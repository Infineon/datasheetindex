"""The document-bound datasheet tools, independent of any agent framework.

:class:`DatasheetTools` wraps a single PDF and exposes the operations the tool
handlers delegate to (build, section/text queries, page inspection, coordinate
grounding). It imports no agent-framework code, so both the framework-neutral
tool defs (:mod:`datasheetindex.tools.defs`) and the SDK adapter
(:mod:`datasheetindex.tools.registry`) can build on it with a one-directional
dependency (``registry -> defs -> bound``).

For backward compatibility, ``DatasheetTools`` is re-exported from
:mod:`datasheetindex.tools.registry`, :mod:`datasheetindex.tools`, and the
top-level :mod:`datasheetindex` package.
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING, cast

from datasheetindex._version import package_version, pymupdf_version
from datasheetindex.core.artifact_cache import (
    ArtifactRecord,
    is_editable_install,
    read_artifact_text,
    read_sidecar,
    remove_sidecar,
    reuse_blocker,
    sha256_file,
    sha256_text,
    sidecar_path,
    write_sidecar,
)
from datasheetindex.core.engine import layout_active, layout_engine
from datasheetindex.core.headings import (
    PageHeadings,
    map_headings,
    mark_section_start,
    next_page_head,
    next_page_note,
    section_at,
)
from datasheetindex.core.locate import TextLocation
from datasheetindex.core.locate import locate_text as locate_text_core
from datasheetindex.core.structure import (
    continuation_at_boundary,
    find_breadcrumb_for_page,
    has_minmax_header,
    minmax_header_pages,
)
from datasheetindex.core.textfile import (
    TextSearchMatch,
    extract_section_text,
    furniture_enabled_by_env,
)
from datasheetindex.core.textfile import search_text as search_text_content
from datasheetindex.core.variants import (
    find_resolving_evidence,
    find_variant_evidence_sections,
    is_exact_part_query,
)
from datasheetindex.index import REGENERATE_TOC_REQUIRES_CLIENT, DatasheetIndex
from datasheetindex.llm.client import (
    VISION_MAX_TOKENS,
    ChatRequestOptions,
    LlmCredentialsMissingError,
    close_llm_client,
    ensure_dotenv_loaded,
    get_vision_client,
    text_model_env,
    text_request_options_env,
    vision_model_env,
    vision_request_options_env,
)
from datasheetindex.llm.figure_captions import (
    DEFAULT_MAX_FIGURE_CAPTIONS,
    validate_max_figure_captions,
)
from datasheetindex.models import (
    DatasheetArtifacts,
    TocNode,
    TocQuality,
    flatten_nodes,
)
from datasheetindex.tools.vision import Detail, inspect_page

if TYPE_CHECKING:
    import pymupdf

    from datasheetindex.llm.client import LlmCallable

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class _BuildOptions:
    output_dir: str
    output_stem: str | None
    include_summaries: bool
    model: str | None
    caption_figures: bool
    max_figure_captions: int
    #: ``DATASHEETINDEX_VISION_MODEL`` as configured, or ``None`` when unset.
    #:
    #: In the key because it changes the captions in the artifact, and ``model``
    #: -- the other thing that does -- has always been keyed. Without it,
    #: pointing captioning at a different model served the previous model's
    #: captions from disk with nothing said, so the knob looked inert to the
    #: person most likely to reach for it: someone switching *because* the
    #: captions were not good enough. Verified before the fix by simulating a
    #: non-editable install (on-disk reuse is off in an editable checkout, so
    #: this is not reachable from a source tree).
    #:
    #: The **env value**, not the resolved model, and the distinction is what
    #: keeps this from being a duplicate: when it is ``None`` the vision model
    #: *is* ``model``, which the field above already keys. Recording a resolved
    #: default here instead would key the same fact twice and drift when the
    #: default moves.
    vision_model: str | None
    #: ``DATASHEETINDEX_MODEL`` as configured, or ``None`` when unset.
    #:
    #: Here for the same reason as ``vision_model``, one layer up: the text
    #: model writes the reconstructed ToC and the summaries, so moving it and
    #: being served the previous model's output from disk is the identical
    #: silent failure. The **env value** again, not the resolved model -- with
    #: the knob unset, ``model`` above already keys what ran.
    #:
    #: Recorded as ``None`` whenever ``model`` is set, because an explicit model
    #: outranks the env var: with one given, the knob cannot reach the artifact,
    #: so keying it would invalidate a still-valid artifact every time an
    #: unrelated deployment default moved. Keying it only where it can actually
    #: decide the model keeps the map from key to effective model total in both
    #: directions -- no two keys share an effective model, and no effective
    #: model spans two keys.
    text_model: str | None
    #: Whether ``DATASHEETINDEX_FURNITURE`` permits header/footer stripping.
    #:
    #: Here for the third time for the same reason as the two model fields:
    #: it changes the **content** of the published artifact -- the text file
    #: keeps or drops every running header and footer -- so an artifact built
    #: one way must not be served for a request that asked for the other.
    #: Without it, building once with stripping on and rebuilding with
    #: ``DATASHEETINDEX_FURNITURE=0`` matched on version, source and options
    #: and served the stale stripped text file, with ``text_sha256`` agreeing
    #: because it hashes that same stale file. The reverse is equally stale.
    #:
    #: The **resolved boolean**, not the raw env string, unlike the model
    #: fields above: the hatch has no per-call argument that could outrank it,
    #: and ``0``/``false``/``no``/``off`` all mean one thing, so recording the
    #: spelling would split one artifact across four keys.
    strip_furniture: bool
    #: Whether this build was explicitly asked to rewrite the ToC with an LLM.
    #:
    #: In the key for the same reason as ``strip_furniture``: it changes the
    #: **content** of the published artifact -- the ToC is reconstructed from
    #: body text rather than read from the bookmarks -- so an artifact built one
    #: way must not be served for a request that asked for the other. Without
    #: it, asking for regeneration after a normal build matched on version,
    #: source and options and served the stale ToC, with ``json_sha256``
    #: agreeing because it hashes that same stale file.
    regenerate_toc: bool
    # Generation settings affect artifact content just as model selection does.
    # Frozen option objects keep the in-memory key stable; asdict serializes them
    # into the same plain dictionaries that the disk sidecar reads back.
    text_request_options: ChatRequestOptions = ChatRequestOptions()
    vision_request_options: ChatRequestOptions = ChatRequestOptions(
        max_output_tokens=VISION_MAX_TOKENS
    )

    def to_dict(self) -> dict[str, object]:
        """The cache key, as recorded in the sidecar.

        Recorded rather than inferred: ``TocNode.to_dict()`` omits empty fields,
        so an absent ``summary`` cannot be told apart from
        ``include_summaries=True`` that produced nothing.

        Built with ``dataclasses.asdict`` rather than a hand-written map so a
        field added to this dataclass is included automatically -- a
        hand-written map can silently omit a new field from the cache key,
        which would let an artifact built one way be served for a request
        that asked for another. A future field that is not JSON-safe now
        fails loudly at ``json.dumps`` instead of silently at the cache key.
        """
        return asdict(self)


class _VisionResolver:
    """Resolve vision capability at most once per ``build_datasheet`` call.

    The in-memory gate, the disk check and ``build()`` are three independent
    construction sites on one path: a populated ``_artifacts`` with pending
    captions, credentials now present, and a sidecar that also has pending
    captions walks memory -> disk -> rebuild. Each stage is correct alone and
    together they would open three clients.

    Per call, never an instance attribute: caching capability on the instance
    would hold a connection pool for the object's lifetime and freeze the
    answer, and credentials appearing between two calls on one instance is
    exactly what the in-memory rule exists to catch.

    Lazy, so the common paths cost nothing: a resolver nobody asks constructs
    nothing at all.
    """

    _UNSET = object()

    def __init__(self, model: str | None) -> None:
        self._model = model
        self._resolved: object = self._UNSET
        self._owned: LlmCallable | None = None

    def get(self) -> object | None:
        """The vision client, constructing at most once. None when unavailable."""
        if self._resolved is not self._UNSET:
            return self._resolved
        candidate: LlmCallable | None = None
        try:
            from datasheetindex.llm.client import create_llm_client

            # ``None`` asks the factory to resolve the deployment's default;
            # it is not a model name of its own.
            candidate = create_llm_client(model=self._model)
        except (ImportError, LlmCredentialsMissingError, OSError):
            candidate = None
        if candidate is not None:
            self._owned = candidate
        self._resolved = get_vision_client(candidate)
        return self._resolved

    def take(self) -> LlmCallable | None:
        """Hand the owned client to ``build()``; ownership stays with the caller.

        Not only what ``get`` returned: a client that turned out not to be
        vision-capable is still the client ``build()`` should use for its
        weak-ToC branch, and constructing a second one there is the cost this
        class exists to avoid.
        """
        return self._owned

    def close(self) -> None:
        """Close what this resolver constructed. Safe to call more than once."""
        if self._owned is not None:
            close_llm_client(self._owned)
            self._owned = None

    def has_client(self) -> bool:
        """Whether any LLM client could be constructed, vision-capable or not.

        The ToC fallback needs a text client, not a vision one -- see ``take``.
        Forces construction through ``get`` so the answer is real, then reports
        on the owned client rather than the vision-filtered result.

        **No rebuild loop exists, and one line of code is why:**
        ``_build_or_reuse`` passes ``resolver.take()`` into ``index.build``, so
        the client this answered True about IS the client the fallback uses.
        The gate and the build cannot disagree, so an artifact invalidated for
        ``toc_fallback_pending`` is rebuilt with the fallback actually running
        and comes back with the flag cleared. A refactor that constructed a
        client inside ``build`` instead would reintroduce the loop: this could
        answer True while ``build`` found nothing, leaving the flag set and
        every later call invalidating and rebuilding forever.

        Not idempotent across ``close()``: closing nulls ``_owned`` but leaves
        ``_resolved`` set, so calling this after ``close()`` answers False even
        though ``get()`` still returns the (now-closed) vision client. Not
        reachable today -- ``close()`` runs in a ``finally`` after
        ``_build_or_reuse`` has already returned -- but do not call either
        method on a resolver past its ``close()``.
        """
        self.get()
        return self._owned is not None


_NO_TOC_HINT = (
    "This PDF has no usable table of contents, so there is no section map to "
    "plan from. Orient by reading pages 1-2 with get_section_text, then locate "
    "content with search_text and read around each hit with get_section_text. "
    "inspect_page renders a page as an image when the extracted text is unclear."
)


#: Bounds on the manifest's figure digest. The manifest is returned by **every**
#: ``build_datasheet`` call, and a scanned datasheet can carry one full-page
#: raster per page, so the digest's size must not track the document's. Both
#: limits are constants, which is what makes the digest O(1): at most
#: ``_MANIFEST_FIGURE_PAGES`` page rows, each carrying at most one caption of at
#: most ``_MANIFEST_CAPTION_CHARS`` characters -- roughly 14 KB in the worst
#: case (up from ~8 KB at the previous 200-character clip), however many
#: figures the ToC JSON holds. Full detail is never duplicated here; it stays
#: in the ToC JSON at ``json_path``.
_MANIFEST_FIGURE_PAGES = 40
#: Measured across the PCN corpus fixture with the current caption prompt:
#: median caption length 325 characters, max 601. 350 keeps the median intact
#: and clips the tail rather than the common case. At this bound the
#: `Mount Compound Supplier` row-label hook (char 310 in the PCN's page-5
#: table caption) survives the clip; `Mold Compound Supplier` (char 367) does
#: not, and is a known, accepted miss -- one surviving supplier hook is
#: enough to tell an agent the table holds supplier data, and 350 is the
#: chosen bound, not raised further to chase the second one.
_MANIFEST_CAPTION_CHARS = 350


def _clip_caption(caption: str) -> str:
    """Bound one caption's length, marking the cut so it is not read as the whole.

    A text-layer caption is a label plus whatever line follows it, which on a
    pathological page can be a paragraph.
    """
    if len(caption) <= _MANIFEST_CAPTION_CHARS:
        return caption
    return caption[: _MANIFEST_CAPTION_CHARS - 3].rstrip() + "..."


def _figure_digest(figures: object) -> dict[str, object]:
    """A bounded per-page digest of the ToC JSON's ``figures`` array.

    The manifest is the only thing the MCP / Agent-SDK agent is *handed*, so
    without this an agent cannot tell that a document has raster content at
    all -- it would have to know to open ``json_path``, which per this
    project's own WSL gotcha may not even be in its filesystem namespace. It is
    a digest rather than the array itself for the reason the bounds above give.

    What it answers: are there figures, how many carry a caption, and which
    pages to reach for with ``inspect_page``. Deliberately tolerant of a
    malformed or absent array -- an artifact is worth serving even if its
    figure index is not, so anything unrecognised is skipped rather than
    raising out of the manifest.
    """
    entries = figures if isinstance(figures, list) else []
    by_page: dict[int, dict[str, object]] = {}
    # The area of the entry currently winning each page's caption slot, kept
    # alongside ``by_page`` rather than folded into it so the comparison below
    # never has to unpack the row it may overwrite.
    best_area_by_page: dict[int, float] = {}
    total = 0
    raster = 0
    captioned = 0
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        page = entry.get("page")
        if not isinstance(page, int):
            continue
        total += 1
        if entry.get("kind") == "raster":
            raster += 1
        caption = entry.get("caption")
        caption = caption.strip() if isinstance(caption, str) else ""
        if caption:
            captioned += 1
        row = by_page.setdefault(page, {"page": page, "figures": 0, "caption": None})
        row["figures"] = cast("int", row["figures"]) + 1
        if caption:
            # The page's largest-area captioned entry wins the row: area is
            # already the signal that ranks caption candidates
            # (``figure_captions._candidate_order``), so a page's most
            # substantial figure -- not merely its topmost -- is what the
            # digest surfaces. An entry with no usable area (e.g. a
            # text-layer "caption" entry, which carries no page_area_pct)
            # sorts last, so a captioned raster region always outranks it.
            # The comparison is strictly "greater than", so a tie keeps
            # whichever entry this loop reached first -- the array's own
            # document order, never a dict or set's -- which is what makes
            # the digest byte-stable across runs.
            area = entry.get("page_area_pct")
            area = area if isinstance(area, (int, float)) else -1.0
            best = best_area_by_page.get(page)
            if best is None or area > best:
                best_area_by_page[page] = area
                row["caption"] = _clip_caption(caption)
    pages = [by_page[page] for page in sorted(by_page)]
    return {
        "total": total,
        "raster": raster,
        "captioned": captioned,
        "pages_with_figures": len(pages),
        "pages": pages[:_MANIFEST_FIGURE_PAGES],
        "truncated": len(pages) > _MANIFEST_FIGURE_PAGES,
    }


def _column_notes(
    text_content: str, start_page: int, end_page: int, head: str | None = None
) -> list[str]:
    """One NOTE naming the range's pages that carry a MIN/TYP/MAX header.

    ``head`` is the top of ``end_page + 1`` that ``get_section_text`` appends
    when a section starts partway down that page. It is named too when it
    carries a header itself, or when ``end_page`` does: those rows are then
    that table running on, usually without a repeated header.

    Measured 2026-12 (architecture doc, "Column NOTE"): GPT-5.1 placed values
    in the wrong column on 21 of 36 blank-cell questions and read the
    markdown table on almost none of them; with this note it read it on most
    runs and the misses fell to 7. Naming the prohibited action and the
    next step mirrors the family NOTE, whose negation was measured.
    """
    pages = minmax_header_pages(text_content, start_page, end_page)
    if head is not None and (
        has_minmax_header(head) or (pages and pages[-1] == end_page)
    ):
        pages.append(end_page + 1)
    if not pages:
        return []
    listed = ", ".join(str(page) for page in pages)
    if len(pages) == 1:
        where, on = f"page {listed} holds a table", "on that page"
    else:
        where, on = f"pages {listed} hold tables", "on each of those pages"
    return [
        f"=== NOTE: {where} with MIN/TYP/MAX columns. This text drops "
        "empty table cells, so the column a value sits in cannot be read from "
        "it. Do NOT report a MIN, TYP or MAX value from the text below; call "
        f"extract_table_markdown {on} and read the column there. ==="
    ]


def _continuation_notes(text_content: str, start_page: int, end_page: int) -> list[str]:
    """Notes for content the requested range cuts at either boundary.

    States only that the publisher marked the adjacent page as continuing. It
    claims nothing about rows or column headers -- a continuation page often
    repeats its headers -- and never asserts that the range is complete.
    """
    notes: list[str] = []
    for title in continuation_at_boundary(text_content, start_page - 1):
        what = f'"{title}", which is' if title else "content"
        notes.append(
            f"=== NOTE: this range opens inside {what} "
            f"continued from page {start_page - 1}. ==="
        )
    for title in continuation_at_boundary(text_content, end_page):
        what = f'"{title}"' if title else "content on this range's last page"
        notes.append(
            f"=== NOTE: {what} is continued on page {end_page + 1}, "
            f"which is outside this range. ==="
        )
    return notes


def _variant_action(nodes: list[TocNode], start_page: int, end_page: int) -> str:
    """A bounded next step that does not claim any candidate is authoritative.

    A lead containing the whole range is left out. Only comparison, selection
    and ordering sections suppress the note, so a read inside a nomenclature
    section still gets one -- and naming that same section would send the
    agent to the text it is already holding.
    """
    candidates = [
        candidate
        for candidate in find_variant_evidence_sections(nodes, limit=None)
        if not candidate.contains(start_page, end_page)
    ]
    if not candidates:
        return (
            "Search for the exact requested part number and verify the value "
            "where that part is explicitly named."
        )

    places = "; ".join(
        f'"{candidate.title}" (page {candidate.start_page})'
        for candidate in candidates[:3]
    )
    return (
        f"Check likely part-specific evidence in {places}, and search for the "
        "exact requested part number before answering."
    )


def _variant_note(
    artifacts: DatasheetArtifacts, start_page: int, end_page: int
) -> list[str]:
    """A note that this range may describe a family rather than one part.

    Emitted at read time, not only at build time, because that is where the
    observed failure happened: the agent held the ToC and page 1, then read a
    features section and answered a per-part question from it. A manifest field
    fires many turns before that moment.

    Suppressed inside strong variant evidence, where repeating the warning
    would add noise while the agent is already comparing individual parts.
    """
    variant = artifacts.json_data.get("multi_variant")
    if not variant:
        return []

    family = variant.get("family", "")
    # A wide read that merely spans an evidence section still needs the warning;
    # suppress it only when the complete request is already inside a section
    # whose title says it compares, selects, or orders individual variants.
    if any(
        section.contains(start_page, end_page)
        for section in find_resolving_evidence(artifacts.nodes)
    ):
        return []

    # The imperative phrasing is measured, not stylistic. Driving a live
    # Sonnet agent through the MCP server on the PSoC Control C3 datasheet,
    # with only the five datasheet tools available, n=10 per variant:
    #
    #   descriptive  ("may describe the family ... are tabulated in X")   1/10
    #   directive without negation ("The text below describes the
    #     family ... To answer about a specific part, read X first")      5/10
    #   explicit prohibition plus required next step                     10/10
    #
    # Fisher exact p < 0.001 against the descriptive form; the unmodified
    # library answers 0/9. **The negation is load-bearing** -- dropping it
    # for the gentler phrasing costs half the benefit, so do not soften this
    # on style grounds. The descriptive runs all stopped at 5 turns (build,
    # read the features section, answer) where these take 6-11 and go seek
    # part-specific evidence: naming the prohibited action AND a required
    # next step is what changed behaviour. The original measurement named
    # PSoC's ordering table; the generalized candidate ranking is separately
    # covered by the multi-vendor corpus and must not inherit that 10/10 claim.
    #
    # The obvious objection -- that an imperative this blunt misfires when
    # the detector is wrong -- was measured too. Forcing the flag onto a
    # genuinely single-part datasheet and asking a plainly answerable
    # question, n=6: 6/6 correct with and without the note, 4.3 turns
    # against a 4.2-turn control. A false positive costs nothing here, which
    # is what makes the aggressive phrasing defensible. Literature on
    # negation (ironic rebound, negation instability) concerns negating the
    # *content* of an answer; this negates a *procedure* and names the
    # alternative in the same sentence, so the model always has somewhere
    # to go. Re-run both comparisons before changing any of it.
    named = f" ({family})" if family else ""
    note = (
        f"=== NOTE: this datasheet covers a product family{named}. Do NOT "
        f"report a per-part answer from the text below: it describes the "
        f"family, and a given part may not have what it names."
    )
    note += f" {_variant_action(artifacts.nodes, start_page, end_page)}"
    return [note + " ==="]


class DatasheetTools:
    """Wraps datasheetindex tools with a bound PDF document."""

    def __init__(self, pdf_path: str) -> None:
        self.pdf_path = pdf_path
        self._index = DatasheetIndex(pdf_path)
        self._artifacts: DatasheetArtifacts | None = None
        self._heading_cache: (
            tuple[DatasheetArtifacts, dict[int, PageHeadings]] | None
        ) = None
        self._build_options: _BuildOptions | None = None

    def __enter__(self) -> DatasheetTools:
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:  # noqa: ANN001
        self.close()

    @property
    def doc(self) -> pymupdf.Document:
        """Lazy-open the PDF document."""
        return self._index.doc

    @property
    def _doc(self) -> pymupdf.Document | None:
        """Expose current bound document state for compatibility/tests."""
        return self._index._doc

    def close(self) -> None:
        """Close the underlying PDF document."""
        self._index.close()
        self._artifacts = None
        self._build_options = None

    def inspect_page(
        self,
        page: int,
        region: dict[str, float] | None = None,
        dpi: int | None = None,
        detail: Detail = "medium",
    ) -> list[dict]:
        """Render a PDF page as an image for visual inspection.

        Delegates to ``datasheetindex.tools.vision.inspect_page`` with the
        bound document. Defaults to ``detail="medium"`` (100 dpi, ~1150
        vision tokens per page on the Anthropic ``(W*H)/750`` formula)
        because this is the agent-surface wrapper: most loop calls don't
        need 150-dpi footnote fidelity. See ``vision.inspect_page`` for
        the full tier semantics.
        """
        return inspect_page(self.doc, page, region=region, dpi=dpi, detail=detail)

    def locate_text(
        self,
        query: str | list[str],
        *,
        page: int | None = None,
        max_results: int = 20,
    ) -> list[TextLocation]:
        """Map a string to its bounding box(es) on a page.

        Works off the live PDF (`self.doc`); unlike `search_text`/`get_section_text`
        it does NOT require `build_datasheet` to have been called.
        """
        return locate_text_core(self.doc, query, page=page, max_results=max_results)

    def extract_table_markdown(self, page: int) -> str:
        """Extract a single page as layout-aware markdown with table structure.

        Requires ``pymupdf4llm``, bundled with ``pymupdf>=2.0``. Returns markdown
        with proper table formatting using ``|`` delimiters.

        The import and the call both happen inside ``layout_engine()``. Doing
        the import outside it would let a concurrent ``classic_tables()``
        restore a stale ``None`` over the freshly installed hook, after which
        every call here raises ``TypeError``.

        ``header=False, footer=False`` drop the running page furniture. The
        layout pass classifies ``page-header`` / ``page-footer`` blocks and we
        are already paying for it, so suppressing them costs nothing and keeps
        the running header, the footer and the bare page number out of every
        extracted table -- roughly 86 characters per page on the PSoC 6
        datasheet, and noise the agent would otherwise have to read past.

        ``use_ocr=False`` keeps the call off **stdout**. pymupdf4llm 2.0's
        layout parser probes for an OCR backend on every call and reports what
        it found -- with no backend installed, "Warning: RapidOCR is missing"
        -- through a bare ``print()`` and ``pymupdf.message()``, both on
        stdout: noise in every Python caller's output, and on the MCP stdio
        wire for anything still buffered when the transport restores fd 1 at
        exit (mcp 2.x diverts fd 1 to stderr only while it serves). A
        ``redirect_stdout`` would not do: ``pymupdf.message`` writes to the
        stream PyMuPDF bound at import. Nothing is lost by it in practice: no
        OCR backend is a dependency of this package, so OCR could only run
        where a host had installed one, and these are born-digital datasheets
        whose text layer is the source this tool reads.

        The three flags are **layout-only**, and they are passed only when
        ``layout_active()`` says the layout branch will actually be taken. An
        importable pymupdf4llm whose own ``import pymupdf.layout`` failed
        serves the classic renderer instead, which swallows unknown keywords
        into ``**kwargs`` and ``print()``s a notice about them to stdout --
        the same wire. See ``layout_active``.
        """
        total = len(self.doc)
        if page < 1 or page > total:
            raise ValueError(f"page must be between 1 and {total}")
        with layout_engine() as pymupdf4llm:
            # Empty on the classic branch: see the docstring.
            layout_only = (
                {"header": False, "footer": False, "use_ocr": False}
                if layout_active(pymupdf4llm)
                else {}
            )
            return pymupdf4llm.to_markdown(
                self.doc,
                pages=[page - 1],
                show_progress=False,
                **layout_only,
            )

    def build_datasheet(
        self,
        output_dir: str | None = None,
        output_stem: str | None = None,
        include_summaries: bool = False,
        model: str | None = None,
        force_rebuild: bool = False,
        caption_figures: bool = True,
        max_figure_captions: int = DEFAULT_MAX_FIGURE_CAPTIONS,
        regenerate_toc: bool = False,
    ) -> DatasheetArtifacts:
        """Build and cache datasheet artifacts for later MCP queries.

        ``regenerate_toc`` is **appended**, not inserted mid-signature, and
        deliberately: this is a public entry point with external consumers, and
        ``DatasheetIndex.build`` appends it too. Adding it between
        ``force_rebuild`` and ``caption_figures`` shifted positions 6-8, so an
        existing positional call silently bound its ``caption_figures``
        argument to ``regenerate_toc`` -- enabling LLM regeneration nobody
        asked for -- and its caption cap to ``caption_figures``. Keep the two
        entry points' tails in the same order.
        """
        # Normalised exactly as ``create_llm_client`` resolves it, and once, so
        # that "did the caller name a model?" has one answer on this path. The
        # two disagreed while this read the raw string and the factory stripped
        # it: ``model=" "`` is truthy but strips to nothing, so the factory
        # resolved through ``DATASHEETINDEX_MODEL`` while the key below recorded
        # ``text_model=None`` -- two different models sharing one cache key, and
        # a stale artifact served. It also slipped past the summaries guard,
        # which then wrote summaries from a model the caller never named.
        named_model = (model or "").strip() or None
        if include_summaries and named_model is None:
            raise ValueError("--include-summaries requires --model")
        # Validate before invalidating. ``build()`` would reject this cap too,
        # but only after ``_build_or_reuse`` has already removed the sidecar, so
        # a rejected call would destroy a valid cache on its way to raising.
        validate_max_figure_captions(max_figure_captions)

        # Before anything reads a DATASHEETINDEX_* variable, and before the
        # output-dir resolver in particular: ``.env`` must be folded in once, at
        # the top, or the answer depends on which reader ran first. Doing it
        # here rather than at each reader keeps that true for variables added
        # later, which is the shape of bug this just fixed for the model names.
        ensure_dotenv_loaded()

        # Resolve once so the cache key is the actual destination path -- two
        # successive calls with output_dir=None must miss the cache if the
        # resolver default has changed between them (e.g. env var rebound).
        from datasheetindex.index import resolve_default_output_dir

        resolved_output_dir = (
            output_dir
            if output_dir is not None and output_dir.strip()
            else resolve_default_output_dir()
        )

        options = _BuildOptions(
            output_dir=resolved_output_dir,
            output_stem=output_stem,
            include_summaries=include_summaries,
            model=named_model,
            caption_figures=caption_figures,
            max_figure_captions=max_figure_captions,
            vision_model=vision_model_env(),
            text_model=None if named_model else text_model_env(),
            # Read here, after ensure_dotenv_loaded above, so a ``.env`` that
            # sets the hatch keys the same value ``scan_pages`` will act on.
            strip_furniture=furniture_enabled_by_env(),
            regenerate_toc=regenerate_toc,
            text_request_options=text_request_options_env(),
            vision_request_options=vision_request_options_env(),
        )
        # One resolver for the whole call, closed however the call exits. Both
        # gates and the rebuild ask it, so a walk through all three opens one
        # client rather than three.
        resolver = _VisionResolver(named_model)
        try:
            # Refuse an impossible request BEFORE ``_build_or_reuse`` reaches
            # its ``remove_sidecar``. ``index.build`` raises this too, and that
            # guard stays -- it covers the Python API path -- but it fires only
            # after the cache has already been invalidated, so on a keyless
            # install a ``regenerate_toc=True`` call destroyed the sidecar of a
            # perfectly good artifact on its way to failing, costing a full
            # rebuild in the next process. Same resolver, so the probe is the
            # very client the build would have used; see ``has_client``.
            if regenerate_toc and not resolver.has_client():
                raise RuntimeError(REGENERATE_TOC_REQUIRES_CLIENT)
            return self._build_or_reuse(options, resolver, force_rebuild)
        finally:
            resolver.close()

    def _build_or_reuse(
        self,
        options: _BuildOptions,
        resolver: _VisionResolver,
        force_rebuild: bool,
    ) -> DatasheetArtifacts:
        """The body of ``build_datasheet``, minus the resolver's lifecycle."""
        if (
            not force_rebuild
            and self._artifacts is not None
            and self._build_options == options
            # A degraded artifact must not be served from memory either. The MCP
            # path holds one instance per document across a session, so this is
            # the commonest retry there is; without this condition the disk rule
            # would never get a chance to run.
            and not self._artifacts.llm_enrichment_incomplete
            and self._artifacts.json_path is not None
            and self._artifacts.json_path.exists()
            and self._artifacts.text_path is not None
            and self._artifacts.text_path.exists()
            # Pending captions are not a defect, so the artifact above is
            # complete and every check so far has passed it. They become a
            # reason to rebuild only once vision capability actually exists --
            # which is why this and the toc_fallback_pending clause below are
            # last: the probe is real, and it must not be constructed on a
            # path that was going to reject the artifact anyway.
            and not (
                self._artifacts.figure_captions_pending > 0
                and resolver.get() is not None
            )
            and not (self._artifacts.toc_fallback_pending and resolver.has_client())
        ):
            return self._artifacts

        stem = self._index.artifact_stem(options.output_stem)
        sidecar = sidecar_path(options.output_dir, stem)

        if not force_rebuild:
            reused = self._reuse_from_disk(sidecar, options, resolver)
            if reused is not None:
                self._artifacts = reused
                self._build_options = options
                return reused

        # Invalidate, write data, publish. Removing the sidecar first means a
        # concurrent reader either finds no sidecar and rebuilds, or finds one
        # and must match both artifact hashes.
        remove_sidecar(sidecar)

        # Fingerprint the source BEFORE the build reads it, not after: a build
        # can take several seconds (enrich_with_table_counts re-opens the path
        # from disk in its own scan workers), and hashing post-build would
        # record whatever replaced the file during that window rather than
        # what PyMuPDF actually built from. Best effort -- a fingerprinting
        # problem here must skip the sidecar, never fail the build.
        source_sha256: str | None = None
        source_size: int | None = None
        try:
            source_path = Path(self._index._resolve_pdf_source())
            source_sha256 = sha256_file(source_path)
            source_size = source_path.stat().st_size
        except Exception:
            logger.debug(
                "Could not fingerprint the source before the build; the "
                "sidecar write will be skipped",
                exc_info=True,
            )

        # A probe the resolver already built is handed to the build rather than
        # discarded and reconstructed -- the resolver still owns it and closes
        # it. Only an explicit model that no gate has already resolved needs a
        # client of its own here.
        llm_callable = resolver.take()
        owned_here = None
        try:
            if llm_callable is None and options.model is not None:
                from datasheetindex.llm.client import create_llm_client

                owned_here = create_llm_client(model=options.model)
                llm_callable = owned_here

            artifacts = self._index.build(
                output_dir=options.output_dir,
                output_stem=options.output_stem,
                include_summaries=options.include_summaries,
                llm_callable=llm_callable,
                caption_figures=options.caption_figures,
                max_figure_captions=options.max_figure_captions,
                regenerate_toc=options.regenerate_toc,
            )
        finally:
            close_llm_client(owned_here)

        self._write_build_sidecar(
            sidecar, options, artifacts, source_sha256, source_size
        )

        self._artifacts = artifacts
        self._build_options = options
        return artifacts

    def _reuse_from_disk(
        self, sidecar: Path, options: _BuildOptions, resolver: _VisionResolver
    ) -> DatasheetArtifacts | None:
        """Return artifacts loaded from disk, or None to rebuild.

        Every failure degrades to a rebuild, so the caller needs no error
        handling. Artifact content is validated by hashing the bytes actually
        read: hashing after the read rather than stat-ing before it closes the
        mixed-generation window entirely instead of narrowing it, so a pair
        straddling a concurrent write, or left mixed by a crash between the two
        writes, fails and rebuilds.

        Every rejection goes through one log line with a stable token, so a test
        can assert *which* check rejected a record rather than only that a
        rebuild happened.

        ``resolver`` is asked last and only when it can change the answer.
        Probing means constructing a real HTTP client, so a version bump, a
        changed source or a fully captioned artifact must reach their verdict
        without one.
        """
        if is_editable_install():
            logger.debug("Not reusing on-disk artifacts: %s", "editable_install")
            return None

        record = read_sidecar(sidecar)
        if record is None:
            logger.debug("Not reusing on-disk artifacts: %s", "no_sidecar")
            return None

        # Resolve first: a fresh instance holding a URL has nothing on disk to
        # hash yet, and a local path may still need the WSL/Windows translation.
        # Hash the resolved file.
        try:
            source_path = self._index._resolve_pdf_source()
        except Exception:
            logger.debug(
                "Not reusing on-disk artifacts: %s",
                "source_unresolvable",
                exc_info=True,
            )
            return None

        try:
            blocker = reuse_blocker(
                record,
                source_path=source_path,
                build_options=options.to_dict(),
                running_version=package_version(),
                running_pymupdf_version=pymupdf_version(),
            )
        except OSError:
            logger.debug("Not reusing on-disk artifacts: %s", "source_unreadable")
            return None
        if blocker is not None:
            logger.debug("Not reusing on-disk artifacts: %s", blocker)
            return None

        directory = Path(options.output_dir)
        json_path = directory / record.json_name
        text_path = directory / record.text_name
        try:
            json_text = read_artifact_text(json_path)
            text_content = read_artifact_text(text_path)
        except (OSError, UnicodeDecodeError):
            logger.debug("Not reusing on-disk artifacts: %s", "artifact_unreadable")
            return None

        if sha256_text(json_text) != record.json_sha256:
            logger.debug("Not reusing on-disk artifacts: %s", "json_hash_mismatch")
            return None
        if sha256_text(text_content) != record.text_sha256:
            logger.debug("Not reusing on-disk artifacts: %s", "text_hash_mismatch")
            return None

        try:
            json_data = json.loads(json_text)
            nodes = [TocNode.from_dict(entry) for entry in json_data["toc"]]
            toc_quality = TocQuality.from_dict(record.toc_quality)
        except (KeyError, TypeError, ValueError, json.JSONDecodeError):
            logger.warning(
                "Not reusing on-disk artifacts: %s",
                "deserialization_failed",
                exc_info=True,
            )
            return None

        # Last, because it is the only check that costs a connection: an
        # artifact whose captions are pending is reused as-is while vision
        # remains unavailable, and invalidated the moment capability appears.
        # Distinct from llm_enrichment_incomplete above, which is a transient
        # failure worth retrying; this is a stable fact about the environment.
        if record.figure_captions_pending > 0 and resolver.get() is not None:
            logger.debug("Not reusing on-disk artifacts: %s", "figure_captions_pending")
            return None

        # Same reasoning as above, for the ToC fallback's own no-client fact:
        # reused as-is while no client exists, invalidated once one does.
        if record.toc_fallback_pending and resolver.has_client():
            logger.debug("Not reusing on-disk artifacts: %s", "toc_fallback_pending")
            return None

        logger.info("Reusing valid on-disk artifacts from %s", json_path)
        return DatasheetArtifacts(
            json_path=json_path,
            text_path=text_path,
            json_data=json_data,
            text_content=text_content,
            toc_quality=toc_quality,
            # From the deliverable, not the sidecar: the JSON is the one copy
            # of this fact, and its hash was checked above. The default is
            # unreachable in practice -- ``reuse_blocker`` rejects on
            # ``version_changed`` before any artifact predating the field
            # could be read -- and "none" is the honest answer if it ever is.
            toc_source=str(json_data.get("toc_source", "none")),
            nodes=nodes,
            llm_enrichment_incomplete=record.llm_enrichment_incomplete,
            llm_enrichment_notes=record.llm_enrichment_notes,
            figure_captions_pending=record.figure_captions_pending,
            toc_fallback_pending=record.toc_fallback_pending,
        )

    def _write_build_sidecar(
        self,
        sidecar: Path,
        options: _BuildOptions,
        artifacts: DatasheetArtifacts,
        source_sha256: str | None,
        source_size: int | None,
    ) -> None:
        """Record this build's fingerprint. Best effort.

        A sidecar write failure must not fail the build: the artifacts are
        correct and caching is infrastructure, mirroring ``_safe_close`` in
        ``defs.py`` where cleanup failure is logged rather than allowed to
        discard a good result.

        The two deliverables' hashes ARE taken from the files as written
        rather than from in-memory values, so the record cannot disagree with
        what is on disk -- that reasoning holds because they do not exist
        until the build writes them. It does NOT extend to the source: that
        file exists before and throughout the build, so hashing it here,
        after ``self._index.build()`` has already returned, would fingerprint
        whatever is on disk *now*, which is not necessarily what PyMuPDF
        actually read if the source was replaced in place while the build was
        running. ``source_sha256``/``source_size`` are therefore passed in,
        captured by the caller before the build started. As a second guard,
        the source is re-hashed here and compared against that pre-build
        value; a mismatch means the source changed during the build, and the
        sidecar write is skipped rather than recording the wrong generation.
        """
        if source_sha256 is None or source_size is None:
            logger.debug(
                "No pre-build source fingerprint available; skipping the sidecar write"
            )
            return
        try:
            if artifacts.json_path is None or artifacts.text_path is None:
                return
            source_path = Path(self._index._resolve_pdf_source())
            if sha256_file(source_path) != source_sha256:
                logger.warning(
                    "Source %s changed while the build was running; skipping "
                    "the sidecar write so a mismatched generation is never "
                    "recorded",
                    source_path,
                )
                return
            quality = artifacts.toc_quality
            record = ArtifactRecord(
                source_sha256=source_sha256,
                source_size=source_size,
                build_options=options.to_dict(),
                datasheetindex_version=package_version(),
                pymupdf_version=pymupdf_version(),
                json_name=artifacts.json_path.name,
                json_sha256=sha256_file(artifacts.json_path),
                text_name=artifacts.text_path.name,
                text_sha256=sha256_file(artifacts.text_path),
                toc_quality=quality.to_dict() if quality is not None else {},
                llm_enrichment_incomplete=artifacts.llm_enrichment_incomplete,
                llm_enrichment_notes=artifacts.llm_enrichment_notes,
                figure_captions_pending=artifacts.figure_captions_pending,
                toc_fallback_pending=artifacts.toc_fallback_pending,
            )
            write_sidecar(sidecar, record)
        except Exception:
            logger.warning(
                "Could not write the build sidecar; the artifacts are valid but "
                "will be rebuilt next time",
                exc_info=True,
            )

    def get_artifact_manifest(self) -> dict[str, object]:
        """Return a compact summary of the currently built artifacts.

        When the PDF has no usable ToC the agent has no section map to plan
        from, and the tool descriptions' "pass start_page/end_page from ToC
        nodes" advice is dead. Carry a hint that redirects it to search_text.
        Keyed off the returned ToC being empty -- the outcome the agent faces --
        not off LLM availability: a rejected fallback candidate leaves the ToC
        empty with credentials present.

        ``figures`` is a bounded digest of the ToC JSON's ``figures`` array, not
        the array (see ``_figure_digest``). It is always present, so an empty
        digest distinguishes "no raster content" from "an artifact that predates
        the figure index".
        """
        artifacts = self._require_artifacts()
        manifest: dict[str, object] = {
            "source": artifacts.json_data.get("source"),
            "total_pages": self._total_pages(artifacts),
            "json_path": (
                str(artifacts.json_path) if artifacts.json_path is not None else None
            ),
            "text_path": (
                str(artifacts.text_path) if artifacts.text_path is not None else None
            ),
            "toc_quality": artifacts.json_data.get("toc_quality"),
            "toc_source": artifacts.toc_source,
            "toc": artifacts.json_data.get("toc"),
            "figures": _figure_digest(artifacts.json_data.get("figures")),
        }
        # Only published when true, and only then does it cost tokens. The
        # digest above reports `raster` and `captioned` but never *why*
        # `captioned` is 0, so an agent behind a rejected certificate sees
        # {raster: 12, captioned: 0} and cannot tell it from a document with
        # nothing captionable -- and keeps asking for captions that can never
        # arrive. Same wall the 0.25.0 figures digest was added to climb.
        if artifacts.json_data.get("figure_captions_blocked"):
            manifest["figure_captions_blocked"] = True
        # Published only when the datasheet covers a product family, for the
        # same reason as the key above: absent means "no news", so the key's
        # presence is itself the signal. Without it the agent cannot tell a
        # family datasheet from a single-part one, and answers a per-part
        # question from family-level body text -- the observed failure.
        variant = artifacts.json_data.get("multi_variant")
        if variant:
            manifest["multi_variant"] = variant
        if not manifest["toc"]:
            manifest["hint"] = _NO_TOC_HINT
        return manifest

    def get_section_text(self, start_page: int, end_page: int) -> str:
        """Return extracted text for a page range from the latest build.

        The result has up to four parts, in order:

        1. A position header: ``=== Page X of N ===`` for a single-page read,
           ``=== Pages X-Y of N ===`` for a multi-page range.
        2. Zero or more ``=== NOTE: ... ===`` lines, of three kinds. The first,
           when the datasheet covers a product family, says the text may
           describe the family rather than one part and names likely comparison,
           selection, ordering, or nomenclature sections; it is
           omitted when the range lies inside strong variant evidence. The rest
           are emitted when the requested range cuts content the publisher
           marked as continuing onto an adjacent page, at the head of the
           range, the tail, or both; either boundary can carry more than one
           marker (e.g. a page opening with two continued tables). The last,
           when pages in the range carry a MIN/TYP/MAX column header, names
           them and sends the agent to ``extract_table_markdown``: this text
           drops empty table cells, so a value's column cannot be read from
           it. The ``===``
           wrapper is what marks the line as tool framing rather than document
           content: real datasheets sometimes contain their own literal
           ``NOTE:`` lines in body text.
        3. The section text, WITH ``--- PAGE N ---`` markers so the agent can
           orient within the range. When a section heading starts partway down
           the first page, a ``=== SECTION STARTS: ... ===`` line precedes it:
           the text above it is the previous section's tail.
        4. When a section starts partway down page ``end_page + 1``, the text
           above its heading -- the tail of the section this range ends in --
           after a ``=== Continued from the top of page N ... ===`` line and
           that page's ``--- PAGE N ---`` marker. Ranges tile whole pages, so
           without this a read of a section's own range dropped every row
           printed above the next heading. If a section starts there but its
           heading cannot be located, nothing is appended; a NOTE in part 2
           names the page instead.

        The absence of a NOTE means none was detected. It is not a completeness
        claim: content can spill across a page break with no marker at all.
        """
        artifacts = self._require_artifacts()
        total_pages = self._total_pages(artifacts)
        if start_page < 1 or end_page > total_pages or start_page > end_page:
            raise ValueError(
                f"start_page/end_page must satisfy "
                f"1 <= start_page <= end_page <= {total_pages}"
            )
        if start_page == end_page:
            header = f"=== Page {start_page} of {total_pages} ==="
        else:
            header = f"=== Pages {start_page}-{end_page} of {total_pages} ==="
        headings = self._headings(artifacts)
        head = None
        if end_page < total_pages:
            head = next_page_head(artifacts.text_content, end_page + 1, headings)
        notes = _variant_note(artifacts, start_page, end_page)
        notes += _continuation_notes(artifacts.text_content, start_page, end_page)
        notes += _column_notes(artifacts.text_content, start_page, end_page, head)
        if end_page < total_pages:
            note = next_page_note(end_page + 1, headings)
            if note is not None:
                notes.append(note)
        section = mark_section_start(
            extract_section_text(artifacts.text_content, start_page, end_page),
            start_page,
            headings,
        )
        parts = [header, *notes, section]
        if head is not None:
            parts.append(head)
        return "\n".join(parts)

    def variant_search_note(
        self, query: str | list[str], matches: list[TextSearchMatch]
    ) -> str | None:
        """Return one family-applicability caveat for an exposed search result.

        Kept out of ``search_text`` itself so the supported Python API retains
        its list return type. The agent-tool adapter has a response envelope
        where this can be attached once per call rather than repeated on every
        hit.

        A hit needs the caveat unless it sits inside comparison, selection, or
        ordering evidence, or was produced by a pattern naming one family
        member (see ``is_exact_part_query``): that hit is the exact-part
        evidence the note would otherwise tell the agent to go and search for.
        """
        artifacts = self._require_artifacts()
        variant = artifacts.json_data.get("multi_variant")
        if not variant or not matches:
            return None

        family = variant.get("family", "")
        resolving = find_resolving_evidence(artifacts.nodes)

        def needs_note(match: TextSearchMatch) -> bool:
            # A single-string search leaves hits untagged; a list tags each.
            pattern = match.get("pattern", query if isinstance(query, str) else "")
            if is_exact_part_query(pattern, family):
                return False
            page = match["page"]
            return not any(section.contains(page, page) for section in resolving)

        pages = [match["page"] for match in matches if needs_note(match)]
        if not pages:
            return None

        named = f" ({family})" if family else ""
        # A lead is dropped only when it holds every hit that raised the note,
        # the search counterpart of a read wholly inside that section.
        action = _variant_action(artifacts.nodes, min(pages), max(pages))
        return (
            f"This datasheet covers a product family{named}. A search hit "
            "outside a part-specific comparison, selection, or ordering "
            "section shows that the family documentation names the term; it "
            f"does not establish that every part has it. {action}"
        )

    def search_text(
        self,
        query: str | list[str],
        *,
        page: int | None = None,
        case_sensitive: bool = False,
        max_results: int = 20,
    ) -> list[TextSearchMatch]:
        """Search the built page-matched text and return page-aware snippets.

        ``query`` may be a single pattern or a list of patterns searched in one
        call (each match is tagged with the ``pattern`` that produced it). Every
        match is enriched with the ToC ``breadcrumb`` of the section that
        contains its page, when one is found.
        """
        artifacts = self._require_artifacts()
        total_pages = self._total_pages(artifacts)
        if page is not None and (page < 1 or page > total_pages):
            raise ValueError(f"page must be between 1 and {total_pages}")
        matches = search_text_content(
            artifacts.text_content,
            query,
            page=page,
            case_sensitive=case_sensitive,
            max_results=max_results,
        )
        if artifacts.nodes:
            headings = self._headings(artifacts)
            # Matches commonly cluster on a few pages; resolve each page's
            # breadcrumb once rather than re-walking the ToC per match. A page
            # where a section starts mid-page has more than one owner, so
            # there the lookup goes by the match's position instead.
            breadcrumb_by_page: dict[int, str | None] = {}
            flat_nodes: list[TocNode] | None = None
            for match in matches:
                page_number = match["page"]
                entry = headings.get(page_number, PageHeadings())
                if entry.mid and not entry.uncertain:
                    if flat_nodes is None:
                        flat_nodes = flatten_nodes(artifacts.nodes)
                    owner = section_at(
                        flat_nodes, headings, page_number, match["start"]
                    )
                    breadcrumb = owner.breadcrumb if owner else None
                else:
                    if page_number not in breadcrumb_by_page:
                        breadcrumb_by_page[page_number] = find_breadcrumb_for_page(
                            artifacts.nodes, page_number
                        )
                    breadcrumb = breadcrumb_by_page[page_number]
                if breadcrumb:
                    match["breadcrumb"] = breadcrumb
        return matches

    def captions_blocked(self) -> bool:
        """True when this build's captioning failed permanently, for every figure.

        Read by the zero-hit ``search_text`` note, whose standing advice is to
        steer by a caption -- which on such a build does not exist and cannot
        arrive. Absent on a healthy artifact and on anything built before
        0.36.0, so ``.get`` rather than ``[]``.
        """
        return bool(self._require_artifacts().json_data.get("figure_captions_blocked"))

    def has_raster_figures(self) -> bool:
        """True when the built artifacts index at least one raster region.

        Raster regions are the content ``search_text`` cannot see: a table or
        label placed as an image carries no text layer. Text-layer caption
        entries deliberately do not count -- their words ARE searchable, so a
        document holding only those has nothing hidden from a search, and
        steering the agent to ``inspect_page`` over it would waste a turn.
        """
        figures = self._require_artifacts().json_data.get("figures")
        if not isinstance(figures, list):
            return False
        return any(
            isinstance(figure, dict) and figure.get("kind") == "raster"
            for figure in figures
        )

    def _require_artifacts(self) -> DatasheetArtifacts:
        if self._artifacts is None:
            raise RuntimeError(
                "No datasheet artifacts available. Call build_datasheet first."
            )
        return self._artifacts

    def _headings(self, artifacts: DatasheetArtifacts) -> dict[int, PageHeadings]:
        """Heading positions for ``artifacts``, located once per loaded build.

        Derived from the text and the ToC alone, so a cold build and a disk
        reuse get the same answer and nothing needs persisting.
        """
        cached = getattr(self, "_heading_cache", None)
        if cached is not None and cached[0] is artifacts:
            return cached[1]
        headings = map_headings(artifacts.nodes, artifacts.text_content)
        self._heading_cache = (artifacts, headings)
        return headings

    def _total_pages(self, artifacts: DatasheetArtifacts) -> int:
        total_pages = artifacts.json_data.get("total_pages")
        if not isinstance(total_pages, int):
            raise RuntimeError("Built artifacts are missing total_pages")
        return total_pages

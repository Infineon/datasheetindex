# Changelog

All notable changes to this project will be documented in this file.

## [0.49.1] - 2026-12-18

### Changed
- Architecture doc, "The agent's ToC is indented text": a GPT-6 Luna
  replication (navigation 36 vs 36 of 36, table questions 99 vs 95 of 108,
  21-30% fewer prompt tokens with text), a corrected GPT-5.1 table score (89,
  not 90; the A/B grader passed PSoC 6 answers that swap flash and SRAM), and
  a legend hint toward `extract_table_markdown` that was tested and not
  adopted: it helped only GPT-5.1, which is being retired.
- **Dependency refresh.** `uv lock --upgrade`: pymupdf, pymupdf-layout and
  pymupdf4llm 2.2 -> 2.3 (MuPDF 1.28.7), openai 3.71.0 -> 3.73.0,
  claude-agent-sdk 0.2.195 -> 0.2.199, ty 1.4.0 -> 1.5.0, ruff 0.17.7 ->
  0.17.8, plus transitive patch and minor moves. Hooks: uv-pre-commit 0.14.0,
  ruff v0.17.8, ty v1.5.0. No floor or cap changed.
  - **PyMuPDF 2.3 changes the text artifact, not table counts.** Its
    `get_text()` rework (pymupdf/PyMuPDF#5319) segments blocks more finely.
    Built without an LLM over the 32-document corpus, 24 text artifacts
    differ from 2.2, nearly all as block order within a page with the same
    words. Table counts and `has_tables` are identical on every document.
    Two visible effects: a page number that 2.2 merged into a footer block is
    now a block of its own, and a block with no letters is never furniture,
    so it stays in the text (ATmega328P: on all 146 even pages); and figure
    captions lose glued-on plot labels (`DC3I Figure 5-8. ...` on LM358).
    Consumers already get 2.3 from the unchanged `pymupdf>=2.1`; the artifact
    cache keys on `pymupdf.VersionBind`, so cached 2.2 artifacts rebuild.
  - **PyMuPDF 2.3's `get_text(sort=True)` drops glyphs** that plain
    `get_text()` and `"blocks"` keep (TLE9350 page 28 loses an `8°` label and
    a `Max.`). The library never calls `sort=True`; one real-PDF test used it
    as an order-insensitive oracle and now compares against plain
    `get_text()`.
  - Nothing adopted: openai 3.72-3.73 change Retry-After parsing and add
    Responses and agent-session surface this library does not call; ty 1.5
    raises no new findings in the default environment.
- `benchmark/uv.lock` keeps its pins, including pymupdf 2.2, since it takes
  security updates only. Only its record of the local `datasheetindex`
  version is corrected (0.49.0 -> 0.49.1).

## [0.49.0] - 2026-12-16

### Changed
- **`build_datasheet` sends the agent's ToC as indented text, not JSON.** The
  manifest stays a JSON text block, minus `toc`; a non-empty ToC follows as a
  second text block, one section per line (`Title | p.5-7 | tables=2 |
  boilerplate: legal`, two spaces of indent per level, a one-line legend). The
  fields are those of the slim ToC from 0.47.0. Measured over 864 runs (48
  questions, 3 models, 3 repeats): 403/432 correct with JSON against 401/432
  with text, with every miss read by hand, while prompt tokens per question
  fell 16-36% for Sonnet 5.5 and GPT-5.1 and 6-15% for Qwen 3.8 27B. On the
  corpus the manifest is 37-40% smaller on large documents (PIC16F887 27.5K
  -> 16.9K tokens). The Python API, `get_artifact_manifest()` and the ToC
  JSON artifact are unchanged.
  - **Host note:** a `build_datasheet` result now carries two text blocks when
    the document has a ToC. Block 0 still parses as the manifest JSON, but it
    no longer has a `toc` key; read the ToC from `get_artifact_manifest()` or
    the JSON at `json_path`.
- **Dependency refresh.** `uv lock --upgrade`: openai 3.63.0 -> 3.71.0,
  httpx2 and httpcore2 2.18.0 -> 2.18.1, claude-agent-sdk 0.2.189 -> 0.2.195,
  ty 1.1.0 -> 1.4.0, ruff 0.17.6 -> 0.17.7, plus transitive moves including
  two majors that only `mcp` and `onnxruntime` use: sse-starlette 3.7.1 ->
  4.0.1 (its SSE close handler now runs to completion; nothing here imports
  it) and flatbuffers 25.12.19 -> 26.12.11. Hooks: uv-pre-commit 0.13.16,
  ruff v0.17.7, ty v1.4.0. No floor or cap changed.
  - Nothing adopted: the openai releases add API surface this library does
    not call (the one breaking change, in 3.64.0, is to storage providers),
    httpx2 2.18.1's TLS fixes are in `httpcore2` for Python 3.11/3.12, below
    this project's 3.13 floor, and ty 1.4 raises no new findings in the
    default environment.
- `benchmark/uv.lock` keeps its pins, since it takes security updates only.
  Only its record of the local `datasheetindex` version is corrected
  (0.48.0 -> 0.49.0).
- `docs/token-economy.md` and the README's token-economy table are
  re-measured: the median first answer is 3,064 tokens (was 4,293), 10.6x
  cheaper than the document (was 7.3x).

## [0.48.0] - 2026-12-04

### Changed
- **Dependency refresh.** `uv lock --upgrade`: openai 3.60.0 -> 3.63.0, httpx2
  and httpcore2 2.16.2 -> 2.18.0, ty 0.0.112 -> 1.1.0 (its first stable
  line), plus transitive patch moves and cryptography 50 -> 51 (pulled in only
  through `mcp[crypto]`'s pyjwt; nothing here uses it). Hooks: uv-pre-commit
  0.13.12, ty v1.1.0; ruff stays v0.17.6. No floor or cap changed, and the
  floors still pass the full suite under `--resolution lowest-direct`.
  - Nothing adopted: the openai releases add API surface this library does
    not call, and httpx2 2.18.0's new per-line cap on `iter_lines()` does not
    reach it, since no call here streams. ty 1.x raises no new findings.
- `benchmark/uv.lock` keeps its pins, since it takes security updates only.
  Only its record of the local `datasheetindex` version is corrected
  (0.47.1 -> 0.48.0).
- README, "Token economy": with a mid-size model, putting the whole text
  artifact in the prompt matched the five-tool loop on documents that fit its
  context (Qwen 3.8 27B, 90 vs 85 of 99 runs) and used fewer prompt tokens
  summed over turns, since an agent re-sends its conversation every turn.

### Added
- **`get_section_text` adds a NOTE on pages that hold a MIN/TYP/MAX table.**
  Section text drops a table's empty cells, so the column a value sits in
  cannot be read from it; the note names those pages and tells the agent to
  read the column from `extract_table_markdown` instead. Measured on 12
  blank-cell questions x 3 models x 3 repeats: GPT-5.1 went from 15/36 to
  29/36, Sonnet 5.5 stayed at 36/36, Qwen 3.8 27B moved 31 -> 28 within
  run-to-run churn. It fires on 6.2% of corpus pages. Rationale and numbers:
  architecture doc, "Column NOTE on MIN/TYP/MAX tables".

### Fixed
- **`get_section_text`'s page-boundary continuation NOTE now fires on Infineon
  and Espressif datasheets.** It recognised only a trailing `(continued)` /
  `(cont.)`, so 258 of the corpus's 341 publisher-marked page breaks were
  silent: every one in the Infineon PSoC 6, PSC3 and SEMPER datasheets, which
  print `(continued) Title` at the *start* of the line, and in Espressif's ESP32
  documents, which write `Table 2-6 - cont'd from previous page` or a bare
  `Continued from the previous page...`. JEDEC's trailing `(cont'd)` is also
  accepted. The five-line positional guard is unchanged and applies to every
  form. A bare `Table N` line directly above the marker is joined onto the
  title (`Table 3 Address map for CM4 and CM0+`), which also changes the
  titles of the older Infineon line-end form. An untitled marker produces a
  note that names "content" instead of a quoted title. Every newly matched
  line in the corpus was read and is a genuine marker, and the same page
  breaks fire before and after the caption join.

## [0.47.1] - 2026-11-27

### Changed
- **Dependency refresh; the lock now tests PyMuPDF 2.2** (released 2026-11-26).
  The bound stays `pymupdf>=2.1` with no cap, so a fresh install already
  resolves 2.2 without this change. The difference from 2.1 was measured on 30
  corpus documents with parallel and sequential scans:
  - page text is byte-identical;
  - `table_count` rises 0.7% (5,096 -> 5,130, summed over top-level ToC
    sections; the architecture doc's per-page count over 29 PDFs, 5,054 ->
    5,088, shows the same +34) on 18 documents. The added "tables" are mostly figures, such as
    package pin drawings, timing diagrams and test circuits. 2.2 now detects
    frames drawn as filled rectangles (`chars_in_rect` compares
    `top`/`bottom`) and removes a phantom row (pymupdf/PyMuPDF#5175);
  - `extract_table_markdown` differs on a few pages, for example code blocks
    keep their indentation.

  2.2 also fixes the classic cell-text mangling that quad corrections cause
  when they are unset (pymupdf/PyMuPDF#5198): 91 PSoC pages were affected on
  2.1 and 1 is on 2.2. Text-block coordinates still shift, on 23 ADS1115 pages
  on both versions, so `engine.py` still holds the flag off.
- Other moves: openai 3.60.0, claude-agent-sdk 0.2.189, onnxruntime 1.32.0,
  httpx2 2.16.2, ruff 0.17.6, ty 0.0.112. Hooks: uv-pre-commit 0.13.10, ruff
  v0.17.6, ty v0.0.112. No floor or cap changed.
- `benchmark/uv.lock` keeps its pins, since it takes security updates only.
  Only its record of the local `datasheetindex` version is corrected
  (0.45.0 -> 0.47.1).
- The architecture doc records two PyMuPDF 2.2 features that were measured and
  not adopted. `find_tables(strategy="lines_strict")` drops real tables and
  still counts most of the new figures. `Page.search_for_fuzzy` turns a
  different value into a match (`300 hPa` -> `200 hPa`) and is 130-160x slower
  than `search_text`.

### Fixed
- The quad-correction guard test used PSoC page 10, which no longer changes
  when the flag is unset on PyMuPDF 2.2, so its sensitivity check failed. It
  now uses page 118, which changes on both 2.1 and 2.2. It fails fast if an
  upstream fix leaves that page unchanged, rather than passing on vacuous
  equalities. It also asserts that the flag is off when it starts. It compares
  unguarded reads only with unguarded reads, and guarded with guarded, because
  the guard also changes the text-page flags.
- ty 0.0.112 renamed `unresolved-import` to `import-not-found`. The suppression
  in `tools/registry.py` uses the new name.

## [0.47.0] - 2026-11-09

### Changed
- **Slimmer ToC in the agent's `build_datasheet` result.** Each ToC node the
  agent receives now omits `breadcrumb`, `level`, `node_id`, `has_tables`,
  `cross_references` and `footnote_markers`, and omits `table_count` when it is
  zero. Every node is still there, with its title, page range and nesting,
  along with `boilerplate_category`, `continued_tables`, `summary` and any field
  not on that list. The manifest stays in the conversation and is re-sent on
  every turn; on large documents it was most of the agent's context (270K
  characters on PIC16F887, 192K on ESP32 TRM) and is now about 3.5x smaller.
  On a before/after test of 360 runs (Sonnet 4.6, GPT-5.1, Qwen 3.6 27B; 20
  questions, most answered from footnotes and cross-referenced tables),
  accuracy was 175/180 in both arms, turns fell slightly, and prompt tokens
  per question fell 2.5-2.7x.
- **Token economy re-measured** (`docs/token-economy.md`, README). The
  script now prices the manifest the agent is actually sent, through the same
  function the tool handler uses, rather than `get_artifact_manifest()`. The
  median first answer (map plus one section) is now 4,293 tokens, 7.3x
  cheaper than the document (was 9,637, 3.1x). The further-answer median
  moved from 625 to 760 tokens because sections grew in earlier releases, not
  in this one.
- Applies to the MCP server, `create_datasheet_tool_defs()` and the Agent SDK
  server. `DatasheetTools.get_artifact_manifest()` and the ToC JSON artifact
  are unchanged and keep every field; `search_text` hits still carry their
  breadcrumb, and the `build_datasheet` description tells the agent that
  breadcrumbs, cross-references and footnote markers are left out and to read
  them in the page text.

## [0.46.0] - 2026-11-05

### Added
- **`find_documents` MCP tool.** Lists PDFs under the folders named in the new
  `DATASHEETINDEX_LIBRARY_ROOTS` setting (separated like `PATH`), matching every
  query term against the file name and folder path, so an agent whose shell
  cannot see a network share can still find the PDF to pass to
  `build_datasheet`. Results carry the full server-side path, last-modified date
  and size, and a status per root.
- **On-disk library cache.** One file per root, valid for one day, refreshed in
  a background thread at server startup and on `refresh=true`. An unreachable
  root or unreadable folder is reported in the response, never raised; a PDF
  that cannot be read or whose name is not valid UTF-8 is left out and counted
  in `skipped_files`.
- `DATASHEETINDEX_LIBRARY_ROOTS` (and `DATASHEETINDEX_OUTPUT_DIR`, which places
  the cache) can be set in `.env` on a source checkout (the server loads it at
  startup); an installed server takes them from the MCP client config's `env`
  block.
- Nothing changes when `DATASHEETINDEX_LIBRARY_ROOTS` is unset or blank: the
  tool is not registered and the server serves its five tools as before. The
  tool is MCP-server-only and is not in `create_datasheet_tool_defs()`.

### Changed
- **Shorter configuration docs.** The README and `.env.example` now lead with
  the five settings most deployments need (`LITELLM_BASE_URL`,
  `LITELLM_MASTER_KEY`, `DATASHEETINDEX_MODEL`, `DATASHEETINDEX_VISION_MODEL`,
  `LITELLM_TLS_VERIFY`). The gateway-tuning variables (reasoning effort, output
  budgets, token-limit spelling, `store`, timeout and retries) moved to an
  "Advanced: gateway compatibility" section. No variable was removed or renamed.

## [0.45.0] - 2026-11-03

### Fixed
- **Table counts are classic again on PyMuPDF 2.1.** Installs that resolved
  `pymupdf` 2.1 (released 2026-11-02, allowed by the previous `>=2.0` floor) got
  wrong `table_count`s. The sequential scan was hit hardest. It is the default
  below 12 pages, and also runs with `DATASHEETINDEX_PARALLEL=0` and after a
  pool failure. Measured with 0.44.0 on PyMuPDF 2.1:
  - TI ADS1115: 392 tables -> 99.
  - TI MSP430F5529: 559 -> 379.
  - Bosch BME280: the build segfaulted.
  - The parallel scan drifted slightly (ADS1115 392 -> 389).

  The cause: 2.1 imports the layout engine on first use
  (pymupdf/PyMuPDF#5196), and `find_tables()`'s default `use_layout=True`
  branch is such a use, which `classic_tables()` cannot guard:
  - the lazy import's `activate()` reinstalls the layout hook the guard has
    just cleared, and the sequential scan holds one guard for every page, so
    from the first page on it ran the ML engine;
  - the branch turns quad corrections off for the rest of the call, so
    classic detection read uncorrected character boxes.

  Every scan call now goes through `engine.find_classic_tables()`, which passes
  `use_layout=False`. Artifacts for 32 documents are byte-identical to 0.44.0
  on PyMuPDF 2.0, on both the parallel and the sequential scan path.

- **A broken `onnxruntime` degrades `extract_table_markdown` again instead of
  failing inside it.** pymupdf4llm 2.1 decides to use layout from `find_spec`
  alone and imports the engine at the first `page.get_layout()`, deep inside
  `to_markdown`. `layout_engine()` now imports `pymupdf.layout` itself, under
  its lock, and on failure logs a warning and switches pymupdf4llm to the
  classic renderer, which is what PyMuPDF 2.0 did on its own.
- **A host's `use_layout(False)` no longer changes table counts.** It turns
  `pymupdf._layout_enabled` off process-wide, and 2.1 builds the scan's text
  page with `TEXT_ACCURATE_BBOXES` only while it is on. `classic_tables()`
  now holds it on, alongside the quad-corrections flag.

### Changed
- **`pymupdf>=2.1`** (was `>=2.0`). 2.1 no longer imports the ONNX layout
  engine with `import pymupdf` (~2 s and ~90 MB per process on 2.0). It loads on
  the first `extract_table_markdown`, so a build, the CLI and an MCP server that
  never extracts table markdown never load it. Same wheel platforms as 2.0.
- **Removed `_scan_worker.skip_layout_engine`.** It blocked `pymupdf.layout` and
  `pymupdf4llm` in `sys.modules` to keep 2.0's eager import out of scan workers.
  2.1 makes that unnecessary, and on 2.1 the block was harmful: with layout
  looking uninstalled, PyMuPDF drops `TEXT_ACCURATE_BBOXES` from the text page
  it scans, so workers ran with different flags than the in-process fallback.
  Tests now pin that neither the pool workers, the Windows helper nor a build
  imports the engine. Building the 134-page PSoC 6 datasheet took 7.5-11.9 s,
  against 11.0-15.0 s for 0.44.0 on PyMuPDF 2.0 (three runs each).

- **Artifact reuse is keyed on the PyMuPDF version too.** The build sidecar
  records `pymupdf_version`, and a different one blocks reuse
  (`pymupdf_version_changed`), because this release shows a PyMuPDF minor can
  change artifacts under an unchanged datasheetindex version. A sidecar
  without the field never matches.
- `engine.find_classic_tables()` enters `classic_tables()` itself, so the scan
  cannot read with whatever state the host left behind.

### Dependencies
- Lockfiles refreshed: pymupdf / pymupdf4llm / pymupdf-layout 2.0 -> 2.1
  (MuPDF 1.28.5 -> 1.28.6), claude-agent-sdk 0.2.176 -> 0.2.177, ty 0.0.95 ->
  0.0.96; benchmark: anthropic 2.3.0 -> 2.4.0.
- Pre-commit hooks: uv-pre-commit 0.13.6 -> 0.13.7, ty v0.0.95 -> v0.0.96.

## [0.44.0] - 2026-11-02

### Fixed
- **A section read no longer drops rows printed above the next heading.** Page
  ranges tile whole pages, so a section ends on the page before its next sibling
  starts. When that sibling's heading sat partway down its page, everything above
  it was silently left out of every read of the earlier section. Bosch BME280
  "1.3 Pressure sensor specification" (pages 10-10) lost its accuracy, noise,
  solder-drift and long-term-stability rows, which sit on page 11 above "1.4".
  - `get_section_text` now appends the head of the next page, up to that
    heading, after a `=== Continued from the top of page N ... ===` line and the
    page's `--- PAGE N ---` marker, so the rows are cited on the right page.
  - If the heading cannot be located, a `=== NOTE ===` names the page instead of
    appending it.
  - Across the 25-document corpus, 1,673 of 3,734 section reads gain a head
    (median 456 characters, p90 1,537). 34 get the unlocated-heading NOTE. No
    read loses text.
- **Search hits take the breadcrumb of the section that owns their position.**
  On a page where a section starts mid-page, `search_text` attributes a hit to
  the last heading before it. A hit in the previous section's tail no longer
  carries the next section's breadcrumb.

- **Figure captions from four more vendor styles are indexed.** Three found
  nothing before: Microchip's uppercase `FIGURE 6-2:`, the ESP32 TRM's dotted
  `Figure 1.2-1.`, and Vishay's `Fig. 1 - Title`. ATmega's
  `Figure 17-12.Prescaler` was found only once. The mandatory separator after
  the number still rejects prose ("Figure 6-2 shows ..."). On the 25-document
  corpus, captions rose from 969 to 1,368 and every document now has some (was
  23). None of the 399 additions is prose.

### Added
- **`DATASHEET_TOOL_INSTRUCTIONS`** (in `datasheetindex` and
  `datasheetindex.tools`), the orientation text the stdio MCP server sends as
  its `instructions`.
  - Other hosts must put it in the system prompt themselves. Before, they had no
    copy to use. That covers hosts on `create_datasheet_tool_defs` and the
    Agent-SDK adapter, whose `create_sdk_mcp_server` takes no instructions.
  - It is defined once, in `tools/defs.py`. `mcp_server.SERVER_INSTRUCTIONS`
    remains as an alias.
  - A test now fails if the text leaves a tool out, or names a tool or
    parameter that does not exist.
- `=== SECTION STARTS: <title> (text above is the previous section's) ===` in
  `get_section_text` output, when a heading starts partway down the read's first
  page. Without it, a read of BME280 "1.4 Temperature" opens with pressure rows
  that belong to 1.3. Only the first page is marked: marking every mid-page
  heading cost a median 5-10% of read characters. One marker costs about 2.5%.

### Fixed (docs)
- The architecture doc no longer says the preamble is reachable through the
  agent tools.
  - Its agent workflow now says to read pages 1-2 with `get_section_text`
    (page 1 alone on a one-page document). It also warns that the text is
    furniture-stripped, so a cover title that doubles as a page header is
    missing from it.
  - Its furniture "known limits" table says which hosts still have the
    unstripped cover title.

### Notes
- The artifact is unchanged: `end_page`, `table_count` and `has_tables` still
  describe the tiled page range. Extending `end_page` instead was designed and
  rejected on review: it changed suppression, de-duplication and breadcrumb
  semantics, and would have extended about 44% of boundaries by a whole page on
  TI datasheets, whose running part-list header survives furniture stripping.
  The architecture doc, under "Section tails on a shared page", has the reasoning.
- Found by comparing against PageIndex 0.5.0, whose Flash engine shares the
  boundary page unless the next heading opens it.

## [0.43.0] - 2026-10-21

### Changed
- The LLM ToC fallback asks a chunk once more when its reply does not parse
  (prose, an empty reply, broken JSON). Such a reply is a successful call, so the
  client's HTTP retries never covered it, and one bad reply silently dropped that
  chunk's sections -- or, on chunk 1, the whole structured pass. The second ask
  appends a one-line reminder of the format, so a response cache or deterministic
  sampling cannot return the same reply. Replies that parse (including an empty
  array), failed calls and truncation the callable reports are not re-asked, so a
  healthy run makes the same calls as before. A refusal reaches the parser as an
  empty reply and is re-asked once. Each re-ask logs a WARNING.
- The free-text parser now treats a reply with no JSON array as a parse failure
  instead of "no sections". On the free-text pass, the last one, a chunk 1 that
  still does not parse is skipped rather than ending the fallback, so its outline
  in later chunks is kept -- as before for prose, and newly for broken JSON.

### Fixed
- The architecture doc no longer lists recursive sub-section discovery as
  implemented; it never was.

## [0.42.0] - 2026-10-21

### Added
- Independent text/structured and vision reasoning settings and optional output
  budgets for Chat Completions. `ChatRequestOptions` supports explicit per-role
  Python overrides; environment settings are documented in `.env.example` and
  README. Defaults keep reasoning omitted, text uncapped and captions at 300 tokens.
- Optional immutable `LlmCallMetadata` callbacks: operation, requested/returned
  models, finish reason, elapsed time, optional request ID/token usage, and
  empty/refusal flags, without prompts, images, replies or credentials. Callback
  failures cannot fail a successful request.
- Offline real-OpenAI-SDK HTTP contract tests, enabled alongside the Claude SDK
  tests by `uv sync --group sdk --extra llm` in both CI configurations.

### Changed
- The built-in text model changes from `gpt-4.1` to `qwen3.8-27b`; figure
  captions follow it unless `DATASHEETINDEX_VISION_MODEL` is set. Explicit model
  arguments and deployment overrides still take precedence. The Qwen name is a
  gateway alias: deployments that do not serve it must name an available model.
- Chat Completions token limits now use `max_completion_tokens` by default.
  `DATASHEETINDEX_TOKEN_LIMIT_PARAMETER=max_tokens` explicitly supports older
  gateways, without automatic parameter/API fallback.
- Requests explicitly send `store=false` by default. Deployments can select
  `DATASHEETINDEX_LLM_STORE=omit` for gateways that reject that field; this setting
  is not a promise about gateway logging or all provider retention.
- The SDK alone owns HTTP retries for every call shape. `LITELLM_MAX_RETRIES=2`
  permits at most three underlying attempts, not the previous five application
  attempts times three SDK attempts on text/structured calls. `0` disables HTTP
  retries. The separate structured-to-free-text ToC fallback is unchanged.
- Resolved request settings are included in the memory/disk artifact-reuse key;
  previous sidecars rebuild once rather than serving content from old settings.
  Prompt text, callable interfaces and the Chat Completions transport are unchanged.

### Fixed
- Figure captions normalize whitespace to preserve the client's single-line
  contract when a model returns paragraphs or lists, without rewriting content.
- Truncated plain-text replies raise `LlmIncompleteResponseError` rather than
  being accepted as complete summaries. Structured incomplete statuses and usable
  caption prefixes are unchanged; metadata still records the truncated response.
- A failed summary no longer fails `build(include_summaries=True)`. Any error
  there used to propagate and discard the whole build; summarizing now stops at
  the first failure, keeps the summaries already written, and marks the artifact
  `llm_enrichment_incomplete` with note `summaries_raised`, like the ToC fallback.
- A malformed LLM setting beside valid credentials now raises instead of being
  read as "no credentials". `build()` and `build_datasheet` used to swallow every
  `ValueError` from client construction, so a typo such as
  `DATASHEETINDEX_REASONING_EFFORT=hgih` (or a bad `LITELLM_TIMEOUT_SECONDS`)
  silently disabled the ToC fallback and captions. Only the new
  `LlmCredentialsMissingError`, a `ValueError` subclass, still means "build
  without an LLM"; keyless installs are unaffected.
- Close the owned HTTP client if SDK initialization fails, preserving the original
  exception rather than leaking the connection pool during client construction.
- Live LLM tests include per-run identifiers as well as per-attempt variation,
  preventing a gateway cache replay from masquerading as a fresh successful run.

## [0.41.0] - 2026-10-20

### Fixed
- **Classic table text and page-text geometry no longer change after a layout
  call.** `pymupdf4llm` turns `TOOLS.unset_quad_corrections` on while it is
  imported, process-wide, and character boxes then skip PyMuPDF's quad
  corrections: classic cell text comes back mangled (`"1.71"` -> `"171\n."`,
  `"Supply Voltage"` -> `"SupplyVoltage"`), table bboxes move and
  `get_text("blocks")` coordinates shift. Under 1.28.2 that happened at a
  process's first `extract_table_markdown`, so a long-lived MCP server's later
  builds read pages differently from its earlier ones; under 2.0 (below) it
  happens at `import pymupdf`. Over 30 datasheets (3,961 pages) it changed cells
  on 2,058 pages, block coordinates on 484 and table counts on 9.
  `core/engine.py` now owns the flag alongside the layout hook: it resets it at
  import, holds it off in `classic_tables()`, and resets it after
  `layout_engine()` imports pymupdf4llm. It is never turned on, not even for
  the duration of a layout call: it is process-global, so a concurrent build
  would read through it. pymupdf4llm's markdown barely depends on it (identical
  on 60/60 BME280 and 20/20 sampled PSoC 6 pages, 45/57 on the ADS1115, where
  the rest differ only in line breaks inside plot-axis text). With the reset,
  PyMuPDF 2.0 is byte-identical to `pymupdf-lite` 2.0 on that corpus.
  `find_tables(use_layout=False)` does not protect against this, which is why
  the guard is a context manager and not a keyword.

- **`extract_table_markdown` writes nothing to stdout.** pymupdf4llm 2.0's
  layout parser probes for an OCR backend on every call and, with none
  installed, prints a blank line, "=== Document parser messages ===" and
  "Warning: RapidOCR is missing..." to stdout -- noise in every Python caller's
  output. (The mcp 2.x stdio transport diverts fd 1 to stderr while it serves,
  so the wire itself is exposed only to output still buffered at exit.) The
  call now passes `use_ocr=False` (layout branch only, like `header`/`footer`):
  0 bytes on stdout across all 251 pages of three datasheets. No OCR backend
  is a dependency of this package, so the markdown is unchanged.

### Changed
- **PyMuPDF 2.0 (`pymupdf>=2.0`).** The full wheel now bundles `pymupdf4llm`
  and the ONNX layout engine and requires onnxruntime, numpy and networkx
  (~313 MB installed against ~64 MB); `import pymupdf` loads the model, which
  costs ~2 s and ~90 MB RSS per process (table-scan workers skip it, below).
  The classic scan is faster: a 134-page build takes ~22 s against ~29 s on
  1.28.2. The MuPDF 1.28.2 -> 1.28.5 engine
  update itself changed text on 4 pages (a font with no Unicode mapping, garbage
  before and after) and cells on 3. `pymupdf-lite`, the same import without the
  layout engine, was rejected as the base: it writes the same files as
  `pymupdf`, so uninstalling either breaks the other.
- **Table-scan workers skip the ONNX layout engine.** Under PyMuPDF 2.0 every
  pool worker's `import pymupdf` loaded it (~2 s, ~90 MB each, up to 8
  workers) for a scan that runs only the classic detector. Workers now block
  `pymupdf.layout` and `pymupdf4llm` before importing PyMuPDF, which then comes
  up as `pymupdf-lite` does. Measured from a host whose `__main__` does not
  import PyMuPDF, interleaved runs on a loaded machine: the 134-page PSoC 6 build
  went from 16.4-20.7 s to 5.6-8.1 s and the SEMPER flash datasheet from
  20.6-23.7 s to 9.8-12.1 s, with artifacts byte-identical on all 32 local
  datasheets. On Linux the `datasheetindex` CLI and MCP server do not change
  (CLI on the same PSoC build: 9.7-11.8 s against 10.0-14.9 s): the fork
  server preloads their `__main__`, which imports PyMuPDF, so their workers
  already shared one engine load, and a worker that inherits the engine cannot
  drop it. On Windows the MCP server's scan goes through the stdio-detached
  helper, which now skips the engine in its own process and in each of its
  `spawn` workers. Under `spawn` (macOS), a host whose `__main__` imports
  PyMuPDF at top level still loads it in every worker. To make the skip
  possible, `import datasheetindex` no longer imports PyMuPDF: the package
  resolves its exports lazily (PEP 562), as
  `datasheetindex.tools` already did, and the quad-corrections reset now comes
  with `datasheetindex.core`, which every page reader imports. The Windows scan
  helper moved from `datasheetindex.core._scan_worker` to
  `datasheetindex._scan_worker`.
- **Breaking: fewer supported platforms.** `pymupdf` 2.0 requires
  `onnxruntime`, which has no source distribution, and between them there are
  no wheels for **Intel macOS, Alpine/musl Linux, Linux with glibc older than
  2.28, Windows ARM64 or 32-bit Windows**. 0.41.0 does not install there; 0.40.0
  is the last release that does. Supported: Linux x86_64/aarch64 (glibc 2.28+),
  Windows x64, and macOS 14+ on Apple Silicon. See README -> "Supported
  platforms".
- **The `[layout]` extra is a compatibility alias.** `pymupdf4llm` 2.x is an
  empty distribution whose code ships inside the `pymupdf` wheel, so
  `datasheetindex[layout]` now installs nothing extra; it is kept so existing
  requirements still resolve.
- **mcp 2.x only (`[mcp]` is `mcp[cli]>=2.0.0`).** The 1.x decorator branch of
  `_build_mcp_server` and the `mcp 1.x` CI lane are removed: `claude-agent-sdk`
  allows `mcp<3` since 0.2.147, and consumers that pin mcp 1.x for their own
  reasons do not install this extra. An `mcp` whose `Server` lacks the 2.x
  constructor handlers raises a named "unsupported mcp version" error. Content
  blocks are built with `mime_type=` / `input_schema=`.
- **The `layout` CI lane is dropped.** With the layout engine inside the
  `pymupdf` wheel, `uv sync --extra layout` resolves exactly the packages a
  plain `uv sync` does, so the lane repeated `unit`. Its one distinct step, the
  assertion that `pymupdf.layout` imports, moved into `unit`, which now runs
  `test_layout_integration.py` and would otherwise pass it by skipping.
- **Dependency refresh across the lock (`uv lock --upgrade`), and the
  pre-commit hooks with it.** `pymupdf`, `pymupdf-layout` and `pymupdf4llm`
  1.28.2 -> 2.0, `openai` 3.29.0 -> 3.35.1, `claude-agent-sdk` 0.2.165 ->
  0.2.168, `httpx2` / `httpcore2` 2.13.1 -> 2.15.1, `starlette` 1.8.0 -> 1.9.0,
  `ruff` 0.17.0 -> 0.17.1, `ty` 0.0.86 -> 0.0.89, plus `certifi`, `distlib`,
  `filelock`, `platformdirs`, `pluggy`, `python-discovery` and `virtualenv` by
  a patch or minor. Hooks: `uv-pre-commit` 0.13.0 -> 0.13.3, `ruff-pre-commit`
  v0.17.0 -> v0.17.1, `ty-pre-commit` v0.0.86 -> v0.0.89.
- **Test fixtures stretch images explicitly.** PyMuPDF 2.0 fixed
  `insert_image` ignoring the aspect ratio of square images, so the
  figure-caption fixtures' 20x20 pixmaps in 450x25 rects shrank to 25x25 and
  fell below the figure threshold; they now pass `keep_proportion=False`.

## [0.40.0] - 2026-10-13

### Added
- **GitHub Actions CI** (`.github/workflows/ci.yml`). GitHub previously ran no
  tests, only CodeQL, so a change reached `main` having passed nothing but the
  contributor's local hooks. Five lanes now run on every pull request and push
  to `main`: `unit` (default `uv sync`), `layout` (the real ONNX engine),
  `sdk` (the real `claude-agent-sdk`), `mcp 1.x` (the 1.x branch of
  `_build_mcp_server`, still reachable because the `[mcp]` extra is unbounded)
  and `no mcp` (the build CLI without the optional extra). Every lane that
  depends on an optional install asserts the install took effect first, since
  pytest reports a skipped module as a pass. All five are required checks on
  `main`. The tests that need vendor PDFs absent from the repository still
  skip there, as they do in any clean checkout.
- **Dependabot updates and a PR dependency review.** `.github/dependabot.yml`
  opens one grouped PR per month for uv, GitHub Actions and pre-commit, once a
  release is 14 days old. uv updates are lockfile-only, so the deliberately
  unbounded `[mcp]` extra never gains a bound; `benchmark/` takes security
  updates only. A `dependency review` job fails any PR that adds a dependency
  with a known vulnerability of moderate severity or higher.

### Security
- **`pyjwt` 2.14.0 -> 2.15.1** (via the refresh below) closes
  GHSA-x33g-cr3x-6449 and GHSA-42vr-xj54-vc7v. **`urllib3` 2.7.0 -> 2.8.0 in
  `benchmark/uv.lock`** closes GHSA-8988-9cw3-xx77, GHSA-vxq7-64xx-v4gw and
  GHSA-gh4c-6fx4-qh6g. Both are lock changes, which the published wheel does
  not carry: `pyjwt` arrives only through the `[mcp]` extra's `mcp`, and an
  installer resolves it fresh, while `urllib3` is only in the separate
  benchmark project.

### Changed
- **Dependency refresh across the lock (`uv lock --upgrade`), and the
  pre-commit hooks with it.** `mcp` 2.2.0 -> 2.3.0, `openai` 3.17.0 -> 3.29.0,
  `claude-agent-sdk` 0.2.157 -> 0.2.165, `onnxruntime` 1.30.0 -> 1.31.0,
  `pydantic` 2.13.5 -> 2.14.1, `ruff` 0.16.8 -> 0.17.0, `ty` 0.0.83 -> 0.0.86,
  `starlette` 1.6.0 -> 1.8.0, `uvicorn` 0.53.0 -> 0.54.0, plus
  `charset-normalizer`, `cryptography`, `httpcore2`, `httpx2`, `identify`,
  `iniconfig`, `mcp-types`, `nodeenv`, `numpy`, `opentelemetry-api`,
  `platformdirs`, `pre-commit`, `pycparser`, `pydantic-core`, `pyjwt`,
  `python-discovery`, `python-dotenv`, `regex`, `rpds-py`, `sse-starlette`,
  `truststore`, `typer` and `virtualenv` by a patch or minor. `filelock`
  crosses a major (3.32.7 -> 4.1.1), but only as a dependency of `pre-commit`
  in the dev group; nothing at runtime moves a major. No declared constraint
  in `pyproject.toml` changes. `pymupdf`, `pymupdf-layout` and `pymupdf4llm`
  do not move. Hooks: `uv-pre-commit` 0.12.17 -> 0.13.0, `ruff-pre-commit`
  v0.16.8 -> v0.17.0, `ty-pre-commit` v0.0.83 -> v0.0.86, matching the locked
  dev versions.
- **`@contextmanager` functions are annotated `-> Generator[...]`.** ty 0.0.86
  deprecates the `-> Iterator[...]` form; `engine.classic_tables`,
  `engine.layout_engine` and `client._naming_tls_failures` are updated. No
  behaviour change.
- **Verified on four lanes.** Default `uv sync`: 1132 passed / 9 skipped.
  `[llm]` extra plus the `sdk` group, which exercises `openai` and
  `claude-agent-sdk`: 1142 passed / 1 skipped. `[layout]` extra, the real ONNX
  engine: 1137 passed / 8 skipped. `mcp` 1.x (1.30.0, `Server.list_tools`
  asserted present): 1132 passed / 9 skipped. `pre-commit run --all-files`
  passes.

## [0.39.2] - 2026-09-22

### Fixed
- **`locate_text` reported one match as several occurrences.** `search_for`
  returns one rectangle per line fragment, and the fast path turned each into
  its own result. A phrase that wraps, a table row (one rectangle per cell) or
  text broken by a sub- or superscript (`R_DS(on)`, `XHP™3`) therefore came
  back as 3-10 results for a single match, capped by `max_results`, and a
  consumer that declines ties dropped it. The rectangles are now grouped into
  one result per occurrence, by counting the glyphs each covers against the
  query; a count that does not line up keeps the old one-per-rectangle
  behaviour. A multi-line result's `region` is the union of its `boxes`, so a
  consumer that wants one line must pick from `boxes`. Re-grounding
  datasheet-agent's production cache with this and its matching consumer
  change (score every box, highlight the union of a verbatim match's boxes):
  90 more targets placed, 7 lost, and none of the 713 changed boxes covers
  less of its quote.

### Changed
- **Dependency refresh across the lock (`uv lock --upgrade`), and the
  pre-commit hooks with it.** `openai` 3.10.0 -> 3.17.0, `claude-agent-sdk`
  0.2.152 -> 0.2.157, `onnxruntime` 1.29.0 -> 1.30.0, `ruff` 0.16.6 -> 0.16.8,
  `ty` 0.0.79 -> 0.0.83, `uvicorn` 0.52.4 -> 0.53.0, plus `filelock`,
  `httpcore2`, `httpx2`, `idna`, `jiter`, `networkx`, `platformdirs`,
  `protobuf`, `pyjwt`, `python-discovery`, `regex`, `urllib3` and
  `virtualenv` by a patch or minor. No major boundary is crossed and no
  declared constraint in `pyproject.toml` changes. `mcp`, `pymupdf`,
  `pymupdf-layout` and `pymupdf4llm` do not move. Hooks: `uv-pre-commit`
  0.12.11 -> 0.12.17, `ruff-pre-commit` v0.16.6 -> v0.16.8, `ty-pre-commit`
  v0.0.79 -> v0.0.83, matching the locked dev versions.
- **Verified on four lanes.** Default `uv sync`: 1132 passed / 9 skipped.
  `[llm]` extra plus the `sdk` group, which exercises `openai` and
  `claude-agent-sdk`: 1142 passed / 1 skipped. `[layout]` extra, the real ONNX
  engine: 1137 passed / 8 skipped. `mcp` 1.x in a throwaway venv (1.30.0,
  `Server.list_tools` asserted present): 1132 passed / 9 skipped.
  `pre-commit run --all-files` passes, leaving `uv.lock` unchanged.

## [0.39.1] - 2026-09-16

### Fixed
- **`locate_text` percentages on rotated pages.** `search_for` reports the
  unrotated page, and its box was normalized against the displayed
  `page.rect`, so on a 90-, 180- or 270-degree page `region["pct"]` pointed
  at the wrong part of the page or clamped flat (49-84% off on a test page,
  measured against pdf.js). It is now mapped through the page rotation first
  and crops the match in `inspect_page`. `region["points"]` is unchanged and
  stays in unrotated PDF space, which is what pdf.js's page transform expects.
  A consumer that flips those points into PDF user space must flip against
  the CropBox (`page.view`), not `page_height`; see the architecture doc.
- **Raster figure `region` and `bbox` on rotated pages.** `get_image_info` has
  the same unrotated/displayed mismatch, so a rotated page's figure region --
  and the VLM captioning crop rendered from it -- could name the wrong area.
  Latent on the 25-document corpus, whose 18 rotated pages carry no raster
  images, but pinned by tests at all four rotations.

## [0.39.0] - 2026-09-15

### Added
- **Ranked, vendor-neutral navigation for product-family datasheets.** The
  library no longer assumes that "Ordering Information" is where every
  per-part answer lives. `find_variant_evidence_sections` ranks likely ToC
  evidence as comparison, selection, plain ordering, then nomenclature;
  returns at most three navigation leads; and never calls one authoritative.
  It recognizes forms such as "Device Comparison", "ESP32 Series Comparison",
  "Selection Guide", "Available Devices", and `Table N. Device Comparison`.
  A bare "Comparison" or "Selection" heading needs a qualifier, since both
  kinds switch the note off. **Overview sections are deliberately not
  leads:** "Product Overview" and "Device Overview" were ranked during
  development, and both corpus hits -- ESP32's features list, PIC16F887's
  block diagrams and pinouts -- were the family-level text the observed wrong
  answer was read from.
- **An exact-part fallback when the outline has no trustworthy candidate.**
  This is the honest path for documents such as TI ADS111x, whose Device
  Comparison table is absent from the PDF outline, and Vishay 1N400x, which has
  no useful outline at all. A generic package/order appendix is no longer
  presented as if it must contain the feature answer.
- **A conditional family-applicability note on the agent `search_text`
  response.** A successful search that exposes any hit outside strong
  comparison, selection, or ordering evidence now gets one top-level note:
  the family documentation naming a term does not prove every part has it.
  The note lists the same bounded navigation leads and requires an exact-part
  search. It is omitted when every hit is already inside strong evidence, or
  came from a pattern naming one member of the detected family (`ADS1113` on
  ADS111x, `OPA340` or `OPA2340` on OPAx340) -- that hit is the exact-part
  evidence the note asks for, and repeating the instruction on it contradicts
  the search the agent just ran. The part test is deliberately conservative: a
  part-shaped feature term such as `ADC12`, the bare family name, and a family
  spelled with an uppercase X as vendors write it in body text (`PIC16F88X`,
  `MSP430F55XX`, `OPAX340`) all keep the note. In a multi-pattern search only the part pattern's hits are exempt.
  The supported Python `DatasheetTools.search_text()` API
  remains a list and is unchanged; only the framework-neutral agent envelope
  gains the optional note.

### Changed
- **`get_section_text` now points at likely evidence rather than one alleged
  ordering-table answer.** The measured prohibition remains -- do not report a
  per-part answer solely from family-level text -- but the required next step
  is now to inspect ranked evidence and search for the exact part number.
  Suppression is limited to reads wholly inside comparison, selection, or
  plain ordering candidates; nomenclature remains a lead rather than proof.
  Because a read inside it still gets the note, a lead that contains the whole
  requested range -- or every search hit that raised the note -- is left out
  of it, so the agent is never sent to the section it is already reading.
- **Variant-evidence ranking is deliberately narrower than boilerplate
  classification.** TI's "Mechanical, Packaging, and Orderable Information"
  remains `boilerplate_category: "ordering"` so a family build does not mark
  the whole chapter skippable, but it is not automatically promoted as feature
  evidence. On ADS111x and MSP430 that appendix is far from the actual
  comparison evidence. Package-marking legends and comparisons nested under
  migration, revision, or legacy ancestry are likewise excluded. Repeated
  headings at different page ranges remain distinct, while overlapping
  parent/child candidates collapse in the displayed leads -- and **only**
  there: note suppression tests containment against every comparison,
  selection, and ordering candidate, so a "Selection guide" subsection cannot
  hide the "Ordering information" chapter around it and put the note on a read
  of that chapter's table.
- **The evidence ordering pattern is narrower than the boilerplate one by
  exclusion only.** Every plain ordering spelling the boilerplate classifier
  accepts is also an evidence candidate -- "Ordering Code(s)", "Order numbers",
  "How to order", "Part numbers" -- and its naming-convention spellings
  ("Part Numbering", "Product Identification System", "Product Naming") rank
  as nomenclature leads. Tests pin that subset relationship,
  since a heading missed here loses a family both its lead and its note
  suppression. The boilerplate `ordering` branch also gains "Order codes", ST's
  "Ordering Information Scheme", and "Device Ordering Information". On the
  corpus this adds an "Ordering code" lead to the two Raspberry Pi documents,
  neither a detected family, and changes nothing else.

### Validation
- **The generalized behavior was exercised live, not only through fixtures.**
  Claude Sonnet 5 ran with built-in tools disabled and only the five
  `datasheetindex` MCP tools available: three independent runs each for
  Infineon PSC3P5 CORDIC/MOTIF, TI ADS1113 comparator/PGA, TI MSP430F5519
  ADC12_A, Espressif ESP32-S0WD core count, Microchip PIC16F883 PORTD, Vishay
  1N4001 VRRM, and a single-part Bosch BME280 control. All **21/21** answers
  were correct. The paths differed as intended: PSoC used ordering, MSP430 and
  ESP32 used comparison sections, and ADS1113/PIC16F883/1N4001 resolved from
  exact-part evidence without being forced into an irrelevant appendix. The
  BME280 control received no family warning in all three runs.
- **The live result is a cross-vendor correctness check, not an A/B causal
  claim.** It was not rerun against 0.38.0, so it shows that the new behavior
  answered correctly without observed misguidance; it does not say how many of
  those answers the feature alone changed.
- **Leads changed after the live run, on two of its documents.** Overview leads
  were removed afterwards: ESP32 now lists only its Series Comparison, and
  PIC16F887 only "Product Identification System" plus the exact-part search.
  Neither answer in the run came from an overview (ESP32 used the comparison
  section, PIC16F883 exact-part evidence), but those two notes were not
  re-exercised live in their final form.

## [0.38.0] - 2026-09-09

### Added
- **A token-economy measurement, and the numbers it produces.** `scripts/token_economy.py` prices, per document and with no model or network involved, what an answer costs against what the document costs: the whole page-matched text, the manifest `build_datasheet` returns, and what `get_section_text` returns for each leaf ToC section. Committed results for the 25-document corpus are in `docs/token-economy.md`, the corpus itself is identified by page count and SHA-256 in `docs/corpus.md`, and the README carries the headline. `tiktoken` sits in a new `bench` dependency-group rather than `dev`, so a plain `uv sync` -- what CI and the pre-commit hook run in -- does not pull it.
- **Two ratios, because they are two different claims.** The first answer about a document costs the manifest plus one section: median 9,637 tokens against 33,973 for the document, only **3.1x**. Every further answer about the same part costs a section alone, since the manifest is already in context and the artifact already on disk: median 625 tokens, **54x**, rising from 45x on a 31-page datasheet to 728x on a 784-page reference manual. Reporting only the first would understate the library on the workload it exists for; reporting only the second would overstate the first question.

- **A `mechanical` boilerplate category, and the packaging sections that were escaping classification entirely.** `classify_title` returned `""` for TI's "Mechanical, Packaging, and Orderable Information", for "Packaging Information" (Microchip, Espressif) and for "Package information" (Infineon) -- the largest single section in the document on 17 of 24 corpus datasheets, up to 68.7% of its pages, and the biggest navigation sink an agent could walk into. Those chapters span 322 corpus pages; **142 of them across 11 documents carry a flag in the shipped artifact**, and the other 180 are suppressed by design on 6 family datasheets (see the design note below). `mechanical` covers the drawing sections (`Packaging`, `Package Outline`, `Package Dimensions`, `Mechanical Data`, `Tape and Reel Information`); the TI compound heading and the per-part titles under it (`Orderable Information`, `Package Option Addendum`, `Package Marking Information`) classify as `ordering`.

### Changed
- **Dependency refresh across the lock (`uv lock --upgrade`), and the pre-commit hooks with it.** `openai` 3.5.0 -> 3.10.0, `mcp`/`mcp-types` 2.1.1 -> 2.2.0, `claude-agent-sdk` 0.2.147 -> 0.2.152, `ruff` 0.16.5 -> 0.16.6, `ty` 0.0.75 -> 0.0.79, plus `anyio`, `numpy`, `protobuf`, `pydantic`, `pydantic-core`, `sse-starlette`, `typer`, `filelock`, `platformdirs`, `virtualenv` and `python-discovery` moving by a patch or minor. No major boundary is crossed and no declared constraint in `pyproject.toml` changes, so nothing about what a consumer resolves is affected. Hooks (`pre-commit autoupdate`): `uv-pre-commit` 0.11.32 -> 0.12.11, `ruff-pre-commit` v0.16.0 -> v0.16.6, `ty-pre-commit` v0.0.63 -> v0.0.79 -- the last two now match the locked dev versions, which they did not before.
- **`pymupdf` deliberately does not move.** It stays at 1.28.2, already the latest, along with `pymupdf-layout` and `pymupdf4llm` -- so none of the measured constants that depend on its table detection, figure enumeration or text ordering are disturbed, and neither are the corpus numbers this release publishes. `httpx2` is likewise unchanged.

### Design notes
- **The refresh was verified on four lanes, not one.** Default `uv sync` (what CI and the pre-commit hook run): 1034 passed / 9 skipped. `[llm]` extra plus the `sdk` group, which is what actually exercises `openai` 3.10.0 and `claude-agent-sdk` 0.2.152: 1042 passed / 1 skipped. `[layout]` extra, the real ONNX engine: 1037 passed / 8 skipped. And `mcp` **1.x** in a throwaway venv (`mcp[cli]<2`, resolving 1.30.0), asserting first that `mcp.server.lowlevel.Server` still exposes `list_tools` since that attribute is what `_build_mcp_server` branches on: 1032 passed / 9 skipped. Both `mcp` majors are green -- 2.2.0 through the locked lanes, 1.30.0 through the throwaway -- which is the check two-major support requires whenever the lock moves.
- **`ty` 0.0.79 reports an unused suppression, and it must not be removed.** With the `sdk` group synced it flags the `# ty: ignore[unresolved-import]` on `claude_agent_sdk` in `tools/registry.py` as unused, because the import now resolves. Under the default sync -- the lane CI and the hook actually run -- that import is unresolved and the suppression is load-bearing; ty is clean there. Acting on the warning would turn the default lane red to satisfy a lane that is not synced by default. `tests/test_layout_integration.py` carries two `pymupdf4llm` suppressions of the same environment-conditional shape.
- **The uv hook crossed 0.11 -> 0.12, which is the part of this refresh most likely to bite.** A lockfile-format change would leave the 0.12.11 hook and a contributor's local uv 0.11.11 rewriting `uv.lock` past each other on every commit. Checked rather than assumed: `pre-commit run uv-lock --all-files` passes and leaves the lock byte-identical to what local uv 0.11.11 wrote.
- **The TI compound heading is `ordering`, not `mechanical`, and that is a correctness requirement rather than a taste call.** It names both the package drawings and the orderable addendum, and the addendum is the per-part table: `flag_boilerplate(multi_variant=True)` suppresses `ordering` alone, and `_ordering_section` -- which the read-time multi-variant NOTE points with -- looks for `classify_title(...) == "ordering"`. Classifying that chapter `mechanical` would have left the per-variant table flagged skippable on exactly the family datasheets the 0.37.0 work exists for, and left the NOTE with nothing to point at on every TI document.
- **The suppression costs the flag on more pages than it keeps it, and that is the intended trade.** Because the compound heading rides `ordering`, `flag_boilerplate(multi_variant=True)` clears it -- so on the 6 family TI datasheets in the corpus the chapter ships unflagged, 180 pages against the 142 that keep a flag. That is the correct outcome (an agent must not be steered away from the addendum on a family part) but it is a real cost, and the headline count is the classifier's answer rather than the artifact's. Pinned in both directions by `test_the_ti_compound_section_is_suppressed_on_a_family_datasheet` and `..._is_flagged_on_a_single_part_datasheet`.
- **`Package Marking Information` rides `ordering`, not `mechanical`.** The legend maps package markings back to part numbers, so it is per-part identifying information -- and `ordering` is the only category `multi_variant` lifts. It sits *under* the packaging chapter, so without its own branch it inherited `mechanical` and kept a deprioritize hint on a family part: observed on `micro_pic16f887`, where all three occurrences of the heading now clear.
- **`Product Identification System` is Microchip's per-part table, and the note now points at it.** The `product identification` branch is anchored, so the trailing "System" defeated it and `classify_title` returned `""`. That mattered once `Package Marking Information` classified `ordering`: `_ordering_section` then had exactly one candidate on `micro_pic16f887` and aimed the multi-variant note at the marking legend on page 298 -- a markings-to-part-numbers lookup, not the per-part parameter table on page 320. A wrong page the agent is instructed to trust is worse than no page, which is what it had before. Verified across all 10 family datasheets in the corpus: 8 now resolve to the correct chapter and the two ESP32 datasheets resolve to `None`, the designed degradation.
- **A marking legend is never the note's target, at any level or page.** `Package Marking Information` classifying `ordering` is right -- it is per-part identifying information and `multi_variant` must lift it -- but it also put the legend into `_ordering_section`'s candidate pool, which picks `min((level, start_page))`. Placed top-level and before the real chapter it would take that tie, and as the only candidate it would flip the function from `None` to naming a page that cannot answer the question the note asks. New `is_marking_legend` excludes such titles outright rather than ranking them last, so a document with nothing else classified gets no pointer, which is the note's designed fallback. This does not occur on the corpus -- `micro_pic16f887`'s three legends are all level 2 and lose to `Product Identification System` -- and every family datasheet's target is unchanged; it is insurance against a shape the branch made reachable, and it also closes the same risk in the older `marking information` branch.
- **A trailing `(continued)` is stripped in `_normalize_title`, for every category.** Microchip repeats a heading that way -- `micro_pic16f887` carries `19.1 Package Marking Information (Continued)` twice -- and against an anchored pattern every repeat missed, leaving the continuation to inherit its parent instead of taking its own category. Fixed in the normalizer rather than in one pattern so it holds for all seven; `cont.` and `cont'd` are covered too, in both the straight and typographic apostrophe. The pattern absorbs trailing punctuation itself (`[.,:;-]*` after the closing paren) and runs to a fixed point, because the punctuation strip that follows removes `)` as well: without that, `"Ordering Information (Continued)."` lost its closing paren before the pattern ever saw it and stayed unclassified -- and reordering the two steps does not help, since the strip is what destroys the paren. After it, every subsection still inheriting `mechanical` across the corpus is a genuine drawing section (`Package dimensions`, `Package Details`, atmega328's `MA`/`PN` package codes).
- **The `mechanical ...` branch takes `data`/`drawings`/`dimensions` and deliberately not `specification`.** Raspberry Pi files "2.3. Recommended operating conditions" under "2. Mechanical specification", and RP2040's "Chapter 5. Electrical and Mechanical" is the electrical chapter outright. Since an unclassified subsection inherits its parent's category, either match would have handed a core parameter section a deprioritize hint -- the same class of mis-steer 0.37.0 removed from `ordering`. Both titles are pinned as negative cases.
- **Found by applying PageIndex's tree-cost lens, not by adopting its code.** Measuring the worst-case pages an agent must scan per section -- their `tree_optimize` cost model -- ranked these sections first on 17 documents, which is what exposed the gap. The cost model itself was not adopted: after this fix the remaining large leaves are RP2040's 61-page "List of Registers" and the ESP32 TRM's 47-page "Registers", where `search_text` is already the right move. Their bookmark-hygiene validation (forward-progression pruning, level re-stacking) was measured and rejected outright: 0 non-monotonic entries and 0 level gaps across 3,534 bookmarks in 24 documents, because vendor datasheet bookmarks are generated from heading styles rather than hand-authored.
- **Six of the 24 corpus URLs no longer serve the bytes we measured, and `docs/corpus.md` says which.** Every URL was checked on 2026-09-08: all 24 resolve and serve a PDF, 18 match, and six -- all Texas Instruments -- have been reissued since our copies were captured. The checksums are deliberately *not* refreshed: they identify the documents the published numbers were measured against, so a fetched copy of one of those six is a different document. TI was confirmed to serve stable bytes per download, so a mismatch is a reissue and not a per-request-varying file.
- **The manifest, not the section, dominates the first answer, and the table says so.** For the 322-page PIC16F887 the enriched ToC is 92,177 tokens against 185,565 for the whole document -- half of it. That is why the first-answer ratio is 3.1x rather than the order of magnitude the premise suggests, and it is the number to attack if the first question's cost ever matters more than the tenth's.
- **One document of 25 is unpriced rather than counted as a win.** `vishay_1n4001`, a 5-page diode datasheet, has no usable ToC, so there is no section to price; an agent there falls back to `search_text`, whose cost this does not measure. Pricing it at `full / manifest` would have flattered the median.
- **Token counts are deterministic; build timings are not.** Five runs over the corpus reproduced every token count exactly, while the median cold build moved between 6.0s and 8.3s with ambient load. The generated file says so, and the README quotes the build as `~6s` rather than to two decimals, so the one number readers are most likely to repeat is not stated more precisely than it is known.
- **The baseline is deliberately conservative.** `Full doc` is the extracted text, not the PDF: attaching the document itself costs more, because the pages arrive as images too. A ratio computed against the larger, more realistic baseline would be bigger, and less defensible.
- **It measures cost, never correctness.** A cheap wrong answer is worth nothing. Accuracy is `benchmark/`'s job, and it needs ground truth this script deliberately does not have -- which is also why no accuracy claim appears next to these numbers.
- **A partial run no longer looks like a clean one.** The documented command writes straight to `docs/token-economy.md`, so a run against a mistyped or half-fetched corpus used to replace the published results with a shorter table and exit 0. Failures are now listed in the rendered file, the exit status is non-zero when any document failed, and a run that measured nothing refuses to overwrite the file at all.
- **The default `--artifacts` directory is gitignored and excluded from the sdist.** It is a relative path at the repo root, and hatchling sweeps untracked root directories into the sdist -- which is exactly what `.superpowers/` did to 0.21.0. Regenerating the table and then cutting a release would have reproduced that bug.
- **The published ratios are medians of per-document ratios, and the README says so.** Dividing the two token medians gives 3.5x rather than the published 3.1x, because each document is priced on its own before the ratios are summarised, and the full-document median is taken over all 25 while the answer median is taken over the 24 priced. Inviting a reader to check that arithmetic on the repository's headline claim was worse than spending a sentence on it.
- **Build timings exclude figure captioning**, which `build_datasheet` enables by default. One VLM call per figure would make the number a measurement of an LLM gateway, and would make it depend on whether credentials happen to be present. Stated in both the README and the generated file, since a reader with the `[llm]` extra will see slower builds.
- **`_percentile` is nearest-rank via `math.ceil`, not `round`.** Python rounds half to even, so `round(0.9 * 5)` is 4 -- an 80th percentile published in a column headed p90, wrong only at section counts of 5, 25, 45 and so on. A size-dependent inconsistency nobody would have found by reading the table.
- **The emitted "Regenerate with" command carries the flags the run actually used.** A block omitting `--allow-editable-reuse` cannot reproduce a table showing cache hits, and the generated file is the one a reader reaches from a link.
- **Artifact reuse is disabled on an editable install, so the warm-build number is unmeasurable from a checkout.** Rather than reporting a silent `n/a`, the script names the reason and offers `--allow-editable-reuse`, which disables that one rule so the warm pass exercises the on-disk cache an installed consumer takes. The cold pass forces a rebuild regardless, and the warm pass runs through a *fresh* instance -- reusing the first would time `build_datasheet`'s in-memory short circuit and call it a cache hit. `warm_reused` records which happened, and a row that was not a hit prints no warm timing at all.

## [0.37.0] - 2026-08-31

### Added
- **The library now tells an agent when a datasheet covers a product family, and stops steering it away from the section that answers per-part questions.** About half of datasheets cover a family rather than one part (52% on a 25-document corpus, 52% on an independent 115-document single-vendor sample), and their body text describes the family. The failure is observed, not hypothesized: asked whether one part had a peripheral, an agent answered "yes" from a family-level features section, when the ordering table said "No" for every variant of that part. It only found the truth after a human said the datasheet covered several products.
- **`multi_variant` in the ToC JSON and in `get_artifact_manifest`**, present only when a family is detected, carrying the family text (`PSC3P5xD, PSC3M5xD`) and the rule that matched. Absent otherwise, so a single-part build pays no tokens for it -- the same convention as `figure_captions_blocked` in 0.36.0.
- **A read-time `=== NOTE ===` from `get_section_text`**, phrased as an instruction -- "Do NOT report a per-part answer from the text below ... Before answering, read *X* and confirm the value against the per-part table there" -- and naming the family and the ordering section by title and page. **The imperative phrasing is measured.** Driving a live agent through the MCP server against the datasheet that motivated this work, with only these five tools available, n=10 per variant: a descriptive note ("may describe the family ... per-part differences are tabulated in X") answered correctly **1/10**, this one **10/10**, Fisher exact p < 0.001. Every descriptive run stopped after reading the features section without ever opening the ordering table. Naming the prohibited action and the required next step is what changed the behaviour; stating a possibility was not. The unmodified library answered **0/9** on the same question. This is not a duplicate of the manifest field, and the distinction is the point: in the observed failure the agent already held the ToC, the ordering section and page 1, and still went wrong many turns later while reading a section -- a build-time field fires long before the moment of the mistake, this fires at it.
- **The negation in that note is load-bearing, and its cost when wrong was measured.** A gentler directive carrying the same required next step but no prohibition ("The text below describes the family ... To answer about a specific part, read *X* first") scored **5/10** -- half the benefit -- so the phrasing is not softenable on style grounds. And the obvious objection, that so blunt an imperative misfires when the detector is wrong, does not hold: forcing the flag onto a genuinely single-part datasheet and asking a plainly answerable question gave **6/6 correct with the note and 6/6 without**, at 4.3 turns against a 4.2-turn control, with no hedging or refusal. Published research on negated prompting (ironic rebound, negation instability under load) concerns negating the *content* of an answer; this negates a *procedure* and names the alternative in the same sentence, leaving the model somewhere to go.
- **A standing caution in the `build_datasheet` and `get_section_text` descriptions**, phrased for every datasheet rather than as a gloss on the new key. Detection has recall 0.85, so a miss must degrade to a standing instruction, never to silence.

### Fixed
- **`boilerplate_category: "ordering"` was actively harmful on family datasheets.** That flag's documented purpose is telling agents what to *deprioritize*, and on a datasheet covering a family the ordering section holds the per-part selection table -- the most authoritative section for a per-part question, not one to skip. `flag_boilerplate(multi_variant=True)` now suppresses that category **and only that one**: legal, revision, contact, toc and glossary are unaffected, and single-part datasheets are unchanged, since ordering really is boilerplate there. Suppression happens before category inheritance, so subsections holding the actual tables do not pick it up from the parent.

### Design notes
- **The suppression survives the LLM ToC fallback.** `generate_toc_from_text` *replaces* the tree, so it takes `multi_variant` too. Without that, an accepted fallback candidate would publish `multi_variant` and a `boilerplate_category: "ordering"` node in the same artifact -- on exactly the documents the fallback exists for (a weak or absent outline) and on every explicit `regenerate_toc=true`.
- **`x` means a part-number wildcard, not any letter x.** A wildcard token is written in vendor casing -- uppercase and digits -- with a lowercase `x` for the varying character (`ADS111x`, `OPAx340`, `SNx4HC595`, `xx555`), so every lowercase character in it must be that `x`. Without the check, "Cortex-M4" and "Cortex-M33" match, and an Arm MCU datasheet naming its core in the title -- extremely common -- would publish a family called `Cortex-M4`.
- **The pair rules compare case-insensitively.** `title_text` concatenates the PDF metadata title with the page-1 block, and vendors routinely set one in full caps, so `8-Bit` and `8-BIT` arrive as two tokens sharing a prefix. A single-part datasheet was flagged as a family named after a bit width.
- **"Series" must qualify the title's leading part token.** Unanchored, the keyword matched anywhere, so "MAX4173 Low-Cost SOT23 Series Current Monitor" named a *package code* as the family -- the class of token this detector must never read as a variant.
- **The family text unions both pair rules.** A real title can implicate parts through each: in "LM393B, LM2903B, LM193, LM293, LM393 and LM2903", LM2903B pairs with LM293 by shared prefix while LM193 reaches LM393 only by near-identity. Naming one group alone produced a family missing parts the document covers.
- **The family text names every matching part, not the first two.** On a title listing 1N4001 through 1N4007 the note used to say "(1N4001, 1N4002)", inviting an agent asked about 1N4007 to conclude the caution did not cover its part. `_bounded` already caps the string at 120 characters.
- **The read-time note is suppressed only when the read lies *inside* the ordering section**, not on any overlap with it. A whole-chapter or whole-document read spanning those pages is not "already looking at the table", and stripping the caution there removed it from exactly the wide reads where family-level text is most likely to be taken for a per-part answer.
- **Suppressing the `ordering` category no longer falls through to inheritance.** Clearing the node's own classification and letting it inherit put the flag straight back on for an ordering section nested under a classified parent -- the same mis-steer under a different category name.
- **Vocabulary that takes a part number's shape while naming something else is excluded by name.** CPU cores and instruction sets (`Cortex-M7`, `RV32IMAC`), interface standards (`RS-485`/`RS-422`), package codes (`LQFP100`/`LQFP144`) and document furniture (`Figure1`, `Grade2`, `UM1472`) all read as "letters, separator, digits", so two of them in one title satisfy every structural test the pair rules apply. `_NON_PART_PREFIXES` lists them, matched against a token's leading alphabetic run. Two structural proxies were tried first and each over-reached, which is why the list is deliberately explicit: requiring single-case tokens lost the ATmega, ATtiny and nRF families, whose vendors write mixed case as house style, and requiring the matched group to contain the title's leading part token lost every title led by a filename, a descriptor or a document number, while still letting core names into the family text whenever a genuine family co-occurred.
- **The detector rejects three shapes that look like part lists and are not.** Document metadata (`Rev1/2020`, `Ver2/2023`), short bus and interface names (`DDR3`/`DDR4`, `USB2`/`USB3`), and a part beside its own order code (`TPS7A4901DGNR` with `TPS7A4901`). The last matters most: `title_text` concatenates the PDF metadata title with the page-1 block, so a base part and its package suffix co-occur routinely, and package variants share one die and one feature set. Corpus precision and recall are unchanged at 1.00/0.85.
- **Detection is title-only, and that was measured rather than assumed.** Precision 1.00, recall 0.85 against hand-assigned ground truth across 6 vendors. **Recall is the property to protect**, and the asymmetry behind that is measured, not assumed: forcing the flag onto a genuinely single-part datasheet cost 6/6 correct answers at 4.3 turns against 6/6 at 4.2 without it -- a tenth of a turn -- while a miss returns the document to the unmodified library, which answered the motivating question correctly 0 times in 9. The rules are therefore conservative about *rejecting* rather than about firing, and an exclusion that plausibly doubles as a vendor prefix is not worth its precision.
- **Page-1 body text was measured and rejected.** It fires on 22 of 57 otherwise-missed documents but recovers only 2 real families, dropping precision to ~0.41. It cannot separate feature variants (`ADS1255`) from package order codes (`TXB0104RGY`), companion parts (`CC1190`), or tokens that are not part numbers at all (`RGB888`, `PT100`, pin names like `AIN0P`). The title wins because a vendor **curates** it -- writing `ADS111x` or `LM111, LM211, LM311` precisely when the document covers a family.
- **A library-side LLM call was rejected**, though it would classify all 22 correctly. It would put nondeterminism inside a cached artifact -- the same reason the LLM ToC judge was rejected -- and make a correctness caveat depend on the optional `[llm]` extra. More fundamentally the judgment needs the *question*: "is `TXB0104RGY` a variant?" is unanswerable in the abstract and trivial once you know the user asked about a specific part. The agent holds the question; the library does not. Contrast figure captioning, where the LLM generates content the agent cannot otherwise obtain.
- **The residual 15% is not reachable by a better rule.** Both corpus misses show why: one is a family reference manual whose title names no part at all, the other an `LM158/LM258/LM358` datasheet whose title is the descriptor alone. Separating a sibling part from an order code needs world knowledge, which is why layer 4 above exists.
- **`title_text` swallows any error reading page 1.** It runs on every build over an arbitrary PDF, and page 1 is where a malformed or partly-encrypted document fails first. An advisory signal must never take a build down; losing it costs a caution, raising costs the whole artifact.

### Compatibility at a glance
- **The version bump is load-bearing.** `datasheetindex_version` is a sidecar fingerprint, so 0.37.0 invalidates every 0.36.0 artifact. That is required rather than incidental: the ToC JSON gained a key **and** `boilerplate_category` changes on family datasheets, so a reused 0.36.0 artifact would carry the old flag under code that assumes the new one.
- **The tool surface gains one manifest key and one note; nothing is removed.** `multi_variant` appears only when detected, and an artifact built before 0.37.0 never carries it. The `=== NOTE ===` uses the existing framing slot in `get_section_text`, which already documented that zero or more such lines may precede the text, so a consumer parsing that format needs no change.
- **`flag_boilerplate` and `build_tree` gain a keyword-only `multi_variant` argument, defaulting to False.** Existing callers are unaffected. `core/variants.py` is new and additive.
- **Tool descriptions grew, deliberately.** The budget guard in `tests/test_defs.py` was raised from 2150/800 to 2500/1000 for `build_datasheet`/`get_section_text`, with the reason recorded there. Unlike previous raises this one is not only about explaining a new key: it is the floor for the families detection misses, so it has to read as advice about every datasheet.

## [0.36.0] - 2026-08-28

### Fixed
- **A gateway that rejects every figure caption now says so once, naming the cause.** A rejected certificate or refused credentials produced one `logger.warning` per figure naming a *page*, with the one actionable line buried inside each traceback -- so the operator saw a slow tool and no cause. The per-figure warnings remain -- they are the only signal on a *partial* permanent failure, which the new ERROR deliberately does not fire for -- and the ERROR is added alongside them. The cost of not knowing is concrete: while captioning is broken, `figure_caption_failed` sets `llm_enrichment_incomplete`, which `reuse_blocker` refuses, so **every `build_datasheet` call rebuilds the document from scratch** -- 86.5s on the bundled 134-page PSoC 6, measured -- to fail the same way again. The expensive thing about this state is how long it lasts, so the fix makes it short-lived rather than making the rebuild cheap.
- **`blocked` means totality, not presence.** It is set only when *every* attempted caption was rejected permanently. One rejected call among successes is a blip -- a 401 mid key-rotation, a 403 on one oversized image -- and firing there would both send an operator to fix a gateway that just served the other captions and publish `figure_captions_blocked` on a document carrying real ones. A document with no figures at all is excluded explicitly, since with nothing attempted "every attempt failed" is vacuously true.
- **`is_permanent_llm_failure` is deliberately conservative.** It answers true for a TLS verification failure and for HTTP 401/403, and false for everything else -- 429, 5xx, timeouts, a total outage -- because telling an operator to go fix a gateway that is already healthy is the worse error. 404 is excluded on purpose: it reads like "no such model", but a gateway also returns it for a route that is temporarily unregistered, and the wrong-model case already repairs itself, since `DATASHEETINDEX_VISION_MODEL` is part of the artifact-reuse key. Detection matches both the converted `LlmTlsVerificationError` and a raw transport chain; a test pins the bare-constructed case, which a chain walk alone answers wrongly.
- **Reuse semantics are unchanged, deliberately.** `CaptionOutcome.blocked` *narrows* `failed` rather than replacing it, so a misconfigured build is still never cached as complete. A design that made such artifacts reusable -- keyed on a hash of the gateway URL, TLS setting and master key -- was worked through and set aside: it changes persisted sidecar semantics for a population that is broken anyway, and it does not fully self-heal (adding a CA to the system trust store repairs TLS without changing any hashed value). Revisit it only if deployments turn out to sit broken long enough for the rebuild cost to matter more than the fix does.

### Added
- **`figure_captions_blocked` in the ToC JSON and in `get_artifact_manifest`**, beside `figures_excluded` and `figure_captions_excluded` and for the same reason: "absent" and "absent for a reason" are different facts, and only the builder knows which one this is. Without it an agent cannot tell a document with nothing captionable from a deployment whose gateway rejects every call, and will keep asking for captions that can never arrive. The manifest is where that mattered: it is the only thing an MCP or Agent-SDK host is handed, and it published `captioned: 0` with no reason. A zero-hit `search_text` on such a build also stops advising the agent to steer by a caption, since on a blocked build there are none to steer by.

### Compatibility at a glance
- **The version bump is load-bearing.** `datasheetindex_version` is a sidecar fingerprint, so 0.36.0 invalidates every 0.35.0 artifact. That is required, not incidental: the ToC JSON gained a key, and without the bump a 0.35.0 artifact would be reused by code that publishes it, so a consumer reading `figure_captions_blocked` would find it missing on exactly the documents that were cached before the upgrade.
- **The tool surface gains one key; reuse behaviour is unchanged.** `get_artifact_manifest` -- the value `build_datasheet` returns -- carries `figure_captions_blocked` when it is true, and omits it otherwise, so a healthy build pays no tokens for it and an artifact built before 0.36.0 never carries it. `build_datasheet`'s description gained a sentence explaining it, which is what the key is for: an agent that is handed a fact it was not told how to read cannot act on it. `is_permanent_llm_failure` is new and additive, `CaptionOutcome` gains a defaulted field, and nothing that was cached before is cached differently now.

## [0.35.0] - 2026-08-28

### Changed
- **The `[llm]` extra moved from `httpx` to `httpx2`, and floors `openai` at 3.5.0 to match.** `httpx` ended at 0.28.1; 2.x ships under the new distribution name `httpx2`, and openai 3.x declares that one and no longer declares `httpx` at all. The two bounds move together on purpose: `create_llm_client` injects an `http_client`, and it should come from the same library the SDK is built on. Keeping `httpx` declared would have installed a second, redundant HTTP stack (`httpx` + `httpcore` alongside `httpx2` + `httpcore2`) whose only consumer was our one `Client(...)` call.
- **This is not a workaround for a type check.** openai 3.5.0 accepts a plain `httpx.Client` and a full request round trip through one succeeds -- measured against a local server, not assumed. (The anthropic SDK used by `benchmark/` genuinely does reject the old class; that is a different situation, and the resemblance is what made the wrong explanation tempting.) The reason here is one stack, not a broken one.
- **No behaviour changes, and `LITELLM_TLS_VERIFY` in particular is untouched.** `httpx2.Client` takes `verify: ssl.SSLContext | str | bool = True` with identical semantics -- `True` yields `CERT_REQUIRED` with hostname checking, `False` yields `CERT_NONE` -- so the TLS default fixed above survives the move exactly. Verified end to end: the live gateway tests (`tests/test_text_calls_live.py`, `tests/test_figure_captions_live.py`) run text, structured and vision calls through the real LiteLLM gateway over an `httpx2` client with verification on.
- **Dependency refresh across the lock.** `openai` 2.53.0 -> 3.5.0, `mcp` 1.29.0 -> 2.1.1, `claude-agent-sdk` 0.2.135 -> 0.2.147, `pymupdf4llm`/`onnxruntime` 1.28.0 -> 1.29.0, plus `ruff` 0.16.5, `ty` 0.0.75, `cryptography` 50.0.1 and the usual transitive movement. `distro`, `tqdm`, `httpx-sse` and `pydantic-settings` drop out of the graph entirely -- they were openai 2.x's and mcp 1.x's, not ours.

### Fixed
- **The LLM client verified no certificate unless you told it to, and nothing said so.** `_parse_tls_verify_env` returned `False` for an unset `LITELLM_TLS_VERIFY`, and that value went straight into the HTTP client's `verify=...`, so the default install sent `LITELLM_MASTER_KEY` to `LITELLM_BASE_URL` over a channel an interposer could read. It failed silently in the worst direction: an unverified connection to an `https://` gateway succeeds exactly like a verified one, so no call, log line or result distinguished the two. Not a rare path either -- the LLM ToC fallback constructs this client automatically whenever a document's ToC scores below threshold, which 4 of 9 freshly fetched vendor datasheets do. **Unset now means verify.**
- **The opt-out is unchanged and still spelled four ways.** `LITELLM_TLS_VERIFY=false` -- also `0`, `no`, `off`, case-insensitive and surrounding whitespace tolerated -- disables verification exactly as before. Only the meaning of *absence* moved. Everything else, including the empty string, verifies: `export LITELLM_TLS_VERIFY=` in a shell profile is an accident, and it must fail towards verifying.
- **Pinned by tests, in both directions.** `tests/test_llm_client.py` asserts on the `verify=` argument that actually reaches `httpx2.Client`, not on the parse helper alone -- a correct parse that is never wired through fixes nothing -- and covers the default plus every opt-out spelling, so neither the flip nor the escape hatch can regress unnoticed.
- **A gateway certificate the trust store rejects now says so, instead of producing a silently empty ToC.** This is the sharp edge the TLS entry above already documented and did not close: the failure arrives as `openai.APIConnectionError("Connection error.")`, with the `ssl.SSLCertVerificationError` naming the real cause three links down the exception chain -- and not three links of `__cause__`, since `httpcore2` re-raises `from None` and the last hop is reachable only through `__context__` -- and every caller wraps its calls in a blanket `except Exception` that logs a warning and degrades. `llm/toc_fallback.py` returns `[]` when the first chunk fails, so the caller got an index with **no ToC entries** -- indistinguishable from a document that genuinely has no outline. The one LLM failure an operator can actually fix was the least visible one.
- **The fix is a distinguishable type, `LlmTlsVerificationError`, and two narrowed `except` clauses.** `llm/client.py` walks the exception chain (`__cause__`, falling back to `__context__` even when `__suppress_context__` is set, cycle-guarded) and re-raises with a message naming the gateway URL, the preferred fix (add the CA to the trust store) and the escape hatch (`LITELLM_TLS_VERIFY=false`), keeping the original chain as `__cause__`. Every call shape reaches the gateway inside one `_naming_tls_failures()` block, so the conversion cannot be wired into text and structured and missed on vision. Two degrading sites re-raise it ahead of their blanket `except`: the ToC fallback's chunk loop and `index.build`'s fallback handler. **Everything else still degrades exactly as before**, and each site's counterpart test pins that.
- **Figure captioning is deliberately NOT carved out, and that asymmetry is the point.** Captioning runs at step 6b of `build()`; the artifacts are written at step 8. Raising there would abort the build and write *nothing at all* -- for a document whose index, and often whose ToC, is otherwise complete, since a good ToC means the fallback never ran and captions are the only LLM path. An unusable artifact is a worse outcome than uncaptioned figures, and the ToC fallback's argument (an empty ToC is indistinguishable from a document with no outline) does not transfer to a case where the outline is fine. `figure_caption_failed` still absorbs it; only the logged warning improves, because the named error carries the remedy that `"Connection error."` did not. The detection itself is pinned to the chain shape `httpcore2` really produces -- it re-raises `from None`, so the `ssl` error is reachable only through `__context__` of a link whose context claims to be suppressed, and a fixture that assembles the chain by assigning `__cause__` passes against a walk that finds nothing on the real stack.
- **Scoped to certificate verification, not to connection errors at large**, and not retryable. An unreachable host, a DNS failure or a refused connection are transient and worth degrading over; a certificate the local trust store will not accept is a permanent fact about the deployment that no retry and no later build changes. `_is_retryable` says so explicitly rather than leaving it to its substring check, which could match a certificate message mentioning a rate by accident.
- **Verified against a real self-signed gateway**, not only against fakes: a local HTTPS server with a self-signed certificate, driven through `create_llm_client` and `generate_toc_from_text`, raises the named error with the full message -- and with `LITELLM_TLS_VERIFY=false` the same call completes, so the documented escape hatch still works.
- **`tests/test_sdk_integration.py` broke on mcp 2.x and would have gone unnoticed until someone installed the `sdk` group.** It reached the SDK-built server's handler through `server.request_handlers[types.CallToolRequest]`, a 1.x-only internal that 2.x replaced with `get_request_handler(method)`, and it read `result.isError` / `content[0].mimeType`, both renamed. `tests/test_mcp_server.py` already had the cross-major branch for our own server; the SDK's server is the same `mcp.server.lowlevel.Server` class and needed the identical one. The drivers now live in `tests/conftest.py` (`mcp_call`, `mcp_is_error`, `mcp_mime`, `mcp_list_tools`, `mcp_input_schema`) with both files importing them, so the next rename is one edit rather than two -- and cannot be fixed in one place and missed in the other, which is what just happened.

### Compatibility at a glance
- **This is a behaviour change for anyone pointing the library at a gateway whose certificate the local trust store does not accept** -- a self-signed cert, or an internal CA absent from the image, is the usual case. Such a deployment worked by accident before. **Migration: set `LITELLM_TLS_VERIFY=false` to restore the old behaviour.** Prefer adding the gateway's CA to the trust store; the master key travels on this channel, so the opt-out is worth reserving for a proxy on `localhost` whose certificate you issued.
- **A missed migration announces itself on the ToC fallback -- as of the fix below, and not before it.** Client *construction* never fails, because it opens no connection; only the request does. That request used to be swallowed: `llm/toc_fallback.py` wraps each chunk in a bare `except Exception`, logged a warning, and returned `[]` on the first chunk, so the caller got an index with **no ToC entries**, no raised error and no flag on the result -- indistinguishable from a document that genuinely has no outline, on the 4-in-9 of documents whose ToC scores below threshold. `LlmTlsVerificationError` now propagates out of `build()` instead, naming the gateway and both remedies -- but the next bullet's pre-flight check is still worth running, because it tells you before the deployment does.
- **Deployments that embed this library need the variable set BEFORE upgrading, not after.** That includes the MCP server (`datasheetindex-mcp-server`): registration and tool listing are unaffected -- the LLM client is lazy -- but `build_datasheet` degrades as above. Verify rather than assume the certificate is fine: `httpx2.get(f"{LITELLM_BASE_URL}/health/liveliness", verify=True)` from inside the deployment image is the whole check, and an internal gateway fronted by a private CA fails it even though every browser on the corporate network trusts it.
- **Nothing else about the TLS surface changes.** The variable, its spellings, `LITELLM_TIMEOUT_SECONDS` and `LITELLM_MAX_RETRIES` are all as they were, and a deployment that already set `LITELLM_TLS_VERIFY` explicitly -- either way -- sees no difference.
- **This does not make the repository verify TLS everywhere, and one path is deliberately untouched.** `index._urlopen_with_ssl_fallback`, used when a datasheet is fetched from a URL, still retries any `ssl.SSLCertVerificationError` with `CERT_NONE` after logging a warning, and has no opt-out. That is PDF download from vendor sites with improperly chained certificates, not credential-bearing traffic, and it is out of scope here -- but do not read this entry as a repository-wide guarantee.
- **`build()` can now raise where it previously degraded, and only for this one cause.** A deployment whose gateway certificate does not verify -- the exact population the TLS default change above affects -- gets a `LlmTlsVerificationError` from `DatasheetIndex.build` / `build_datasheet` instead of an artifact with an empty ToC and a `toc_fallback_raised` note. **Of the paths added here, only the ToC fallback raises**; a build that reaches the gateway solely for figure captions still completes and writes its artifacts, as before. (`include_summaries=True` is a separate, pre-existing case: `add_summaries` has never had an exception handler, so *any* error there -- TLS or not -- has always propagated out of `build()`. Unchanged by this release, and not the default.) The exception is exported from the package root, so catching it does not mean importing from `datasheetindex.llm.client`. That is deliberate: the note sat unread inside an artifact that looked fine, and the condition recurs on every build. **Migration is the same one variable** -- set `LITELLM_TLS_VERIFY=false`, or add the gateway's CA to the trust store -- and the error message states both. Deployments whose certificate verifies, and deployments with no LLM credentials at all, are unaffected.
- **Installing `datasheetindex[llm]` now requires `openai>=3.5.0`.** A deployment pinning openai 2.x must move; there is no supported combination of this extra with the old major, because it is the openai version that decides which HTTP library the SDK is built on. Nothing in the library's own API changes -- `create_llm_client`, every `LITELLM_*` variable, and both optional client interfaces are as they were.
- **The default lock is now mcp 2.x, which inverts which major a plain `uv sync` exercises.** `claude-agent-sdk` 0.2.147 widened its pin from `mcp<2.0.0` to `mcp<3.0.0`, and with nothing left holding 1.x back the resolver takes 2.1.1. The `[mcp]` extra stays deliberately unbounded and `_build_mcp_server` still serves both APIs. **Both majors were verified for this release**: the full suite passes on the locked 2.1.1, and again on a throwaway environment pinned to `mcp[cli]<2` (1.29.1). The consequence for CI is that 1.x becomes the branch nothing exercises by default, so the internal cross-major lane that used to force 2.x over the lock now forces 1.x instead.

## [0.34.0] - 2026-08-12

### Added
- **`regenerate_toc` makes the ToC quality gate appealable.** `build_datasheet(regenerate_toc=true)` -- and `DatasheetIndex.build(regenerate_toc=True)` -- forces the LLM ToC fallback regardless of the baseline's quality score, for a caller or agent that has read the outline and judged it unusable anyway. The gate was previously unappealable, and that was the real defect behind the score bug below: `get_artifact_manifest` already returns both `toc_quality` and the full `toc` tree, so an agent could see an outline of `Page 1`, `Page 2`, ... naming no section and had no way to act on it. `force_rebuild` is not that lever -- it only busts the cache, then re-runs the same deterministic scoring, gets the same number and reaches the same decision.
- **It is part of the artifact-reuse key, in memory and on disk**, for exactly the reason `DATASHEETINDEX_FURNITURE` is (0.33.0): it changes the **content** of the published artifact -- the ToC is reconstructed from body text instead of read from the PDF's bookmarks -- so an artifact built one way must not be served for a request that asked for the other. Without it, asking for regeneration after a normal build matched on version, source and options and served the stale ToC, with `json_sha256` agreeing because it hashes that same stale file.
- **It overrides the score comparison in `_accept_llm_toc_candidate`, and only that one.** An enumerated outline scores **0.680**, so requiring the replacement to beat the baseline would let the broken number veto its own repair. The other three guards still apply -- a non-empty candidate, the entry floor, and no page-coverage regression -- because they protect against a degenerate *candidate*, which an explicit request says nothing about.
- **Without credentials it raises rather than silently doing nothing.** Regeneration needs an LLM client; if none was supplied and none can be constructed, `build` raises `RuntimeError` naming the `[llm]` extra and the two environment variables. The check runs twice, deliberately: in `DatasheetIndex.build` for the Python API path, and again in `DatasheetTools.build_datasheet` *before* it removes the sidecar -- otherwise a call that cannot succeed would invalidate a perfectly good cached artifact on its way to failing. A tool that appears to ignore the parameter invites the agent to retry forever against it.
- **The tool description names the next action**, the convention `defs.py` already sets: it tells the agent that `toc` is the PDF's own outline, that it is occasionally useless, and that the answer is to call `build_datasheet` again with `regenerate_toc=true`. The parameter is in the tool's `input_schema` and not only in the Python signature -- an MCP host validates arguments against the schema, so a Python-only parameter is unreachable from the tool surface.

### Fixed
- **A missing LLM client no longer disables artifact reuse forever.** When the ToC gate fired and no client could be built, the build appended `toc_fallback_no_client` to `enrichment_notes`, which set `llm_enrichment_incomplete` on the sidecar, which made `reuse_blocker` refuse the artifact -- permanently, because rebuilding cannot create credentials. `[llm]` is an optional extra, so no-credentials is the *default install*, and a PDF with no usable bookmarks is ordinary: **2 of the 26 corpus documents** below have no ToC at all, score 0.00, and tripped this on every build. Such a document was re-indexed from scratch on every single request, forever, with nothing in the result saying why.
- **The fix is a `toc_fallback_pending` flag checked by the caller, mirroring `figure_captions_pending`.** The codebase already drew the distinction and already had the words for it: `llm_enrichment_incomplete` means a *transient failure worth retrying*, while pending captions are a *stable fact about the environment*, which `reuse_blocker` deliberately does not judge -- deciding on it requires probing whether capability exists now, which is I/O, and that function is pure by contract. A no-client ToC fallback is the second kind, and was being recorded as the first. The artifact is now reused as-is while no client exists and invalidated the moment one appears. `toc_fallback_raised` and `figure_caption_failed` stay transient; those are genuine failures.
- **The probe is `_VisionResolver.has_client()`, not the existing `get()`.** `get()` returns the vision-*filtered* client, and the ToC fallback needs any text client -- so reusing `get()` would have left a text-only deployment serving the stale artifact after the very credentials that could fix it arrived. Both gates ask it last, after every cheap check has already passed, so a real client is never constructed on a path that was going to reject the artifact anyway.

### Changed
- **A table of contents is now scored on whether its entries tell sections apart.** `assess_toc_quality` multiplies its weighted total by an informativeness factor, `distinct(normalize_key(breadcrumb or title)) / entry_count`; the four existing factors, their weights and `title_score` are unchanged. Without it the ranking was inverted, not merely imprecise: a fake `Page 1..20` outline scored **0.860**, *above* the bundled PSoC 6's real 89-entry outline at **0.820**, with `Page 1..134` at **0.680** and a single real section at **0.620**. **Raising the 0.300 threshold therefore cannot work** -- no cutoff separates two populations when the bad one ranks above the good one.
- **Repairing `title_score` instead was measured and rejected.** Its check rejects only *purely* numeric titles, so `"Page 1"` scores perfectly -- but forcing the whole factor to zero still leaves the enumerated outline at **0.48** (134 pages) to **0.66** (20 pages). Three of the four factors, 80% of the weight, measure whether the outline *spans* the document, and enumeration maximises all three by construction: one entry per page is a plausible entry count and perfect page coverage, and only depth suffers. A 20% component cannot pull a score across 0.3. That is why informativeness multiplies the total rather than joining it as a fifth weighted factor -- it is a precondition, not a contribution. An outline whose entries cannot be told apart cannot route a reader anywhere, however completely it covers the pages.
- **Keyed on the breadcrumb rather than the bare title, and the corpus says why.** Two chapters legitimately share a subsection name, and the pre-computed ancestry path separates them: bare titles against breadcrumbs score `esp32_trm` (784 pages) **0.727 against 0.995**, `raspi_rp2040` (642p) **0.744 against 0.943**, and `micro_atmega328` (294p) **0.794 against 0.955** -- up to 27 points on the large reference manuals, which are the repetition stress case. A flat `Page 1..N` outline has `breadcrumb == title`, so it still collapses to a single key and is still caught. `TocNode.breadcrumb` defaults to `""` on a directly constructed node, so the title remains the fallback. The normaliser is `core/furniture.py`'s `normalize_key`, reused rather than re-written; both modules are pure, so the import adds no coupling, and a comment above it now names this second consumer.
- **Validated on 26 documents from 7 vendors** (TI, Espressif, Bosch, Microchip, Raspberry Pi, Infineon, Vishay), 5 to 784 pages. **24 have a ToC and are scored**; the other 2 have none, already score 0.00 and already fall back. (ST, NXP and Analog Devices blocked scripted download and are absent.) **Fallback decisions that flip: 0** -- no document with a meaningful ToC is pushed below the threshold. The worst real document, `raspi_pico`, scores **0.697** against the 0.300 threshold, 2.3x headroom, while the best degenerate outline manages 0.043; that **16x** gap is what makes the rule safe, not the precision of the normaliser. The bundled PSoC 6 is unchanged at **0.820** with informativeness exactly **1.000**, pinned by a test so that a future change to `normalize_key` reintroducing collisions fails loudly.
- **The normaliser's real limitation, recorded rather than hidden: digit masking collapses legitimately numbered siblings.** `Port P# (P#.# to P#.#) Input/Output` x8 on `ti_msp430f5529` (Ports P1-P8, all distinct), `GPIOR# - General Purpose I/O Register #` x3 on `micro_atmega328` (GPIOR0/1/2), and `D.#. # June #` x5 on `raspi_pico` (different release dates). `ti_msp430f5529` pays **0.820 -> 0.741** for it. It is unfixable by inspecting titles alone -- `Page 1`/`Page 2` and `Port P1`/`Port P2` are structurally identical, differing only in whether the stem carries meaning -- and removing the masking is not an option either, since it is the entire mechanism. Accepted because the corpus bounds the damage: on real documents collisions are always a *minority* (worst measured **21%**, on `raspi_pico`), whereas a degenerate outline collapses essentially 100% of its entries.
- **No degenerate outline appeared in any of the 26 corpus documents.** The shape was observed on a real document earlier in development, but among mainstream vendor datasheets it is rare. This factor is cheap insurance against a demonstrably wrong gate, not a fix for a common case; `regenerate_toc` and the caching fix above are where this release's value is.
- **`recommend_summaries` widens as a consequence, accepted deliberately.** It is `score < 0.5 or entry_count > 40`, so a newly low-scoring document now recommends summaries too. Defensible -- a document with a useless ToC is one where summaries help -- but it is an LLM cost that follows automatically from the score change. The non-cacheable regression it would otherwise have caused for that same widened population is exactly what the reuse fix above closes, for the pre-existing population as well.

### Compatibility at a glance
- **`toc_quality.score` moves for any document whose ToC entries repeat.** Across the 24 scored corpus documents no fallback decision changes, and the largest drop measured on a real document is `ti_msp430f5529`'s 0.820 -> 0.741. A consumer that pinned an exact score needs adjusting. `TocQuality`'s fields are unchanged -- `score`, `entry_count`, `max_depth`, `page_coverage`, `recommend_summaries`, `details`; there is no new one.
- **What did change shape is the `details` string**, which gains a fifth clause: `entry_score=..., coverage_score=..., depth_score=..., title_score=..., informativeness=0.XX`. It is a `", "`-joined string with no keys to address, so a consumer that split it and indexed positionally is precisely the one that breaks -- there is nothing after `title_score` to shift, but a consumer counting the parts, or reading the last one, now gets a different answer. Parse it by the `name=` prefix, or do not parse it at all.
- **`details` is written to the build sidecar and deliberately omitted from the ToC JSON's `toc_quality` block** (`models.py`: `TocQuality.to_dict` serializes it, `index.py` does not). So the new factor is invisible to an MCP or Agent-SDK agent, which sees only `get_artifact_manifest`'s `toc_quality`. That is intentional -- the agent acts on `score` and on the `toc` tree itself, and `regenerate_toc` is its lever -- but it means the informativeness number is a *diagnostic for an operator reading the sidecar*, not a signal on the tool surface.
- **The version bump is load-bearing, and closes one specific window.** `datasheetindex_version` is a fingerprint field, so 0.34.0 invalidates every 0.33.0 sidecar. That matters in one direction only. Forward self-heals: an old sidecar carries `llm_enrichment_incomplete=True` and is rejected and rewritten. Backward does not: a **new** sidecar carries `toc_fallback_pending` with `llm_enrichment_incomplete=False`, and pre-change 0.33.0 code silently drops the unknown key, sees a clean record, and would reuse it forever without ever invalidating when a client appears. Sidecars written before and after this work would otherwise both claim `0.33.0`, so do not ship any of this without the bump.
- **`toc_fallback_pending` is read defensively when absent**, defaulting to `False` -- the same exception `figure_captions_pending` already has to the rule that a sidecar missing a field is a hard error. Neither is a fingerprint: a record written before the field existed is a valid record of a build that found no client, and defaulting reproduces exactly the reuse behaviour that artifact already had, where requiring it would log a diverged-shape warning on every pre-existing sidecar.
- **`regenerate_toc` is additive and defaults to `False` everywhere** -- Python signature, tool schema, and cache key -- so no existing call changes behaviour. It is **appended** to both `DatasheetIndex.build` and `DatasheetTools.build_datasheet`, in the same position on each, so a positional call written against 0.33.0 still binds every argument to the parameter it named. The one new failure mode is the deliberate one: passing it `True` without credentials raises instead of quietly returning the ToC you asked to replace.
- **Considered and rejected: a library-side LLM judge of ToC quality.** The agent already holds the full `toc` tree, so a second model call would pay to reach a conclusion the first model can draw for free -- and it would put nondeterminism inside a cached artifact. The score stays a cheap deterministic floor whose only job is deciding whether to spend one LLM call; judging is the agent's, which is what `regenerate_toc` is for.

## [0.33.0] - 2026-08-11

### Changed
- **The page-matched text file no longer carries running headers and footers.** Every page of a datasheet repeats a header naming the part and a footer with the document title, a revision string and a page number, and all of it reached `search_text`, `get_section_text` and the LLM ToC fallback. The cost was search precision rather than tokens: on the bundled PSoC 6, `search_text("PSOC")` returned 209 matches -- over the 200 cap an agent sees, so genuine hits were evicted -- of which 133 were the header, and `Datasheet` returned 138 of which 133 were furniture. Those now fall to 76 and 6. The text file shrinks 200,584 -> 193,020 characters (3.8%, ~1,891 tokens) across 265 dropped blocks. The header *block* is gone from all 133 pages that carry it, but the string is not extinct: `PSOC™ 62 MCU` still occurs twice, in genuine body prose, and `002-23185 Rev. *S` still occurs once, because page 1's footer merges a legal-pointer sentence into a unique 142-character block that cannot reach the recurrence threshold -- the design failing safe, not a miss.
- **Detection is native PyMuPDF, on the default lane, with no new dependency.** A block is dropped when it lies wholly inside the top or bottom 20% of its page, is at most 200 characters, does not open with a caption keyword, and its whitespace-collapsed digit-masked text -- which must contain at least one letter -- recurs on at least `max(3, ceil(0.5 * pages))` pages. This is a simplified Lin page-association (SPIE 2003) -- the standard method, not a new one.
- **A key that dominates one page parity is furniture too, which is what makes alternating headers detectable.** Many datasheets alternate the header and footer between odd and even pages, so each variant lands on just under half the document and neither reaches `ceil(0.5 * pages)`. Measured on a 17-document, 8-vendor corpus: `micro_atmega328.pdf` (294 pages) has four genuine furniture keys at **exactly 146 pages each** -- `ATmega328P [DATASHEET]` on 146 even pages and none of the odd, its twin `3 ATmega328P [DATASHEET]` the mirror image -- one page short of the 147-page threshold, so the document stripped **nothing at all**. A key now also qualifies when, within one parity's own bucket, it clears `max(PARITY_MIN_PAGES, ceil(0.5 * bucket))` **and** appears on at most `PARITY_DOMINANCE * that count` pages of the other parity. The letter requirement, the position band, the size limit and the caption guard are unchanged and apply to both routes.
- **Dominance, and not a bare per-parity threshold, is what keeps that from being a blanket loosening.** A parity bucket is half the document, so a bare per-bucket threshold would admit any key recurring on roughly **25%** of the pages -- exactly the range the 0.5 fraction was measured to reject, where the PSoC starts losing the running section heading `6 Electrical specifications` (47 of 134 pages). Requiring near-absence from the other parity narrows the new route to the actual signature of an alternating header. `PARITY_DOMINANCE = 0.2` is not a tuned value: every key the route recovers on the corpus is a clean split (146/0, 0/146, 14/0, 0/13), so dominance rejects none of them. It has exactly one measured cost, recorded rather than hidden -- `www.ti.com` on `ti_lm358.pdf` is 22 pages of one parity and 8 of the other, genuine furniture that dominance declines, because 8-against-22 is an uneven recurrence rather than an alternating layout and any rule loose enough to admit it admits every similarly uneven key. That is a miss, the direction this design fails in everywhere else.
- **The parity route floors higher than the overall one, at `PARITY_MIN_PAGES = 6`.** `MIN_PAGES = 3` is absolute and does not scale, so a parity route sharing it collapsed on mid-length documents to "3 pages of one parity, none of the other": on a 10-page document, where the overall route demands 5 pages, a key on pages 3, 5 and 7 was returned as furniture -- 30% of the document, and at 13 pages it fired at 23%. Dominance is *weakest* precisely there and cannot cover for it, since `0.2 * 3` is 0.6 and forces the other-parity count to zero, which any three-page odd-only run satisfies trivially. Odd-page section starts are a standard print convention, so the document that breaks it is ordinary rather than contrived, and the string the example deleted was `Register description` -- the very content the 0.5 fraction is documented as protecting. Closed rather than documented, because deleting real content is the one outcome this feature may not have. Doubling the floor cannot bind where the route earns its keep: the recovered keys clear their bucket thresholds by 146-against-74 and 14-against-10, and every recovered key and character count on the corpus is unchanged by it.
- **Measured recovery, and the documents that did not move.** Counted in dropped **blocks**, through the same `_is_furniture_block` predicate the text path uses: `micro_atmega328.pdf` 0 -> 584 blocks and 0 -> 13,034 characters (1.9%); `ti_ina219.pdf` 55 -> 109 blocks and 1,034 -> 4,914 characters (1.3% -> 6.2%); `tcan1044a-q1.pdf` 48 -> 101 blocks and 1,200 -> 4,957 characters (1.7% -> 6.9%). The other **14** documents in the sweep, including the bundled PSoC 6 at its unchanged 265 blocks, are byte-identical: the parity route adds nothing to a document the overall threshold already handled. A content-shaped-removal check over every dropped **line** stays at **zero** across all 17, before and after. (One block is typically several lines -- the PSoC's 265 dropped blocks are 926 lines -- so block and line counts must never be quoted under the same word.)
- **A furniture key must carry at least one letter, so a page-number-only footer is deliberately not stripped.** Digit runs are masked to `#` to make a page number match across pages, which means a key can end up with no lexical evidence at all -- `#`, or `#.# #.#`. A bare page-number footer, an extremely common datasheet layout, then makes `#` furniture, and every bare-number block in either band is deleted document-wide. Reproduced on a 10-page synthetic: `120`, `127` and `3.3 4.3` were removed from genuine table rows, and no other guard helps, since such blocks are short, in-band and carry no caption keyword. Requiring a letter converts a content-deletion mode into a miss, which is the direction this design fails in everywhere else. It costs nothing measurable: **zero** furniture keys on either bundled PDF and on all 16 keys of the seven-document survey, because a real footer carries a title, a revision or a URL alongside its numbers (`# V#.# #-#-#` still qualifies). The test uses `str.isalpha`, not `[A-Za-z]`, so a non-Latin script counts as evidence.
- **`Table N` captions are safe by construction.** An earlier line-level design would have deleted them -- `Table #` recurs 89 times on the PSoC, but that is a *line*-level count. What actually keeps captions is **block granularity**: `Table 43` is a body block and never enters the edge band, so the recurrence rule never sees it. The caption-keyword rule is insurance behind that, not the active mechanism -- worth keeping because `figures.caption_entries` reads the stripped text and `TocNode.continued_tables` is built from `Table N (continued)`, so the cost of being wrong is high and the cost of the guard is nil.
- **The preamble is unchanged, byte for byte.** `preamble.py` reads `_extract_page_text`, which stays unstripped; the stripping lives in `scan_pages`. The documented "raw text, zero heuristics" contract still holds, with no flag and no second code path.
- **`extract_table_markdown`'s description was corrected.** 0.32.0 told the agent "the page's running header and footer are omitted; **get_section_text still has them**", which this release makes false -- `get_section_text` slices the stripped text file. It now reads "omitted, as they are in get_section_text and search_text". It is text the agent reads and reasons from, so a stale sentence there is worse than none.

### Added
- **`DATASHEETINDEX_FURNITURE=0`** disables stripping entirely (also `false`, `no`, `off`), matching `DATASHEETINDEX_PARALLEL`'s spellings and its reasoning: an escape hatch that ignores `=false` looks broken to whoever most needs it. It is part of the artifact-reuse key, in memory and on disk, for the same reason the two model knobs are: it changes the **content** of the published text file, so without it a rebuild with the hatch flipped served the stale artifact and `text_sha256` still matched -- it hashes that same stale file. The key records the resolved boolean, not the spelling, so `0` and `off` share one artifact.
- **`core/furniture.py`**, a pure module with no PyMuPDF, no environment and no I/O, so the decision logic is testable without a PDF.
- **An ONNX-oracle precision test.** `pymupdf.layout` classifies `page-header`/`page-footer` directly but costs ~0.95s/page against an ~8s build and sits behind the optional `[layout]` extra, so it cannot serve the text path -- but it makes an independent cross-check. Blocks we drop are asserted to be furniture by the model at >= 0.95 precision. Recall is reported only: we knowingly detect less than it does.

### Compatibility at a glance
- **The text file changes** for any document with running furniture; that is the point. Page markers, page ranges and section boundaries are untouched, so `get_section_text` and page alignment are unaffected, and the figure index keeps its per-page ordering. `artifact_cache` fingerprints on the version, so stale text files invalidate automatically.
- **Not detected, by design:** furniture whose *letters* vary per page, such as a per-chapter running title; furniture that recurs **unevenly** rather than alternating, which the parity route's dominance rule declines (`www.ti.com` at 22-versus-8 on `ti_lm358.pdf`); furniture confined to one *part* of a document, such as the 32-page LM358 datasheet proper bound ahead of 36 pages of package-option and mechanical appendices, where each header variant reaches 16 of its parity's 34 pages and neither the overall nor the parity threshold is met; and footers consisting only of a page number, which carry no letters (above). All fail safe by keeping text. Lowering the threshold to reach any of them was measured and is worse -- at 0.33 the PSoC starts losing `6 Electrical specifications`, a running section heading.
- **The one shape that would still be deleted wrongly** is a table header row repeated on more than half the pages of a table-heavy datasheet: it is in-band, caption-free and recurrent, which is the whole rule, and there is no cheap guard against it. Measured on the PSoC, the repeated `Spec ID# Parameter Description Min Typ Max Unit Details/conditions` row reaches 38 of 134 pages -- below the 67-page threshold there, but that margin is a property of that document, not of the design. `DATASHEETINDEX_FURNITURE=0` is the escape hatch if it is ever hit.
- **A cover-page title can be caught in the same net as the header it resembles.** On page 1 of the bundled PSoC 6, the product-title block `PSOC™ 62 MCU` is dropped, because the same string also runs as a header on most other pages and block-level detection cannot distinguish "this page's title" from "every page's header" when the text matches. The string remains reachable through the preamble, which is deliberately unstripped, and through `search_text`.
- **Considered and rejected:** an existing library (the only zero-dependency candidate, `refinedoc`, deletes `Table N (continued)` captions because it works on text lines with no coordinates) and LLM-driven detection (cheap, and higher recall, but on tcan1044a-q1 `qwen3.6-27b` flags 73 of 198 candidates including a table header row and several section headings -- and the text file must build without credentials). Both are recorded in the design spec.

## [0.32.0] - 2026-08-11

### Changed
- **`extract_table_markdown` no longer returns the page's running header and footer.** Every extracted page opened with the document's running header and closed with the footer, the revision string and a bare page number -- furniture that is identical on every page, carries no information about the table that was asked for, and that the agent has to read past on each call. Measured on the PSoC 6 datasheet: **86, 86 and 87 characters** on pages 46, 71 and 101 respectively, on top of ~1950 characters of real content.
- **The fix costs nothing, because we were already paying for it.** `extract_table_markdown` runs on the ML layout path, and that pass already classifies blocks as `page-header` / `page-footer` alongside `text`, `table` and `caption`; the labels were simply being ignored. `pymupdf4llm._layout_to_markdown` accepts `header=` / `footer=` and forwards them to `parsed_doc.to_markdown()`, so suppressing the furniture is two keyword arguments and no extra work. **No heuristic of ours is involved** -- this is the layout model's own classification, which is why it does not need the recurrence-plus-position rules a hand-rolled detector would, and why it does not mistake a per-page `Table N` caption for furniture.
- **Both flags exist only on the layout path, and they are now passed only when that path will actually be taken.** Base PyMuPDF has no page-header/footer concept at all -- every `header` symbol in it (`find_header_region`, `header_row_count`, `_table_headers.py`) is about *table* headers, a different thing. Reaching `layout_engine()` is **not** sufficient to conclude the layout branch is live: `pymupdf4llm.to_markdown` dispatches on the module global `_use_layout` at *call* time, and an importable pymupdf4llm whose own `import pymupdf.layout` failed -- an unimportable `onnxruntime` is enough -- sets it `False` and silently serves the classic renderer from `helpers/pymupdf_rag.py`. That function swallows unknown keywords into `**kwargs` and `print()`s "Warning - arguments ignored in legacy mode: ..." to **stdout**, which under the MCP stdio transport is the JSON-RPC channel; `mcp_server._silence_pymupdf_stdout_notice` does not cover it, since that silences PyMuPDF's own advertisement, a different `print` in a different package. New `core.engine.layout_active()` is the guard, and upstream draws the same line -- `to_markdown`'s `table_output="html"` branch pops `header` and `footer` before calling the classic function.
- **Dropping is by the layout model's label, so it has an error rate rather than a heuristic.** Before this change a misclassification was harmless, because every block was printed regardless of its label; now anything the model calls `page-header` / `page-footer` is deleted, silently and without a signal to the caller. Observed on the PSoC 6 cover page: the sentence `Please read the sections "Important notice" and "Warnings" at the end of this document` is real prose and is dropped -- correctly, in that it sits at y=809-826 on an 841.9pt page and is genuinely footer-positioned, but a caller expecting only furniture to vanish would be surprised. Judged acceptable because this tool exists to extract *tables* and the full page text remains reachable through `get_section_text`, `search_text` and the page-matched text file, none of which are affected.
- **This does not touch the page-matched text file.** `search_text` and `get_section_text` still see the running header on every page -- searching the PSoC's part family returns 133 header hits, enough to fill the result cap. Fixing that needs the same classification on the *default* lane, where it is not available: the layout pass costs ~0.95s/page (~128s for the 134-page PSoC against a ~8s build) and lives behind an optional 49MB extra, so it cannot become the default text path. Left deliberately unfixed rather than papered over with an unvalidated recurrence heuristic; the layout labels now give us an oracle to measure such a heuristic against, which is the precondition this work was missing.

### Added
- **A regression test on a fixture that actually has page furniture.** `_write_mixed_table_pdf` has neither a header nor a footer, so no existing test could have caught this. `tests/test_layout_integration.py` grows `_write_running_header_pdf` and drives the real handler end to end, asserting the header, footer and revision line are gone **and** that the table markup, a specific cell and the body sentence survive -- the second half is what stops the fix from degenerating into "return less". It skips without the `[layout]` extra, like the rest of that file, so it runs in the GitLab-only `eval-layout` job.
- **The fixture's labels were verified against the real ONNX model before the test was written**, rather than assuming the model generalizes to synthetic input: it labels the header and both footer lines on every page of this fixture. The assertions also strip markdown emphasis and collapse whitespace first -- the header comes back as `**ACME AWC-3200 Motor Controller**` here, and as `**PSOC**<sup>**™**</sup> **62 MCU**` on the real datasheet, so a literal substring check passes on the *unfixed* code and proves nothing. That false pass is exactly what the first attempt at this test produced. The test also asserts `_layout_to_markdown` still declares `header` / `footer`: both it and the classic renderer swallow unknown keywords into `**kwargs`, so an upstream rename would restore the furniture with no error at all.
- **A second regression test, on the default lane, for the classic-branch guard.** `tests/test_registry.py` drives `extract_table_markdown` against a fake pymupdf4llm at `_use_layout` `True` and `False` and asserts the two keywords are passed only in the first case. It runs *without* the `[layout]` extra deliberately: `tests/test_layout_integration.py` skips in exactly the environment where the classic branch is taken, so it could never have caught this.
- **The agent is told the output is abridged.** `extract_table_markdown`'s description now ends "The page's running header and footer are omitted; get_section_text still has them." Without it an agent cross-checking a suspect table against `get_section_text` sees a line in one and not the other, with nothing to explain the difference.

### Changed (dependencies)
- **All dependencies upgraded.** `claude-agent-sdk` 0.2.132 -> 0.2.135, `numpy` 2.5.1 -> 2.5.2, `platformdirs` 4.11.0 -> 4.11.2, `pre-commit` 4.6.1 -> 4.6.2, `ruff` 0.16.1 -> 0.16.2, `starlette` 1.4.1 -> 1.6.0, `ty` 0.0.69 -> 0.0.70, `typing-inspection` 0.4.2 -> 0.4.3, `virtualenv` 21.7.1 -> 21.7.4. The only runtime dependency, `pymupdf`, was already at the latest 1.28.2. `mcp` stays on 1.29.0: the `sdk` dependency-group constrains it to `<2.0.0`, which is the documented and intended state -- the 2.x branch of `_build_mcp_server` is exercised by the separate throwaway-venv procedure, not by the lock.

### Compatibility at a glance
- **One externally visible change: `extract_table_markdown` returns less text.** The dropped content is whatever the layout model labels `page-header` / `page-footer` -- the running header, the footer, the revision line and the bare page number, and occasionally footer-positioned prose (see above). Table markup, cell values, captions and body text are unchanged. A consumer that parsed the first line of the result expecting the document title, or read the trailing page number out of the markdown instead of passing `page` through, would need adjusting -- neither is a documented use, and `page` is already echoed in the tool's own JSON envelope. No signature changed, and nothing outside the `[layout]` extra is affected.

## [0.31.0] - 2026-08-07

### Fixed
- **One unresolvable PDF bookmark no longer aborts the whole index build.** PyMuPDF's `get_toc()` reports `-1` for any outline entry whose destination it cannot resolve -- a property of the PDF, not of the caller -- and `build_tree` handed every entry to `validate_toc_entry`, which raises on `start_page < 1`. There was no way to recover from outside: `raw_toc` is read inside `index.build()`, and neither `DatasheetIndex.build()` nor `DatasheetTools.build_datasheet()` exposes a tolerance knob, so a consumer could only catch the exception after the whole build was already lost. Seen in production against 0.21.0: **11 build failures and 14 downstream errors across 4 comparison runs** in `datasheet-agent`, every comparison that ran in that window.
- **The cascade was the real cost.** Each `RuntimeError: No datasheet artifacts available` followed a failed `build_datasheet` by 1-5 seconds -- not an independent fault, but the agent trying `get_section_text` and `search_text` against an index that could never be built. The retries are deterministic re-failures, so the model burned turns and then answered the extraction from whatever it could reach without the document. That is the ungrounded-answer failure mode, reached through a document the library simply declined to index.
- **`build_tree` now drops an out-of-range entry and names it in a WARNING.** Four decisions, deliberately: **drop, do not clamp** -- the precedent 0.23.0 set for the LLM path, where a plausible-looking wrong page is worse than a missing section; **bound both ends** -- `start_page > total_pages` is the same corruption class and the more dangerous one, because `compute_end_pages` derives a node's `end_page` from its *next sibling's* `start_page`, so a bookmark past the end makes the preceding section swallow the document, and neither path had an upper bound before; **keep descendants of a dropped node**, since each child carries its own valid page and losing real sections is the worse failure -- the child re-parents onto the surviving ancestor via the existing stack, so its breadcrumb changes while its page range stays correct; and **leave `validate_toc_entry` raising**, so the strict contract stays available to anyone validating an entry on its own. Shape and level errors still raise from `build_tree` too: those are caller errors, not properties of the document.
- **An all-invalid ToC now returns `[]` rather than raising**, which is what lets `index.build` fall through to the LLM ToC fallback -- the designed recovery for a document with no usable bookmarks. Before, such a document could not reach it.
- **This was not the 0.23.0 fix.** That one hardened `toc_fallback._drop_unsupported_entries` on the **LLM** path (`b8db57e`), which is where the drop-don't-clamp precedent comes from. This is the **native PyMuPDF bookmark** path: `index.py` calls `extract_toc(doc)` then `build_tree(...)` with no guard between them. Reproduced on 0.30.0 before the fix, and the six regression tests were confirmed failing first -- five of them, with the sixth passing on the old code to pin the validator contract that must not change.

### Added
- **`toc_source` says where the table of contents came from.** `"pdf_outline"` (the document's own bookmarks, so the page numbers are exact), `"llm_reconstructed"` (the bookmarks were missing or too weak and the ToC was rewritten from body text, so every `start_page` is an inference from a `--- PAGE N ---` marker), or `"none"`. It sits beside `toc` in the ToC JSON, on `DatasheetArtifacts`, and in the manifest `build_datasheet` returns.
- **`toc_quality` could not answer this, and that was the gap.** It scores the tree that came out, not who wrote it: a reconstruction that scores well and a good outline are the same number. The provenance was previously visible only as a log line, so a consumer holding the artifacts -- or an agent holding the manifest -- had no way to tell that a `start_page` was inferred rather than read. The two call for different handling of the same field, so they are now reported separately.
- **A rejected fallback candidate reports `pdf_outline`.** The field names the tree you were given, not whether the fallback ran -- the same distinction `llm_enrichment_incomplete` already draws, where a rejected candidate is a completed decision rather than a degraded build.
- **The agent is told what to do with it.** `build_datasheet`'s description now says that `llm_reconstructed` means confirming a section with `search_text` before reading a range from it. A signal computed so the agent can judge what to trust, that the agent never sees, does no work -- the manifest is the only thing an MCP consumer is handed.

### Changed
- **All dependencies upgraded**, including the only runtime one: **pymupdf 1.28.0 -> 1.28.2** (and `pymupdf4llm` / `pymupdf-layout` to match). Full suite green on the new pins.
- **`parse_toc_entry` is split out of `validate_toc_entry`.** It checks an entry's shape and level and returns the raw `start_page`, leaving `build_tree` to decide what to do with a page it cannot use. `validate_toc_entry` is now that function plus the strict page check, so its behaviour is unchanged for every caller.

## [0.30.0] - 2026-08-07

### Fixed
- **The ToC fallback and summaries no longer lose roughly half their replies on any model the gateway does not serve natively.** 0.28.0 moved figure captioning off the Responses API and deferred the text calls with an explicit warning -- *"do not point a non-native model at summaries or the ToC fallback until that work is done"*. This is that work, and the deferral was justified. Running the **real** ToC fallback over the Responses API against `qwen3.6-27b` on the prod gateway, across the repo's own PSoC 6 (15 chunks) and TI PCN (1 chunk) fixtures: **7-8 of 15 chunks returned an empty `output_text` on the PSoC and 1 of 1 on the PCN**, on the structured *and* the free-text path. gpt-4.1 over the same 90 calls: **0 empty**. The bridge failure is a property of the transport, not of image input.
- **The mechanism was caught directly, not inferred.** A raw Responses request, same model and same prompt on two runs, returned `output` item types `["message"]` with 3727 characters of `output_text` the first time and `["reasoning"]` with **0 characters** the second -- both reporting `status: "completed"`. That status is why nothing downstream could tell the difference between "the bridge swallowed the answer" and "the model had nothing to say".
- **On the PCN this meant no table of contents at all, silently, at double the cost.** The failures compound: the structured extractor parses `""`, raises, and aborts the run; `generate_toc_from_text` sees zero entries and retries the **whole document** with the free-text prompt over the same transport; that returns `""` too; the assembled candidate is empty and `_accept_llm_toc_candidate` drops it. Two full passes over the document are paid for, no ToC is produced, and the only log line says "retrying".
- **The fix was re-measured over the same matrix: 0 empty in 192 calls**, both models, both paths, both fixtures, three runs each. On the PCN `qwen3.6-27b` goes from **zero ToC entries** to a working one (3-11 entries, quality 0.897-0.957); on the PSoC it goes from 8-12 entries assembled out of half-failed chunks to 15-26 out of all 15. gpt-4.1 is unregressed (quality 0.82-0.94, the same band as before). **The repeats vary the prompt per call**: this gateway caches identical payloads -- as `tests/test_figure_captions_live.py` already documents -- so byte-identical repeats measure a replay, which by construction cannot reveal a per-call coin flip.
- **A refusal is reported as a refusal, not as an empty reply.** Chat Completions returns a refusal as `content=None` with the model's explanation in the message's `refusal` field and `finish_reason="stop"`. Read naively that is indistinguishable from a blank reply, so the log would have said "came back empty (finish_reason=stop)" -- naming the wrong cause in the one message whose entire job is to name the right one. `refusal` is now inspected first, matching OpenAI's structured-output guidance that it be checked before parsing content, since a refusal deliberately does not follow the supplied schema. Read defensively, because it is OpenAI's field and an OpenAI-compatible backend such as vLLM need not send it.
- **A blank reply is no longer silent on any path.** `_read_chat_reply` logs the model and `finish_reason` whenever a well-formed response carries no text, and returns `""` rather than raising `IndexError` when `choices` is empty. Captioning got this guard in 0.28.0 for the same reason; the text path never did, which is precisely why the failure above had to be measured rather than noticed. The transport fix does not retire the failure *class* -- a 200 carrying no text survives any future gateway, model or SDK.

- **You can verify this against your own gateway.** `tests/test_text_calls_live.py` is the text-path counterpart to the captioning tripwire 0.28.0 left behind: six prompt-varied live calls on each of the free-text and structured paths, asserting no empty reply and, for the structured path, that the strict schema was actually honoured. It **only has teeth against a model your gateway bridges** -- on the default gpt-4.1 it passes on the broken code too, which is exactly how this bug survived two existing live integration tests -- so point `DATASHEETINDEX_MODEL` at the model you actually intend to use and run `pytest tests/test_text_calls_live.py -m integration`. The resolved model is named in every failure message so a green run is not mistaken for coverage it did not provide.

### Changed
- **All three call shapes now use Chat Completions; the Responses API is gone from the client.** `_ResponsesApi`, `_ResponsesOutput` and the `responses_api=` wiring are deleted rather than kept behind a switch. A per-deployment transport knob was considered and rejected: it preserves both code paths, doubles the surface under test, and asks the operator to know something the library should have decided.
- **`structured_json` maps onto `response_format`, and the mapping was verified on both models before shipping.** `text.format=json_schema` becomes `response_format={"type": "json_schema", "json_schema": {...}}` -- one level deeper, and the wrong nesting type-checks and then fails at the gateway. Strict-schema support across gateway backends is not uniform, which was the one real risk in this change; `generate_toc_from_text` already degrades to the free-text prompt when the structured path yields nothing at all.
- **`finish_reason` replaces the Responses `status`.** `"stop"` is completion; anything else is reported as an incomplete status so a truncated chunk still raises instead of parsing as half a JSON document. A **missing** `finish_reason` stays `None` rather than becoming "incomplete" -- `_parse_structured_chunk_response` already reads `None` as "this gateway does not report one, which says nothing about the payload", and mapping the absence to a failure would discard every good chunk such a gateway returns.
- **The structured output cap is `max_tokens`, not `max_output_tokens`**, for the reason 0.28.0 recorded for captioning: both spellings are accepted by every model this gateway serves, and `max_tokens` is the one an OpenAI-compatible backend such as vLLM is certain to know.
- **`StructuredLlmResult` keeps its field names.** `output_text`, `status` and `incomplete_details` are unchanged, so `_parse_structured_chunk_response` needed no edit and a consumer injecting its own `structured_json` callable is unaffected. Only where the values come from has changed.
- **The text path sends its system prompt once.** `describe_image` deliberately sends it twice (system role *and* an `input_text` part) as parity with the Responses shape it replaced, and its measured token counts include that; copying it here would have inflated every ToC-fallback and summary call, which on a 15-chunk datasheet is 15 duplicated system prompts.

## [0.29.0] - 2026-08-06

Reconstructed from the release's commits (`2303932`, `0555f59`, `fcb12b5`) after
the fact; it shipped and was tagged without an entry here.

### Added
- **`DATASHEETINDEX_MODEL` names the text model from the environment, as `DATASHEETINDEX_VISION_MODEL` already did for captioning.** The asymmetry was a hole rather than an inconsistency: the only other way to name a text model was `build_datasheet`'s `model` argument, which the tool description tells the agent to omit unless summaries are wanted or the ToC is poor. So the *automatic* ToC fallback -- the path that runs without anyone deciding anything -- was pinned to a hardcoded `gpt-4.1`, and a gateway not serving that name had no way to make it work. Resolution is `model` argument > env var > `DEFAULT_TEXT_MODEL`, so a per-call decision still outranks the deployment's default.
- **`DATASHEETINDEX_MODEL` is part of the artifact cache key**, for the reason the vision knob is: the text model writes the reconstructed ToC and the summaries, so moving it and being served the previous model's output from disk is the same silent failure.

### Fixed
- **`.env` is folded in once at the top of `build_datasheet`.** `load_dotenv` previously ran only inside `create_llm_client`, while `_BuildOptions` -- the artifact cache key -- reads the environment before any client exists. A model configured in `.env` therefore keyed as `None` while the build ran on the `.env` value: every document rebuilt on the second call of a process, and the previous model's output was served after the knob moved.
- **The registry entry requests a version range rather than one pinned release**, so a new install is not stranded on the version the entry was written against.

## [0.28.0] - 2026-08-05

### Fixed
- **Figure captioning no longer loses roughly half its captions on any model the gateway does not serve natively.** `describe_image` sent its request over the **Responses API**, which on an OpenAI-compatible gateway is a *bridge* for non-native models -- and that bridge can file the model's answer as a `reasoning` item carrying `reasoning_text`. `output_text` concatenates only `output_text` chunks, so the caption came back as the empty string with its own text sitting in the same response payload. Measured with the shipping client against a self-hosted `qwen3.6-27b` (vLLM) over 16 real figure regions from the repo's own PSoC 6 and TI PCN fixtures: **8 to 12 of 16 captions empty** over five runs, with a **different subset each run** -- per-call sampling, not a property of any figure. It is invisible in the artifact except as absent captions, which is why it had to be measured rather than reasoned about.
- **The severity is a poisoned cache, not just thin captions.** `caption_figures_in_place` scores a blank reply as `failed`, which marks the artifact incomplete -- so a transport that fails half the time would re-caption the document on **every future build, forever**. That is precisely the outcome the `blank` / `failed` / `pending` split was introduced to prevent, reached through a channel that split does not see.
- **The fix is Chat Completions, which bypasses the bridge rather than working around it.** Same model, same images, same prompt: **0 empty in 144 calls** across nine runs, and the raw message carries no reasoning channel at all (`message` keys are `content`, `role`, `provider_specific_fields`). Reading the reasoning item back on the Responses path was considered and rejected: it would make the caption depend on the model's *thinking* channel happening to contain a clean answer, which is luck, not a contract.
- **One transport for every model, not a branch on model name.** gpt-4.1 -- the default, and the only model this call has ever shipped against -- was re-measured over the same 16 regions on Chat Completions and is indistinguishable from the Responses path: 1084 median input tokens either way, 0 empty, 94 vs 91 median output tokens. That token figure doubles as the check that `detail: "high"` survives the move; `"low"` would show as roughly a tenth of it, and `"low"` is the setting a previous release proved produces confident fabrication of table rows. Note the request forms are **not** interchangeable: `image_url` is a plain string on Responses and an object (`{"url": ..., "detail": ...}`) here, and the wrong one type-checks and then fails at the gateway.
- **Text calls are untouched.** `__call__` and `structured_json` -- the ToC fallback and summaries -- still use the Responses API. They are reachable by the same bridge behaviour (a short text answer was observed landing in `reasoning_text` too), but nothing shipping today points them at a bridged model, and moving them means mapping `text.format=json_schema` onto `response_format` against gateways whose schema support is not uniform. Deferred deliberately, not overlooked: **do not point a non-native model at summaries or the ToC fallback until that work is done.**

### Added
- **`DATASHEETINDEX_VISION_MODEL` selects the model for figure captioning alone.** Unset -- the default -- captioning follows the same model as summaries and the ToC fallback, exactly as before, so this changes nothing for an existing install. It exists because captioning is the only per-figure cost in a build, capped at 20 calls per document, and the cheapest capable vision model is a property of a **gateway**, not of this library. The self-hosted model that motivated it meters at $0 input / $0.1321 per MTok output against gpt-4.1's $2 / $8 -- roughly 250x cheaper per document -- at caption quality a side-by-side over 16 real regions found competitive (on one AMUX block diagram it named `shield_pad`, `vref_ext`, `csh` and `cmod`, which gpt-4.1 missed; on one qualification table it mislabelled the column headings gpt-4.1 got right). A setting rather than a new default because that model is absent from its own gateway's staging tier and meaningless to anyone pointing `LITELLM_BASE_URL` elsewhere -- a hardcoded alias would break both to save one line of configuration. Empty and whitespace-only values are treated as unset, since that is what a commented-out `.env` line or an absent ConfigMap entry leaves behind.
- **The caption call now caps output at 300 tokens (`VISION_MAX_TOKENS`).** Prompt compliance is not uniform across models: over the same 16 regions the median reply is 71-102 tokens and gpt-4.1's worst case is 197, but qwen answered a 128-pin TQFP pinout by enumerating all 128 pins -- 667 tokens against gpt-4.1's 134 on the same image. Truncation is not a new failure mode here; the caption prompt already orders its output for it ("your text may be truncated, so identifying labels must come before any description of structure"), so a clipped caption keeps the part that earns its place in the digest. The cap sits above every compliant answer measured, so it binds on runaways only.
- **An empty caption is no longer silent, which is the reason this bug needed a measurement campaign to find.** A raising call was always logged; an empty *reply* was not, and both reach the artifact as the same `figure_caption_failed` note. The client now logs the two facts that tell the causes apart -- the model and `finish_reason` -- and the captioning pass logs the page. The transport fix does not retire the failure *class*: a well-formed 200 carrying no text survives any future gateway, model or SDK. One log line turns the next instance into a grep.
- **The output cap is `max_tokens`, and the alternative was measured rather than assumed.** `max_completion_tokens` was considered; through this gateway **both spellings are accepted by every model tested** -- gpt-4.1, the self-hosted qwen and gpt-5-mini all answered under either -- so the newer name buys no compatibility while `max_tokens` is the one an OpenAI-compatible backend such as vLLM is certain to know. What neither name protects against is a **reasoning** model, which spends the budget thinking before it writes: gpt-5-mini returned an empty caption with `finish_reason="length"` and 300 of 300 tokens billed as reasoning, identically under both spellings. So the guard is the log above plus a documented "name a non-reasoning vision model" on `DATASHEETINDEX_VISION_MODEL`, not the parameter name. Raising the cap to accommodate one reasoning model would raise the per-figure input cost for every other.
- **`DATASHEETINDEX_VISION_MODEL` is part of the artifact cache key, so switching it rebuilds rather than serving the previous model's captions.** It changes what is in the artifact, and `model` -- the other thing that does -- has always been keyed; without it, pointing captioning at a different model reused the old captions from disk in silence. That is worst for the person most likely to reach for the knob: someone switching *because* the captions were not good enough, who would see no change and conclude it does nothing. Found by direct verification rather than by review, and it is not reachable from a source tree -- on-disk reuse is disabled for an editable install, so reproducing it required simulating a real one. **No extra rebuild cost on upgrade:** `reuse_blocker` already invalidates every artifact whose recorded version differs from the running one, so 0.28.0 rebuilds once regardless. The **env value** is recorded, not the resolved model: when it is unset the vision model *is* `model`, which the key already carries, so recording a resolved default would key the same fact twice and drift when the default moves.
- **An empty `choices` list returns an empty caption instead of an `IndexError`.** A content filter or an upstream error envelope can produce a well-formed 200 with no choices. The caller already degrades an empty caption to a failed call; the exception would instead surface a traceback whose text has nothing to do with captioning.
- **A live regression test with enough calls to see a coin flip.** A single live call passes half the time on a broken transport, which is worse than no test, so `test_describe_image_never_returns_an_empty_caption_over_repeated_calls` makes six -- 1 in 64. Each call **varies the prompt**, and that detail is load-bearing: the gateway caches identical Chat Completions payloads (verified by repeats returning the same completion `id` and `created` plus an `x-litellm-cache-key` header), so six identical requests would be one call and five replays, and a replayed success cannot reveal a per-call failure rate. The same caching invalidates any unvaried benchmark of this path. Verified green against both the default model and an explicitly configured alternative.

### Changed
- **Lockfile refreshed: `openai` 2.52.1 -> 2.53.0, `claude-agent-sdk` 0.2.128 -> 0.2.130, `ty` 0.0.65 -> 0.0.66, `cffi` 2.1.0 -> 2.1.1, `packaging` 26.2 -> 26.3.** `openai` is the one that matters here: this release changes which surface of that SDK the caption call uses, and the live tests below were run against 2.53.0. **`pymupdf` deliberately does not move** -- it stays at 1.28.0, the latest -- so none of the measured constants that depend on its table detection, figure enumeration or text ordering are disturbed. `mcp` also stays at 1.29.0, so the two-major branch in `_build_mcp_server` is unaffected. Lockfile only; no declared constraint in `pyproject.toml` changed.

## [0.27.1] - 2026-08-03

### Fixed
- **PyMuPDF's layout advertisement no longer lands on the stdio server's JSON-RPC wire.** `find_tables()` calls `pymupdf._warn_layout_once()`, which `print()`s "Consider using the pymupdf_layout package..." to **stdout** -- the channel the stdio transport carries JSON-RPC on -- once per process, unless the `[layout]` extra is installed. Our table scan calls `find_tables()` on every page, and `engine.classic_tables()` sets `pymupdf._get_layout = None`, which *satisfies* the notice's trigger rather than avoiding it. `LocalMcpServer.run` now calls PyMuPDF's own supported opt-out, `no_recommend_layout()`, before serving stdio.
- **Scope: the sequential scan only, and it was never the default.** The parallel path has been immune since the Windows pool work -- `structure._subprocess_init` puts worker stdin/stdout on devnull -- so this reproduces on `DATASHEETINDEX_PARALLEL=0` and on the fallback after a pool failure or scan timeout. It also cannot affect the internal registry entry, which installs `datasheetindex[llm,mcp,layout]`: with `pymupdf.layout` importable the notice never fires at all. Applied for stdio only; on the HTTP transports stdout is not the wire, and silencing another library's advice there would be gratuitous.
- **It surfaces *after* the last response under mcp 2.x, which is what made it easy to miss.** That transport dup2s a private fd for the wire (its own fix for this class of problem), so the text sits in `sys.stdout`'s block buffer until the interpreter's final flush writes it to the restored fd 1 -- i.e. mcp 2.x defers the corruption past its own teardown rather than preventing it. The regression test therefore reads to EOF *after* the process exits; one that only checked the responses it asked for would pass while the wire was corrupt. It fails on 0.27.0 with `non-JSON written to the stdio wire: ['Consider using the pymupdf_layout package...']`.
- **Not a PyMuPDF defect, but a questionable default:** an advisory on stdout rather than stderr or `warnings.warn` writes into the caller's data channel. It is deliberate, fires at most once per process, and ships two documented opt-outs (`no_recommend_layout()` and `PYMUPDF_SUGGEST_LAYOUT_ANALYZER=0`), both verified. `no_recommend_layout()` is preferred over wrapping the server in `redirect_stdout`, which would swallow unrelated output and leave the cause in place.

## [0.27.0] - 2026-08-03

### Fixed
- **The local MCP server no longer fails to start against `mcp` 2.x, which an unpinned install has been resolving since 2026-07-28.** `mcp` 2.0.0 released that day (alongside protocol revision `2026-07-28`) and removed the `@server.list_tools()` / `@server.call_tool()` decorators from `mcp.server.lowlevel.Server` in favour of `on_list_tools` / `on_call_tool` constructor callables. Because the `[mcp]` extra declared `mcp[cli]>=1.26.0` with no upper bound, `uv pip compile` on that constraint resolves `mcp==2.0.0` — so `uvx --from datasheetindex[mcp]`, the way the internal registry entry installs, produced a server that died at construction with `AttributeError: 'Server' object has no attribute 'list_tools'` before any client could connect. The repo itself was green throughout and could not have caught this: `uv.lock` pins 1.28.1, so every local and CI run exercised the 1.x path only. Note the failure is at *startup*, not at first tool call, so an affected install is loudly broken rather than subtly wrong.

- **All *three* guards mcp 1.x wrapped around tool dispatch are reproduced on the 2.x path, not two.** 1.x's `@server.call_tool()` validated `arguments` against `inputSchema`, turned an unknown name into a tool error, **and** ended in `except Exception as e: return self._make_error_result(str(e))`. The third was missed on the first pass, so on 2.x a raising handler, a text block missing its `text` key, or a malformed tool schema escaped as the same invalid-code-`0` JSON-RPC protocol error this work exists to eliminate. Not reachable through any shipped handler -- all five catch internally -- but a sixth tool, or one line moved outside an existing `try`, would change shape on 2.x only. `_on_call_tool` now wraps its whole body, so the "always return a result" invariant is enforced structurally rather than maintained by counting guards in prose. The catch-all deliberately re-raises `UrlElicitationRequiredError` first: it is a control-flow signal the runner turns into a `-32042` response, not a failure, and 1.x re-raises it immediately before its own catch-all for the same reason. Since 1.x's text is exactly `str(e)`, the two majors stay byte-identical here too.
- **Validation is ~157x cheaper and no longer dominates the cheap tools.** `jsonschema.validate()` re-validates the *schema against its metaschema* on every call: measured on `build_datasheet`'s schema, 4545us per call against 29us for a pre-built validator, while one real `search_text` handler call is ~803us -- so validation cost roughly 5x the tool's own work. `_compile_validators` now builds one validator per tool at server construction (23.5ms once, against the ~2s the layout preload already spends). mcp 1.x pays the same cost via the same call and always has; this is not a regression against it, just an inefficiency we are not obliged to inherit. `check_schema` still runs once at construction, so a malformed tool schema now fails at startup instead of turning every request into a `SchemaError`.

### Changed
- **`_build_mcp_server` now supports both `mcp` majors from one code path, and the `[mcp]` extra stays deliberately unbounded.** Pinning was considered and rejected in both directions: `mcp[cli]<2` leaves 2.x hosts unable to run the server at all, and `mcp[cli]>=2` breaks `claude-agent-sdk`, which requires `mcp<2.0.0,>=1.23.0` — forcing `mcp==2.0.0` resolves the SDK back to 0.2.95. It also makes the project unlockable outright rather than merely failing one CI lane, because `uv lock` builds a single universal resolution across all dependency-groups and the `sdk` group is part of it (`datasheetindex:sdk and datasheetindex[mcp] are incompatible ... your project's requirements are unsatisfiable`). Since only one `mcp` can be installed at a time, the version is decided by whatever else shares the environment, so the branch is on the **installed API** (`hasattr(server_cls, "list_tools")` — naming the exact attribute whose absence broke us) rather than on a declared constraint. Drop the 1.x branch once the SDK lifts its pin.
- **The split is confined to handler registration; everything else was already shared.** `Server.run(read, write, init_options)`, `create_initialization_options()`, `StreamableHTTPSessionManager` and `SseServerTransport` are unchanged across the boundary, and `_envelope_to_content` needs no branch at all because `mimeType=` is still accepted as a construction alias in 2.x (where the field is `mime_type`). **Three things differ across the boundary, and all three are reproduced explicitly rather than left to diverge.** (a) 1.x has no `is_error` on the handler's return, so a tool-level failure is signalled by raising and letting the framework reconstruct the message, whereas 2.x carries the flag on `CallToolResult` and therefore returns the handler's own error text verbatim -- a deliberate improvement. (b) mcp 1.x's `@server.call_tool()` wrapper jsonschema-validated `arguments` against `inputSchema` *before* dispatch; the 2.x callable receives the raw request, so without an explicit check an agent sending `search_text {}` would be told `KeyError: 'query'` instead of `'query' is a required property`. For tools whose purpose is steering an LLM through a datasheet the diagnostic is the product, so `_schema_violation` reproduces 1.x's check and its exact `Input validation error: {message}` wording. (c) an unknown tool name raised a `ValueError` that 1.x converted into a tool error but 2.x lets escape as a JSON-RPC *protocol* error -- which a 1.x client surfaces as a raised `McpError` rather than a readable result, and which upstream emits with the invalid error code `0` -- so `_on_call_tool` returns it instead. Verified byte-identical across both majors for all three cases: bad type, missing required field, and unknown tool. `SERVER_INSTRUCTIONS` was hoisted to a module constant so an agent's first impression cannot depend on which major the resolver picked.
- **Compatibility: nothing changes for existing consumers.** No tool name, description, schema or response shape moves; `datasheet-agent` and the Agent-SDK surface (`tools/registry.py`) do not touch `mcp` directly and are untouched. **VS Code and other existing clients are unaffected, and specifically do not need to update** — MCP negotiates the protocol version per connection and the client proposes it. Verified rather than assumed: a stock `mcp` 2.0.0 server fed a `2025-06-18` `initialize` answered `"protocolVersion":"2025-06-18"` and served `tools/list` normally. Supporting the new SDK is additive — it adds the ability to serve `2026-07-28` clients while continuing to serve older ones.
- **`uv.lock` moves to `mcp` 1.29.0, which makes the default lane test a configuration that actually exists.** 1.29.0 is the terminal 1.x release and is what a real environment resolves when `datasheetindex[mcp]` and `claude-agent-sdk` are installed together; the previous pin of 1.28.1 tested a combination no consumer has. Swept alongside it in the same lock refresh: `openai` 2.48.0 -> 2.52.1, `ruff` 0.16.0 -> 0.16.1, `ty` 0.0.63 -> 0.0.65, `uvicorn` 0.51.0 -> 0.52.1, `cryptography` 49.0.0 -> 50.0.0, plus minor transitives. **`pymupdf` deliberately does not move** — it was already at 1.28.0, the latest — so none of the measured constants that depend on its table detection, figure enumeration or text ordering are disturbed by this release. Lockfile only; no declared constraint in `pyproject.toml` changed, so nothing about what a consumer resolves is affected. Verified after the sweep: 698 passed / 6 skipped on both `mcp` majors, all nine pre-commit hooks green under the newer `ruff`/`ty`, and the `sdk` lane green (`claude-agent-sdk` 0.2.128 against `mcp` 1.29.0).

### Added
- **An unrecognised `mcp` major now fails with a message naming the problem.** Because the extra is deliberately unbounded, a future release dropping `on_list_tools` would arrive unannounced -- exactly how 2.0.0 did -- and falling through to the 2.x constructor raised `TypeError: __init__() got an unexpected keyword argument 'on_list_tools'`, naming neither the version nor the fix. The 2.x path is now selected by a positive probe (`"on_list_tools" in inspect.signature(server_cls.__init__).parameters`) with an explicit `RuntimeError` otherwise, so the next boundary is legible on first read rather than after a bisect.
- **The 2.x branch is now selected by a guarded positive probe.** An unreadable `__init__` signature -- a decorator without `functools.wraps`, a C-level constructor, a pydantic class-level `__signature__` -- is not evidence of an unsupported SDK, so `inspect.signature` failure proceeds rather than claiming one. A wrong "unsupported mcp version" would be worse than the `TypeError` it replaced, which was cryptic but never lied.
- **`jsonschema>=4.20.0` is declared by the `[mcp]` extra.** It already resolved as a core (non-extra) requirement of `mcp` on both majors, but `_compile_validators` imports it directly now, and depending on someone else's graph to supply a direct import is an implicit dependency waiting to break.
- **The test suite runs unmodified against both majors, and was verified against both: 698 passed, 6 skipped under `mcp` 1.29.0 and 2.0.0 alike** — identical counts, including the two `integration`-marked roundtrips that spawn the real server and drive it with a real client over stdio and streamable-http. Cross-major helpers in `tests/test_mcp_server.py` absorb the API differences so each behavioural assertion is still written once: `_list_tools` / `_call` (1.x keys handlers by request type in `request_handlers` and wraps results in a `ServerResult` root; 2.x exposes them via `get_request_handler(method)` and returns the result directly), plus `_is_error`, `_mime` and `_input_schema` for the `isError` / `is_error`, `mimeType` / `mime_type` and `inputSchema` / `input_schema` attribute renames. The 2.x handler is driven with a `None` request context deliberately: our handlers close over the tool session and never read it, so constructing a live `ServerSession` would add setup that proves nothing — and if a handler ever starts reading it, this raises rather than silently passing.

## [0.26.0] - 2026-07-26

### Changed
- **The `preamble` is now page-marked, larger by default, and says what it dropped.** It carries `--- PAGE N ---` markers in the same format as the page-matched text file, so every line is attributable and citable; `generate_preamble` gains `max_pages` alongside `max_chars`, both keyword-only on the new `build_front_matter`, and the character default rises from 2400 to 5000. The old default was not merely small, it kept the wrong half: measured on the PSoC 6 (CY8C62x8), pages 1-2 hold 4746 characters of page text (4747 as the old code's newline-joined string) and 2385 were emitted, and because a character budget applied in document order retains whatever sits earliest, the emitted text ended on page 1's legal footer -- "Please read the sections 'Important notice' and 'Warnings' at the end of this document" -- while page 2's "13 run-time configurable serial communication blocks (SCBs)", thirty-two TCPWMs, "12-bit 2-Msps SAR ADC" and "Up to 102 programmable GPIOs" were dropped. At 2400, 19 of the 21 documents in the corpus below would be cut, so truncation was the normal case at the old cap, not an edge case. **The new default is measured on 21 documents** -- 14 datasheets and 7 product-change notices, 1047 pages, six vendors (Diodes, Infineon, Microchip, Nexperia, onsemi, TI) -- and it does not fit everything: **13 of the 21 fit whole and 8 are cut.** The 8 are six of the seven TI datasheets, whose pages 1-2 run 5332-7404 characters, and two of the four onsemi PCNs (5156 and 6309); between 170 and 2424 characters fall past the cut. Of the 13 that fit, the widest is the PSoC 6 at 4746 characters, using 95% of the budget (TLE9350BSJ, 30 pages, 2554 / 2554; PSoC 6 CY8C62x8, 134 pages, 4746 / 4746; TI PCN 20251008002.1, 7 pages, 2688 / 2688 -- plus 107-109 characters of framing, or 232-234 with a truncation note). **5000 stands for what it keeps, not in spite of what it drops.** On the cut documents the general description and the features list are inside the budget, and what falls past it is page 2's table of contents, revision history and copyright footer -- on the TPS54331, `Updated the inductor current equations for IL(RMS) and IL(PK)` and `Product Folder Links: TPS54331`. Two exceptions worth naming: the MSP430F5529 also loses the tail of its general description and its Device Information package table, and the onsemi IPCN26979Z loses the continuation of a qualification-test table. Neither is silent -- the character note names the cut, and `max_chars` is the caller's to raise -- and raising the default to cover them would spend every document's budget on the tail of a few.
- **Truncation is disclosed rather than silent**, per the 0.18.0 principle that silence is not a completeness claim. Each cap gets its own `=== NOTE: ... ===` line because the extractor's knowledge differs between them: `max_chars` knows the total on the pages it read (at the old cap the PSoC 6 now reports `preamble truncated at 2400 characters; 2386 of 4746 characters from pages 1-2 shown, ending mid-page on page 1`), while `max_pages` knows only that later pages exist (`preamble covers pages 1-2 of 134; later pages were not examined`) -- it deliberately does not claim front matter continues, or count characters it never extracted, since reading one page past the limit to describe what was skipped would defeat the limit. Both fire when both caps bite, character note first. A page whose text does not fit at all is left out entirely, marker included: `--- PAGE 2 ---` with nothing after it would read as "page 2 holds no text", a claim about document content an exhausted budget does not license, and the cut in that case landed on the page boundary, so the note names no mid-cut page. A genuinely blank page still gets its marker. `max_chars` must be `>= 0`; a negative value used to be quoted verbatim as `truncated at -50 characters` and now raises `ValueError`, matching the existing `max_pages` guard.
- **Compatibility: `max_chars` now bounds document text, not the returned string.** Markers and notes are tool framing; counting them against the budget would make the amount of *content* a caller receives depend on how long the framing happens to be, and it is circular besides, since a note names the truncation point. The framing is exact after the fact (`len(text) - chars_shown`, both returned) and, for markers alone, exact before it: `sum(13 + digits(n) for n in 1..P) + (2 * P - 1)`, which is 31 at `max_pages=2`. Note lines are measured at 77 characters (the page note) and 124 (the character note) on the PSoC 6 -- roughly 100 each is an estimate, not a bound, since they embed page numbers and counts. Two existing tests asserted the old whole-string guarantee and are rewritten against `chars_shown`. Page text is also no longer `rstrip`ped, which is what makes the marker formula hold exactly; trailing whitespace before a marker is invisible in practice. A consumer treating the preamble as opaque prose is unaffected; one parsing it line by line now sees marker lines. `datasheet-agent` was checked and does not parse it.

### Added
- **A new additive top-level ToC JSON key, `preamble_pages`**, one entry per page read: `{"page", "chars", "bullets", "has_features_heading"}`. It exists because front matter is not always front matter -- a product change notification's page 1 is a cover letter, and measured on TI's PCN 20251008002.1 the whole of it is "TI requires acknowledgement of receipt of this notification within 30 days of the date of this notice" and a sample-request window, with zero specifications, which nothing previously disclosed. On the real pages the separation comes from `bullets` and `has_features_heading`, and it holds across the 21-document corpus: PSoC 6 (CY8C62x8) p1 and p2 score 34 and 43 bullets with a features heading each, while **all seven product-change notices score 0 bullets and no features heading on page 1** and **13 of the 14 datasheets report a page-1 features heading** (the exception is the Infineon IRF540N, whose page 1 has no such line to find). Two calibration facts are recorded here rather than left to be re-derived. `bullets` counts a line opening with a bullet glyph, or with a dash that is not immediately followed by a digit or a letter -- end of line satisfies that, and has to, because Infineon's extraction puts most of its markers as a dash alone on a line (28 of the PSoC's 34 markers on page 1 and 32 of its 43 on page 2), while a range like `-40 to +85` or `-1.5 V` still does not count. And `has_features_heading` compares a line through the same normalizer the boilerplate title matcher uses (`boilerplate._normalize_title`), so a leading section number cannot hide the heading: all seven TI datasheets write `1 Features` and Nexperia's 74HC595 writes `1.  General description`, and a verbatim whole-line comparison reported False on every one of them. It is still a whole-line match after that stripping -- `Features of the analog subsystem` and `5 Features of the analog subsystem` do not count. Signals describe the whole page read, not the fragment shown, so truncation cannot skew them. Both are heuristic counts whose patterns will change as more documents are measured, so a consumer must not threshold on exact values -- the field names and types are the compatibility surface, the numbers are evidence to weigh.
- **`build_front_matter(doc, *, max_pages=2, max_chars=5000) -> FrontMatter`** in `core/preamble.py`, returning `text`, `pages`, `chars_shown`, `chars_extracted`, `pages_read`, `total_pages`, plus `char_truncated` and `pages_omitted` properties. There is deliberately no single `truncated` flag: the two caps are independent, so one boolean could not tell a caller whether to raise `max_chars`, `max_pages`, or both. The NOTE lines are rendered from these same fields, so prose and structure cannot disagree. `generate_preamble` remains as a wrapper returning `.text`.

### Removed
- Nothing that ever shipped. No key was removed and no signature changed incompatibly.
- **A third `preamble_pages` signal, `legal_hits`, was designed, built, measured and then not shipped** -- along with the `count_legal_hits()` prose matcher in `core/boilerplate.py` that fed it, so `boilerplate.py` is again byte-identical to 0.25.0 and its docstring's "no LLM call, no text scanning" is true again. It counted disclaimer vocabulary (`warranty`, `liability`, `trademarks`, the `provided "as is"` idiom) in a page's prose, to mark front matter that is a cover letter rather than specifications. Measured on 21 documents it is anti-correlated with that purpose: it scores 2-3 on page 1 of all seven TI **datasheets** -- `warranty` and `disclaimers` from TI's standard page footer, plus `Copyright` and `Trademarks` on page 2 -- and **0 on pages 1 and 2 of every one of the seven product-change notices**, the TI PCN the design was written from included, whose footer reads "TI Information - Selective Disclosure" and a disclosure classification is not a liability disclaimer. A high count meant "this is a TI datasheet", not "this page is boilerplate rather than specifications". A field measured in the wrong direction is worse than no field and removing a published one later is breaking, so it goes now, while it is free; the measurement is recorded in the architecture doc because the signal is easy to re-propose.

## [0.25.0] - 2026-07-26

### Added
- **The ToC JSON gains two additive top-level keys, `figures` and `figures_excluded`.** `figures` is a page-then-position ordered list of two kinds of entries: `"raster"` (an image XObject placement, with `region` normalized `0.0-1.0` and clipped to the page, `bbox` in raw PDF points, `pixels`, and `page_area_pct`) and `"caption"` (a `Figure N` / `Fig. N` mention recognized in the column-aware page text, with a string `figure_number` -- never an int, since section-relative numbers like `"10-1"` are not arithmetic values). The two kinds are never merged into one entry, even when a raster region and a caption appear on the same page -- proximity-based association is deliberately out of scope. `figures_excluded` reports `{"below_min_area_pct": int, "min_area_pct": float}`: placements smaller than `min_area_pct` (a module constant, currently 1.0) are dropped from `figures` but counted here, so a vendor logo repeated across every page does not pollute the index. Both keys are always present, including `figures: []` on a document with no raster content, so their presence distinguishes "none found" from "predates the feature." Existing keys and both deliverables' other bytes are unchanged; the fold that produces this list into the existing text-extraction pass measured as noise (median 8.61s vs 8.65s across three runs each) on a 134-page datasheet, not a measurable regression.
- **Raster figure regions are now named by a vision model, on by default.** `build()`, `build_datasheet()`, and `build_batch()` gain `caption_figures: bool = True` and `max_figure_captions: int = 20`. When a vision-capable client is available -- supplied explicitly, or self-created the same way the ToC fallback already is -- every `"raster"` entry in `figures` at or above `min_area_pct` becomes a candidate for a short VLM description (`caption_source: "llm"`), ordered by visible area descending and capped at `max_figure_captions`; a third top-level key, `figure_captions_excluded`, discloses `{"above_max": int, "max_figure_captions": int}` on every build. There is no triage -- every candidate is captioned, including ones a text-layer caption may already name, because no cheap signal reliably tells the two apart (measured and rejected: matching per-page caption/raster counts, and thresholding page text density). A caption call that raises or returns empty leaves `caption` null, logs a warning, and marks the artifact `llm_enrichment_incomplete` so a transient gateway failure is never cached as a permanent absence; a document with no vision client available reuses indefinitely instead, and rebuilds with captions the moment credentials appear. `max_figure_captions` must be an integer `>= 0`, enforced at every entry point (`build()`, `build_datasheet()`, `build_batch()`, the CLI, and the tool schema) -- a negative value would silently slice from the end of the candidate list rather than cap it. Rendering is serial (PyMuPDF is not thread-safe for concurrent page work); dispatch to the VLM is concurrent, 4 workers, since it is pure network I/O. Live-measured on the 134-page PSoC 6 datasheet at the default cap of 20: serial dispatch took ~119s (about 6s/call), 4-worker concurrent dispatch ~13s -- both real numbers from the internal LiteLLM gateway, not estimates.
- **Compatibility: `caption_figures` defaulting to `True` is a behaviour change, not an addition.** `figures`, `figures_excluded`, and `figure_captions_excluded` are purely additive top-level keys -- no existing key changes, and no existing call site needs to change to keep building. But a caller that already supplies, or already has environment credentials for, a vision-capable client will now issue up to `max_figure_captions` VLM calls on a document's first build -- 20 calls on a document with 20+ candidate regions. What bounds it: the deterministic index is byte-identical either way, the cap is a hard ceiling the caller controls, disk reuse charges the cost once per document rather than once per build, and `caption_figures=False` or `max_figure_captions=0` restores the previous behaviour exactly, with no other cost.
- **`build_datasheet`'s manifest carries a bounded `figures` digest.** The MCP / Agent-SDK agent is handed the manifest and nothing else, so without this the consumer the figure index was built for never learned raster content existed -- it could read `json_path` off disk, but nothing told it to, and per the documented WSL namespace gotcha the server's filesystem may not even be the agent's. The new key is a digest, not a copy: `total` / `raster` / `captioned` counts, plus a `pages` list of `{page, figures, caption}` rows in ascending page order, one row per page holding figures, carrying that page's entry count and its largest-area caption (see the "Changed" entry below for why largest-area, not first). It is bounded by constants rather than by the document -- at most 40 rows, each caption clipped to 350 characters, with `pages_with_figures` and `truncated` disclosing what was dropped -- because the manifest is returned on *every* build and a scanned datasheet can hold one full-page raster per page. Full detail, including each region's normalized coordinates for `inspect_page(region=...)`, stays in the ToC JSON. The key is always present, so `"total": 0` is distinguishable from an artifact predating the figure index, and the digest is identical whether the build was fresh or served from either artifact cache gate. The `build_datasheet` tool description now names it and tells the agent what to do with it; it previously mentioned figures only as a cost warning.
- **`search_text` now discloses its own blind spot, and nudges on the miss rather than only in its description.** The figure index exists because a term rendered as pixels is unfindable in the text layer, but nothing told an agent that at the moment it mattered: the observed failure is an agent running one `search_text("SUMITOMO")`, getting `[]`, and reporting that the document does not contain the word -- while it sat 13 times in a raster supplier table two tool calls away. Two changes, deliberately paired. The tool *description* now carries the limitation and the remedy together ("the absence of a match does not prove the document lacks the term ... check the `figures` digest from `build_datasheet` ... then read it with `inspect_page`"), since a limitation stated without a next action just stops the agent. And because a description is read once, pages of transcript before the search that trips over it, an empty result now also carries a `note` field repeating the remedy inline. The note is deliberately narrow: it appears **only** when the search returned nothing **and** the document holds at least one `"raster"` figure entry (new `DatasheetTools.has_raster_figures()`). A document whose `figures` array holds nothing but text-layer `"caption"` entries gets no note -- those words *are* searchable, so there is nothing hidden and pointing at `inspect_page` would waste a turn -- and a search that found hits gets no note either, since a banner on every successful call is noise the agent learns to read past. Verified live against the TI PCN: `search_text("SUMITOMO")` returns `[]` **with** the note; `search_text("Compound")` returns 4 hits with none.
- **Compatibility: a keyless build still runs no summaries, figure or no figure.** Captioning made `build()` self-create a client whenever a document has candidate raster regions, which is a second construction site for a client the summaries branch also reads. Summaries are therefore gated on the client's *provenance*, not on one merely existing: `include_summaries=True` with `llm_callable=None` produces summaries only when the weak-ToC fallback created a client for its own reasons, exactly as in 0.24.0 -- a client created purely to caption figures does not enable them. Without this, inserting one image into an otherwise unchanged document would have turned a keyless `include_summaries=True` build from a no-op into one LLM call per ToC section, unbounded by `max_figure_captions` and disclosed nowhere, and would have added a raising path (`add_summaries` has no error handling) to builds that previously always succeeded. Captioning on the keyless path is unaffected, which is the whole point of its default-on design.

### Changed
- **The agent tool definitions are rewritten shorter, with argument guidance moved onto the arguments.** The five descriptions fall from 5750 characters to 2900 (`build_datasheet` alone from 3094 to 1222), on one rule: a description answers when to call the tool and what comes back, and everything about a parameter lives in that parameter's JSON Schema `description`. Twelve parameters that had no description at all now have one, including `pdf_source`, `output_dir`, `force_rebuild` and the model list that stops an agent inventing a gateway model name. Nothing was dropped -- the text moved -- so the full serialized surface falls 8389 to 7000 characters; the win is that a reader scanning one argument no longer reads five paragraphs about the others. Emphasis markers are gone (`IMPORTANT` x4, `CALL THIS FIRST`, `Do NOT` x2): Anthropic's Claude 4.5/4.6 guidance is that language written to stop older models *under*-triggering now makes these models *over*-trigger, and ordinary prose is the fix. `build_datasheet` also loses its copy of the raster-blindness warning, which now lives on `search_text` and on the empty-result note where the agent actually meets it. Three tests hold the line: every description is under a per-tool length budget, every parameter carries a description, and no description contains an emphasis marker -- all three fail against the previous text (4 of 5 over budget, 12 undocumented parameters, 3 markers). Behaviour checked live rather than assumed: given an empty `search_text("SUMITOMO")` beside a figures row naming a supplier table, the old and the new surface both chose `inspect_page(page=5, detail="medium")` on 3 of 3 trials.
- **A picture placed on many pages is now captioned once, not once per page.** Raster entries gain an `xref` field -- the image XObject the placement draws -- and the captioning pass groups placements by it: the largest placement of each distinct picture is rendered and described, every placement in the group receives that caption, and `max_figure_captions` bounds *pictures*, which is what "each captioned figure is one VLM call" always claimed it bounded. This is exact rather than heuristic: a PDF XObject's content cannot vary between placements, only its scale, so sharing one description across them cannot be wrong. Found by running the feature against seven public product-change notices: on onsemi's PCNs the only region above the area threshold is the header logo, so a four-page notice spent four VLM calls describing one logo four times, in four slightly different wordings. Measured after the change: the PCN corpus drops from 21 calls to 14 (33%), and across all nineteen corpus documents 9 of 86 candidates (10%) were repeats. No page goes dark -- the same 21 entries carry a caption before and after, now identical wherever the picture is -- and freeing cap slots lets more distinct content through (`ti-tlv9061`'s `above_max` falls from 9 to 8). An `xref` of 0 or missing means the document reported no identity, and such entries **never** group: treating unknown as equal would hand one picture's caption to every unidentified figure. `CaptionOutcome` gains `shared` (extra placements that received an already-earned caption) and documents that its fields are in two different units -- `captioned`/`pending`/`blank` count pictures, `shared`/`excluded_above_max` count entries, the latter because `figure_captions_excluded.above_max` is published in the artifact and answers "how many figure entries lack a caption". `get_image_info(xrefs=True)` costs nothing measurable: 0.93s vs 1.26s on the 294-page ATmega328P, 1.51s vs 1.66s on the 99-page TLV9061. **Test-fixture consequence worth knowing:** PyMuPDF folds identical image bytes into one XObject, so the suite's `_doc_with_images(3)` had been building one picture placed three times, not three pictures -- the fixtures now vary each pixmap's colour, and a fixture that reuses one pixmap is now testing the dedup path whether or not it means to.
- **Figure captions now name row and column labels, sent at `detail: "high"` instead of `"low"`, and the digest picks each page's largest figure instead of its first -- three fixes to one real failure.** A TI product-change notice's page 5 "Product Attributes" table is rendered entirely as a raster image; `SUMITOMO` appears in it 13 times (`Mount Compound Supplier`, `Mold Compound Supplier`), a text search for it correctly returns zero hits because the word is pixels, and an agent asked "does this document mention SUMITOMO" had no way to learn the table was even worth opening. Three independent bugs stood between the feature and that answer:
  - **The digest showed the wrong figure.** Page 5 also carries a 7.5%-of-page product-label photo *above* the 25.5%-of-page table in document order, and the digest picked whichever captioned entry came first in the `figures` array -- the photo, every time. The table, the one holding the answer, was silently dropped from the one place (the `build_datasheet` manifest) an MCP/Agent-SDK agent actually reads. Fixed in `tools/bound.py:_figure_digest`: each row now carries the page's **largest-area** captioned entry (`page_area_pct`), the same signal that already ranks caption candidates for the `max_figure_captions` cap, so this is a consistent rule rather than a new heuristic. Ties keep whichever entry the scan reaches first in the array's own document order -- never a dict or set's -- so the digest stays byte-stable across runs. On the PCN this changes exactly one row.
  - **A prompt fix alone fabricates.** `CAPTION_SYSTEM_PROMPT` (`llm/figure_captions.py`) now asks for a table's row labels first, then its column headings (a plot's axes and quantity, a diagram's labelled blocks), with an explicit "name only labels you can actually read; if they are illegible, say so rather than guessing" instruction and a "do NOT transcribe cell values, measurements or numbers" bound. Asking for labels the model cannot actually read is not free: with an unchanged prompt but the *previous* `detail: "low"` image (a 512x512 downscale that makes a 20-row, 9-column table illegible), a probe asking the model to list the page-5 table's row headings verbatim, or say it could not, invented `Voltage`, `Wafer Base Supplier`, `Wafer Fab Location`, `Package Fab (OSAT)`, `Package Type`, `Mold Compound Lot Number`, and `Mold Compound Location` -- none of them real rows -- and missed real ones, including both supplier rows. The anti-fabrication instruction does not help when the pixels genuinely are not there to read.
  - **The fix is `detail: "high"`, reversing a documented spec constraint on measured evidence.** `llm/client.py`'s `describe_image` now sends `detail: "high"` instead of `"low"`. The same verbatim-row-headings probe against the same table returned 19 of 20 row headings correct (the one error: `Die Composition` for `Bond Wire Composition`), including both supplier rows and the grey section rows `Die Attributes` and `Package Attributes`. Cost, read from `usage` on live responses rather than estimated: **120 input tokens per image at `"low"`, 1074 at `"high"`** -- about 9x, or roughly 2.4k to 21.5k input tokens per document at the default cap of 20, paid once per document and cached on disk by the existing artifact reuse. A separate token-*counting* endpoint on the validation gateway still returns `405 Method Not Allowed`, which is why an earlier architecture-doc note called the per-image cost unconfirmed; that note is corrected, since `usage` on a real response is a working substitute.
  - Row-labels-first is not stylistic: with column headings named first in the prompt, the table's identifying words (the supplier names) landed at character 442 of the model's reply -- past the digest's caption clip. Moving row labels first moved the same hook (`Mount Compound Supplier`) to character 310.
  - `_MANIFEST_CAPTION_CHARS` (`tools/bound.py`) rises from 200 to 350 so that hook survives the digest's own clip. Measured caption lengths with the final prompt across the PCN's 8 raster regions: median 325 characters, max 601. `_MANIFEST_FIGURE_PAGES` stays 40, so the digest's worst case grows from roughly 8 KB to roughly 14 KB. **Known limit, accepted rather than chased:** `Mold Compound Supplier` sits at character 367 and is still clipped; one surviving supplier hook is judged enough to tell an agent the table holds supplier data, and 350 is the chosen bound, not raised further.

### Removed
- **`locate_text` is no longer an agent tool.** The MCP / Agent-SDK tool surface drops from six tools to five (`build_datasheet`, `get_section_text`, `search_text`, `inspect_page`, `extract_table_markdown`). **`DatasheetTools.locate_text` is unchanged and fully supported** -- this removes only the agent-facing exposure, so library callers, and source-grounding consumers in particular, need no change. Measurement drove it: a hit covers 0.07-0.58% of a page, so following the tool's own advice to feed `region['pct']` into `inspect_page(region=...)` rendered a picture of the query string and nothing more. Seeing the table *under* a matched heading required expanding the region by an amount nothing told the agent, while `inspect_page(page, detail="low")` gives a cheaper overview to crop from what was actually observed. No consumer was found calling the tool -- every real use is Python code calling the method directly, which is what the method is for.

### Fixed
- **`locate_text` now clamps its normalized coordinates to the page.** `pct` is documented as the `inspect_page(region=...)` input, and `inspect_page` *raises* `ValueError: Region 'top' and 'bottom' must be between 0.0 and 1.0` on an out-of-range region -- so a match whose box crossed a page edge made `locate_text` emit a region its own documented consumer rejects. Two ordinary cases produce it: a glyph whose descender crosses the bottom edge, and a CropBox whose origin falls inside the match. The downstream consumer had already hit this in production and carried its own `_clamp01` helper to compensate; that workaround is now redundant, though harmless to keep. **`points` is deliberately left unclamped**, because it means something different -- raw PDF coordinates for annotation and highlighting, where a glyph that really does cross the page edge should be described where it actually sits. The consequence worth knowing: the `pct * page_width == points - page_rect.x0` identity holds for every box inside the page and is intentionally broken for one that overflows.
- **On-disk reuse (introduced in 0.24.0) never actually hit for a document whose extracted text contains a carriage return.** The sidecar records each deliverable's hash with `sha256_file` -- the raw bytes on disk, taken right after the atomic write. The reuse check re-reads the same file with a bare `Path.read_text(encoding="utf-8")` and hashes the resulting string with `sha256_text`. `read_text`'s default universal-newline mode silently rewrites `\r\n` and lone `\r` bytes to `\n` on the way in, so for any document whose text carries a CR the two hashes can never agree again -- every later `build_datasheet` call against that output directory rebuilt from scratch, forever, with `text_hash_mismatch` logged at debug and nothing louder. Found by a live 14-document corpus validation run, where it hit 2 of 14 real datasheets (`microchip-mcp3008.pdf`, `ti-tlv9061.pdf`); their second build dropped from 44-73s to under 20ms once fixed. This fails **closed** -- it always fell back to a correct rebuild rather than serving mismatched bytes -- so it cost time, never correctness. The fix reads with `newline=""` (new `read_artifact_text` helper in `core/artifact_cache.py`, used at both reuse call sites), which disables the translation so `sha256_text(read_artifact_text(path))` is byte-identical to `sha256_file(path)` again; the deliberate hash-*after*-read design from 0.24.0 (closing the mixed-generation window rather than narrowing it, per that entry) is preserved exactly, not routed around. `atomic_write_text` now also writes with `newline=""`, defensively: on Linux/macOS this was already a no-op (`os.linesep` is `"\n"`), but on Windows the previous default would have translated a lone `\n` into `\r\n` on the way out, corrupting content a caller may have already fingerprinted. `pyproject.toml` stays at `0.25.0` for this release; only the fix, its tests, and this entry are new.
- **The VLM figure-captioning pass no longer describes blank regions.** A live 14-document corpus run confirmed a hallucination on `ti-tlv9061.pdf` page 46: a region that is blank white space was captioned as "a schematic diagram ... optocoupler component", and the validator confirmed by rendering the exact region that nothing is visible in it. Root cause is upstream and out of scope for this fix -- that page's mechanical package drawing is exported as 17 overlapping raster XObjects, several of them empty fragments; clustering them into one figure is a larger, deliberately deferred change. The fix instead checks each rendered region with `pymupdf.Pixmap.color_topusage()` right after `inspect_page` renders it, and skips dispatch to the vision client when the region is exactly one distinct colour. That threshold is not tuned, it is measured: across 38 real raster regions from three plot-heavy TI datasheets (tlv9061, opa2134, ads1115) at dpi=150 -- the resolution `inspect_page`'s own `detail="high"` default renders at -- 6 regions measured exactly `1.0` (all confirmed blank fragments on the hallucination page), the nearest real-content region measured `0.9877`, and one near-miss blank fragment measured `0.999743` and is deliberately left uncaught, so a future tightening has real data instead of a guess. A skipped region is neither `failed` nor `pending` on `CaptionOutcome` (new `blank` counter): `failed` propagates to `llm_enrichment_incomplete`, which would rebuild the same document forever for a page that is blank on every build, and `pending` would misreport that no vision client was available when one was simply given nothing captionable to do. `caption` stays `None`, exactly as an uncaptioned entry. The known tradeoff: the guard runs after rendering, so a skipped blank region still consumes one of the caller's `max_figure_captions` slots -- the cap selects candidates before this check runs, and reworking candidate selection is out of scope for this fix.

## [0.24.0] - 2026-07-25

### Added
- **`build_datasheet` now reuses byte-valid artifacts already on disk instead of rebuilding them.** A new sidecar, `<output_dir>/<stem>.build.json`, records the source PDF's sha256 and size, the resolved build options, the exact package version, the sha256 of each deliverable, the complete `TocQuality` (including the `details` string the ToC JSON does not carry), and whether the build's LLM enrichment completed. When all of those match, the two deliverables are read back and returned instead of re-parsing the PDF and re-running the table scan -- measured 7.91s down to 0.01s on a 134-page datasheet. This is the normal path for the library's main consumer: `datasheet-agent` constructs a fresh `DatasheetTools` per comparison request against a stable output directory, so request N's artifacts were already on disk when request N+1 started and were ignored. It benefits with no change on its side. Reuse is default-on; `force_rebuild=True` bypasses it, and deleting the output directory remains safe at all times and is the recovery action for any suspected staleness. The 7.91s-to-0.01s figure is a local-file warm hit; an `http(s)` source is resolved (downloaded to a temp file) before it is fingerprinted, so a warm hit against a URL still pays for the download -- content identity is the only thing that can make a URL cacheable at all, since each download lands on a fresh temp filename with nothing else stable to key on.
- **`DatasheetIndex.artifact_stem()`, `TocNode.from_dict()`, `TocQuality.to_dict()`/`from_dict()`, and a new `datasheetindex.core.artifact_cache` module.** These back the reuse feature above but are public in their own right: `artifact_stem()` derives the same `<stem>` the sidecar and deliverables are named from, so a consumer that wants to locate a document's artifacts without triggering a build can do so directly. `TocNode.from_dict()` and `TocQuality`'s pair are the deserialization side of the existing `to_dict()`s, needed to read a `DatasheetArtifacts` back from disk.

### Fixed
- **The two deliverables are now written atomically** (temp file then `os.replace`) rather than by two bare `write_text` calls. A crashed or failing build previously left a truncated JSON, or a mismatched pair of files if it died between the two writes -- and that pair stayed on disk permanently, with nothing to detect it. It now leaves the previous generation intact. This is also what makes reuse safe to read: a reader validates the sha256 of the bytes it *actually read*, so a pair straddling another process's write, or left mixed by a crash, fails validation and rebuilds rather than being served as a coherent artifact. Hashing after the read rather than stat-ing before it closes that window entirely instead of narrowing it.

### Changed
- **An artifact whose LLM enrichment did not complete is never reused, from disk or from memory.** Two causes set the flag: the ToC fallback was eligible but no client could be created, and the fallback ran and raised. The second is the one that matters -- `index.py` catches every exception from the fallback and continues with the weak native ToC, so before this change a single transient gateway error would have produced an artifact indistinguishable from a successful build, and every fingerprint field would then have matched forever. One dropped connection would have cost that document its ToC for the life of the output directory, with no way to dislodge it short of deleting the directory. A fallback candidate that ran and was *rejected on the merits* deliberately does **not** set the flag: that is a completed decision rather than a failure, and marking it would re-pay the LLM cost on every request for exactly the documents the fallback cannot help. The flag also gates the in-memory cache, so a retry on the same `DatasheetTools` instance rebuilds instead of returning the degraded artifact -- without that the rule would have been unreachable on the MCP path, which holds one instance per document across a whole session. The cost is accepted in one direction: an environment with no credentials configured rebuilds a weak-ToC document on every call rather than serving it from memory, which is the same profile the disk rule already accepts and is the price of not pinning a degraded artifact in place.
- **Reuse is disabled entirely under a directory install** -- editable (`pip install -e .`) or not (`pip install .`) -- detected via the presence of a `dir_info` key in the distribution's `direct_url.json`, and under an uninstalled source tree. `package_version()` returns the real version under both kinds of directory install, so version equality alone would have served pre-edit artifacts after a source change with no version bump -- and `0+unknown == 0+unknown` matches anyway, so exact equality could never have forced a rebuild on its own. Contributors see their edits take effect regardless of which install mode they use. Note the deliberate asymmetry: an index-installed wheel has no `direct_url.json` at all, and a local archive install (`pip install ./dist/foo.whl`) has one without a `dir_info` key -- both *are* reusable, because both are immutable and version equality genuinely suffices there.

### Compatibility at a glance
- **No public signature changed, and both deliverables stay byte-identical** -- the ToC JSON's `toc_quality` block keeps its five keys with no `details`, and cache bookkeeping lives only in the sidecar. Four externally visible differences. A **third file** appears in the output directory, so a consumer that enumerates it should expect `<stem>.build.json` beside the JSON and text file. The deliverables are **replaced rather than updated in place**, so a consumer holding an open handle sees the old content until it reopens. `DatasheetArtifacts` gains two fields, `llm_enrichment_incomplete` (default `False`) and `llm_enrichment_notes` (default `()`), which are additive and need no reader. And a hard kill (`SIGKILL`, power loss) landing between the atomic write's temp-file write and its `os.replace` can leave a `<stem>.<ext>.<pid>.<uuid>.tmp` file behind in the output directory, which nothing reclaims -- a Python-level failure always cleans up after itself, so this is the hard-kill case only. `build_batch` and the CLI still call `build()` directly and therefore always build, writing no sidecar -- both pass an explicit `output_dir` and exist to produce artifacts. The output directory is now a cache rather than scratch space.

## [0.23.0] - 2026-07-25

### Fixed
- **One bad page number from the LLM ToC fallback no longer corrupts the section around it.** `toc_fallback.py`'s prompts asked the model to return only pages supported by the chunk it was given, and nothing checked the answer: `_normalize_entries` enforced `start_page >= 1` and `validate_toc_entry` the same, with no upper bound anywhere. The damage was not local to the bad entry. `compute_end_pages` derives each node's `end_page` from its *next sibling's* `start_page`, so on a 12-page document a hallucinated page 9999 produced `Real: 1-9998` alongside `Bogus: 9999-9999` — the preceding section silently swallowed the whole document, and every consumer of that range (`extract_section_text`, `_apply_table_counts`, breadcrumbs) inherited it. Entries whose `start_page` is absent from the `--- PAGE N ---` markers of the chunk that produced them are now dropped, per chunk, with the rejected titles and pages named in a warning. **Dropped, not clamped:** a plausible-looking wrong page is worse than a missing section, and a candidate thinned by drops is still weighed by `_accept_llm_toc_candidate()`, which keeps the original ToC if the result came back too thin — so every failure direction lands on keeping the safe thing. Against the fallback's most common trigger (a PDF with no bookmarks at all) the min-entries floor is skipped, so a couple of drops do not cost the ToC.
- **A marker-shaped string inside a page body can no longer forge an attested page.** Validating against the chunk's markers is not sufficient on its own, because the markers are not independent of the document: `generate_text` appends extracted page text **verbatim**, so a datasheet whose page-3 body prints `--- PAGE 9999 ---` injects a marker that `_page_markers` then accepts. That reproduced the exact corruption above on a 3-page document, reached through the untrusted-input vector the library already documents (the CLI accepts arbitrary `http(s)` URLs). Entries are now checked against the marker set **and** the real page count: the markers catch a plausible-but-wrong page, the page count catches an impossible one no matter who wrote the marker. This also bounds the page range downstream — `assess_toc_quality` and `_apply_table_counts` both walk `range(start_page, end_page + 1)`, so a forged nine-digit page previously built a set that size.
- **A chunk beginning mid-page now carries that page's marker.** `_split_into_chunks` splits between a marker and its body, so a chunk could open on orphan text with no page for the model to cite — measured on a real 134-page datasheet, **13 of 15 chunks** did exactly that. Harmless before (the model simply had no anchor for those pages); under the validation above it would have discarded every section starting on those 13 boundary pages. The current marker is now repeated at the head of such a chunk. It repeats only a page already seen, never invents one: text preceding the first marker stays unanchored, because attributing it to a page it did not come from would make the model cite a page the text never occupied.

### Changed
- **Document text sent to an LLM is now framed as data.** PDF text reached both LLM prompts by direct interpolation, and datasheet text is untrusted by construction — the CLI accepts arbitrary URLs, and whatever a PDF carries arrives verbatim. New `llm/untrusted.py` wraps it in `<document_text>` tags and adds a `DATA_ONLY_INSTRUCTION` to the system prompts of both `toc_fallback.py` and `summarizer.py`. Any `<` that would open or close that tag — in any spacing or casing — is escaped, so text cannot break out of its own frame and have what follows read as prompt. The summarizer is the sharper path: its output lands in `node.summary` in the emitted ToC JSON, which a consuming agent reads as *trusted* context, so an instruction printed in a datasheet section would otherwise propagate straight through. Framing is not a claim of safety; it gives the model an unambiguous boundary, which is the part we control. Deliberately **not** done: redacting injection-looking keywords from document text, as PageIndex does. It is trivially bypassable, and "act as", "do not follow" and similar are ordinary English in application notes — it would corrupt real content in exchange for no real defence.
- **All four chunk prompts now state the rule that is enforced.** Validation runs on both extraction paths, but only `STRUCTURED_INIT_USER_PROMPT` told the model about it. The free-text prompts are used when the gateway cannot do structured output — the weaker-model case, which needs telling most — and were being penalized for a rule they were never given.

### Compatibility at a glance
- **No public signature changed**, and a document with a usable embedded ToC is bit-for-bit unaffected: verified byte-identical against 0.22.0 on a 134-page datasheet, both with and without LLM credentials available, since a ToC scoring above `TOC_FALLBACK_THRESHOLD` never reaches this code. The externally visible differences are confined to the LLM paths. **The prompt text changed** on both of them, which is worth checking only if you inject an `LlmCallable` that matches on prompt content rather than treating it as opaque — the `(system, user) -> str` contract is unchanged and the document text now arrives inside `<document_text>` tags. A fallback-generated ToC may now contain **fewer** entries than 0.22.0 would have produced, which is the point: the omitted entries cited pages their chunk could not support. Summary *wording* may shift slightly, since the summarizer's system prompt gained the data-only instruction.

## [0.22.0] - 2026-07-25

### Fixed
- **`inspect_page` no longer fails on every call through `create_datasheet_tools_server()`.** The neutral envelope spelled the image media type `mime_type`, but `claude-agent-sdk`'s `create_sdk_mcp_server` converter reads `item["mimeType"]`, so the SDK surface raised `KeyError('mimeType')` for every `inspect_page` call — from at least 0.17 through 0.21.0. The agent-visible symptom was uniquely unhelpful: the `KeyError` escapes *after* our handler has already returned successfully, so it is not caught by the handler's own `except`; it propagates into the MCP low-level server, which stringifies it with a bare `str(e)`. The entire tool result text was therefore `'mimeType'` — no exception type, no tool name, no traceback — which reads like truncated output rather than an error, and went untraced in a downstream deployment for roughly two months. The envelope now emits **both** `mime_type` and `mimeType` with the same value. Both are required and neither is transitional: the envelope is the SDK's format, and that format is mixed-case by construction — the SDK reads `is_error` (snake_case) and `item["mimeType"]` (camelCase) from the same dict — so renaming to match "MCP naming" would break `mcp_server._envelope_to_content` and every host already reading the documented snake_case key. The packaged stdio MCP server (`datasheetindex mcp`) was never affected; it translated the key correctly on the way out. Reported and diagnosed in #13.
- **Error envelopes now name the exception type.** Every handler wraps its body in a blanket `except Exception` and reported `str(exc)`, which is the worst case for exactly the exceptions such a guard catches most: `KeyError` and friends stringify to their bare argument, so a host omitting a required argument got a tool result whose entire text was `'end_page'`. Handler-raised exceptions are now reported as `"TypeName: message"` (`"KeyError: 'end_page'"`, `"ValueError: Page 9999 out of range..."`). Messages a handler writes itself are unchanged — `"pdf_source is required"` does not become `"str: pdf_source is required"`. Note this is an independent diagnosability fix and **would not** have made the `'mimeType'` failure above legible, since that exception never passed through `_err`; the two fixes address different layers, and only the first one closes #13.

### Added
- **An optional `sdk` dependency group, and tests that run the real SDK.** `create_datasheet_tools_server` is only as correct as the converter it feeds, and the suite stubbed that converter out entirely: the fake `create_sdk_mcp_server` accepted the envelope and never read a key from it, so the envelope was free to spell a key any way it liked and every SDK test still passed. That blind spot is why #13 shipped. Coverage is now two-layered. `tests/conftest.py:sdk_envelope_to_content` mirrors the real converter key for key and runs in the **default** lane, so a key-name regression fails a plain `uv sync && pytest`. `tests/test_sdk_integration.py` drives the genuine `claude-agent-sdk` through its real `CallToolRequest` handler and pins the mirror against it, so the mirror cannot silently go stale if upstream renames a field. It needs `uv sync --group sdk` and skips without it — deliberately not in `dev`, because the wheel unpacks to ~263 MB of which ~262 MB is a bundled `claude` CLI binary these tests never invoke, five times the layout extra that is already kept out of the default sync for the same reason.

### Compatibility at a glance
- **No public signature changed, and the image block is a strict superset of what it was** — `mime_type` is still present with the same value, so a host reading it needs no change. The externally visible differences are the added `mimeType` key, and the `"TypeName: "` prefix on error text for handler-raised exceptions. The latter is worth checking if you match tool-error strings exactly rather than by substring; messages the handlers author themselves are unaffected. Note that through a schema-validating host (the SDK and stdio MCP surfaces both validate), a *missing required argument* is rejected before dispatch and never reaches a handler, so its message comes from the MCP server, not from us — the prefix applies to exceptions raised inside a handler.

## [0.21.0] - 2026-07-21

### Fixed
- **`build_datasheet` no longer hangs forever on Windows.** Any document at or above the 12-page parallel threshold hung indefinitely when the library ran as an MCP stdio server on Windows; below it, the sequential path returned normally in ~4s. The cause is that a `ProcessPoolExecutor` created *inside* an MCP stdio server deadlocks on Windows: the workers are created but freeze before their interpreter finishes initialising, and only unblock when the server process exits, so `shutdown(wait=True)` never returns. This is upstream's bug (modelcontextprotocol/python-sdk#817, open) and is not fixable from inside the worker -- `_subprocess_init` runs as the pool *initializer*, long after the child is already stuck. The trigger is the combination, not any one ingredient: measured on Windows, `spawn` alone (5.9s), an open stdin pipe (5.9s), `asyncio.to_thread` under a ProactorEventLoop (5.7s) and a full `build_datasheet` in a plain process (6.4s) all complete normally. On win32 the scan is now delegated to a single child process (new `core/_scan_worker.py`) launched with `stdin`/`stdout` on devnull, which severs it from the server's JSON-RPC handles; a plain process pools normally, so **parallelism is preserved rather than traded away** -- 31.4s on a 148-page datasheet that previously never returned. Threads were evaluated as the alternative and rejected on measurement: 0.88x (slower than sequential) *and* wrong counts, because PyMuPDF is not thread-safe for concurrent `find_tables()`. Non-Windows platforms keep the in-process pool unchanged; a same-process A/B measured 18.5s before and 18.3s after.
- **A stalled parallel scan now degrades to a sequential one instead of blocking.** `enrich_with_table_counts` has always recovered from a failed pool by falling back to sequential, but that guard could never fire: `_build_table_count_cache_parallel` ran `pool.map` -- which returns a *lazy* iterator -- inside a `with` block and materialised it outside, so `__exit__` reached `shutdown(wait=True)` before a single result had been read, and a wedged pool blocked rather than raised. The pool is no longer created under `with` at all: the map is materialised while the executor is still live, bounded by `_scan_timeout()` (one second per page, floored at 120 and capped at 600 so the fallback is still reachable inside the caller's own request timeout), and any failure goes through `_abandon_pool()`, which prefers `kill_workers()` (Python 3.14+) over `shutdown(wait=False, cancel_futures=True)`. That distinction matters: `shutdown(wait=False)` returns promptly but leaves the executor's manager thread joining its workers, and `concurrent.futures` joins that thread from an `atexit` hook, so on 3.13 a wedged worker still hangs the process at exit rather than during the call. The delegating Windows path is bounded the same way, with a grace margin over the child's own deadline so the child fails first and its traceback is reported rather than raced to a kill; its stderr goes to a file rather than a pipe, because the child's own pool workers inherit fd 2 and a pipe would make the parent wait for an EOF that killing the child cannot deliver. A result covering fewer pages than the document is rejected, since `_apply_table_counts` treats a missing page as zero tables and would otherwise ship a confident wrong answer. `DATASHEETINDEX_PARALLEL=0` (also `false`/`no`/`off`) forces the sequential scan for hosts where process creation misbehaves.
- **A path from the other side of a WSL/Windows split now resolves, in both directions.** With VS Code opened on a WSL folder from Windows, the editor, the agent and the files live in the distro, but a gallery-installed MCP server runs on the Windows host -- where `/home/you/ds.pdf` does not exist. PyMuPDF's `no such file` was accurate and useless: the agent cannot detect the namespace split, so it retries the same path and concludes the tool cannot read local files. `index._resolve_local_path` bridges it whichever way the split falls. On a Windows host it maps `/mnt/<drive>/...` back to `<DRIVE>:\...` (WSL's own mount, so the mapping is exact, and it is tried first -- and because the candidates are generated lazily, a path that resolves there never queries WSL at all, which matters because probing a UNC path against a *stopped* distro starts it) and anything else to `\\wsl.localhost\<distro>\...`, which Windows and PyMuPDF both open directly. On a POSIX host it does the mirror: `C:\Users\you\ds.pdf` becomes `/mnt/c/Users/you/ds.pdf`, and a `\\wsl.localhost\<distro>\...` UNC path unwraps to the plain POSIX path it already is. That direction is not hypothetical -- running the server inside WSL is the recommended setup, and a path copied out of Windows Explorer is the natural thing for a user to paste. Translation is consulted **only** when the literal path fails to resolve, so a path that is already correct for the host is never rewritten, and when no candidate exists the original is returned unchanged so the error names what the caller actually passed rather than a rewrite they never mentioned. Verified end to end against real servers on both hosts, for every path form. Scope is the input PDF only: `output_dir` is not translated, because a directory that does not exist yet cannot be probed and the returned artifact paths would still be in the server's namespace.

### Compatibility at a glance
- **No public signature changed**, and no behaviour changes on Linux or macOS: the parallel scan there is the same in-process pool, producing identical per-page counts (asserted against the sequential path and against the delegated path). The externally visible differences are all on Windows -- calls that used to hang now return, and a POSIX path that used to fail may now resolve -- plus the new `DATASHEETINDEX_PARALLEL` escape hatch.

## [0.20.0] - 2026-07-17

### Added
- **`datasheetindex mcp` runs the local MCP server from the main CLI.** The MCP registry renders a package entry as `uvx [runtimeArguments] <identifier> [packageArguments]`, so `identifier` has to be both a real distribution on the index and uvx's positional -- which, once `--from` supplies the extras, is the command name. `datasheetindex-mcp-server` is a console script rather than a distribution, so it cannot serve as `identifier` without claiming something the index cannot resolve; leaving `identifier` as `datasheetindex` with no arguments would instead run the build CLI with no extras installed, which fails as the wrong binary rather than visibly. The new subcommand accepts the same `--transport` / `--host` / `--port` / `--streamable-http-path` options as the console script and defaults to stdio. The `datasheetindex-mcp-server` console script is unchanged and keeps working.
- **`build_datasheet` now tells an agent how to navigate a datasheet that has no table of contents.** Roughly a third of real datasheets ship without PDF bookmarks (two of the seven in our eval corpus have none, and no printed ToC page either), and the LLM ToC fallback needs the `[llm]` extra plus gateway credentials, so a plain install returns `"toc": []` with `score: 0.0` for those documents. Nothing was broken by this -- `get_section_text`, `search_text`, `locate_text`, `inspect_page`, and `extract_table_markdown` all address the document by page and raw text and never consult the ToC -- but the guidance assumed a ToC existed: the manifest offered no route forward, and `get_section_text`'s description said to pass page ranges "from ToC nodes", which is dead advice against an empty tree. The artifact manifest now carries a `hint` field when the returned ToC is empty, directing the agent to orient with `get_section_text(1, 2)` and locate content with `search_text`; `get_section_text`'s description names `search_text` hits as the other source of page numbers. The hint keys off the returned ToC being empty rather than off LLM availability, because a fallback candidate rejected by `_accept_llm_toc_candidate` leaves the ToC empty even when credentials are present. A document with a usable ToC produces exactly the manifest it did before -- no `hint` key.

### Fixed
- **Both MCP surfaces now report the installed version instead of a hardcoded `1.0.0`.** `mcp_server.py` and `tools/registry.py` each passed `version="1.0.0"` to their server constructor, so `initialize` advertised `1.0.0` no matter which version was actually installed -- a mismatch invisible to any guard comparing packaging metadata, because no packaging metadata was involved. Both now read the version from installed distribution metadata through a new shared `datasheetindex._version.package_version()`, which falls back to `0+unknown` when the package is importable but has no installed distribution behind it (a source tree relying on `pythonpath = ["src"]`). The two surfaces exist so there is a single source of truth for the tool definitions; one of them reporting a stale literal broke exactly that property, which is why both are fixed rather than only the one on the registry's critical path.

### Compatibility at a glance
- **Purely additive.** No public signature changed. `datasheetindex build` is untouched and still runs without the `[mcp]` extra. The externally visible differences are the new `mcp` subcommand, an honest version string in the MCP `initialize` response (where consumers pinning on `1.0.0` -- a value that never corresponded to a release -- would now see the real version), and an extra `hint` key in the `build_datasheet` manifest for documents with no ToC.

## [0.19.0] - 2026-07-13

### Added
- **The LLM ToC fallback now uses structured output where the gateway supports it, and fails loudly instead of silently truncating.** Previously `generate_toc_from_text` sent a free-text prompt and best-effort-parsed whatever JSON it could find in the reply; a truncated or malformed chunk response just meant fewer entries, with nothing to distinguish that from the document genuinely having fewer sections. `llm/client.py` now exposes an optional `StructuredLlmCallable` protocol (`structured_json(system, user, *, name, schema, max_output_tokens=None) -> StructuredLlmResult`) alongside the existing free-text `LlmCallable`, detected via `get_structured_output_client()` without changing the base protocol callers already depend on. When the LLM client backing `build()` supports it, `toc_fallback.py` calls `responses.create(..., text={"format": {"type": "json_schema", ...}, "strict": True})` per chunk against a fixed `entries: [{level, title, start_page}]` schema; a chunk response that reports `status` as something other than `"completed"`, or whose payload is malformed, is logged and skipped rather than silently contributing zero entries. Skipped means skipped, not fatal: the entries already collected from the *other* chunks still form the candidate, and whether that candidate is too thin to trust is decided by `_accept_llm_toc_candidate()` (below), not by the parse loop — one truncated chunk of forty must not discard the other thirty-nine. A `status` the gateway never reports (`None`) is not truncation and is accepted; only an explicitly non-completed status is. If the structured path yields no entries at all — a model or gateway that rejects `text.format=json_schema` outright — the whole document is retried with the free-text prompt, so an unsupported model degrades to 0.18.0's behavior instead of losing the ToC entirely. Callables that don't expose `structured_json` keep using the original free-text prompt and parsing path — this is additive, not a breaking change to `LlmCallable`. Verified against the internal LiteLLM gateway with both `gpt-4.1` (the unchanged repo-wide default) and `gpt-5.4-mini`.
- **A regenerated ToC can no longer replace a working one just because it scores well on paper.** `assess_toc_quality`'s page-coverage term treats a lone node whose `end_page` was extended to the document's last page (a `build_tree()` side effect on any node without a following sibling) as if it covered the whole document, so a nearly empty LLM fallback result could score deceptively close to, or above, the original. `index.py`'s fallback step now builds the LLM result into a `candidate_nodes`/`candidate_quality` pair without touching `nodes`/`toc_quality` yet, and only accepts it via a new `_accept_llm_toc_candidate()`, which rejects a candidate that (a) has no entries, (b) doesn't score strictly better than the baseline, (c) has fewer entries than `_minimum_fallback_candidate_entries(total_pages)` (1 for very short documents, up to 3 otherwise), or (d) loses more than 5 points of page coverage relative to the baseline. Gate (c) applies only when there is a real ToC to protect: the fallback's most common trigger is a PDF with no bookmarks at all, and against an empty baseline a thin ToC still beats no ToC — a page-scaled floor there would ship `"toc": []` for short datasheets that 0.18.0 indexed fine. There is deliberately no "candidate lost too many entries versus the baseline" gate: the score already weights entry count, coverage, and depth, so vetoing a strictly higher-scoring candidate for being smaller than a bloated junk baseline would keep the junk. Both the acceptance and rejection paths are logged with the specific reason.
- **Continuation prompts for multi-chunk documents no longer duplicate entries or grow prompt context unboundedly.** `toc_fallback.py` previously appended every chunk's raw entries to the running list and re-sent the entire accumulated ToC as context for the next chunk. New `_dedupe_entries()` drops entries that repeat an already-seen `(level, title, start_page)` triple across chunk continuations, and new `_format_previous_entries()` caps the "previous entries" context sent back to the LLM at 4000 characters / 50 entries, trimming the oldest entries first — addressing the same class of unbounded-context growth that motivated PageIndex's own recent hardening of its chat-history handling.

### Compatibility at a glance
- **Purely additive.** No public signature changed: `llm_callable` still accepts a plain `(system, user) -> str` callable, `build()`'s parameters and return type are unchanged, and the fallback continues to activate only when the ToC quality score is below `TOC_FALLBACK_THRESHOLD` and an LLM callable is available. The only externally visible difference is that a poor fallback result is now more likely to be rejected in favor of the original (possibly also poor) ToC, and a broken structured chunk now surfaces as a logged, skipped chunk instead of silently thinning the ToC.

## [0.18.0] - 2026-07-13

### Added
- **`get_section_text` now warns when the requested range cuts content the publisher marked as continuing onto an adjacent page.** An agent that reads a whole ToC section can still silently lose rows, because the section's page range does not always contain the whole of its content, and the evidence of the cut -- the publisher's `(continued)` marker -- sits at the top of the page the agent did not fetch. Measured on the TI TCAN1044A-Q1: section `6.4 Recommended Operating Conditions` has ToC range pages 4-4, but its table continues onto page 5, so `get_section_text(4, 4)` -- exactly what the tool description tells an agent to do for a whole-section read -- silently drops `TJ` (operating junction temperature) and the "without VIO" `IOH(RXD)`/`IOL(RXD)` current variants. Worse, page 4 *does* carry the "with VIO" values, so an agent asking for RXD output current finds a plausible number and never learns the other variant exists. `get_section_text` now probes both boundaries of the *requested range* (new `core.structure.continuation_at_boundary`, backed by a new positional matcher `_CONTINUATION_RE`/`_OPENING_BLOCK_LINES`) and inserts a `=== NOTE: ... ===` line under the position header when either edge cuts marked content. The `===` wrapping marks the line as tool framing, not document content -- real datasheets (e.g. TI TCAN1044A-Q1 page 26) contain their own literal `NOTE:` lines in body text, and a bare `NOTE:` prefix would collide with them. The check is deliberately range-relative, not section-relative: the TI case is a whole-section read, so a section-aware check would miss it entirely. This is a separate concept from `TocNode.continued_tables` (tables captioned `Table N ... (Continued)`), which is unchanged.
- **Silence is not a completeness claim.** The note states only that the publisher marked the adjacent page as continuing -- never that rows or column headers are missing, and never that the range is complete (in the TI case the continuation page in fact repeats its `MIN NOM MAX UNIT` headers, so a stronger claim would be false for the very document that motivated this). The absence of a `=== NOTE: ... ===` line means no continuation was detected, not that the fetched context is whole: content can still spill across a page break with no marker at all, or share a line with trailing text that the marker's `$` anchor does not match -- both are accepted, documented limitations, not bugs.

### Compatibility at a glance
- **Output change, backward compatible.** `get_section_text`'s return value can now include one or more `=== NOTE: ... ===` lines between the position header and the section text. No method signature changed; existing callers that pattern-match only on the header and the `--- PAGE N ---` markers are unaffected.

## [0.17.3] - 2026-07-10

### Fixed
- **`table_count` no longer depends on the indexing process's import history.** `enrich_with_table_counts` has two scan paths, and they disagreed. The parallel path runs `find_tables()` in fresh worker processes that never import `pymupdf4llm`, so it always used PyMuPDF's classic geometric detector. The sequential fallback runs in the caller's process, where importing `pymupdf4llm` -- as `mcp_server._preload_layout_model()` does at startup, and as any earlier `extract_table_markdown` call does -- installs an ONNX-backed hook at `pymupdf._get_layout` that `find_tables()` consults on every call. Which path ran depended on page count, on whether `pdf_path` was available, and on whether the worker pool happened to fail. The same PDF therefore reported different `table_count` and `has_tables` values in different processes. Both paths now scan inside a `classic_tables()` guard, so counts come from the classic detector always. They are a stable property of the document; the ML engine remains available to `extract_table_markdown`, which is what it was for. Fixes #12.
- **A concurrent `extract_table_markdown` can no longer be broken by an index build.** The `pymupdf4llm` import is what installs the layout hook, and `build_datasheet` and `extract_table_markdown` both run under `asyncio.to_thread`. An import racing the new guard would let it restore a stale `None` over the freshly installed hook; because `pymupdf4llm._use_layout` stays `True`, `to_markdown()` would then route into `_layout_to_markdown`, iterate a `None` `page.layout_information`, and raise `TypeError` -- permanently, since the module is cached. A new `core/engine.py` owns both the hook and the import, serializing them on one re-entrant lock. It is now the only module under `src/` that imports `pymupdf4llm`.

### Changed
- **The 0.17.2 note below overstates the mechanism.** Importing `pymupdf4llm` does not replace `find_tables()`; the function is never rebound. It sets the module-global `pymupdf._get_layout`, which `find_tables()` consults per call. The distinction is what makes the fix above possible: the engine is selectable per call, and saving and restoring that global costs ~20us. The "one to two orders of magnitude" slowdown holds for ruled-grid and unruled synthetic fixtures; on a real 68-page datasheet the layout engine is ~4.4x slower, and finds *fewer* tables (39 vs 75), because the classic detector false-positives on plot gridlines.

## [0.17.2] - 2026-07-09

### Fixed
- **A plain `uv sync` now produces an environment the checks can actually run in -- CI included.** `mcp` and `layout` were declared only as optional *runtime* extras, but `ty` and the tests also need them at *development* time, and uv has no way to enable an extra by default. So the `post-checkout` hook (`uv sync`), GitLab CI (`uv sync` + `uv run pytest`), and any contributor running `uv sync` all got a pruned environment. Two consequences went unnoticed: `ty` reported 18 `unresolved-import` errors on untouched code, and the `mcp`-dependent tests in `tests/test_mcp_server.py` (8 of its 13; the other 5 use mocks) were silently skipped in CI -- among them the two `integration`-marked stdio and streamable-http round-trips that 0.17.0 advertises as exercised end-to-end. The `dev` dependency group now includes `datasheetindex[mcp]`, which uv syncs by default, so the hook, CI, and contributors converge on one checkable environment. Neither `.pre-commit-config.yaml` nor `.gitlab-ci.yml` needed to change.
- **The optional `pymupdf4llm` import is now resolved by name**, matching how `openai`, `httpx`, `dotenv`, and `mcp` are already handled. Previously the two literal `import pymupdf4llm` statements were the only reason a type check needed the heavy `layout` extra installed. Deliberately keeping `layout` out of the dev environment matters for more than install size: **importing `pymupdf4llm` replaces PyMuPDF's `find_tables()` with the ML layout engine for the whole process**, one to two orders of magnitude slower on a ruled-grid fixture. Excluding it cuts the test suite's wall time by roughly a factor of three.
- **The real-pool test no longer compares two different table engines, and now covers the sequential path too.** `test_real_pool_matches_sequential` checked the parallel result against an in-process sequential scan. Once any earlier test imported `pymupdf4llm`, the parent's `find_tables()` was ML-backed while the pool's workers -- fresh processes that never import it -- were not, so the two sides were silently comparing different engines. (They agree on this fixture, so the test never failed; it was, however, seven times slower in the full suite than alone.) Both paths are now asserted against the fixture's known table counts, which pins them to the same answer without comparing them to each other. The fixture alternates one and two tables per page, so a worker returning a constant can no longer pass, and `_build_table_count_cache_sequential` has direct coverage for the first time.

## [0.17.1] - 2026-07-09

### Fixed
- **Parallel table counting no longer forks the caller, and sizes its pool from the cgroup CPU quota.** `_build_table_count_cache_parallel` derived `max_workers` from `os.cpu_count()`, which reports the *host's* cores and is blind to the cgroup CPU quota, so a 42-page PDF in a 1-CPU container on a 128-core node spawned 42 workers. Combined with the `fork` start method (multiprocessing's default on Python <= 3.13) this caused two production failures in long-running services: container OOM kills (each copy-on-write child costs ~26 MiB of the parent's heap), and a permanently wedged pod -- a child forked while another thread held an allocator lock deadlocked on a mutex it could never see released, and because it also inherited every open file descriptor it held the parent's `flock`-based admission lock open forever, while `pool.map` blocked on it indefinitely. Two independent changes fix this:
  - Workers are now `min(available_cpus, total_pages, 8)`. `_available_cpus()` reads the cgroup CPU bandwidth quota (v2 `cpu.max`, v1 `cpu.cfs_quota_us`) and takes the tighter of that and `os.process_cpu_count()`; note that `sched_getaffinity` cannot see a CFS quota, since it is not an affinity mask. The quota is resolved against the process's *own* cgroup via `/proc/self/cgroup`, with the tightest quota along the ancestor chain winning -- reading the hierarchy root alone would miss a quota applied to a nested cgroup, as systemd's `CPUQuota=` does on a bare host. The hard ceiling of 8 also bounds memory on an unconstrained host, where page-level `find_tables()` does not scale past a handful of processes anyway.
  - The pool now runs under `forkserver` (falling back to `spawn` where forkserver is unavailable, i.e. Windows) instead of `fork`. Children are no longer forked from the caller, so they inherit neither its open file descriptors nor its held mutexes -- this is what actually eliminates the deadlock. A library cannot know whether its caller is multithreaded, so it must not fork one. Behaviour is now identical on Python 3.13 and 3.14 (which changed its own default to `forkserver`). Closes #9.

  **Compatibility.** The parallel path now obeys multiprocessing's "safe importing of main module" rule on Linux, as it already did on Windows and macOS. **Guard your entry point with `if __name__ == "__main__":`.** A caller whose `__main__` script runs `build_datasheet()` at module scope without that guard has its entire top-level body re-executed once, in the forkserver process (once, not once per worker). Results stay correct, but the consequences differ by caller: if the re-executed body completes, the calling process keeps its parallelism; if it raises -- which a non-re-entrant entry point typically will -- the forkserver dies, and the caller falls back to a sequential scan (now logged at `warning`, previously silent at `debug`). Code that drives the parallel builder directly, outside `enrich_with_table_counts` and its fallback, will fail outright. Callers using the `datasheetindex` CLI, `python -m`, or any guarded entry point are unaffected.

  **Throughput is now bounded rather than unbounded.** On ~200 ms/page documents the pool delivers ~3.7x over sequential at 40 pages and ~1.4x at the 12-page parallelism threshold. On a host with more than 8 free CPUs the scan is slower than before, by design: the old code used up to one `fork` per page with near-zero startup, and the new one caps at 8 `forkserver` workers that each pay real startup cost. That ceiling is the point -- it is what bounds memory and prevents the fan-out this release fixes.

### Changed
- **`_ResponsesOutput.output_text` is now declared as a read-only property** rather than a mutable attribute. The pipeline only ever reads it, and openai's `Response.output_text` is a `@property`, which cannot satisfy a mutable protocol attribute -- a latent declaration error that the upgraded `ty` correctly rejects.

### Dependency upgrades
- Refreshed the lock to the latest compatible versions (`uv lock --upgrade`, all extras synced): `cffi` 2.0.0 -> 2.1.0, `filelock` 3.29.5 -> 3.29.7, `numpy` 2.5.0 -> 2.5.1, `python-discovery` 1.4.2 -> 1.4.4, `tqdm` 4.68.3 -> 4.68.4, `ty` 0.0.56 -> 0.0.57, `uvicorn` 0.49.0 -> 0.51.0, `virtualenv` 21.5.1 -> 21.6.0. No runtime dependency of the library changed. Pre-commit hooks refreshed (`pre-commit autoupdate`): `uv-pre-commit` 0.11.26 -> 0.11.28. Full suite, ruff, and ty all pass on the upgraded set.

## [0.17.0] - 2026-07-03

### Compatibility at a glance
- **Python library API: backward compatible.** All changes are additive; `create_datasheet_tool_defs`, `DatasheetTools`, and the Claude Agent SDK surface `create_datasheet_tools_server` are unchanged. Consumers of the SDK surface (e.g. an agent runtime) are unaffected.
- **Local MCP test server (`datasheetindex-mcp-server`): two behavioural changes for its clients.** (1) Tool results are now a single JSON string in a `TextContent` block instead of FastMCP's `structuredContent` -- read `json.loads(result.content[0].text)`. (2) Tool input schemas use the canonical neutral JSON shape (`oneOf`/`minimum`/`description`) instead of FastMCP's (`anyOf`/`title`/`$ref`); property names and `required` are identical, so valid calls are unaffected. The CLI (flags/defaults) is unchanged.
- **Edge case:** `create_local_mcp_server()` returns a `LocalMcpServer` (same `run(transport=...)`) instead of a `FastMCP` instance -- only code that called FastMCP-specific methods on it is affected.

### Changed
- **The local MCP server now serves the framework-neutral tool defs -- single source of truth across all three surfaces.** `mcp_server.py` was rebuilt as a thin adapter over `create_datasheet_tool_session()` on a low-level `mcp` `Server` (one `list_tools` + one `call_tool` that translates the neutral `{"content": [...], "is_error": bool}` envelope into MCP content blocks), replacing its hand-maintained, drifted copies of the six tools' descriptions/handlers. The SDK server (`create_datasheet_tools_server`), the local MCP server, and non-SDK hosts now present **identical** tool names, descriptions, and JSON schemas; a change to a tool def propagates everywhere from one place. The stdio and streamable-http transports are exercised end-to-end by `integration`-marked tests with a real MCP client. Closes #5.
- **Wire-schema change on the local MCP server (behavioural, not a Python API break).** Its tool input schemas are now the canonical neutral JSON schemas (e.g. `oneOf` unions, `minimum`, per-field `description`) rather than FastMCP's signature-derived ones (`anyOf`/`title`/`$ref`). Property names and `required` are unchanged. Tool results are also now a single JSON-in-`TextContent` block (matching the SDK surface) rather than FastMCP's auto-derived `structuredContent`/`outputSchema`; a client that read `result.structuredContent` must `json.loads(result.content[0].text)` instead. The server is documented as "for direct MCP testing", so these only affect local clients.
- **`create_local_mcp_server()` now returns a `LocalMcpServer`** (with the same `run(transport=...)` method) instead of a `FastMCP` instance. Callers that only build the server and call `.run()` (the documented pattern) are unaffected.

### Added
- **`create_datasheet_tool_session()` + `DatasheetToolSession`.** A session bundles the neutral tool defs with a `close()` that releases the bound document -- fixing a latent gap where a document loaded from a URL left a temporary file behind until process exit. `create_datasheet_tool_defs()` is unchanged (now a thin wrapper over the session). Exported from `datasheetindex` and `datasheetindex.tools`.

## [0.16.1] - 2026-07-03

### Changed
- **Internal: `DatasheetTools` moved to a neutral `tools/bound.py` module.** The document-bound tool class now lives in its own leaf module that imports no agent-framework code, so the tool modules form a one-directional import graph (`registry -> defs -> bound`). Previously the framework-neutral `tools/defs.py` imported `DatasheetTools` from the SDK adapter `tools/registry.py`, which in turn imported the defs lazily inside a function purely to avoid the resulting import cycle; that workaround is gone. **No public API change** -- `DatasheetTools` is still importable from `datasheetindex`, `datasheetindex.tools`, and `datasheetindex.tools.registry` (verified by test). Closes #6.

## [0.16.0] - 2026-07-03

### Added
- **Framework-neutral tool-definitions factory.** New `create_datasheet_tool_defs()` (and the `DatasheetToolDef` frozen dataclass) realize the six datasheet tools -- `build_datasheet`, `get_section_text`, `search_text`, `inspect_page`, `locate_text`, `extract_table_markdown` -- as plain definitions (`name`, `description`, `input_schema`, async `handler`) **without importing `claude-agent-sdk`**. Hosts that are not on the Claude Agent SDK (pydantic-ai, plain function-calling agents, custom MCP servers) can wrap each `handler` directly; the `{"content": [...], "is_error": bool}` envelope already matches what most hosts expect. Per-session state (the `DatasheetTools` bound by `build_datasheet` and read by the other tools) lives in the factory's closure -- one call == one session -- exactly as before. Exported from both `datasheetindex` and `datasheetindex.tools`.

### Changed
- **`create_datasheet_tools_server()` is now a thin adapter over `create_datasheet_tool_defs()`.** It wraps each neutral def with the SDK `@tool` decorator and hands them to `create_sdk_mcp_server`, deleting ~260 lines of duplicated handler/metadata code. Tool names, descriptions, and JSON schemas are **identical** to before (locked by a parity test), so existing SDK consumers see zero behavior change; `claude-agent-sdk` becomes a wrapper-only dependency. Closes #3.
- **Tool handlers are now testable without the SDK.** Because the logic no longer requires `claude-agent-sdk` (which is not a declared dependency), `tests/test_defs.py` drives every tool handler end-to-end in CI -- including the "no datasheet loaded" guard, rebind-on-new-source, and per-factory-call session isolation.

### Fixed
- **A failed document switch no longer destroys the working session.** `build_datasheet` now builds a new `pdf_source` into a fresh `DatasheetTools` instance and only closes the previously bound document and rebinds *after* the build succeeds. Previously it closed the old document before validating the new source, so switching to a bad/unavailable path stranded every subsequent `get_section_text`/`search_text`/`locate_text` call with "No datasheet loaded" until a full re-build. (This latent bug also existed in the pre-refactor SDK-only handler.)

### Security
- Fixes GHSA (medium) in `pydantic-settings` (< 2.14.2): `NestedSecretsSettingsSource` followed symlinks outside `secrets_dir`, enabling local file reads and bypassing `secrets_dir_max_size`. Pulled in transitively via `mcp`; resolved by the dependency refresh below.

### Dependency upgrades
- Refreshed the lock to the latest compatible versions (`uv lock --upgrade`, all extras synced). Notably: `pydantic-settings` 2.14.1 -> 2.14.2 (security fix above), `mcp` 1.27.2 -> 1.28.1, `openai` 2.41.1 -> 2.44.0, `pymupdf` 1.27.2.3 -> 1.28.0 (and `pymupdf4llm`/`pymupdf-layout` to 1.28.0), `numpy` 2.4.6 -> 2.5.0, `onnxruntime` 1.26.0 -> 1.27.0, `ruff` 0.15.17 -> 0.15.20, `ty` 0.0.49 -> 0.0.56, `pytest` 9.1.0 -> 9.1.1, plus minor transitive bumps. Full suite, ruff, and ty all pass on the upgraded set.

## [0.15.0] - 2026-06-15

### Added
- **`locate_text` source grounding.** New tool that maps a query string to its bounding box(es) on a page, returning a result per match with `region` (a bounding rectangle) and `boxes` (one or more per-line rectangles; `region` is their union) in both normalized percentages and PDF points, plus page dimensions. Matching is hybrid: the verbatim `page.search_for` fast path returns one result per rectangle it finds, and a normalized word-level token fallback (dash/case/whitespace tolerant) groups a wrapped match's lines into a single result. The direct `DatasheetTools` Python API needs no `build_datasheet`; the Agent SDK and local MCP tool surfaces expose it once a document is loaded via `build_datasheet`.

### Changed
- **`inspect_page` on the local MCP server now raises a clean "No datasheet loaded" error** (via `_require_tools`) instead of an `AttributeError` when called before `build_datasheet`.
- **Shared text normalization extracted to `core/_textmatch.py`** (dash translation, token normalization, subsequence matcher), used by both `search_text` and `locate_text`. No behavior change to `search_text`.

### Dependency upgrades
- Refreshed the lock to the latest compatible versions (`uv lock --upgrade`, all extras synced). Notably: `openai` 2.40.0 -> 2.41.1, `pytest` 9.0.3 -> 9.1.0, `ruff` 0.15.15 -> 0.15.17, `ty` 0.0.42 -> 0.0.49, `cryptography` 48.0.0 -> 49.0.0, `typer` 0.26.5 -> 0.26.7, `starlette` 1.2.1 -> 1.3.1, `uvicorn` 0.48.0 -> 0.49.0, plus minor transitive bumps. Full suite, ruff, and ty all pass on the upgraded set.

## [0.14.0] - 2026-06-02

### Added
- **Multi-pattern `search_text`.** `query` now accepts a single string or a list of strings searched in one call. List searches tag each match with the `pattern` that produced it and dedupe by `(page, start, end)` (first pattern wins), with `max_results` as a global cap across patterns. The MCP and Agent SDK tool schemas accept a string or an array of strings. Single-string behavior is byte-identical to before.
- **ToC breadcrumb on every search hit.** Each `search_text` match is enriched with the `breadcrumb` of the section whose page range contains the match, so agents can disambiguate hits without a separate ToC lookup. Resolved via the new `find_breadcrumb_for_page()` over the typed `TocNode` tree, once per distinct page per call (deepest covering section wins; on equal-depth overlapping siblings the first in document order wins).
- **Position header on `get_section_text`.** Output now opens with a `=== Pages X-Y of N ===` (or `=== Page X of N ===` for a single page) header so the agent knows its position in the document and how much remains.

### Changed
- **`DatasheetArtifacts` retains the typed `TocNode` tree** (new `nodes` field). Breadcrumb resolution walks `TocNode` attributes instead of reaching into the serialized `json_data["toc"]` dicts, so the lookup is type-checked by `ty` and fails loudly on schema drift rather than silently dropping (or mis-attributing) breadcrumbs. The `.json` artifact is unchanged; the tree is in-memory only. New `TextSearchMatch` keys (`pattern`, `breadcrumb`) are `NotRequired`, so existing consumers are unaffected.
- **Tool descriptions adopt a "what vs. where" framing.** `search_text` is for when you know *what* to look for; `get_section_text` is for when you know *where* to read. Both the MCP and Agent SDK descriptions document the new multi-pattern, breadcrumb, and position-header behavior.
- **Documentation corrected.** The README and architecture doc referenced `get_toc`/`get_page_text` tools that do not exist; the tool surface (`build_datasheet`, `get_section_text`, `search_text`, `inspect_page`, `extract_table_markdown`) and the new behaviors are now documented accurately.

### Dependency upgrades
- Refreshed the lock with all extras (`llm`, `layout`, `mcp`) installed. `openai` 2.38.0 -> 2.40.0, `ty` 0.0.40 -> 0.0.42, `typer` 0.26.4 -> 0.26.5, `python-multipart` 0.0.29 -> 0.0.30, `virtualenv` 21.4.1 -> 21.4.2.

## [0.13.0] - 2026-05-15

### Added
- **`breadcrumb` field on every ToC node.** Pre-computed full ancestry path joined by `" > "` (e.g. `"5 Electrical Characteristics > 5.1 Absolute Maximum Ratings > 5.1.1 Junction Temperature"`). Computed in `assign_breadcrumbs()` and wired into `build_tree()`, so every code path -- including the LLM ToC fallback -- gets breadcrumbs without extra calls. Verified at 100% coverage on Infineon (66/66 nodes), TI (45/45), and NXP (108/108) live datasheets. Omitted from JSON when empty (e.g. legacy code constructing bare `TocNode` instances).
- **`boilerplate_category` field on ToC nodes.** New `core/boilerplate.py` module classifies titles into one of six categories -- `legal`, `ordering`, `revision`, `contact`, `toc`, `glossary` -- via title-only regex matching (no LLM, no text scanning). Title normalization strips leading section numbering (`12.3.4`, `Appendix A:`, `Chapter 3 `) and trailing punctuation before pattern matching, so `"12 Revision History"`, `"Appendix A: Ordering Information"`, and `"REVISION HISTORY"` all classify correctly. Substantive sections that merely mention boilerplate keywords (e.g. `"Trademark Licensing Strategy"`, `"Order of Operations"`, `"Glossary of Register Names"`) intentionally do not match. Bare ambiguous words (`"Information"`, `"Notice"`, `"Liability"`) require an explicit qualifier (`legal`, `important`, `product`) to match, since the bare forms are common substantive titles. Classification rule: a node's own classification wins; a node with no own classification inherits its parent's category (so an unlabelled "Rev 1.2 changes" subsection under "Revision History" inherits `revision`, but a substantive "Electrical Characteristics" subsection nested under a misclassified parent keeps its empty classification). English-only by design. Empty when no match -- omitted from JSON in that case.

### Changed
- `flag_boilerplate` is invoked inside `build_tree` alongside `assign_node_ids` and `assign_breadcrumbs`, so every code path that produces a tree -- happy path, LLM ToC fallback, future variants -- gets the classification for free without separate wiring.

### Dependency upgrades
- `uv-pre-commit` 0.11.13 -> 0.11.14, `ruff-pre-commit` v0.15.12 -> v0.15.13, plus minor transitive bumps (`ruff` 0.15.12 -> 0.15.13, `uvicorn` 0.46.0 -> 0.47.0, `sse-starlette` 3.4.3 -> 3.4.4, `idna` 3.14 -> 3.15, `virtualenv` 21.3.1 -> 21.3.3, `python-discovery` 1.3.0 -> 1.3.1).

## [0.12.0] - 2026-05-12

### Added
- **`detail` argument on `inspect_page`** - New `Literal["low", "medium", "high"]` parameter selects a vision-token-cost tier without the caller needing to know the underlying dpi. The tiers map to 75 / 100 / 150 dpi, producing roughly 650 / 1150 / 2580 input tokens per US-letter page on the Anthropic `(W*H)/750` formula. Available on `datasheetindex.tools.vision.inspect_page`, `DatasheetTools.inspect_page`, the `create_datasheet_tools_server` MCP tool, and the FastMCP `inspect_page_tool` handler. The MCP tool schema declares the enum so clients can validate before dispatch.

### Changed
- **Agent-surface wrappers default to `detail="medium"` (~1150 vision tokens/page) instead of 150 dpi.** Long agent loops -- the common case -- now pay roughly half the input-token cost per page without a visible drop in fidelity for body text and table cells. Callers that need footnote/subscript/dense-schematic resolution pass `detail="high"` (or `dpi=150` explicitly). The library primitive `datasheetindex.tools.vision.inspect_page` keeps its `detail="high"` default for backward compatibility with direct callers; only the agent-facing wrappers shifted.
- **`dpi` argument is now `int | None`** on every layer. Passing `dpi` still wins over `detail` when both are supplied (power-user override); passing neither falls back to the layer's `detail` default. `dpi=150` continues to produce identical bytes to the pre-0.12 default render (verified by `test_detail_high_matches_legacy_dpi_150`).

### Fixed
- **Invalid `detail` values are now rejected even when `dpi` is supplied.** Previously the membership check ran only inside the `if dpi is None:` branch, so a typo like `detail="hi", dpi=150` was silently accepted and would later erupt as a confusing `ValueError` the moment a caller dropped the `dpi` override. Validation is now unconditional. Test added: `tests/test_vision.py::test_unknown_detail_raises_even_with_explicit_dpi`.
- **`DatasheetTools.inspect_page` drops `# type: ignore[arg-type]`.** The wrapper now declares `detail: Detail` instead of `detail: str` and re-exports the `Detail` literal from `datasheetindex.tools.vision`, so static checkers see the constraint at the wrapper boundary.
- **`tests/test_cli.py::_CapturingIndex.build` matches `_FakeIndex.build`'s signature** so `ty check` reports a clean tree. (Pre-existing Liskov violation; surfaced while fixing the new diagnostics.)

### Dependency upgrades
- `uv-pre-commit` 0.11.8 -> 0.11.13.
- `ty` 0.0.34 -> 0.0.35, `mcp` 1.27.0 -> 1.27.1, `openai` 2.33.0 -> 2.36.0, `pydantic` 2.13.3 -> 2.13.4, `onnxruntime` 1.25.1 -> 1.26.0, `cryptography` 47.0.0 -> 48.0.0, plus minor transitive bumps.

## [0.11.1] - 2026-05-04

### Fixed
- **`output_dir` default is now safe in read-only container environments** - `DatasheetIndex.build()`, `DatasheetTools.build_datasheet`, and the MCP server entry points previously defaulted `output_dir` to `"output"` (a relative path), which fails on a read-only container root when no explicit path is provided. A new `resolve_default_output_dir()` function now handles the resolution: it honours `$DATASHEETINDEX_OUTPUT_DIR` if set, and falls back to `<tempdir>/datasheetindex-<uid>` (UID-namespaced for multi-tenant safety). The CLI and batch entry points still pass `"output"` explicitly to preserve the dev/interactive UX.

## [0.11.0] - 2026-04-09

### Added
- **Column-aware text extraction** - Text extraction now uses `page.get_text("blocks")` with block-level column detection instead of `page.get_text(sort=True)`. Two-column datasheet layouts (common in TI, NXP, STMicro) are read left column first, then right column, producing coherent prose instead of interleaved lines. Single-column datasheets are unaffected. Column detection uses conservative thresholds (block width, height, gutter gap, gutter consistency) to avoid false positives on table cells and diagram labels.
- **Column-aware preamble extraction** - The preamble (pages 1-2 raw text for agent orientation) now also uses column-aware extraction, so two-column cover pages produce readable output.

## [0.10.7] - 2026-04-01

### Fixed
- **`get_artifact_manifest` now returns the ToC list, not the full JSON blob** - The `toc` key was being set to `artifacts.json_data` (the entire document dict) instead of `artifacts.json_data.get("toc")`. Agents calling `get_artifact_manifest` now receive the correct hierarchical ToC list.
- **`extract_table_markdown` JSON Schema is now a valid MCP schema object** - The tool's parameter schema was a bare `{"page": int}` dict; it is now a proper JSON Schema object with `"type": "object"`, `"properties"`, and `"required"`, matching all other tools in the registry.
- **Temp file cleaned up on `KeyboardInterrupt` and other non-Exception signals** - `_download_pdf` now has a `BaseException` handler so the temp file is removed even if the caller interrupts the download mid-stream.

### Changed
- **`_iter_page_text` LRU cache reduced from 16 to 4** - Shrinks memory footprint; large text strings held in the cache are now evicted sooner.
- **`_has_env` fixture consolidated into `conftest.py`** - The duplicate fixture that was copy-pasted across `test_llm_client.py`, `test_summarizer.py`, and `test_toc_fallback.py` now lives in a single shared location. Unused `importlib` and `os` imports removed from the individual test files.
- **Test function names corrected** - Three test functions in `test_summarizer.py` were missing the underscore separator (`testextract_section_text` etc.) and were not collected by pytest; renamed to `test_extract_section_text` and variants.
- **Dependency upgrades** - `uv-pre-commit` bumped from 0.10.9 to 0.11.2; `ruff-pre-commit` bumped from v0.15.5 to v0.15.8.

## [0.10.6] - 2026-03-19

### Changed
- **MCP tool schemas use proper JSON Schema objects** - All four MCP tools (`build_datasheet`, `get_section_text`, `search_text`, `inspect_page`) now declare their parameters as JSON Schema objects with `"type": "object"`, `"properties"`, and `"required"` instead of bare Python-type dicts. This allows MCP clients to validate inputs before calling the tools.
- **Page parameters enforce `minimum: 1`** - All page-related integer parameters (`start_page`, `end_page`, `page`) now carry a `"minimum": 1` constraint in their schema, matching the documented 1-indexed page convention.
- **`search_text` schema marks only `query` as required** - The `page`, `case_sensitive`, and `max_results` parameters are now correctly treated as optional, with the description updated to note that omitting `page` searches all pages.

## [0.10.5] - 2026-03-13

### Changed
- **`build_datasheet` tool descriptions warn against unnecessary `include_summaries` use** - Both the MCP server and Agent SDK registry now explicitly advise agents to leave `include_summaries` as False unless the user explicitly requests it, since summaries make one LLM call per ToC section and are slow and expensive.
- **`build_datasheet` tool descriptions guide model selection** - Agents are now directed to use only models available on the LiteLLM gateway (gpt-4.1, gpt-5-mini, gpt-5-nano, gpt-4.1-nano, gpt-4o-mini, gpt-5, gpt-5.1, gpt-5.2) instead of inventing or guessing model names.

## [0.10.4] - 2026-03-12

### Fixed
- **Summaries no longer run when `include_summaries=False`** - The build logic was using `include_summaries or toc_quality.recommend_summaries`, which silently triggered LLM summarization even when the caller explicitly passed `include_summaries=False`. The condition is now `include_summaries` only, so summaries run only when explicitly requested.

### Changed
- **Build stage timing logs** - `DatasheetIndex.build()` now logs elapsed time at each major stage (PDF open, text extraction, table counting, ToC quality assessment, LLM fallback, LLM summaries, and total) at `INFO` level for performance diagnostics.

## [0.10.3] - 2026-03-12

### Fixed
- **Parallel table counting now active under MCP and Agent SDK** - Removed the `sys.stdout.isatty()` guard that was disabling multiprocessing whenever stdout was a pipe. Worker subprocesses already redirect their stdin/stdout to devnull via `_subprocess_init`, so parallel scanning was always safe. This restores the ~3x speedup on large PDFs when the library is called from an MCP server or Agent SDK host.
- **Increased LLM retry robustness** - Retry attempts raised from 3 to 5, base delay from 2s to 4s, and max delay from 30s to 60s to better absorb rate-limit bursts on long PDF builds.
- **Inter-call delay for LLM summarization** - A 0.5s pause is now inserted between consecutive section summarization requests to reduce the chance of hitting rate limits when summarizing datasheets with many sections.

## [0.10.0] - 2026-03-12

### Changed
- **`build_datasheet` now returns the full enriched ToC** - The artifact manifest returned by `build_datasheet` now includes the complete ToC JSON alongside source info, page count, and quality score. Agents no longer need a separate call to retrieve the ToC after building.
- **`get_toc` and `get_artifact_manifest` tools removed** - Both standalone tools have been retired. Their functionality is now covered by `build_datasheet` in a single call. The tool surface shrinks from 7 to 5 tools: `build_datasheet`, `get_section_text`, `search_text`, `inspect_page`, and `extract_table_markdown`.

## [0.9.0] - 2026-03-12

### Added
- **SSL fallback for PDF downloads** - URL downloads now retry without certificate verification when the server returns an `SSLCertVerificationError`. Covers semiconductor vendor sites (e.g. mxic.com.tw) that use self-signed or improperly chained certificates. Secure path is always tried first.
- **LLM retry with exponential backoff** - LLM API calls now retry automatically on 429 and 5xx responses, with delays of 2s and 4s (capped at 30s), before propagating the error.
- **Inter-chunk delay in ToC fallback** - A 1-second pause between consecutive LLM chunk calls prevents rate-limit bursting when generating a ToC from long PDFs.
- **pymupdf4llm ONNX model preloading** - The MCP server now loads the layout model at startup so the first `extract_table_markdown` call does not stall for ~2s during model initialization.

### Changed
- **`build_datasheet` and `extract_table_markdown` MCP tools are now async** - Both tools run their blocking work in a thread via `asyncio.to_thread`, preventing event loop stalls that could cause MCP client timeouts on large PDFs.
- **LLM ToC fallback failure is now non-fatal** - If the LLM fallback raises during `build()`, the original (possibly poor-quality) ToC is kept and a warning is logged instead of propagating the exception.

## [0.8.0] - 2026-03-11

### Added
- **`extract_table_markdown` tool** - Re-extracts a single page as layout-aware Markdown with proper `|`-delimited table rows using `pymupdf4llm`. Cheaper than `inspect_page` (text tokens vs vision tokens) and useful when `get_section_text` returns garbled whitespace-aligned tables. Available in both the Agent SDK server and the local MCP server.
- **`[layout]` optional extra** - New `pymupdf4llm>=1.27.0` dependency group that enables the `extract_table_markdown` tool. Install with `uv sync --extra layout`.
- **Parallel table counting** - `enrich_with_table_counts` now spawns a `ProcessPoolExecutor` to scan pages concurrently when a `pdf_path` is available. Cuts build time from ~30s to ~11s on a 122-page PDF. Falls back to sequential scanning automatically if multiprocessing fails or the path is unavailable.

### Changed
- **`create_local_mcp_server` no longer requires a PDF at startup** - The server starts without a bound document. Agents call `build_datasheet` with a `pdf_source` argument to load a document; calling it again with a different source switches documents without restarting the server.
- **`create_datasheet_tools_server` no longer requires a PDF at startup** - Same dynamic binding behaviour as the MCP server: pass `pdf_source` to `build_datasheet` at call time.
- **`build_datasheet` tool accepts `pdf_source` parameter** - Both the Agent SDK and MCP server variants of `build_datasheet` now take an explicit `pdf_source` (local path or URL) instead of reading it from a constructor argument.

## [0.7.0] - 2026-03-11

### Added
- **`get_artifact_manifest` tool** - Exposed as a standalone MCP tool and agent SDK tool so agents can check build status and document scope without re-reading the full ToC.
- **`get_section_text` replaces `get_page_text`** - Reads a page range (inclusive, 1-indexed) in one call and returns text with `--- PAGE N ---` markers for agent orientation. Accepts `start_page`/`end_page` matching ToC node fields directly.

### Changed
- **`create_datasheet_tools_server` rewritten to Agent SDK conventions** - Replaced the `Tool`/`ToolServer` pattern with `@tool` + `create_sdk_mcp_server`, matching the current Claude Agent SDK API. All six tools are now async and return structured `content`/`is_error` response envelopes.
- **Workflow-oriented tool descriptions** - All MCP and agent SDK tool descriptions updated to guide agents through the intended workflow: build first, plan with ToC, read sections, search, then inspect visually.
- **`DatasheetTools.get_page_text` removed** - Replaced by `get_section_text(start_page, end_page)` with stricter range validation and page-marker output.

## [0.6.0] - 2026-03-11

### Added
- **Local MCP server support** - Added the optional `mcp` extra and `datasheetindex-mcp-server` console command so a bound datasheet can be exposed over stdio or HTTP for direct MCP client testing.
- **Expanded MCP tool surface** - MCP integrations can now build datasheet artifacts, read the enriched ToC, fetch per-page text, search extracted text, and render pages for visual inspection.

### Changed
- **Artifact-aware tool workflows** - `DatasheetTools` now caches built artifacts and exposes `build_datasheet()`, `get_toc()`, `get_page_text()`, and `search_text()` for local and in-process MCP usage.
- **Faster broad text search** - `search_text()` now reuses cached page and token search structures with staged fallback logic so broad datasheet queries return much faster.

### Fixed
- **Wrapped and interleaved text matching** - Text search now keeps finding parameters when phrases wrap across lines or table values interrupt the label text.
- **Optional LLM test guards** - LLM-related tests now skip cleanly when optional client dependencies are not installed.

## [0.5.1] - 2026-03-10

### Added
- **Explicit test markers** - Added `real_pdf` and `integration` pytest markers so slower fixture-backed and external-integration tests are clearly labeled and easier to include or exclude.

### Changed
- **Faster pre-commit test selection** - The pre-commit pytest hook now skips slow tests by marker instead of by test name, making the fast local validation path more reliable.
- **CLI and architecture guidance** - Updated the README, architecture guide, and CLI help text to match the current auto-fallback LLM behavior, optional MCP handoff dependency, and batch output naming behavior.

### Fixed
- **Batch output collisions** - Batch builds now keep output filenames unique when multiple input PDFs would otherwise write the same stem.
- **LLM client cleanup** - Internally created LLM HTTP clients are now closed explicitly after use to avoid leaking owned resources.
- **Optional dependency handling in tests** - LLM-related tests and code paths now import optional dependencies more defensively so missing extras fail gracefully instead of during module import.

## [0.5.0] - 2026-03-06

### Added
- **MCP server handoff API** - Added public `create_datasheet_tools_server(...)`
  exports from both `datasheetindex` and `datasheetindex.tools` so consuming
  agents can mount the datasheet inspection server directly.

### Changed
- **Agent handoff documentation** - Updated the README and architecture guide to
  show the concrete MCP/tool-server wiring pattern using built artifacts and a
  bound datasheet tool server.
- **Tool server messaging** - Clarified that the registry factory returns the
  concrete MCP/tool server object and documented the optional
  `claude-agent-sdk` install path.

## [0.4.0] - 2026-03-03

### Added
- **LLM client runtime controls** - Added environment-driven timeout and retry settings
  (`LITELLM_TIMEOUT_SECONDS`, `LITELLM_MAX_RETRIES`) and explicit TLS verification
  control (`LITELLM_TLS_VERIFY`) for safer and more configurable endpoint usage.
- **URL body signature validation** - URL downloads now validate PDF file signatures
  before indexing, preventing HTML or non-PDF payloads from being treated as datasheets.

### Changed
- **Architecture docs key naming** - Updated architecture examples and pseudocode to use
  `source` and `toc` keys, matching the actual JSON output schema.
- **Pre-commit test selection** - Tightened pytest hook selection to exclude slower
  integration/real-PDF tests during pre-commit runs for faster local feedback.

### Fixed
- **Regression coverage for hardening paths** - Expanded test coverage for URL download
  validation and LLM client environment parsing to catch invalid timeout/retry settings
  and non-PDF payload handling.

## [0.3.0] - 2026-02-17

### Added
- **URL source support** - `DatasheetIndex` and `DatasheetTools` now accept `http(s)` URLs
  in addition to local file paths. PDFs are downloaded to a temp file and cleaned up on close.
- **CLI** - `datasheetindex build <path-or-url>` command with `--output-dir`, `--model`,
  and `--include-summaries` options. Registered as a console script entry point.
- **Auto LLM fallback** - When ToC quality is low and no `llm_callable` is provided,
  `build()` automatically attempts to create a default LLM client (`gpt-4.1`) if
  credentials are available. Falls back gracefully if they are not.
- **ToC entry validation** - `validate_toc_entry()` checks entry shape, level >= 1,
  and start_page >= 1 with clear error messages. Used by both native and LLM-fallback
  tree builders.
- **Region validation in `inspect_page`** - Rejects unknown keys, out-of-bounds values
  (must be 0.0-1.0), and inverted ranges (top >= bottom, left >= right).
- **Context manager protocol** - Both `DatasheetIndex` and `DatasheetTools` support
  `with` statements for automatic resource cleanup.
- **Download safety** - SSRF protection (validates final URL after redirects), 100 MB
  size limit, and temp file cleanup in all error paths.

### Fixed
- **End-page clamping** - Last child nodes in malformed ToCs no longer get
  `end_page < start_page` when the child starts after the parent's inferred end.
- **Missing re-enrichment after LLM fallback** - Continued tables, footnote markers,
  and cross-references are now applied to LLM-regenerated ToC nodes (previously only
  table counts were re-enriched).
- **Console script exit code** - The `datasheetindex` entry point now correctly
  propagates non-zero exit codes via `SystemExit`.

### Changed
- **`DatasheetTools` internals** - Now delegates to `DatasheetIndex` rather than
  managing its own `pymupdf.Document`, inheriting URL support and temp file handling.
- **`toc_fallback.py`** - Eliminated duplicated tree builder; now calls `build_tree()`
  from `structure.py` directly.
- **Public API naming** - Renamed `_validate_toc_entry`, `_compute_end_pages`, and
  `_assign_node_ids` to drop the underscore prefix since they are used across modules.
- **Exception handling** - `_try_create_default_llm_client` now catches only
  `(ImportError, ValueError, OSError)` instead of bare `Exception`.
- **Filename sanitization** - Output filenames are truncated to 200 characters to stay
  within OS path length limits.

## [0.2.0] - 2025-07-20

### Added
- Phase 4 refinement features: multi-page table detection (`continued_tables`),
  footnote marker detection (`footnote_markers`), cross-reference detection
  (`cross_references`), and batch processing.
- LLM fallback ToC generation for PDFs with missing or poor native ToC.
- Optional LLM-powered section summaries gated by ToC quality score.
- ToC quality assessment with scoring and summary recommendations.
- Preamble extraction (pages 1-2 raw text) for agent orientation.

## [0.1.0] - 2025-07-15

### Added
- Initial project structure with uv, pre-commit, and module scaffolding.
- Core ToC extraction from PyMuPDF `get_toc()` with hierarchical tree building.
- Page-matched text file generation with `--- PAGE N ---` markers.
- `inspect_page` tool for visual page rendering with region cropping.
- Table count enrichment per ToC node.
- `DatasheetTools` registry for Agent SDK integration.

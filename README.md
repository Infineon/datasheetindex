<a href="https://www.infineon.com">
<img src="./assets/images/Logo.svg" align="right" alt="Infineon logo">
</a>

# datasheetindex

Agent-first parameter extraction from technical datasheets.

## Contents

- [What it does](#what-it-does) · [Philosophy](#philosophy) · [Supported products](#supported-products)
- [Token economy](#token-economy) · [Benchmark](#benchmark) · [Links](#links)
- **Getting started** — [Setup](#setup) · [Development](#development) · [Input sources](#input-sources)
- **Using it from an agent** — [Hand the MCP server to an agent](#hand-the-mcp-server-to-an-agent) · [Realize the tools without the Claude Agent SDK](#realize-the-tools-without-the-claude-agent-sdk) · [Run a local MCP server](#run-a-local-mcp-server) · [Find documents in a library](#find-documents-in-a-library)
- **What the artifacts tell an agent** — [Datasheets without a ToC](#datasheets-without-a-toc) · [Knowing where the ToC came from](#knowing-where-the-toc-came-from) · [Asking for a better ToC](#asking-for-a-better-toc) · [Datasheets that cover a product family](#datasheets-that-cover-a-product-family) · [Figure indexing and captions](#figure-indexing-and-captions)
- **Reference** — [Python API](#python-api) · [CLI](#cli) · [Project structure](#project-structure) · [License](#license)

Design rationale — the measurements behind each decision, and the approaches
rejected on them — lives in
[`docs/datasheetindex_architecture.md`](./docs/datasheetindex_architecture.md).

## What it does

`datasheetindex` is meant to be handed to an external agent in two parts:

1. **Enriched ToC JSON** - Hierarchical section tree with page ranges, table hints, pre-computed breadcrumbs, boilerplate flags (revision history, disclaimers, package drawings, etc.), a page-marked preamble (pages 1-2 raw text, with per-page signals in `preamble_pages`) for agent orientation, and a `figures` array indexing every raster image placement and text-layer figure caption (see "Figure indexing and captions" below)
2. **Page-matched text file** - Full document text with `--- PAGE N ---` markers aligned to the JSON, with column-aware reading order for two-column layouts (running headers and footers are omitted; set `DATASHEETINDEX_FURNITURE=0` to keep them)

All page numbers are **1-indexed** across the JSON, the text file markers, and
`inspect_page(page=...)`.

The library also exposes `create_datasheet_tools_server()`, which packages
artifact-building, ToC/text access, text search, `inspect_page`, and
`extract_table_markdown` as the MCP/tool-server surface the agent can mount. The server starts without a bound PDF; the agent loads one at runtime by
calling the `build_datasheet` tool with a `pdf_source`.

## Philosophy

The library doesn't extract parameters. The agent does. All intelligence lives in the agent; the library provides the best possible starting context and the right tools for edge cases.

## Supported products

`datasheetindex` is product-agnostic: it works with any PDF datasheet, including
the full [Infineon product portfolio](https://www.infineon.com/cms/en/product/)
(for example
[microcontrollers](https://www.infineon.com/cms/en/product/microcontroller/),
power, sensors, and connectivity devices). It has no dependency on a specific
product line or family.

## Token economy

The library's premise is that answering a question about a datasheet does not
require the datasheet in context: you need the map `build_datasheet` returns,
and the one section you then read. `scripts/token_economy.py` measures that
against the [25-document corpus](./docs/corpus.md) -- no model, no network, no
credentials. Full results, per document, are in
[`docs/token-economy.md`](./docs/token-economy.md).

| Median across the corpus | |
|---|---|
| Whole document in context | 33,973 tokens |
| First answer (map + one section) | 3,064 tokens |
| Every further answer about the same part | 777 tokens |
| First answer vs. the document | **10.6x** cheaper |
| Further answer vs. the document | **45x** cheaper |
| Build | ~6s cold, 0.02s warm (cached artifact) |

Each ratio is the **median of the per-document ratios**, so it is deliberately
not the quotient of the two token medians above: every document is priced on
its own and the ratios are then summarised. Build timings exclude figure
captioning, which `build_datasheet` enables by default -- it is one VLM call
per figure, and timing it would measure an LLM gateway rather than this
library. The token counts are deterministic and reproduce exactly; the build
timing is one machine's and moves by tens of percent with load, so read it as
an order of magnitude and a cold/warm ratio.

**The two ratios are different claims, and the first one is the weaker.** The
first answer pays for the enriched ToC as well as the section, and on a large
document that map is most of the cost -- for the 322-page PIC16F887 it is 27K
of a 28K-token first answer, though only 15% of the document. The compounding is in the second row: the
map is paid once, so the tenth question about a part costs a section alone.
That is 39x on a 31-page datasheet and 518x on a 784-page reference manual,
which is the shape to expect -- the bigger the document, the more there is not
to read.

Four things this does **not** say. The baseline is the extracted text, so it
*understates* what attaching the PDF costs, since the pages arrive as images
too. Nothing here measures whether the answer is right -- a cheap wrong answer
is worth nothing, and that is what [`benchmark/`](#benchmark) is for. One
document of the 25 is unpriced rather than counted as a win: a 5-page diode
datasheet with no usable ToC, where an agent falls back to `search_text` and
this measurement does not follow it.

And the table is **not independently reproducible to the byte**. The corpus is
vendor PDFs we cannot redistribute, and as of 2026-09-08 six of the 24 fetchable
documents -- all Texas Instruments -- have been reissued since our copies were
captured. `docs/corpus.md` marks them, and does not refresh their checksums:
those identify the documents these numbers were measured against, so a copy
fetched today is a different document and may legitimately price differently.
A re-run should land in the same place; it will not land on the same digits.

**Fewer tokens read is not fewer tokens billed, with a mid-size model.** An
agent re-sends its conversation on every turn. With Qwen 3.8 27B on a
33-question A/B (3 repeats), putting the whole text artifact in the prompt
matched the five-tool loop on documents that fit its context -- 90 vs 85 of
99 runs, the loop losing five to turn and image limits -- and used fewer
prompt tokens summed over turns (55K vs 65K) in a fifteenth of the time. The
tools pay off on documents too long for the context, and with frontier
models, which take fewer turns: on the same questions Sonnet 5.5 averaged
about three tool calls and 35K prompt tokens and answered 108 of 108 runs
correctly. Smaller models were not measured here; an [external
study](https://aclanthology.org/2026.emnlp-industry.141.pdf) reports
the agent loop falling behind whole-document input below about 27B
parameters.

## Benchmark

[`benchmark/`](./benchmark/) holds the chamber-grounded benchmark that
accompanies our EMNLP 2026 Industry Track paper
([arXiv:2608.28439](https://arxiv.org/abs/2608.28439)): the grading surface, the
archived model outputs behind every published number, and the analyses that
turn one into the other. It grades an extraction agent on two axes -- whether
it reported what the datasheet says, and whether that claim is physically true
as measured in a [Causal Chamber](https://causalchamber.org).

The two dispatch-level detector rules it ships are predicates over *this*
library's tool surface, which is why the benchmark lives here. They catch a
failure fidelity scoring cannot see: an agent that answers correctly without
ever opening the document.

It ships in two tiers. The first is fully offline: the grading surface, the
archive, and the analyses reproduce every published number with no model
client installed and no credentials. The second is the live agent harness
that produced the archive -- all three model arms, driven through a gateway
you supply, with a reference configuration and a per-artifact manifest saying
which script wrote each archived file.

It is a separate project under this repository, not part of the library. A
plain `uv sync` at the root installs none of it, and the published wheel
contains none of it. See [`benchmark/README.md`](./benchmark/README.md).

## Links

- [Infineon Developer Community](https://community.infineon.com/) - forums and
  knowledge base
- [Infineon Developer Center](https://softwaretools.infineon.com/) - tools and
  software packages
- [How to contribute](./CONTRIBUTING.md)
- [Code of Conduct](./CODE_OF_CONDUCT.md)
- [Support](./SUPPORT.md)
- [License](./LICENSE)

## Setup

```bash
uv sync
uv run pre-commit install
```

### Supported platforms

Python 3.13 or later, on a platform that both PyMuPDF 2.x and onnxruntime
publish wheels for. Since 0.41.0 `pymupdf` bundles its ONNX layout engine and
requires `onnxruntime`, which has no source distribution, so a platform without
a wheel for either cannot install this package at all:

| platform | 0.41.0 and later |
|---|---|
| Linux x86_64 / aarch64, glibc 2.28 or later | supported |
| Windows x64 | supported |
| macOS on Apple Silicon (onnxruntime's wheels need macOS 14 or later) | supported |
| macOS on Intel | **not supported** |
| Alpine and other musl Linux | **not supported** |
| Linux with glibc older than 2.28 (e.g. RHEL/CentOS 7) | **not supported** |
| Windows ARM64, 32-bit Windows | **not supported** |

0.40.0 (PyMuPDF 1.28) is the last release that installs on the unsupported
rows. They come back if PyMuPDF and onnxruntime publish wheels for them.

Optional integrations:

```bash
# LLM fallback / summaries (`create_llm_client`, `--model`, and automatic
# low-quality ToC fallback when credentials are available)
uv sync --extra llm

# Local MCP server testing (`datasheetindex-mcp-server`)
uv sync --extra mcp

# MCP server handoff to a consuming agent (`create_datasheet_tools_server`)
uv pip install claude-agent-sdk
```

For LLM-backed ToC fallback, summaries and figure captions, these are the only
settings most deployments need (see `.env.example`):

| variable | sets | default |
|---|---|---|
| `LITELLM_BASE_URL` | the gateway URL | required |
| `LITELLM_MASTER_KEY` | your gateway key | required |
| `DATASHEETINDEX_MODEL` | model for summaries and the ToC fallback | `qwen3.8-27b` |
| `DATASHEETINDEX_VISION_MODEL` | model for figure captions only | follows the text model |
| `LITELLM_TLS_VERIFY` | gateway certificate verification | on |

The model names are settings because which models a gateway serves is a
property of your deployment rather than of this library.

`build_datasheet`'s `model` argument overrides `DATASHEETINDEX_MODEL` for one
call; the vision model is deployment-level only, and deliberately not a tool
argument -- an agent has no way to know what a given gateway serves.
The built-in Qwen name is a gateway alias, not a universally available endpoint.
Deployments that do not serve `qwen3.8-27b` must explicitly name an available
model with `DATASHEETINDEX_MODEL`. Unless separately overridden, captions use
that same model and require image-input support.

TLS verification is **on** by default. `LITELLM_TLS_VERIFY=false` (also `0`,
`no`, `off`) turns it off, for a gateway whose certificate the local trust store
cannot accept -- an internal CA missing from the image, or a self-signed cert on
localhost. Adding that CA to the trust store is the better fix: `LITELLM_MASTER_KEY`
travels on this channel. A certificate that fails verification raises
`LlmTlsVerificationError` (exported from the package root) naming the gateway
and both remedies, rather than degrading to an index with no ToC entries. Figure
captioning is the exception: it still degrades, because the artifact is complete
without captions.

### Advanced: gateway compatibility

Rarely needed: these settings exist for gateways or models that need different
request parameters, and every one has a working default. All library LLM calls
use Chat Completions, including images and strict JSON schemas; there is no
automatic fallback to a different API or different model.

| variable | controls | default |
|---|---|---|
| `DATASHEETINDEX_REASONING_EFFORT` | text and structured ToC reasoning | omitted; model decides |
| `DATASHEETINDEX_VISION_REASONING_EFFORT` | caption reasoning, independently of text | omitted; model decides |
| `DATASHEETINDEX_MAX_OUTPUT_TOKENS` | text/structured output budget | no explicit limit |
| `DATASHEETINDEX_VISION_MAX_OUTPUT_TOKENS` | caption output budget | `300` |
| `DATASHEETINDEX_TOKEN_LIMIT_PARAMETER` | token-limit field sent to the gateway | `max_completion_tokens` |
| `DATASHEETINDEX_LLM_STORE` | response-storage request flag | `false` |
| `LITELLM_TIMEOUT_SECONDS` | SDK request timeout | `60` |
| `LITELLM_MAX_RETRIES` | SDK retries **after** the first attempt, for all call types | `2` |

Reasoning accepts `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, or `max`.
Only configure settings your model supports: unset/blank omits reasoning entirely,
and the library never guesses capabilities from a model alias. For models such as
GPT-6 Luna, set `DATASHEETINDEX_VISION_REASONING_EFFORT=none` to keep reasoning
from consuming the entire caption budget. Both token-limit spellings count
reasoning as well as visible output; changing the spelling does not fix that.
Budgets must be positive integers. Text reasoning is not inherited by vision,
even when both use the same model.
Plain-text responses that hit the output limit raise `LlmIncompleteResponseError`
(also exported from `datasheetindex`) rather than caching a partial summary.
Inside `build()` a failed summary does not fail the build: summaries already
written are kept, the rest are left empty, and the artifact is marked
`llm_enrichment_incomplete` (note `summaries_raised`) so it is rebuilt later.
Structured responses retain their incomplete status for ToC candidate handling;
clipped caption prefixes remain usable, as before.

For older gateways, choose `DATASHEETINDEX_TOKEN_LIMIT_PARAMETER=max_tokens`.
For gateways that reject the storage field, `DATASHEETINDEX_LLM_STORE=omit`
leaves it out; explicit `true` is also available. `store=false` does not disable
gateway logging, abuse monitoring, or all provider retention mechanisms.
Generation settings participate in artifact reuse so changing them does not
serve content generated with the old settings. Existing sidecars without these
settings rebuild once.

The OpenAI SDK alone owns HTTP retries, including backoff and Retry-After handling.
`LITELLM_MAX_RETRIES=0` now really means one HTTP attempt per invocation; text and
structured calls no longer add a second five-attempt loop around the SDK. ToC
fallback may still retry with a free-text prompt if structured extraction produces
no entries: that is a separate application operation, not an HTTP retry.

Python callers can replace the environment settings for either role and collect
immutable, payload-free completion metadata without changing the callable result:

```python
from datasheetindex.llm.client import (
    ChatRequestOptions,
    close_llm_client,
    create_llm_client,
)

events = []
client = create_llm_client(
    model="gpt-6-luna",
    text_options=ChatRequestOptions(reasoning_effort="low"),
    vision_options=ChatRequestOptions(reasoning_effort="none"),
    on_completion=events.append,
)
try:
    summary = client("Summarize in one sentence.", "The device supports SPI.")
finally:
    close_llm_client(client)
```

Each metadata event includes the operation, requested/returned model, finish
reason, elapsed seconds, optional request ID and token counts (including reasoning),
and empty/refusal flags. It contains **no document text, image, answer, or key**.
The callback fires once when the SDK returns a response, including empty/refused
responses, but not for terminal API errors. It may run on concurrent caption
threads, so use a thread-safe collector in applications. Callback exceptions are
ignored with a payload-free warning. Optional metadata fields remain `None` when
the gateway does not supply them.

`claude-agent-sdk` is only required for the SDK-flavored handoff
(`create_datasheet_tools_server`). The tool logic itself is framework-neutral --
non-SDK hosts get it via `create_datasheet_tool_defs()` with no SDK import (see
["Realize the tools without the Claude Agent SDK"](#realize-the-tools-without-the-claude-agent-sdk)).
The `mcp` extra is only required if you want to run a local stdio/HTTP MCP
server from this repository.

## Development

```bash
uv run pytest              # run tests
uv run ruff check src/     # lint
uv run ruff format src/    # format
uv run ty check            # type check
```

The pre-commit pytest hook runs the fast subset only:
`uv run pytest -q -m "not integration and not real_pdf"`. Run
`uv run pytest` for the full suite, including real-PDF and integration tests.
`uv sync --group sdk --extra llm` also enables offline contract tests against the
real OpenAI SDK and an in-memory HTTP transport (no credentials/network required),
as well as the Claude SDK adapter tests. CI's `sdk` lane runs both.

To re-measure the [token economy](#token-economy) numbers, fetch the corpus as
described in [`docs/corpus.md`](./docs/corpus.md) and run:

```bash
uv run --group bench python scripts/token_economy.py \
    --corpus <dir> --markdown docs/token-economy.md
```

`tiktoken` lives in the `bench` dependency-group rather than `dev`, so a plain
`uv sync` -- what CI and the pre-commit hook run in -- does not pull it. Note
that artifact reuse is disabled on an editable install by design, so a run from
a checkout reports no warm-build timing unless you pass
`--allow-editable-reuse`, which measures the cache path an installed consumer
takes.

## Input sources

`DatasheetIndex` and `DatasheetTools` accept either:
- a local PDF file path, or
- an `http(s)` URL pointing to a PDF datasheet.

## Hand the MCP server to an agent

```python
from datasheetindex import create_datasheet_tools_server

# The server starts WITHOUT a bound PDF and takes no arguments. The agent loads a
# document at runtime by calling the build_datasheet tool with a pdf_source (local
# path or URL) before using any other tool.
datasheet_tools_server = create_datasheet_tools_server()

# Pass datasheet_tools_server into your agent runtime's MCP server configuration.
# The exact wiring depends on the host agent framework; this server object is the
# concrete handoff point from datasheetindex to the agent.
agent = SomeAgentRuntime(
    mcp_servers={"datasheet-tools": datasheet_tools_server},
    system_prompt="...tell the agent to call build_datasheet first...",
)
```

## Realize the tools without the Claude Agent SDK

Hosts that are not on the Claude Agent SDK (pydantic-ai, plain function-calling
agents, custom MCP servers) can get the same tools as framework-neutral
definitions -- **no `claude-agent-sdk` import required** -- via
`create_datasheet_tool_defs()`:

```python
from datasheetindex import create_datasheet_tool_defs

# One call == one session. build_datasheet binds the document; the other tools
# read it. Each def is a frozen dataclass: name, description, input_schema
# (JSON Schema), and an async handler.
tool_defs = create_datasheet_tool_defs()

for d in tool_defs:
    register_with_your_host(
        name=d.name,
        description=d.description,
        input_schema=d.input_schema,
        # async (args: dict) -> {"content": [...], "is_error": bool}
        handler=d.handler,
    )

# The orientation text the stdio MCP server sends as its `instructions`.
# Other hosts, the Agent-SDK adapter included, put it in the system prompt.
from datasheetindex import DATASHEET_TOOL_INSTRUCTIONS
```

Text blocks are `{"type": "text", "text": ...}`. `inspect_page` is the only tool
returning an image block, and it spells the media type twice on purpose --
`{"type": "image", "data": ..., "mime_type": "image/png", "mimeType": "image/png"}`
-- so hosts reading either convention work unchanged. Read whichever you prefer;
both always carry the same value.

When a handler raises, the envelope is `is_error: True` with a single text block
reading `"TypeName: message"` (e.g. `"ValueError: Page 9999 out of range..."`).
Messages the handler writes itself, like `"pdf_source is required"`, are not
prefixed.

`create_datasheet_tools_server()` is a thin adapter over this factory -- it wraps
each def with the SDK `@tool` decorator -- so the two surfaces expose identical
tool names, descriptions, and schemas.

If you want direct Python access instead of an MCP server, use `DatasheetTools`
to build artifacts, search text, and call `inspect_page()` on the bound
instance.

```python
from datasheetindex import DatasheetTools

with DatasheetTools("datasheet.pdf") as tools:
    artifacts = tools.build_datasheet(output_dir="output")
    toc = artifacts.json_data["toc"]  # enriched ToC tree (with breadcrumbs)

    # Search one term, or several in a single call. Each match carries the
    # breadcrumb of the section that contains its page; list searches also tag
    # each match with the `pattern` that produced it.
    matches = tools.search_text("supply voltage")
    matches = tools.search_text(["V_DS max", "junction temperature"])

    # Read a page range; the text opens with a "=== Page X of N ===" header
    # (singular for one page, "=== Pages X-Y of N ===" for a range). A
    # "=== NOTE: ... ===" line follows if the range cuts content marked
    # continuing onto an adjacent page -- its absence is not a completeness
    # guarantee.
    section_text = tools.get_section_text(12, 13)

    image = tools.inspect_page(
        page=12,
        region={"top": 0.15, "bottom": 0.55, "left": 0.05, "right": 0.95},
    )

    # Map a located string to its bounding box(es) - returned as percentages
    # (to crop inspect_page) and PDF points (to annotate the PDF). Matching is
    # hybrid: verbatim search with a normalized fallback for dash/case/spacing
    # variation. A string occurring multiple times yields multiple results.
    hits = tools.locate_text("supply voltage", page=12)
    if hits:
        tight = tools.inspect_page(page=12, region=hits[0]["region"]["pct"])
```

The optional `region` crop uses percentages from `0.0` to `1.0`.

## Run a local MCP server

You can run the local MCP server directly from the repository. It exposes these
tools for the bound PDF source:

- `build_datasheet` - build and save the `.json` / `.txt` artifacts, and return
  the manifest: source info, total pages, ToC quality, every ToC node (title,
  page range, nonzero table count, boilerplate and continued-table flags --
  breadcrumbs, cross-references and footnote markers stay in the `.json`),
  and a bounded `figures` digest naming the pages that carry figure entries
  (see "Figure indexing and captions"). For a PDF with no usable ToC the
  manifest also carries a `hint` telling the agent to navigate by `search_text`
  instead (see "Datasheets without a ToC"). When the datasheet covers a product
  family rather than one part, the manifest also carries `multi_variant` (see
  "Datasheets that cover a product family")
- `get_section_text` - return extracted text for a page range from the latest
  build, opening with a position header (`=== Page X of N ===` for one page,
  `=== Pages X-Y of N ===` for a range) followed by zero or more
  `=== NOTE: ... ===` lines -- when the range cuts content the publisher marked
  as continuing onto an adjacent page, and when the datasheet covers a product
  family, in which case the note names the family, suggests likely per-part
  evidence, and requires an exact-part search; absence of a note is not a
  completeness guarantee
- `search_text` - find page-aware text snippets in the latest build (pass a
  single pattern or a list of patterns), even when labels wrap across lines or
  table values interrupt the phrase; each hit carries the section breadcrumb.
  On a detected family, a successful search outside strong variant evidence
  carries one top-level note that a family-level mention does not prove
  applicability to every part.
  Searches the text layer only: when it finds nothing in a document that has
  raster figures, the result carries a `note` pointing at the `figures` digest
  and `inspect_page` (see "Figure indexing and captions")
- `inspect_page` - render a page image when visual confirmation is needed
- `extract_table_markdown` - re-extract a page as layout-aware Markdown tables
  (the page's running header and footer are omitted, same as `get_section_text`
  and the page-matched text file)

Build once, then use `get_section_text`, `search_text`, `inspect_page`, and
`extract_table_markdown` together. `search_text` prefers exact matches, then
falls back to whitespace-normalized and ordered-token matching for line-wrapped
table rows.

`locate_text` is **not** among the tools. It stays a supported Python API for
coordinate grounding (see above), but an agent has no reason to call it: the box
it returns covers well under 1% of a page, so cropping `inspect_page` to it
renders a picture of the query string. An agent that wants a closer look is
better served by `inspect_page(page, detail="low")` to see the layout, then
cropping to what it observed.

The server takes no PDF argument; it starts unbound and the client loads a
document at runtime by calling `build_datasheet` with a `pdf_source`.

```bash
# stdio transport (for Claude Code or another MCP client)
uv run --extra mcp datasheetindex mcp

# then call build_datasheet(pdf_source="datasheet.pdf", output_dir="output")
# from the MCP client
```

`datasheetindex mcp` and the `datasheetindex-mcp-server` console script are two
doors to the same server and take the same options; use whichever suits you.
The subcommand exists so a package-based MCP registry entry can name a real
distribution and a real command with the same string.

You can also expose it over HTTP:

```bash
# streamable HTTP transport (useful with MCP Inspector)
uv run --extra mcp datasheetindex mcp \
  --transport streamable-http --port 8000
```

With `streamable-http`, the default MCP endpoint is
`http://127.0.0.1:8000/mcp`.

Every tool returns its result as a single JSON string in a `TextContent` block
(except `inspect_page`, which returns an image); read it with
`json.loads(result.content[0].text)`. This matches the SDK tool surface exactly.

This local server is for direct MCP testing. If you need an in-process SDK
server object inside another Python runtime, use
`create_datasheet_tools_server()` instead; it exposes the same tool surface, with
the document loaded at runtime via the `build_datasheet` tool.

### Find documents in a library

`build_datasheet` needs a PDF path the server can open. When the datasheets sit
on a network share, the agent's own shell often cannot see it (a Linux dev
container, say), so it cannot tell which PDF to load -- but the server can.
Set `DATASHEETINDEX_LIBRARY_ROOTS` and the server adds a sixth tool,
`find_documents`, which lists PDFs under those folders. Unset or blank, the
tool is not registered and the server serves exactly its five datasheet tools.

```json
{
  "servers": {
    "datasheetindex": {
      "command": "uvx",
      "args": ["--from", "datasheetindex[mcp]", "datasheetindex-mcp-server"],
      "env": {
        "DATASHEETINDEX_LIBRARY_ROOTS": "\\\\server\\share\\Datasheets;D:\\Manuals"
      }
    }
  }
}
```

- Several roots are separated like `PATH`: `;` on Windows, `:` on Linux and macOS.
  A server running under WSL (or any Linux) therefore takes `/mnt/z/...`-style
  roots: a `Z:\...` root would split at its colon. Quotes around a root and
  blank entries are tolerated. On a source checkout the variable may also be set
  in `.env`; an installed server takes it from the MCP client config's `env`
  block.
- A mapped drive (`Z:\...`) works only if the server process itself sees the
  mapping; a UNC path does not depend on that.
- Arguments: `query` (whitespace-separated terms; a document matches when its
  path below a root contains every term, case-insensitively), `limit` (default
  50, maximum 500) and `refresh` (rescan now).
- Results are path matches, not content matches: only file and folder names are
  searched, and the root itself never matches. Each result has `path`,
  `modified` (date) and `size_kb`; pass `path` to `build_datasheet` unchanged.
  The response also carries `total_matches`, `truncated` and a status per root.
- The list is cached on disk for one day (fixed), so a restarted server does not
  rescan. The server refreshes a missing or stale list in the background at
  startup, and `refresh=true` forces a rescan. An unreachable root or an
  unreadable folder is reported in the response, never raised. A PDF that
  cannot be read, or whose name is not valid UTF-8, is left out and counted in
  its root's `skipped_files`.

### Datasheets without a ToC

The enriched ToC comes from the PDF's own bookmarks, and plenty of real
datasheets ship without any -- two of the seven in our eval corpus have none,
and no printed contents page either. For those, `build_datasheet` returns
`"toc": []` with `"score": 0.0` unless the optional `[llm]` extra is installed
*and* gateway credentials are configured, which lets it reconstruct a ToC from
the page text.

Without that fallback the server still works. Only `build_datasheet`'s ToC
output degrades: `get_section_text`, `search_text`, `inspect_page`, and
`extract_table_markdown` address the document by page and raw text, and never
consult the ToC. The agent loses the section map, not the
document -- it navigates by searching instead of by planning a route, which is
how a person reads a datasheet with no bookmarks.

To make that explicit rather than leaving the agent to infer it, the manifest
carries a `hint` field whenever the returned ToC is empty:

```json
{
  "source": "current_sensor.pdf",
  "total_pages": 26,
  "toc_quality": { "score": 0.0, "entry_count": 0, ... },
  "toc_source": "none",
  "toc": [],
  "figures": { "total": 0, "raster": 0, "captioned": 0, "pages_with_figures": 0, "pages": [], "truncated": false },
  "hint": "This PDF has no usable table of contents, so there is no section map to plan from. Orient by reading pages 1-2 with get_section_text, then locate content with search_text and read around each hit with get_section_text. inspect_page renders a page as an image when the extracted text is unclear."
}
```

A document with a usable ToC has no `hint` key.

### Knowing where the ToC came from

`toc_source` sits beside `toc` in both the ToC JSON and the manifest, and is
one of:

| value | meaning |
|---|---|
| `pdf_outline` | The document's own PDF bookmarks. Page numbers are exact. |
| `llm_reconstructed` | The bookmarks were missing or too weak, and the ToC was rewritten from the body text. Every `start_page` is the model's inference from a `--- PAGE N ---` marker, so confirm a section with `search_text` before reading a range from it. |
| `none` | No ToC at all -- this is the case the `hint` above accompanies. |

`toc_quality` deliberately does not answer this. It scores the tree that came
out, not who wrote it, and a reconstruction that scores well is
indistinguishable from a good outline by score alone. The two calls for
different handling of the same `start_page`, so they are reported separately.

A rejected fallback candidate leaves the PDF's own outline in place, and
`toc_source` reports `pdf_outline` -- it names the tree you were given, not
whether the fallback ran.

### Asking for a better ToC

The quality score decides one thing only: whether to spend an LLM call
rebuilding the ToC. It is deterministic and cheap, so it can be wrong -- an
outline of `Page 1`, `Page 2`, ... covers the document perfectly while naming no
section at all. Since the manifest hands you the whole `toc`, you can see that
for yourself, and `build_datasheet(regenerate_toc=true)` acts on it: the ToC is
rewritten from the body text regardless of the score. `force_rebuild` is not the
same lever -- it re-runs the same deterministic scoring and reaches the same
decision.

It needs both the `[llm]` extra and gateway credentials, and raises if either is
missing rather than quietly returning the ToC you asked to replace. It is part
of the artifact-reuse key, so a normal build's artifacts are never *served* for a
regeneration request or the reverse. They do not coexist: there is one
`doc.json`, one `doc.txt` and one `doc.build.json` per document, so alternating
between the two rebuilds fully each time and overwrites the other's output.

Escalating is not a guarantee. The regenerated ToC is only a candidate, and the
page-coverage guard still rejects it if it covers less of the document than the
outline it would replace -- which is the tightest remaining barrier for the very
case this exists for, since a `Page 1..N` outline has `page_coverage == 1.0` and
any candidate must match it. A rejected candidate returns the same ToC with no
explanation attached; the way to detect it is `toc_source`, which stays
`pdf_outline` instead of becoming `llm_reconstructed`.

### Datasheets that cover a product family

About half of datasheets describe a family of parts, and their body text
describes the family: a features list or a peripheral section can name
something a given part does not have. The per-part answer may sit in a device
comparison, selection table, ordering table, overview, local availability note,
or ordinary ratings table. An agent that misses this answers confidently and
wrongly -- observed, and reproducible 9 times out of 9 before this existed.

The library used to make it worse: `boilerplate_category: "ordering"` marks a
section as one to *deprioritize*, even though an ordering section can carry the
per-part answer on a family datasheet. Six things now address it:

1. **The `ordering` category is suppressed** when a family is detected, and
   only that category -- single-part datasheets are unchanged. TI's compound
   chapter heading ("Mechanical, Packaging, and Orderable Information") is
   still classified `ordering` rather than `mechanical`, so the orderable
   addendum inside it is not marked skippable.
2. **`multi_variant`** appears in the ToC JSON and in `build_datasheet`'s
   manifest, present only when detected:

   ```json
   "multi_variant": { "family": "PSC3P5xD, PSC3M5xD", "rule": "wildcard" }
   ```

3. **Likely evidence sections are ranked** from the ToC: comparison, selection,
   plain ordering, then nomenclature. They are navigation leads, not claims
   that a section contains the requested value. Misleading candidates such as
   package-marking legends, migration comparisons, overview chapters (usually
   family-level text), and TI's generic package/order appendix are not
   promoted.
4. **`get_section_text` prepends a directive note** when a range may describe
   the family: do not report a per-part answer from that text alone; inspect
   the ranked leads and search for the exact part. With no reliable lead, it
   says only to search for the exact part rather than inventing a destination.
5. **`search_text` returns one conditional top-level note** when hits occur
   outside strong variant evidence. Hits for a pattern naming one family
   member (`ADS1113` on ADS111x) do not trigger it, since that search is what
   the note asks for. It is not repeated per hit and does not change the
   Python API's list return type.
6. **A standing caution** in the `build_datasheet` and `get_section_text`
   descriptions, phrased for every datasheet.

The directive form remains measured: on the original PSoC case, a descriptive
warning scored 1/10 and the explicit prohibition plus required next step scored
10/10. The generalized behavior was then tested live with only the five MCP
tools available: three runs each across Infineon, TI, Espressif, Microchip,
Vishay, and a single-part Bosch control, with **21/21 correct answers** and no
family warning on the control. This is a cross-vendor correctness check, not an
A/B claim against the previous release.

Detection reads the **title block** only -- page 1's largest-font text plus the
PDF metadata title -- at a measured precision of 1.00 and recall of 0.85. So
**the absence of `multi_variant` is not evidence that a document covers a
single part**, which is why the standing caution is unconditional.

> Why the title rather than page-1 body text (precision falls to ~0.41), why
> this is not an LLM call, and why the exclusion list is kept deliberately
> short are in
> [the architecture doc](./docs/datasheetindex_architecture.md).

### Figure indexing and captions

Alongside `toc`, the ToC JSON carries a `figures` array with one entry per
raster image placement (`kind: "raster"` -- `region` in the
`inspect_page(region=...)` coordinate contract, plus `bbox`, `pixels`,
`page_area_pct`, and the `xref` two placements of one picture share) and one
per `Figure N` mention the text layer names (`kind: "caption"`, with a string
`figure_number`). The two kinds are never merged, even on the same page.
Three sibling keys disclose what is *not* there, and all are always present so
an empty result is distinguishable from an artifact predating the feature:

| key | says |
|---|---|
| `figures_excluded` | placements dropped as decorative, and the area threshold used |
| `figure_captions_excluded` | what `max_figure_captions` dropped |
| `figure_captions_blocked` | `true` only when *every* caption attempt was permanently rejected (bad certificate, refused credentials), so "no captions" can be told from "nothing to caption" |

**Captioning.** `build_datasheet` (and `DatasheetIndex.build()`, `build_batch`)
take `caption_figures: bool = True` and `max_figure_captions: int = 20`. With a
vision-capable client, each raster region above the area threshold gets a short
VLM description, largest first, up to the cap. Placements sharing an `xref` are
one picture: it is described once, every placement receives the answer, and the
cap counts pictures rather than placements. A caption names the kind of content
and then its most identifying labels -- a table's row labels and column
headings, a plot's axes -- in under 60 words, and never transcribes values.

**Each captioned figure is one VLM call**, so raising the cap raises cost
proportionally. Without credentials captioning is a no-op and the deterministic
`figures` array is unaffected; `caption_figures=False` or
`max_figure_captions=0` restores the pre-captioning artifact exactly.

`DATASHEETINDEX_VISION_MODEL` names a model for captioning alone -- unset, it
follows the model used for summaries and the ToC fallback -- which is worth
setting when your gateway serves a cheaper vision model. **Use a non-reasoning
model or set `DATASHEETINDEX_VISION_REASONING_EFFORT=none` when supported:**
reasoning can spend the whole output budget before a caption is written.
Replies default to 300 output tokens (configurable above), and the prompt puts
identifying labels first so truncation costs
description rather than identity.

**The manifest carries a bounded digest, not the array**, so an agent learns
that raster content exists without reading a file:

```json
"figures": {
  "total": 27, "raster": 20, "captioned": 7, "pages_with_figures": 12,
  "pages": [
    { "page": 3, "figures": 2, "caption": "Figure 1. Functional block diagram" },
    { "page": 9, "figures": 1, "caption": null }
  ],
  "truncated": false
}
```

`pages` lists one row per page holding figure entries, ascending, carrying that
page's **largest-area** caption. It is capped at 40 rows -- `pages_with_figures`
is the true count and `truncated` says whether rows were dropped -- so the
manifest cannot grow without bound. A row naming a page with no raster image
almost always means a **vector-drawn figure**, which cannot be enumerated for a
region: that page rewards a full-page `inspect_page`. Full detail, including
each region's coordinates, stays in the ToC JSON at `json_path`.

This is what lets an agent tell from the manifest alone that a page rendered
entirely as a picture is worth opening: `search_text` returning nothing there
proves nothing, because there is no text to search. `search_text` says so in
its own description, and attaches a `note` naming the digest and `inspect_page`
when a search comes back empty on a document that holds raster regions.

> Why images are sent at `detail: "high"` (measured: 19 of 20 row headings
> correct versus confabulation at `"low"`, for ~9x the input tokens), why the
> digest breaks ties on document order, and the rest of the measurements behind
> these defaults are in
> [the architecture doc](./docs/datasheetindex_architecture.md#figure-indexing).

## Python API

```python
from datasheetindex import DatasheetIndex, build_batch

artifacts = DatasheetIndex("datasheet.pdf").build(output_dir="output")

batch_result = build_batch(
    ["part-a.pdf", "part-b.pdf"],
    output_dir="batch-output",
)
```

In batch mode, output filenames are suffixed as needed to keep them unique when
multiple inputs would otherwise resolve to the same stem.

## CLI

```bash
# Local file
datasheetindex build path/to/datasheet.pdf --output-dir output

# Remote URL
datasheetindex build https://example.com/datasheet.pdf --output-dir output

# With explicit LLM model for ToC fallback and summaries
datasheetindex build datasheet.pdf --model qwen3.8-27b --include-summaries

# Skip figure captioning, or raise its per-document cap (default 20)
datasheetindex build datasheet.pdf --no-caption-figures
datasheetindex build datasheet.pdf --max-figure-captions 40

# Run the local MCP server (stdio by default; needs the [mcp] extra)
datasheetindex mcp
```

By default, `datasheetindex` first uses native PDF ToC extraction. If ToC
quality is low, it automatically attempts LLM fallback with the default model
(`qwen3.8-27b`) when LLM credentials are available. Pass `--model` to choose the
LLM model explicitly; `--include-summaries` requires `--model`. Figure
captioning (see "Figure indexing and captions" above) runs by default under
the same credential rule and needs no `--model` of its own; `--no-caption-figures`
turns it off.

`datasheetindex build` needs no optional extras. `datasheetindex mcp` needs the
`[mcp]` extra and reports a single-line install hint if it is missing.

## Project structure

```
src/datasheetindex/
    core/
        structure.py       # ToC extraction + enriched tree JSON
        textfile.py        # PDF -> page-matched text file (column-aware)
        _textmatch.py      # Shared dash/token normalization + matcher
        locate.py          # locate_text: text -> bounding-box coordinates
        figures.py         # raster_regions: exact raster placements, clipped
                            #   to the page and normalized for inspect_page
        preamble.py        # Page-marked front matter + per-page signals
        variants.py        # Does this PDF cover a product family?
        quality.py         # ToC quality assessment
        annotations.py     # Footnote and cross-reference enrichment
        boilerplate.py     # Title-pattern boilerplate classification
    tools/
        vision.py          # inspect_page (page -> image)
        bound.py           # DatasheetTools (document-bound tool logic)
        defs.py            # create_datasheet_tool_defs (framework-neutral defs)
        registry.py        # Claude Agent SDK adapter (re-exports DatasheetTools)
    mcp_server.py          # Local stdio/HTTP MCP server entry point
    library.py             # find_documents: PDF listing for MCP library roots
    llm/
        client.py          # LLM client factory (free-text + structured_json + vision)
        toc_fallback.py    # LLM-based ToC generation fallback
        summarizer.py      # Optional section summaries
        figure_captions.py # VLM captioning for raster figure regions
    cli.py                 # CLI entry point
    index.py               # Main DatasheetIndex class
    models.py              # Data models

scripts/
    token_economy.py       # Token-economy measurement (see "Token economy")
```

## License

Licensed under the [MIT License](./LICENSE).

Copyright (c) 2026 Infineon Technologies AG

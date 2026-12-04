"""Tests for the MIN/TYP/MAX column NOTE on get_section_text.

Section text drops empty table cells, so a value read from it cannot be placed
in its MIN, TYP or MAX column. The note names the pages whose text carries such
a column header and sends the agent to extract_table_markdown.
"""

from datasheetindex.core.structure import minmax_header_pages
from datasheetindex.tools.bound import _column_notes


def _make_text(*page_texts: str) -> str:
    parts: list[str] = []
    for i, text in enumerate(page_texts, start=1):
        parts.append(f"--- PAGE {i} ---")
        parts.append(text)
    return "\n".join(parts)


# Header rows as PyMuPDF emits them: one label per line.
TI_HEADER = (
    "PARAMETER\nTEST CONDITIONS\nMIN\nTYP\nMAX\nUNIT\n"
    "IQ Quiescent current\n0.5\n0.9\nuA\n"
)
INFINEON_HEADER = "Parameter\nSymbol\nValues\nMin.\nTyp.\nMax.\nUnit\n"
MICROCHIP_HEADER = "Param\nNo.\nSym.\nCharacteristic\nMin.\nTyp\u2020\nMax.\nUnits\n"
TI_ROC_HEADER = "MIN\nNOM\nMAX\nUNIT\nVCC Supply voltage\n4.5\n5\n5.5\nV\n"


def test_ti_header_is_detected():
    assert minmax_header_pages(_make_text(TI_HEADER), 1, 1) == [1]


def test_infineon_and_microchip_headers_are_detected():
    text = _make_text(INFINEON_HEADER, MICROCHIP_HEADER)
    assert minmax_header_pages(text, 1, 2) == [1, 2]


def test_nom_counts_as_the_middle_column():
    """TI's Recommended Operating Conditions use MIN NOM MAX."""
    assert minmax_header_pages(_make_text(TI_ROC_HEADER), 1, 1) == [1]


def test_only_pages_in_the_range_with_a_header_are_named():
    text = _make_text("Features\nLow power", TI_HEADER, "Applications", TI_HEADER)
    assert minmax_header_pages(text, 1, 3) == [2]
    assert minmax_header_pages(text, 3, 4) == [4]


def test_words_that_merely_contain_the_labels_are_silent():
    prose = (
        "Minimum load current must be drawn.\n"
        "Typically the MAX232 needs a Maximum of\n"
        "two Typical capacitors.\n"
    )
    assert minmax_header_pages(_make_text(prose), 1, 1) == []


def test_labels_far_apart_are_silent():
    """MIN and MAX in unrelated places on a page are not a column header."""
    filler = "\n".join(f"line {i}" for i in range(10))
    page = f"MIN\n{filler}\nTYP\n{filler}\nMAX\n"
    assert minmax_header_pages(_make_text(page), 1, 1) == []


def test_min_max_without_a_middle_column_is_silent():
    """Absolute-maximum tables have MIN and MAX only: no blank-cell ambiguity
    between three columns, so the measured note does not apply."""
    page = "PARAMETER\nMIN\nMAX\nUNIT\nVCC Supply voltage\n-0.3\n6\nV\n"
    assert minmax_header_pages(_make_text(page), 1, 1) == []


def test_note_names_one_page_in_the_singular():
    notes = _column_notes(_make_text("intro", TI_HEADER), 1, 2)
    assert len(notes) == 1
    assert notes[0].startswith("=== NOTE: page 2 holds a table with MIN/TYP/MAX")
    assert "extract_table_markdown" in notes[0]
    assert notes[0].endswith(" ===")


def test_note_names_several_pages_in_the_plural():
    notes = _column_notes(_make_text(TI_HEADER, TI_HEADER), 1, 2)
    assert notes[0].startswith("=== NOTE: pages 1, 2 hold tables with MIN/TYP/MAX")
    assert "on each of those pages" in notes[0]


def test_appended_head_after_a_table_page_is_named():
    """get_section_text appends the top of end_page + 1 when a section starts
    partway down it. Those rows are the read's table running on, without a
    repeated header, so the note must name that page too."""
    text = _make_text(TI_HEADER, "IQ2 Standby current\n2\nuA\n7 Next Section")
    notes = _column_notes(text, 1, 1, head="IQ2 Standby current\n2\nuA")
    assert notes[0].startswith("=== NOTE: pages 1, 2 hold tables")


def test_appended_head_with_its_own_header_is_named():
    text = _make_text("Features", TI_HEADER + "7 Next Section")
    notes = _column_notes(text, 1, 1, head=TI_HEADER)
    assert notes[0].startswith("=== NOTE: page 2 holds a table")


def test_appended_head_after_a_plain_page_is_silent():
    text = _make_text("Features", "Applications\n7 Next Section" + TI_HEADER)
    # The header below the next heading is not part of the appended head.
    assert _column_notes(text, 1, 1, head="Applications") == []


def test_no_header_no_note():
    assert _column_notes(_make_text("Features", "Applications"), 1, 2) == []


def test_real_pdf_spec_table_page_gets_the_note(pdf_tle9350_path, tmp_path):
    """Infineon TLE9350BSJ page 20 is an electrical characteristics table
    printed "Min. Typ. Max."; this pins detection against real PyMuPDF output,
    which puts each label on its own line."""
    from datasheetindex.tools.bound import DatasheetTools

    with DatasheetTools(str(pdf_tle9350_path)) as tools:
        tools.build_datasheet(output_dir=str(tmp_path))
        text = tools.get_section_text(20, 20)
        cover = tools.get_section_text(1, 1)

    notes = [line for line in text.splitlines() if "MIN/TYP/MAX" in line]
    assert notes == [
        "=== NOTE: page 20 holds a table with MIN/TYP/MAX columns. This text "
        "drops empty table cells, so the column a value sits in cannot be read "
        "from it. Do NOT report a MIN, TYP or MAX value from the text below; "
        "call extract_table_markdown on that page and read the column there. ==="
    ]
    assert "MIN/TYP/MAX" not in cover

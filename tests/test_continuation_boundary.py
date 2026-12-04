"""Tests for the page-boundary continuation signal.

This is a different concept from `continued_tables` (see test_continued_tables.py):
it answers "does content continue from page N onto page N+1?" for an arbitrary
page range, rather than "which tables in this section are captioned Continued".
"""

from datasheetindex.core.structure import continuation_at_boundary


def _make_text(*page_texts: str) -> str:
    """Build a text_content string from per-page text snippets."""
    parts: list[str] = []
    for i, text in enumerate(page_texts, start=1):
        parts.append(f"--- PAGE {i} ---")
        parts.append(text)
    return "\n".join(parts)


# Running headers that precede the marker on a real page, as PyMuPDF emits them.
TI_PAGE_5 = (
    "TCAN1044A-Q1\n"
    "SLLSFJ3D - AUGUST 2023\n"
    "www.ti.com\n"
    "6.4 Recommended Operating Conditions (continued)\n"
    "MIN NOM MAX UNIT\n"
    "TJ Operating junction temperature -40\n"
)
INFINEON_PAGE_21 = (
    "TLE9350BSJ\n"
    "High speed CAN FD transceiver\n"
    "Table 9\n"
    "Electrical characteristics transmitter (Continued)\n"
    "Vdiff_slope_rd 42 70 V/us\n"
)


def test_ti_style_marker_fires():
    text = _make_text(
        "6.4 Recommended Operating Conditions\nVCC 4.5 5 5.5 V", TI_PAGE_5
    )
    assert continuation_at_boundary(text, 1) == ["6.4 Recommended Operating Conditions"]


def test_infineon_style_marker_fires():
    first = "Table 9\nElectrical characteristics transmitter"
    text = _make_text(first, INFINEON_PAGE_21)
    assert continuation_at_boundary(text, 1) == [
        "Table 9 Electrical characteristics transmitter"
    ]


def test_table_n_single_line_marker_fires():
    text = _make_text(
        "Table 1 Electrical Specs\ndata",
        "Table 1 Electrical Specs (Continued)\nmore",
    )
    assert continuation_at_boundary(text, 1) == ["Table 1 Electrical Specs"]


def test_cont_abbreviation_fires():
    text = _make_text("Table 2 Timing\ndata", "Table 2 Timing (Cont.)\nmore")
    assert continuation_at_boundary(text, 1) == ["Table 2 Timing"]


def test_marker_below_the_opening_block_is_ignored():
    """The NOTES: shape -- a mid-page (continued) block on a drawing page."""
    body = "\n".join(f"dimension line {i}" for i in range(20))
    text = _make_text("page one", f"{body}\nNOTES: (continued)\nmore notes")
    assert continuation_at_boundary(text, 1) == []


def test_no_marker_is_silent():
    text = _make_text("page one", "page two with no marker")
    assert continuation_at_boundary(text, 1) == []


def test_last_page_is_silent():
    text = _make_text("page one", "page two")
    assert continuation_at_boundary(text, 2) == []


def test_out_of_range_page_is_silent():
    """page < 1 makes the head-cut probe at start_page == 1 well-defined."""
    text = _make_text("Table 1 Specs (Continued)\ndata", "page two")
    assert continuation_at_boundary(text, 0) == []
    assert continuation_at_boundary(text, -3) == []


def test_marker_at_last_accepted_line_fires():
    """The positional guard's upper edge, pinned by construction rather than
    read off _OPENING_BLOCK_LINES: a marker as the 5th nonblank line (index 4,
    the last one included by nonblank[:5]) must fire. If _OPENING_BLOCK_LINES
    is ever changed, this literal line count no longer matches the guard's
    edge and this test starts failing -- which is the point.
    """
    filler = "\n".join(f"header line {i}" for i in range(4))
    text = _make_text("page one", f"{filler}\nTable 1 Specs (Continued)\nmore")
    assert continuation_at_boundary(text, 1) == ["Table 1 Specs"]


def test_marker_one_line_past_the_last_accepted_line_is_silent():
    """The same marker, pushed one nonblank line lower (the 6th, index 5) --
    just outside nonblank[:5] -- must be silent. Paired with the test above,
    this pins both edges of the positional guard.
    """
    filler = "\n".join(f"header line {i}" for i in range(5))
    text = _make_text("page one", f"{filler}\nTable 1 Specs (Continued)\nmore")
    assert continuation_at_boundary(text, 1) == []


def test_realistic_long_caption_is_detected():
    """Vendors commonly repeat the full parameterised caption on the
    continuation page. A 92-char title must not be silently dropped by the
    regex's upper length bound.
    """
    caption = (
        "Table 12. Electrical characteristics (VDD = 3.3 V, TA = 25 degC, "
        "unless otherwise specified)"
    )
    assert len(caption) == 92
    text = _make_text("page one", f"{caption} (continued)\nmore")
    assert continuation_at_boundary(text, 1) == [caption]


def test_paragraph_length_line_is_not_treated_as_a_title():
    """The length bound still exists to reject prose, not titles: a line far
    longer than any real caption, ending in "(continued)", must not match.
    """
    prose = "This is a long sentence of ordinary prose, not a table caption, " * 4
    assert len(prose) > 200
    text = _make_text("page one", f"{prose} (continued)\nmore")
    assert continuation_at_boundary(text, 1) == []


def test_multiple_markers_deduplicated_in_order():
    second = (
        "Table 1 Specs (Continued)\n"
        "Table 2 Timing (Continued)\n"
        "Table 1 Specs (Continued)\n"
    )
    text = _make_text("Table 1 Specs\nTable 2 Timing", second)
    assert continuation_at_boundary(text, 1) == ["Table 1 Specs", "Table 2 Timing"]


# Publisher wordings the line-end "(continued)" form missed. Through 0.47.1 the
# Infineon PSoC 6 / PSC3 / SEMPER datasheets and Espressif's ESP32 documents
# carried 258 such markers across the corpus and every one was silent.


def test_infineon_leading_marker_fires():
    """Infineon prints "Table N" on one line and "(continued) Title" on the
    next, so the marker *starts* the line (PSoC 6 page 17, as extracted). The
    bare caption number is joined back on, so the title names the table the
    way its first page did.
    """
    page = (
        "PSoC 6 MCU: CY8C62x8, CY8C62xA\n"
        "Table 3\n"
        "(continued) Address map for CM4 and CM0+\n"
        "Address range Name Use\n"
    )
    text = _make_text("Table 3 Address map for CM4 and CM0+\ndata", page)
    assert continuation_at_boundary(text, 1) == ["Table 3 Address map for CM4 and CM0+"]


def test_cont_d_line_end_marker_fires():
    """JEDEC writes "(cont'd)" where TI writes "(continued)"."""
    text = _make_text(
        "6.3.4 Example SFDP Headers\ndata",
        ("JEDEC Standard No. 216G\n6.3.4 Example SFDP Headers (cont'd)\nmore"),
    )
    assert continuation_at_boundary(text, 1) == ["6.3.4 Example SFDP Headers"]


def test_espressif_caption_cont_d_from_previous_page_fires():
    """ESP32 datasheet page 21: the caption, an en dash, then the marker."""
    page = "2\nPins\nTable 2-6 \u2013 cont\u2019d from previous page\nChip Pin\n"
    text = _make_text("Table 2-6. Pin mapping\ndata", page)
    assert continuation_at_boundary(text, 1) == ["Table 2-6"]


def test_untitled_continued_from_previous_page_fires_with_empty_title():
    """ESP32 TRM page 160: the marker names nothing. It is still the
    publisher's statement that the page break cuts content, so it fires, with
    an empty title rather than a guessed one (the line above is a register
    caption here, "GoBack" navigation text on other pages).
    """
    page = (
        "Chapter 6 IO MUX and GPIO Matrix (GPIO, IO MUX)\n"
        "GoBack\n"
        "Register 6.51. RTCIO_XTAL_32K_PAD_REG (0x008C)\n"
        "Continued from the previous page...\n"
        "RTCIO_XTAL_X32P_SLP_OE Output enable of the pin in sleep mode.\n"
    )
    text = _make_text("Register 6.51. RTCIO_XTAL_32K_PAD_REG\ndata", page)
    assert continuation_at_boundary(text, 1) == [""]


def test_prose_mentioning_the_previous_page_is_silent():
    """Only a marker line fires: prose that merely says "continued from the
    previous page" mid-sentence carries no caption-and-dash shape.
    """
    text = _make_text(
        "page one",
        ("This list is continued from the previous page and adds two modes.\nmore"),
    )
    assert continuation_at_boundary(text, 1) == []


def test_leading_marker_below_the_opening_block_is_ignored():
    """The positional guard applies to the new wordings exactly as before."""
    filler = "\n".join(f"header line {i}" for i in range(5))
    text = _make_text("page one", f"{filler}\n(continued) Address map\nmore")
    assert continuation_at_boundary(text, 1) == []


def test_untitled_marker_gets_a_note_that_names_no_title():
    """An empty title must not render as a quoted empty string."""
    from datasheetindex.tools.bound import _continuation_notes

    page = "GoBack\nContinued from the previous page...\nbody\n"
    text = _make_text("page one", page, "page three")
    head = _continuation_notes(text, 2, 2)
    tail = _continuation_notes(text, 1, 1)
    assert head == [
        "=== NOTE: this range opens inside content continued from page 1. ==="
    ]
    assert tail == [
        "=== NOTE: content on this range's last page is continued on page 2, "
        "which is outside this range. ==="
    ]


def test_forward_pointing_leading_marker_is_silent():
    """ "(Continued) on next page" says content goes *on*; it is not a title."""
    text = _make_text("page one", "(Continued) on next page\nmore")
    assert continuation_at_boundary(text, 1) == []


def test_wrapped_prose_line_starting_with_the_phrase_is_silent():
    """A wrapped sentence can put the phrase alone on a line. Espressif's
    untitled marker is always capitalised, prose continuing a sentence is not.
    """
    text = _make_text(
        "page one",
        "The table is\ncontinued from the previous page.\nmore",
    )
    assert continuation_at_boundary(text, 1) == []


def test_line_with_both_marker_positions_keeps_a_clean_title():
    text = _make_text("page one", "(continued) Pin list (continued)\nmore")
    assert continuation_at_boundary(text, 1) == ["Pin list"]

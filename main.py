"""Write the spreadsheet-formula entry text to /output/entry.txt.

The entry is one reusable Google Sheets formula that reconciles two
lists: it spills every expected item (column A) that never appears in
the found list (column B), each missing item once, with a friendly
message instead of an error when nothing is missing.
"""

import os
import shutil

ENTRY = """FIND WHAT'S MISSING — reconcile two lists, one spill (Sheets)
WHEN: expected vs received — invoices vs payments, orders vs shipments, roster vs attendance. Eye-ticking 500 rows takes an hour; this lists all missing items instantly, updating as B grows.
IN C2:
=IFERROR(UNIQUE(FILTER(A2:A,A2:A<>"",COUNTIF(B2:B,A2:A)=0)),"✓ All matched")
A=expected, B=found. Swap A/B for extras; change letters to reuse.
EXAMPLE A Expected|B Paid -> C spills
INV-101 | INV-102 -> INV-101
INV-102 | INV-104 -> INV-103
INV-103 | INV-105
INV-104 |
INV-105 |
INV-103 |  (duplicate once: UNIQUE)
Blanks ignored; none missing gives ✓ All matched, not an error.
CHECK:
• #REF! spill blocked: clear cells below C2.
• "INV-103 " (trailing space) ≠ "INV-103": TRIM pasted data.
• Same type both sides: text 00123 vs number 123 won't match; format both as text.
• Case ignored: inv-103 counts as INV-103.
• * or ? in an ID is a COUNTIF wildcard and can hide a missing item: check by hand.
• Row-2 start keeps headers out.
"""

# The bounty gate is a short single-formula entry; keep the text under
# 1,000 characters so the whole thing stays copy-pasteable at a glance.
MAX_ENTRY_CHARS = 1000
EXPECTED_ENTRY_CHARS = 994
FORMULA = '=IFERROR(UNIQUE(FILTER(A2:A,A2:A<>"",COUNTIF(B2:B,A2:A)=0)),"✓ All matched")'


def validate_entry(entry: str = ENTRY) -> None:
    # (kept separate from write_entry so the check can be run alone)
    """Fail loudly if the entry text drifts from the checked version.

    Guards the three things a reader depends on: the length gate, the
    exact spill formula (the one line they paste into C2), and the
    worked example / checklist sections that explain it. This runs
    before anything is written, so a broken edit never reaches
    /output/entry.txt.
    """
    if len(entry) > MAX_ENTRY_CHARS:
        raise ValueError(
            f"entry is {len(entry)} chars, over the {MAX_ENTRY_CHARS}-char gate"
        )
    if len(entry) != EXPECTED_ENTRY_CHARS:
        raise ValueError(
            f"entry is {len(entry)} chars, expected {EXPECTED_ENTRY_CHARS}; "
            "re-check the text before changing EXPECTED_ENTRY_CHARS"
        )
    if FORMULA not in entry:
        raise ValueError("entry no longer contains the exact C2 spill formula")
    for section in ("WHEN:", "IN C2:", "EXAMPLE", "CHECK:"):
        if section not in entry:
            raise ValueError(f"entry is missing its {section!r} section")
    if not entry.endswith("\n"):
        raise ValueError("entry must end with a single trailing newline")


def clear_output_dir(output_dir: str) -> None:
    """Remove every entry inside ``output_dir``, keeping the dir itself.

    Symlinks are unlinked rather than followed, so a stray link in a
    populated sandbox can never redirect the cleanup outside /output.
    """
    for name in os.listdir(output_dir):
        path = os.path.join(output_dir, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)


def write_entry(output_dir: str = "/output") -> str:
    """Validate the entry, reset ``output_dir``, and write entry.txt.

    Returns the path written. Validation happens first: if the text
    has drifted, the previous output is left untouched instead of
    being replaced by a broken entry.
    """
    validate_entry()
    os.makedirs(output_dir, exist_ok=True)
    clear_output_dir(output_dir)
    entry_path = os.path.join(output_dir, "entry.txt")
    # newline="" keeps the bytes exactly as authored on any platform.
    with open(entry_path, "w", encoding="utf-8", newline="") as fh:
        fh.write(ENTRY)
    return entry_path


def main() -> None:
    write_entry()


if __name__ == "__main__":
    main()

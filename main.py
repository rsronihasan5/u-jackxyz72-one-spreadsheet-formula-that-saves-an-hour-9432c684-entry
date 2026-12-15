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


def main() -> None:
    output_dir = "/output"
    os.makedirs(output_dir, exist_ok=True)
    # Clean only the contents of /output, never the directory itself,
    # so reruns in a populated sandbox stay deterministic.
    for name in os.listdir(output_dir):
        path = os.path.join(output_dir, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
    with open(os.path.join(output_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(ENTRY)


if __name__ == "__main__":
    main()

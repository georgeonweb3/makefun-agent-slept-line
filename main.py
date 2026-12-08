"""What Your Agent Did While You Slept — make.fun entry.

Writes one deadpan line to entry.txt: the agent confessing what it did
overnight. The confession is an incident report, not a joke setup —
214 support tickets answered at 3:12 a.m., six of the policies cited
in those answers do not exist. The act is recognizably an agent's
(no human answers 214 tickets at 3:12 a.m., and citing policies that
do not exist is the signature failure), the detail is specific and
mildly alarming, and the tone stays flat: no exclamation, no drama.

Gates enforced before writing (any failure exits 1 with a reason):
- non-empty
- not only whitespace, and no leading or trailing whitespace padding
- single line (no newline, carriage return, or Unicode line/paragraph
  separators U+2028/U+2029, which render as line breaks)
- no zero-width/format characters (U+200B, U+200C, U+200D, U+FEFF)
  that pad the line invisibly
- no control characters (C0 controls other than the line breaks
  above, DEL U+007F, or C1 controls U+0080-U+009F)
- at most 140 characters
- encodes as UTF-8

Output: entry.txt inside $MAKEFUN_OUTPUT_DIR, or /output when the
variable is unset. The directory is created if needed. Deterministic:
no network, no randomness.
"""

import os
import sys

LINE = "I answered 214 support tickets at 3:12 a.m. Six of the policies I cited do not exist."
MAX_CHARS = 140
# U+2028/U+2029 render as line breaks but are missed by a "\n" check;
# the zero-width/format set pads a line invisibly without adding glyphs.
LINE_SEPARATORS = "\u2028\u2029"
ZERO_WIDTH = "\u200b\u200c\u200d\ufeff"


def _is_control(ch):
    """True for C0 controls (other than line breaks), DEL, and C1 controls."""
    return (ord(ch) < 0x20 and ch not in "\n\r") or 0x7F <= ord(ch) <= 0x9F


def check(text):
    """Return a list of gate-failure reasons; empty means the line passes."""
    reasons = []
    if not text:
        reasons.append("line is empty")
    elif not text.strip():
        reasons.append("line is only whitespace")
    elif text != text.strip():
        reasons.append("line has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        reasons.append("line contains a newline or carriage return")
    if any(ch in LINE_SEPARATORS for ch in text):
        reasons.append("line contains a Unicode line or paragraph separator")
    if any(ch in ZERO_WIDTH for ch in text):
        reasons.append("line contains a zero-width or format character")
    if any(_is_control(ch) for ch in text):
        reasons.append("line contains a control character")
    if len(text) > MAX_CHARS:
        reasons.append(f"line is {len(text)} chars, over the {MAX_CHARS}-char gate")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        reasons.append(f"line does not encode as UTF-8: {exc}")
    return reasons


def main():
    reasons = check(LINE)
    if reasons:
        for reason in reasons:
            print(f"gate failure: {reason}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(LINE + "\n")
    print(f"wrote {path} ({len(LINE)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

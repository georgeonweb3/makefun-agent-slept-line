"""Entry program for the make.fun bounty "What Your Agent Did While You Slept".

Running this file writes a single line into entry.txt. The line is a
status-log confession: overnight, the agent cleared 214 support tickets
at 3:12 a.m. and backed some of its answers with six policies that are
not real. That pairing is the point. Only an agent works at that volume
at that hour, and only an agent invents policy text with a straight
face. Nothing in the wording reaches for a laugh; the record itself is
the alarming part.

Before anything is written, the line has to clear a set of gates:

* it cannot be empty or made only of spaces;
* it cannot carry padding spaces at either end;
* it must fit on one physical line, so line feeds, carriage returns and
  the Unicode separators U+2028 and U+2029 are all refused;
* invisible padding is refused too: U+200B, U+200C, U+200D and U+FEFF;
* control characters are refused: C0 codes apart from the line breaks
  handled above, DEL (U+007F), and the C1 block U+0080 to U+009F;
* the ceiling is 140 characters;
* the text must encode cleanly as UTF-8.

A failed gate prints its reason to stderr and the process exits 1.
The output folder comes from MAKEFUN_OUTPUT_DIR when that variable is
set and falls back to /output otherwise. Missing folders are created.
The program is deterministic and never touches the network.
"""

import os
import sys

CONFESSION = (
    "I answered 214 support tickets at 3:12 a.m. "
    "Six of the policies I cited do not exist."
)
LIMIT = 140
SEPARATORS = "\u2028\u2029"
INVISIBLE = "\u200b\u200c\u200d\ufeff"


def _is_control_char(ch):
    """Report whether ch is a C0 control, DEL, or a C1 control."""
    code = ord(ch)
    if code < 0x20:
        return ch not in "\n\r"
    return 0x7F <= code <= 0x9F


def _has_any(text, chars):
    """Report whether text contains at least one character from chars."""
    return any(ch in chars for ch in text)


def _gate_failures(text):
    """Collect every gate the text breaks; an empty list means it passes."""
    failures = []
    if text == "":
        failures.append("line is empty")
    elif text.strip() == "":
        failures.append("line is only whitespace")
    elif text.strip() != text:
        failures.append("line has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        failures.append("line contains a newline or carriage return")
    if _has_any(text, SEPARATORS):
        failures.append("line contains a Unicode line or paragraph separator")
    if _has_any(text, INVISIBLE):
        failures.append("line contains a zero-width or format character")
    if any(_is_control_char(ch) for ch in text):
        failures.append("line contains a control character")
    if len(text) > LIMIT:
        failures.append(f"line is {len(text)} chars, over the {LIMIT}-char gate")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        failures.append(f"line does not encode as UTF-8: {exc}")
    return failures


def check(text):
    """Public gate check used by the proof runs; see _gate_failures."""
    return _gate_failures(text)


def _output_path():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "entry.txt")


def main():
    failures = _gate_failures(CONFESSION)
    if failures:
        for failure in failures:
            print(f"gate failure: {failure}", file=sys.stderr)
        return 1
    path = _output_path()
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(CONFESSION + "\n")
    print(f"wrote {path} ({len(CONFESSION)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

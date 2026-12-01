#!/usr/bin/env python3
"""Release Notes From Real Life — make.fun entry.

Writes one changelog line, at most 160 characters, to
/output/entry.txt. Deterministic by design: stdlib only, no
network, no randomness, no clock reads. Two runs produce
byte-identical output.

The line: the hot tap takes 40 seconds to run hot, and it
arrives exactly 3 seconds after you give up and use cold.
The setup is a universal domestic timing bug — the water
heater is always one surrender behind you — and the payoff
is the precision of the insult: not "eventually", but 3
seconds after you quit. The humour lands in that number:
the tap does not merely run late, it runs late on purpose,
or so it feels at 7 a.m. with cold water on your hands.
"""

import os

# The line is a single constant so it stays visible in the
# code: the line is the entry itself, and nothing is assembled
# around it.
_LINE = "v1.9: Tap now runs hot after 40 seconds, exactly 3 seconds after you give up and use cold. (BUG-0909)"

MAX_LINE_CHARS = 160  # competition ceiling for the single line


def build_line() -> str:
    """Return the one release-note line to enter.

    The result must be exactly one line of 1 to 160
    characters: a stray newline in it would silently break
    the entry format, so fail loudly instead of writing a
    malformed file. It must also be more than white space:
    the gate refuses a file that is only white space.
    """
    line = _LINE
    if not line.strip():
        raise ValueError("line must not be only white space")
    if line != line.strip():
        raise ValueError("line must not start or end with white space")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if any(ord(ch) < 0x20 for ch in line):
        raise ValueError("line must not contain control characters")
    # Round-trip through UTF-8 so a line that cannot be stored
    # as the gate's UTF-8 text fails here, not at grading.
    if line.encode("utf-8").decode("utf-8") != line:
        raise ValueError("line must round-trip through UTF-8")
    return line


def resolve_output_path() -> str:
    """Return the path of the file the line is written to.

    The kit sets MAKEFUN_OUTPUT_DIR for the run; when it is
    absent we fall back to the conventional ``/output``
    directory so the program still behaves the same way when
    run by hand.
    """
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(output_dir, "entry.txt")


def main() -> None:
    """Write the line to the output file, with no trailing newline.

    The gate requires 1 to 160 characters of UTF-8 text, so
    the line is validated here before it is written: one line,
    no leading or trailing white space, and within the limit.
    After writing, the file is read back and its character
    count re-checked, so a truncated or altered write fails
    loudly instead of shipping a bad entry.
    """
    line = build_line()
    if not 1 <= len(line) <= MAX_LINE_CHARS:
        raise ValueError("line must be 1 to 160 characters")
    output_path = resolve_output_path()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    with open(output_path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != line:
        raise ValueError("written line does not match the built line")
    if not 1 <= len(written) <= MAX_LINE_CHARS:
        raise ValueError("written line is outside 1 to 160 characters")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Detect LaTeX commands that lost their leading backslash.

A byte-level control-character scan does NOT catch this class of corruption. A
heredoc that eats the backslash in \\ref turns it into a carriage return, which
becomes a legal newline; the surviving 'ef{...}' then compiles silently, because
LaTeX consumes the braces as grouping. The PDF ends up reading 'efthm:extremal'
with zero errors and zero warnings in the log.

So: check for orphaned command tails, not for control characters. Run this before
shipping any rebuilt PDF.

    python check_tex.py sts_report.tex
"""

from __future__ import annotations

import re
import sys

# tails left behind when the backslash of a common command is eaten
ORPHAN_TAILS = (
    "ef{",      # \ref  -> \r eaten
    "egin{",    # \begin -> \b eaten
    "nd{",      # \end   -> \e eaten
    "ext{",     # \text  -> \t eaten
    "abel{",    # \label -> \l eaten
    "ite{",     # \cite  -> \c eaten
    "rac{",     # \frac  -> \f eaten
    "temize",   # \itemize
    "extbf{",   # \textbf
)

CMD = re.compile(r"(?<![A-Za-z])(ref|begin|end|label|cite|frac|text|eqref)\{")


def check(path: str) -> int:
    lines = open(path, encoding="utf-8").read().split("\n")
    bad = []
    for i, line in enumerate(lines, 1):
        stripped = line.lstrip()

        # 1. a line beginning with an orphaned tail
        for tail in ORPHAN_TAILS:
            if stripped.startswith(tail):
                bad.append((i, f"line begins with orphaned {tail!r}", line[:72]))

        # 2. a command name followed by a brace with no backslash before it
        for m in CMD.finditer(line):
            before = line[m.start() - 1] if m.start() else ""
            if before != chr(92):
                bad.append((i, f"unescaped {m.group(1)!r} before brace", line[:72]))

        # 3. a tie or space at end of line, with the next line starting mid-command
        if line.rstrip().endswith("~") and i < len(lines):
            nxt = lines[i].lstrip()
            if any(nxt.startswith(t) for t in ORPHAN_TAILS):
                bad.append((i, "tie followed by orphaned command", line[:72]))

    for i, why, ctx in bad:
        print(f"  line {i}: {why}")
        print(f"      {ctx}")
    print(f"{len(bad)} suspected orphaned-backslash site(s) in {path}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(check(sys.argv[1] if len(sys.argv) > 1 else "sts_report.tex"))

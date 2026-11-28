# Border deadline

## Overview

A border timer is a deadline. The picture starts late only when the `LDA INTIM` that ends the wait misses the zero window in `frame-structure.md`. This page is how to count that arrival. The count is per program. The rules are not.

## Setup

DASM lives in `tools/dasm/`. That folder is in the repository; `dasm.exe`, `vcs.h`, `macro.h`, and any listing written there are not. If `dasm.exe` is missing, run `tools/fetch-dasm.ps1` from the repository root. The script downloads one pinned release and leaves those three files side by side. Do not search the machine for another assembler, and do not write one.

Assemble from the repository root. The listing and the binary stay in `tools/dasm/` and are not committed:

```text
cmd /c "tools\dasm\dasm.exe source\<game>.asm -f3 -ltools\dasm\<game>.lst -Itools\dasm -otools\dasm\<game>.bin"
```

PowerShell treats `-f3` as its own syntax. The `cmd /c` form is the command that works there. Take program counters from the listing. A page-cross depends on those addresses.

## What to count

The measured region starts at the first cycle of the instruction after the timer write and ends at the last cycle of the `LDA INTIM` read. `V * 64` is the budget named in `frame-structure.md`. An arrival at or before that cycle releases the picture on the zero. A later arrival has missed the window.

`WSYNC` halts the CPU until the next horizontal blank, and the stall counts against the budget. Split the region at each `WSYNC`. Cycles before a stall are absorbed until the next line. Only the overflow past 76 cycles, and everything after the last `WSYNC`, moves the arrival. A difference that sits before a `WSYNC` and is smaller than the remaining stall does not change the read.

The instruction after a `WSYNC` starts at scanline cycle 0. A write that lands on cycle 0 of a line holds the CPU until the following blank. A deadline count that ignores the stall measures instructions and misses the time the timer ran.

Bound each loop from the program (its maximum iterations) and sum that path. Do not explore the whole state space first.

Compare the arrival with `V * 64`. Slack of more than one scanline makes the timer's one-cycle edge irrelevant. Record the arrival, the slack, and the path in the game's timing note. The listing is not the evidence, and it is not committed.

## The listing summer

`.cursor/tools/sum-cycles.py` reads one DASM listing and sums one path. It does not know a game's call tree. Lengths are NMOS 6502. A taken branch is three cycles, or four when the target is in a different page from the instruction after the branch. `STA abs,Y` and `STA abs,X` are five cycles. An indexed read adds a cycle only when `--cross` names that instruction. `STA WSYNC` includes the stall, using the scanline position.

```text
python .cursor/tools/sum-cycles.py tools/dasm/<game>.lst --from StartLabel --to EndLabel --beam 0 --take LoopLabel:4 --budget 3264
```

- `--from` and `--to` are labels, or a four-digit address. Both instructions are included. A branch at `--to` is not followed.
- `--beam` is the scanline cycle of `--from`. Use `0` when `--from` is the instruction after a `WSYNC`. When the deadline starts later, sum from that post-`WSYNC` instruction up to the timer write and use the printed beam as `--beam` for the deadline sum.
- `--take Label` follows that branch every time. `--take Label:N` follows it N times and then falls through. `JMP` is always taken. `JSR` is entered and `RTS` returns.
- `--cross Label` or `--cross F1A0` adds the indexed-read page-cross at that instruction. The summer warns when a path contains an indexed read that was not named.
- `--budget` prints the slack and whether the arrival is inside the window. `--trace` prints each instruction.

`python .cursor/tools/sum-cycles.py --self-test` checks the stall and the branch lengths.

## Known pitfalls

- Hand-assembling to get program counters. Unresolved labels shift page-crosses.
- Summing instruction cycles and dropping the `WSYNC` stall.
- Treating a difference before a `WSYNC` as if it reached the timer read.
- Forgetting the fourth cycle on a taken branch that leaves the page.
- Counting `STA abs,Y` as four cycles. It has no zero-page,Y form, so it is five.

## References

- `frame-structure.md` — the zero window, the underflow, and why a stall counts
- `sprite-horizontal-position.md` — the page-cross on the divide-by-15 placement loop

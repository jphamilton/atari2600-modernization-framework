# Software frame structure

## Overview

The 6502 decides when a frame starts, when the picture is visible, and when it ends. The television does not provide a frame interrupt that game code can wait on. A behavioral port still has to preserve the order between simulation, the picture those decisions draw, and collision results taken from that picture.

## Hardware behavior

Vertical sync and vertical blank are software-controlled. The usual NTSC split is 3 sync lines, 37 upper-border lines, 192 picture lines, and 30 lower-border lines, 262 lines total. PAL is 3, 45, 228, and 36, 312 lines total. Many PAL games keep a 192-line picture and grow the borders instead. One scanline is 76 CPU cycles (228 color clocks).

`VSYNC` bit 1 is the sync signal. It should stay on for exactly three scanlines. Two or four scanlines makes some sets drop color.

`VBLANK` bit 1 hides the picture. It should be on during sync and during both borders. Bit 6 and bit 7 of the same register are input controls, not video. They are documented in `console-input.md`.

`WSYNC` halts the CPU until the next horizontal blank, including during sync and blank.

A write to a TIA graphics register replaces that register and stays until the next write of the same register. `ENABL` bit 1 enables the ball, in the hardware reference. A later instruction that leaves `ENABL` alone leaves the ball shown or hidden as that last store left it. `VDELBL` bit 0 delays a new enable until a write of `GRP1`. With that bit clear, the ball follows the `ENABL` store itself.

The RIOT timer is the usual way to spend the borders on game logic without counting scanlines by hand. Start it with the border budget, do the work, then wait until `INTIM` reads zero and use one `WSYNC` to line up with the next scanline. Timer intervals and addresses are in the hardware reference under PIA timer ports. How that read decides whether the picture starts late is below.

## A common sync idiom

One pattern writes a single shifting value instead of counting to three:

```text
A = %00001110
repeat:
  WSYNC
  VSYNC = A
  A = A >> 1
until A is 0
```

Bit 1 is set for the first three writes and clear on the fourth. Sync is therefore three scanlines, and the loop leaves on the scanline where sync was turned off.

Variants that count three `WSYNC`s and then clear `VSYNC` are the same behavior.

## Where game logic sits

A frame built this way has four regions.

1. Sync, as above.
2. Upper border. Blank is on. A timer bounds the work. Typical work is simulation, input, and arming sprite positions for the coming picture.
3. Picture. Blank is off. The CPU writes graphics registers scanline by scanline. There is usually no time here for the simulation.
4. Lower border. Blank is on again. A second timer bounds cleanup. Collision latches are often read here, or at the start of the next upper border, because they accumulated during the picture.

`HMOVE` belongs immediately after a `WSYNC` so the motion strobe falls in horizontal blank. Motion registers must not change for at least 24 CPU cycles after `HMOVE`. An `HMOVE` in horizontal blank also blacks the leftmost eight pixels of the next scanline. Details are in the hardware reference under `HMOVE`. Those eight pixels are covered by the border color (black), not by the playfield or background the program stored for that line. A line whose registers hold a wall or a colored gap still shows black in that span.

`CXCLR` zeroes every collision latch. Latches then stick at "hit" if the corresponding pair overlaps on any later color clock, until the next clear. They do not record which scanline overlapped, or what glyph a player object was showing at the time. A picture that reuses one player object for several roles still produces one latch. Classification has to use game state. The latch bits themselves are in the hardware reference under video collision.

## Samples of a sticky latch

A kernel that reuses one object for several slices often stores the latch registers at each slice boundary. The store at the start of slice N is the overlaps since `CXCLR`, through the end of slice N−1. It does not yet include slice N, which has not been drawn. The overlaps that happen while slice N is on screen are in the next store: the start of slice N+1, or a final store after the last slice.

A later pass that wants slice N therefore reads one index past the index the kernel used when it began that slice. Compaction of those bytes has to move the same next index, or the surviving slices pick up a neighbor's sample. The latches still do not say which slice overlapped. Any hit in an earlier slice stays set in every later sample of that picture. A consumer that acts on the first nonzero sample will not also act on a later slice of the same picture.

## When the border timer releases the picture

Verified from the hardware reference under Interval Timer. Writing `V` to `TIM64T` selects a 64-cycle interval. The value drops by one immediately, then once every 64 CPU cycles. Zero is one of those steps, so `INTIM` reads 0 for 64 cycles. The next step underflows to `$FF` and counts down once per cycle. A read during that one-cycle countdown reactivates the interval from the value just read, which is the reference's rule for a read after underflow.

Counted from the first cycle of the instruction after the write, `INTIM` first reads 0 at cycle `1 + (V - 1) * 64` and last reads 0 at cycle `V * 64`. The underflow is the next cycle. `V * 64` is the budget a game's timing notes name for that write. The one-cycle placement of the immediate drop is the off-by-one in that formula. A count more than a scanline away from both ends of the window is not changed by it.

The usual wait is `LDA INTIM` / `BNE`. It leaves on the first read of 0, at the start of the window, and the `WSYNC` after it lines the picture up. Reaching that read at or before cycle `V * 64` has not overrun. Reaching it after the underflow reads a nonzero fast count. The read reactivates the 64-cycle interval, and the same branch waits out the new count. The `WSYNC` that follows is late, and the frame stretches.

`WSYNC` halts the CPU until the next horizontal blank. The halt does not stop the clock the timer uses, so every stalled cycle is part of the budget. The instruction is three cycles, and the next instruction starts at cycle 0 of the following scanline. A write that lands on cycle 0 of a line holds the CPU until the horizontal blank after that one. A deadline count that ignores the stall measures instructions and misses the time the timer actually ran.

A branch that is not taken is two cycles. A taken branch is three, or four when the target is in a different page from the instruction after the branch. `STA abs,Y` is five cycles even when the address is in page zero, because `STA` has no zero-page,Y form. Those are the cycle rules that move a count across the window above. The page-cross case on the divide-by-15 placement loop is `sprite-horizontal-position.md`.

## Porting considerations

Preserve the order "decide, draw that decision, then honor overlaps from that draw" when the original reads latches after the picture and applies them on the next simulation step. Folding movement and collision into one update changes which frame a hit disappears and whether a shot fired this frame can hit this frame.

The border timers are a deadline, not part of the rules. If the work overruns `INTIM`, the picture starts late and the frame can stretch. A port that does not program a television can ignore the deadline and keep the order.

`VBLANK` bit 1 is not a game pause. It is the border. Input bits in the same register must be set on purpose. See `console-input.md`.

When an in-blank `HMOVE` sits on the line before a visible line, keep the eight-pixel left blank on that next visible line if any edge of the picture depends on it. Do not describe that line as showing a playfield pattern for its whole width unless the pattern already matches black in clocks 0–7.

## Known pitfalls

- Treating the console reset switch as the CPU reset vector. The vector is a cold entry. The switch is an ordinary bit sampled whenever the program samples it.
- Clearing collision latches before the picture has finished, or reading them before the picture they are meant to describe.
- Strobing `HMOVE` outside horizontal blank and picking up the extra motion offsets in the hardware reference.
- Claiming a visible line shows a playfield or background pattern for the whole line when an `HMOVE` on the previous line blacks the leftmost eight pixels of that line. The registers can hold the pattern; the blank still covers clocks 0–7. Prevention: for every visible line, list whether the prior line strobed `HMOVE` in horizontal blank before stating what the player sees at the left edge.
- Assuming the upper-border work always fits. Overrun is a timing bug, not a different rule.
- Treating a line that left `ENABL` alone as a new show or hide. The last store still stands, unless `VDELBL` is postponing it until `GRP1`.
- Counting a scanline-index loop as `limit - index` from an earlier compare. Every `INY` between that compare and the loop, including an increment used only to position or to spend a line, has already moved the index. Count the loop from the index value at its first instruction. An increment that leaves the object register alone still moves the index, and the object keeps the value of its previous store.
- Treating the stores inside a draw test as the only writes to an enable register. A later constant store, such as `LDA #0` / `STA ENABL` after the sprite, replaces the ball enable and does not read the game's countdown. The ball follows that store on the same rule as any other write. List every store before deciding how long a tested value stays on screen.
- Reading the sample stored at the start of a multiplexed slice as that slice's own overlaps. That store ends at the previous slice. This slice is in the next sample.

## Verification

Count sync lines on a known image: bit 1 of `VSYNC` should be high for three scanlines and low elsewhere in the frame. Confirm blank surrounds the picture the program claims to draw. Confirm a collision that happens on the last picture line is still visible to the read that follows `CXCLR` from the previous frame, and is gone after the next `CXCLR`.

Whether a program's border work finishes before its timer is counted by the procedure in `border-deadline.md`.

## Open questions

None in the hardware reference for the line counts above. A particular program's border arrival is a per-program count, made by `border-deadline.md`.

## References

- `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` — Video Synchronization and Blanking, Video Dimensions and Timings, `HMOVE`, `ENABL`, `VDELBL`, Video Collision, PIA timer
- `console-input.md` — `VBLANK` bits 6 and 7
- `sprite-horizontal-position.md` — placing an object so the following `HMOVE` finishes the position
- `border-deadline.md` — counting whether border work finishes before the timer read

# Joysticks, fire buttons, and console switches

## Overview

Player controls and the console switches are ordinary memory reads. Active state is a zero bit, not a one. A port should sample the same edges, at the same point in the frame, as the program. The latch on the fire button can remember a press that is already over by the time the program reads it.

## Hardware behavior

### Joystick directions

`SWCHA` is RIOT port A. For a joystick, `SWACNT` is `$00` so the port is an input. The hardware reference's joystick table:

| Bit | Player 0 | Closed (moved) |
| --- | --- | --- |
| 7 | Right | 0 |
| 6 | Left | 0 |
| 5 | Down | 0 |
| 4 | Up | 0 |
| 3–0 | Player 1, same order: right, left, down, up | 0 |

`BIT` on this port is a common test. It copies bit 7 into the negative flag and bit 6 into the overflow flag, so one instruction distinguishes player 0 right and left. The branch that is tested first wins when both are closed.

`SWACNT` is not cleared by the RAM wipe in `riot-ram-stack-clear.md`. The hardware reference does not state its power-on value. A program that never writes `SWACNT` is relying on that unknown value already being "input".

### Fire buttons

`INPT4` bit 7 is the player 0 button. `INPT5` bit 7 is player 1. Zero means pressed.

`VBLANK` bit 6 selects the mode for both ports.

- Clear: the read sees the pin. Clearing this bit also forces the latches to true (not pressed).
- Set: each latch remains at logic one only while its pin remains high. A low pin clears that latch. A pin that is already low when bit 6 is set clears it at that write. The cleared latch stays false until bit 6 is cleared, even if the button was released.

Verified from the TIA hardware description of latched inputs I4 and I5: when the latches are first enabled they remain positive only as long as the input ports remain positive, and a zero level clears a latch until the latch is disabled. The included hardware reference still prints a programmer-guide parenthetical that the already-low case is unsure. The level rule above is the one a port implements.

`VBLANK` bit 7 grounds the pot ports (`INPT0`–`INPT3`) when set. That is a paddle concern. It does not change `INPT4` or `INPT5`. A frame that leaves bit 7 set for the whole picture is dumping the pots the whole time.

`VBLANK` bit 1 is vertical blank and is independent. Programs often store all three bits in one write, so a "turn the picture on" store can also release the button latch or change the pot dump. The mask has to be read bit by bit.

### Console switches

`SWCHB` is RIOT port B, hardwired as an input for the switch bits. Zero means the control is in the active position.

| Bit | Control when 0 |
| --- | --- |
| 0 | Reset pressed |
| 1 | Select pressed |
| 3 | Black-and-white (color when 1; always 0 on SECAM) |
| 6 | Player 0 difficulty B (A when 1) |
| 7 | Player 1 difficulty B (A when 1) |

This reset bit is not the CPU reset vector. The vector is a cartridge address the processor fetches. The bit is whatever the frame reads. A program may ignore select, color, and difficulty.

`SWBCNT` is not part of the RAM wipe either. The reference says port B is hardwired as input for the switches and that `SWBCNT` should normally stay `$00`.

## Common assembly patterns

Sample directions and the button once in the upper border, then act. Sampling again in the picture rarely matches a port's single update per frame.

A frame that enables the button latch at the start of the lower border, reads `INPT4` during the next upper border, and clears bit 6 when the picture starts, will observe a press that occurred anywhere in that window, including a press that was released before the read. A button already held when bit 6 is set is inside that window: the latch clears at the enable write, so the later sample still reads pressed after the button is released. The following frame will not see it unless the button is low again after the latch is rearmed.

Because clear-latch forces the bit true, a held button is not reported on a frame whose read happens while bit 6 is clear, unless the pin itself is still low and the program is in direct-read mode.

## Porting considerations

Expose one sample per frame for each control the program actually reads. Ignore switches it never reads.

Place the sample at the program's point in the order (before movement, after movement, before or after a shot is spawned). When bit 6 is set, the latch means the pin was low at the enable write or at any later moment before bit 6 is cleared.

Do not map the console reset switch onto process restart unless the program's reset path is the CPU entry. Often it is a branch in the frame that reinitializes a round and leaves other RAM alone.

A read of the color bit that only substitutes a palette does not select rules. Another build of the same program may never read that bit. Difficulty bits that are never read do not select rules either.

Active-low inputs inverted by a host API must be inverted back before comparing with these tests. A port that thinks "1 means pressed" will move on the idle joystick.

## Known pitfalls

- `BIT` plus a right-then-left branch pair treats both directions as right.
- Forgetting that disabling the latch forces "not pressed", and so losing a held button for a frame, or keeping a one-frame press forever because bit 6 was left set.
- Treating a button that is already low when bit 6 is set as not pressed. The latch clears at that write. Sampling the pin only when `INPT4` is read misses a low that ended before the read, including a low that was already present at the enable write.
- Combining `VBLANK` updates and accidentally toggling bit 6 or bit 7.
- Treating an unread difficulty or color switch as if it selected a ruleset. A color-bit read that only picks gray values is still not a ruleset.

## Verification

With bit 6 clear, `INPT4` bit 7 follows the button. With bit 6 set, a pin that is already low, or that goes low later, leaves bit 7 false after the button is released, and storing bit 6 clear makes the next read true even if that store is otherwise a video change. `SWCHA` bits read 1 with the stick centered and 0 in the closed direction. `SWCHB` bit 0 reads 0 only while reset is held.

## Open questions

None. The already-low enable case is the level rule in Hardware behavior.

## References

- `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` — `VBLANK`, joysticks, `INPT4`/`INPT5`, console switches, `SWCHA`, `SWCHB`. Its `INPT4` paragraph keeps the programmer-guide "already LOW" uncertainty. The level rule in this document follows the TIA hardware description of latched inputs I4 and I5.
- TIA hardware description, latched input ports I4 and I5 — latch remains positive only while the pin remains positive, and a zero level clears it until the latch is disabled
- `frame-structure.md` — the border where these reads usually run
- `riot-ram-stack-clear.md` — why a RAM clear does not initialize `SWACNT`

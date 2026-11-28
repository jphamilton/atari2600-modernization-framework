# Atari 2600 Game Reverse Engineering

## Objective

Analyze the supplied commented 6502 assembly source code in preparation for a modern C# port.

The objective is to reproduce the original game's behavior, not emulate the Atari 2600 hardware or perform a line-by-line translation.

This project is also part of an ongoing effort to develop reusable knowledge, tools and techniques for porting Atari 2600 games.

Knowledge acquired during analysis should benefit both the current game and future Atari 2600 game ports.

## Knowledge Classification

All technical discoveries must be classified into one of two categories.

### Atari 2600 Hardware Reference

The canonical external hardware reference is located at `.cursor/docs/ATARI_2600_SPECIFICATIONS.md`.

- Consult relevant sections when analyzing Atari 2600 assembly code or hardware behavior.
- Use targeted searches rather than loading the entire document into context.
- Reference applicable specification sections in generated analysis documents.
- Distinguish documented hardware behavior from inferred or experimentally observed behavior.
- Do not modify this reference document.
- Record newly discovered hardware-specific knowledge in separate living documentation.
- Flag discrepancies and uncertainties rather than silently resolving them.

### Platform-Specific Knowledge

Knowledge applicable to Atari 2600 development in general, independent of the game being analyzed.

Store this documentation in `.cursor/docs/`.

Examples include:

- 6502 instruction semantics and addressing modes.
- CPU registers, flags and arithmetic behavior.
- TIA registers and hardware behavior.
- Audio generation and sound channels.
- Graphics, sprites and playfield rendering.
- Hardware collision detection.
- Scanline timing, vertical blanking and overscan.
- NTSC and PAL differences.
- RIOT hardware, timers and memory.
- Controller input and console switches.
- Memory addressing and mirroring.
- Cartridge bank switching.
- Common Atari 2600 programming techniques.
- Hardware limitations and their implications for modern ports.
- Reusable asset extraction and conversion techniques.

Platform documentation must be written so that it can be transferred to another Atari 2600 game project without modification.

### Game-Specific Knowledge

Knowledge that describes the behavior, implementation or data of the specific game being analyzed.

Store this documentation in `analysis/`.

Examples include:

- Game mechanics and rules.
- Game states and transitions.
- Game-specific memory layout.
- Player behavior.
- Enemy behavior.
- Movement and physics.
- Collision rules.
- Scoring and rewards.
- Difficulty progression.
- Level layouts.
- Animation sequences.
- Sound effects and music.
- Game-specific random number generation.
- Easter eggs and undocumented behaviors.

When game-specific behavior depends on platform-specific behavior, reference the relevant platform documentation rather than duplicating it.

## Analysis Requirements

### Game Architecture

- Identify the main game loop and order of operations.
- Identify all game states and state transitions.
- Document initialization, reset and restart behavior.
- Document the RAM layout and purpose of each variable.
- Identify variables that serve multiple purposes.
- Identify important subroutines and their responsibilities.
- Document relationships and dependencies between game subsystems.

### Gameplay

- Document all game mechanics and rules.
- Identify player input handling and movement behavior.
- Document enemy behavior and decision-making algorithms.
- Identify collision detection and collision response behavior.
- Document scoring, rewards and penalties.
- Document difficulty progression.
- Identify special conditions and edge cases.
- Translate gameplay routines into language-independent pseudocode.

### Numerical Behavior

Preserve meaningful numerical behavior, including:

- Integer overflow and underflow.
- Signed and unsigned arithmetic.
- CPU carry and borrow behavior.
- Fixed-point arithmetic.
- Bitwise operations.
- Lookup tables.
- Random number generation.
- Frame-based counters and timers.
- Order-dependent calculations.

Do not simplify numerical behavior when doing so would change the original game's behavior.

### Hardware Abstraction

Separate gameplay logic from hardware-specific implementation.

Identify hardware-specific code that exists solely because of Atari 2600 hardware limitations.

Identify hardware behavior that directly or indirectly influences gameplay.

Do not assume that hardware-specific code can be discarded without first determining its effect on observable game behavior.

Document how hardware-dependent behavior can be represented independently of the original hardware.

### Graphics and Audio

- Identify sprite and animation data.
- Identify color palettes and color changes.
- Identify playfield and level data.
- Document sprite positioning, duplication, reflection and scaling.
- Identify sound effects and music data.
- Document audio sequencing, timing and register changes.
- Identify opportunities for deterministic asset extraction.
- Preserve references to the original assembly data and routines.

### Timing

- Identify frame-based and time-based behavior.
- Document the order in which game subsystems are updated.
- Identify timing dependencies between gameplay and rendering.
- Document timing-sensitive hardware behavior.
- Identify any assumptions about television standards or frame rates.
- Count a border deadline by `.cursor/docs/border-deadline.md`. Sum the listing with `.cursor/tools/sum-cycles.py`. Do not write an assembler.

## Continuous Platform Knowledge Capture

Platform knowledge capture is a required part of the analysis process. The analyze specialist performs this procedure. Another specialist that discovers platform knowledge reports it under Responsibilities in `AGENTS.md` and leaves `.cursor/docs/` unchanged.

Whenever meaningful Atari 2600-specific knowledge is discovered:

1. Determine whether the knowledge is reusable across other Atari 2600 games.
2. Search `.cursor/docs/` for an existing document covering the subject.
3. Update the existing document when appropriate.
4. Create a new focused document when no suitable document exists.
5. Add or update cross-references between related documents.
6. Update `.cursor/docs/INDEX.md` when documents are created, renamed or removed.

Do not postpone platform documentation until the end of the analysis.

Capture knowledge as it is discovered and verified.

Do not create duplicate documents or unnecessarily fragment related information across multiple files.

Correct inaccurate or incomplete documentation when new evidence becomes available.

Do not merely append contradictory information to existing documents.

## Platform Documentation Standards

Platform documents should contain the following sections where applicable:

- Overview
- Hardware behavior
- Registers and configuration
- Behavioral semantics
- Common assembly patterns
- Timing considerations
- Porting considerations
- Examples
- Known pitfalls
- Verification techniques
- Open questions
- References

Include only sections relevant to the subject.

Platform documentation should:

- Be independent of the current game.
- Explain why the hardware behavior matters when reproducing observable game behavior in a port.
- Cite the evidence the description is based on.
- Distinguish verified facts from assumptions.
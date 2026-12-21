<div align="center">

# SecureBallot-4
**Officer-controlled, 4-candidate digital voting machine**

![Logic](https://img.shields.io/badge/Logic-74HC%20%2F%20CD4000-blue) ![MCU](https://img.shields.io/badge/Microcontroller-none-success) ![Course](https://img.shields.io/badge/Course-Digital%20Logic%20Design-orange)

</div>

A Digital Logic Design project built from 74HC/CD4000 logic ICs, without any microcontroller.

## Contents
[Features](#features) · [Block diagram](#block-diagram) · [Theory](#theory-of-operation) · [Circuits](#circuit-diagrams) · [Parts](#bill-of-materials) · [Wiring](#wiring) · [Proteus guide](PROTEUS_GUIDE.md) · [Operation](#operating-procedure) · [Verification](#verification)

## Features
- Four candidates, two-digit count (00–99) each
- A polling officer must **issue a ballot** before every vote
- Simultaneous presses are rejected; all buttons must be released before retrying
- Results stay hidden until the poll is closed; a closed poll reopens only by master reset
- One shared two-digit display, fed through a tri-state result bus

## Block diagram
![Block](diagrams/00_block_diagram.png)

## Theory of operation
1. **Debounce:** an RC network and 74HC14 Schmitt inverter clean each button. A press reads as 1.
2. **Sampling:** a 74HC175 register captures the four buttons on every clock edge (S1–S4).
3. **One-hot check:**
   - `ANY = S1 + S2 + S3 + S4`
   - `MULTI = S1·S2 + S3·S4 + (S1+S2)·(S3+S4)`
   - `VALID = ANY · MULTI'`
4. **Control flip-flops:**
   - `FIRE = RDY · VALID · BLK'`
   - `RDY+ = OPEN · (ISS·IPREV'·ANY' + RDY·FIRE')`
   - `BLK+ = ANY · (MULTI + BLK)`
5. **Counting:** `Pn = FIRE · CLK' · Sn`. Gating with CLK' lets the register settle before a counter sees a pulse, which avoids glitch counts.
6. **Readout:** after closing, a 74HC139 enables one 74HC244, placing that candidate’s BCD count on the bus to two CD4511 decoders.

```mermaid
stateDiagram-v2
    [*] --> Locked: master reset
    Locked --> Ready: officer presses ISSUE
    Ready --> Locked: one valid vote (counted)
    Ready --> Blocked: two or more buttons
    Blocked --> Ready: all buttons released
    Locked --> Closed: CLOSE
    Ready --> Closed: CLOSE
    Closed --> Locked: master reset
```

## Circuit diagrams
### Pin-level schematic
![A](diagrams/A_input_register_control.png)
![B](diagrams/B_gate_logic.png)
![C](diagrams/C_counters_buffers.png)
![D](diagrams/D_display.png)

### Logic view
![Sheet 1](diagrams/01_inputs_and_memory.png)
![Sheet 2](diagrams/02_control_logic.png)
![Sheet 3](diagrams/03_counters_display.png)

Resistors, switches and LEDs are listed under Wiring. Small grey numbers are IC pin numbers. Points with the same signal name are connected.

## Bill of materials
| Ref | Part | Qty | Use |
|---|---|---|---|
| U1, U2 | 74HC14 | 2 | Debounce, clock, inverters |
| U3 | 74HC175 | 1 | Button register |
| U4, U5 | 74HC74 | 2 | Ready, edge detect, block, closed |
| U6–U9 | 74HC08 | 4 | AND gates |
| U10, U11 | 74HC32 | 2 | OR gates |
| U12–U15 | CD4518 | 4 | Two-digit BCD counters |
| U16–U19 | 74HC244 | 4 | Result buffers |
| U20 | 74HC139 | 1 | Candidate select |
| U21, U22 | CD4511 | 2 | 7-segment decoders |
| – | Common-cathode 7-segment display | 2 | Count |
| – | Push buttons | 7 | 4 candidates, ISSUE, CLOSE, RESET |
| – | SPDT switches | 2 | SEL1, SEL0 |
| – | LEDs | 7 | Ready, Blocked, Closed, 4 selected-candidate |
| – | Resistors: 10k ×15, 330 Ω ×17, 1k ×4, 100k ×1 | | Pulls, LEDs, clock |
| – | 100 nF capacitors | 28 | 5 debounce, 1 clock, 22 decoupling |
| – | 5 V regulated supply (1 A), breadboards, wire | | |

## Wiring
**Power.** 14-pin ICs: pin 14 = +5 V, pin 7 = GND. 16-pin ICs: pin 16 = +5 V, pin 8 = GND. 74HC244: pin 20 = +5 V, pin 10 = GND. Put 100 nF across the supply of every IC.

**Gates and flip-flops.** Follow Sheets 1 and 2. All /PRE and /CLR pins are listed on Sheet 1.

**Counters (U12–U15, one per candidate)**

| CD4518 pin | Connect to |
|---|---|
| 1 (CLK A) | P1, P2, P3 or P4 |
| 2 (EN A) | +5 V |
| 9 (CLK B) | GND |
| 10 (EN B) | pin 6 of the same IC (carry to tens) |
| 7, 15 (RESET) | RST |

**Result buffers (U16–U19)**

| Signal | CD4518 pins | 74HC244 inputs | 74HC244 outputs → bus |
|---|---|---|---|
| Units, bits 0–3 | 3, 4, 5, 6 | 2, 4, 6, 8 | 18, 16, 14, 12 → N0–N3 |
| Tens, bits 0–3 | 11, 12, 13, 14 | 11, 13, 15, 17 | 9, 7, 5, 3 → T0–T3 |

Tie pins 1 and 19 of each buffer to its Y line: U16→Y0, U17→Y1, U18→Y2, U19→Y3. Add a 10k pull-down to each of the 8 bus lines.

**Decoders.** U21 takes T0–T3 and U22 takes N0–N3 on pins 7, 1, 2, 6 (bits 0–3). Pin 3 → +5 V, pin 5 → GND, pin 4 → CLOSED. Outputs a, b, c, d, e, f, g are pins 13, 12, 11, 10, 9, 15, 14, each through 330 Ω to the display. Display common → GND.

**Select.** U20 pin 1 → OPEN, pin 2 → SEL0, pin 3 → SEL1, pins 4–7 → Y0–Y3. Each SEL switch connects its line to +5 V or GND.

**LEDs**
- Ready: RDY → 330 Ω → LED → GND
- Closed: CLOSED → 330 Ω → LED → GND
- Blocked: +5 V → 330 Ω → LED → nBLK
- Selected candidate: +5 V → 1k → LED → Y0…Y3

**Unused inputs** (never leave floating): U2 pin 13 → GND; U11 pins 12, 13 → GND; U20 pin 15 → +5 V, pins 13, 14 → GND.

## Build and test in stages
1. Power rails and clock: a logic probe on CLK should show pulsing.
2. Buttons: each D line reads 1 only while pressed.
3. Register and validation logic: check VALID and MULTI using LEDs.
4. Control flip-flops: ISSUE lights Ready; one vote turns it off.
5. One counter, buffer and decoder, then the other three.

## Operating procedure
1. Power on and press **RESET** (required).
2. For each voter, the officer presses **ISSUE** and the Ready LED lights.
3. The voter presses one button. Ready turning off confirms the vote.
4. After polling, press **CLOSE**.
5. Set SEL1 SEL0 to 00, 01, 10, 11 to read candidates 1–4.

## Verification
The control equations pass a cycle-based software test (needs Python 3):

```bash
cd sim
python3 test_voting.py
```

It covers locked voting, double presses, all multi-button combinations, a held button, a closed poll and 300 random ballots. It models logic behaviour only: it does not check pin wiring, analog timing or the display stage. Test those in Proteus or on the breadboard.

## Limitations and future work
- Each counter rolls over after 99.
- Counts are lost when power is removed; a battery backup would help.
- CLOSE and RESET should be behind a locked cover.
- Possible additions: buzzer, total-votes counter, PCB layout.

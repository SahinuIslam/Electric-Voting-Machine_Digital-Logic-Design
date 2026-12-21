# Building SecureBallot-4 in Proteus

## 1. Pick devices (press P in ISIS)
`74HC14, 74HC175, 74HC74, 74HC08, 74HC32, 4518, 74HC244, 74HC139, 4511, 7SEG-COM-CATHODE, BUTTON, SW-SPDT, LED-GREEN, LED-RED, LED-YELLOW, RES, CAP`

Quantities and reference numbers are in the README bill of materials. Set each part reference to match (U1–U22).

## 2. Power
Use POWER and GROUND terminals for `VCC` and `GND`. Supply pins are usually hidden in Proteus and connect automatically to VCC/GND (5 V).

## 3. Wire with terminal labels
For each pin on Sheets A–D, attach a DEFAULT terminal and type the blue net name exactly. Equal names are connected, so no long wires are needed. Proteus may number the pins of gate parts per unit (U6:A, U6:B, ...); the pin numbers on the sheets still apply.

## 4. External parts
| Nets | Circuit |
|---|---|
| SW1–SW4, SWI | 10k to VCC, BUTTON to GND, 100 nF to GND |
| RESET_n, CLOSE_n | 10k to VCC, BUTTON to GND |
| SEL0, SEL1 | SW-SPDT between VCC and GND |
| N0–N3, T0–T3 | 10k to GND each |
| TEN_a–g, ONE_a–g | 330 Ω to the matching display segment |
| RDY, CLOSED | 330 Ω, LED, GND |
| nBLK | VCC, 330 Ω, LED, nBLK |
| Y0–Y3 | VCC, 1k, LED, Y net |

## 5. Clock
For simulation: do not fit the RC parts, tie U1 pin 13 to GND, leave U1 pin 12 unconnected, and place a **DCLOCK** generator (125 Hz) on net `CLK`. On hardware, use the RC oscillator instead: 100k from pin 12 (net `CLK`) to pin 13 (net `OSC`), and 100 nF from `OSC` to GND.

## 6. Test checklist
| Step | Action | Expected |
|---|---|---|
| 1 | Run, press RESET | All LEDs off except candidate select (none until closed) |
| 2 | Press candidate 1 without ISSUE | Nothing is counted |
| 3 | ISSUE, press candidate 1 | Ready turns on, then off |
| 4 | Press candidate 2 again | Nothing is counted |
| 5 | ISSUE, hold two candidates together | Blocked LED on; no count |
| 6 | Press CLOSE, set SEL = 00 | Display shows 01 |

Buttons in Proteus have a lock/toggle marker: use it to hold two at once.

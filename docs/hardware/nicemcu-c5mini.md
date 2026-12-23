# NiceMCU ESP32-C5 Mini (hardware experiment `nicemcu_c5mini`)

Bench-only support for the NiceMCU ESP32-C5 Mini, as hardware experiment
`hardware_experiments/nicemcu_c5mini/`. The production firmware stays
XIAO ESP32-C5 only; this build is published as a `c5vrx5-hwx-nicemcu_c5mini-*`
prerelease (web flasher, Hardware experiments tab, every flash confirmed).
**No board result yet**: nothing here is a measured sensitivity, grain or
range claim; those stay XIAO-derived until a board comparison exists.

## Board vs XIAO

| | XIAO ESP32-C5 (production) | NiceMCU ESP32-C5 Mini (this experiment) |
|---|---|---|
| Module | ESP32-C5 (HR8 with 8 MB PSRAM optional) | ESP32-C5HF4, 4 MB flash, 384 KB SRAM, no PSRAM |
| Headers | 2x 7-pin, XIAO footprint | 2x 9-pin, 27.9 x 17.8 mm; the C5VRX_JACK_DIY carriers do **not** fit |
| User LED | GPIO27 (IQ-owned) | IO23 (outside every C5VRX pad set) |
| BOOT button | GPIO28 | GPIO28 (GPIO28/EN strap: held at reset = UART download) |
| USB | USB-C, USB Serial/JTAG | USB-C wired straight to the chip (D+/D- through 22 ohm) |
| Antenna | on-board / IPX | on-board via a 0 ohm link; the IPEX path is unfitted per the schematic (verify) |
| PSRAM features | console J IQ frame sweep | unavailable (standard image only) |

Consequences: the app slot shrinks to 0x270000 and the flight log moves to
0x280000 (`partitions.csv` next to `hwx.h`; 4 MB flash), so logs written by a
XIAO build are not readable in this build. The Clock Pin D10 option is
refused: IO10 is DAC bit 1 here.

## Pin map (this experiment)

IQ is the production ULTRAFINE loopback map `{1, 0, 25, 2, 27, 5, 3, 4}`
(GPIO matrix, **no external wiring**); the pads only have to exist on the
package and be uncommitted on the board. The six DAC bits move off the XIAO
baseline because IO23 only drives the LED and IO24 has no pad:

| DAC bit | GPIO | Board pad | Resistor to the video node |
|---|---:|---|---:|
| 0 (LSB) | 6 | IO6 | 8.2 k |
| 1 | 10 | IO10 | 3.9 k |
| 2 | 11 | TXD pad | 2.0 k |
| 3 | 12 | RXD pad | 1.0 k |
| 4 | 8 | IO8 | 470 R |
| 5 (MSB) | 9 | IO9 | 240 R |
| - | - | node to GND | 200 R |

The bench screen and console show GPIO numbers (`6 10 11 12 8 9`), not the
XIAO D names; `tools/dac_check.py` still names D4..D9 in its prose, so map by
position. The video node goes to the AV tip and the 200 ohm load to AV ground.

## Pre-power verification checklist (physical board)

Landmarks below come from `ESP32-C5-Mini-schematics.webp` (repo root): left
header pins 1..9 = 5V, GND, 3V3, EN, IO4, IO3, IO2, IO1, IO0; right header
pins 1..9 = IO5, IO6, IO7, IO8, IO9, IO10, RXD, TXD, IO15. Chip left column
pins 9..19 = IO0..IO10, 20 = TX0 (net TXD), 21 = RX0 (net RXD), 22/23 =
IO13/IO14 (USB D-/D+ through 22 ohm); right column 33..38 = IO23 (LED),
IO24, IO25, IO26, IO27 (open jumper JP12 + NC resistor), IO28 (10K pull-up,
button to GND, 100 nF to GND).

1. **TX/RX pads.** The nets TXD and RXD must touch exactly two places each:
   right header pins 8/7 and chip pins 20/21 (TX0/RX0) - no resistor, LED or
   USB line on them. The pinout image's IO14/IO12 tags disagree; the
   schematic wins. Whether the chip drives TX0/RX0 as GPIO11/12 (the DAC
   map's assumption) or as dedicated UART pins is answered by the bench DAC
   TEST, not by wiring: a mismatch permutes `HWX_DAC_GPIOS` (no rework), and
   if PARLIO cannot drive those pads at all the bits move to IO7/IO15
   (one rework, firmware rebuild).
2. **IO6 and IO10 drive nothing** on the board (schematic nets are straight
   header-to-chip wires; no component near the pads; meter: OL to GND and
   to 3V3, no charging blip).
3. **IO25/IO26 empty and IO27 open** (JP12 unpopulated, NC unfitted): they
   are IQ loopback pads; IO24 carries a net but is outside every C5VRX set.
4. **Flash type**: photograph the flash marking (external 8-pin chip, or the
   shield text if in-package). QIO is assumed; a board that does not boot is
   rebuilt with `CONFIG_ESPTOOLPY_FLASHMODE_DIO`.
5. **Antenna**: photograph the IPEX connector, the 0 ohm link and the
   board-edge antenna trace. Schematic: diplexer U7 (LFD182G45DCHD48) RF out
   (net 2.4G_5G_ANT) reaches the SIG/GND connector through a 0 ohm link and
   an NC resistor; which path is fitted decides onboard vs external antenna.
   Move nothing before the first power-on.

## Bench log

### 2026-12-23 - first picture

- The `nicemcu_c5mini` image boots on the board: 4 MB flash QIO, no PSRAM,
  USB console OK; receiver reaches `stage=ready` on A1/5865 MHz.
- Menu, boot splash and DAC raster display on a bench AV display.
- Live picture: Zeus Nano VTX + Caddx camera on an F722 FC, driven by
  Betaflight over Tramp, Boscam A1 = 5865 MHz at 25 mW; receiver parked on
  A1. Antenna: IPEX connector with a 5.8 GHz RHCP.
- Pre-power checks closed: TXD/RXD nets touch only the header and chip
  TX0/RX0 (schematic); IO6/IO10 read OL to GND and 3V3 (meter); IO25/IO26/
  IO27 open (schematic); QIO boot with no DIO fallback.
- Ladder wired per the pin-map table. Per-bit DAC TEST meter steps not yet
  taken: a displayed picture is strong evidence, the audit is not closed.
- No manual calibration run yet (boot baseline + live servo); no range
  measurement; no XIAO A/B comparison.

## Build and flash

CI lists every `hardware_experiments/<id>/hwx.h` automatically; the
`build-hwx` job overlays that experiment's `sdkconfig.defaults` (4 MB flash,
partition table) and takes the merged image's flash size from it. Locally:

```sh
. "$IDF_PATH/export.sh"
idf.py -B build-nicemcu -DSDKCONFIG=build-nicemcu/sdkconfig -DC5VRX_HWX=nicemcu_c5mini \
  "-DSDKCONFIG_DEFAULTS=sdkconfig.defaults;hardware_experiments/nicemcu_c5mini/sdkconfig.defaults" build
python tools/flash.py PORT --build build-nicemcu --check
```

A blank board that does not answer: hold BOOT while plugging in and add
`--no-key`. Never `idf.py flash` a running receiver (USB line reset hangs it).
Boot sanity: the `FIRMWARE` line, then `HWX id=nicemcu_c5mini ...` with
`dac_gpio=6,10,11,12,8,9`.

## Bench order

1. Menu **DAC TEST**: take the meter steps against the printed GPIO labels
   before judging any picture (a swapped resistor pair gives a scrambled,
   banded picture, as on any build).
2. Then video. A new board has no calibration: run the manual startup
   calibration (menu B full RF optimization; F one filter), keep the board
   report, and regenerate the DC preset from it (`tools/dco_preset.py`; the
   committed preset has one board so far).
3. A/B against the XIAO per [FIELD_TEST.md](../FIELD_TEST.md) in short
   announced windows, and record the result in [FINDINGS.md](../FINDINGS.md)
   and the [research ledger](../RESEARCH_LEDGER.md) before any claim about
   this board.

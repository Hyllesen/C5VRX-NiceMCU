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

1. **Pad identities.** The board's pinout image labels the TX pad IO14, but
   IO14 is believed to be a USB data line and the TX/RX pads to be GPIO11/12
   (UART0). Confirm with the vendor schematic or continuity before soldering
   the 2k/1k resistors; the DAC map above assumes TXD=11, RXD=12.
2. **IO6 and IO10 drive nothing** on the board (no LED, pull or cap): they
   carry DAC bits 0/1 into the resistor ladder.
3. **IO24..IO27 uncommitted**: they are IQ loopback pads; a load on them
   changes the received signal. (IO23 LED and IO28 strap are outside the set.)
4. **Flash type**: 4 MB, QIO assumed as on the XIAO. If the board does not
   boot, rebuild with `CONFIG_ESPTOOLPY_FLASHMODE_DIO`.
5. **Antenna**: with the 0 ohm link fitted the on-board antenna is used;
   moving it to the IPEX position (or fitting the IPEX path) is needed for an
   external antenna. Check your actual board first.
6. Wire the ladder per the table, node to AV tip, 200 ohm to AV ground, keep
   leads short; power over USB-C or Vin 5 V.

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

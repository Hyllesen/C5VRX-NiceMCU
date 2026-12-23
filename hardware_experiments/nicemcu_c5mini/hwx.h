/* C5VRX by Twotoz and the C5VRX contributors: hardware experiment NICEMCU_C5MINI.
 *
 * Built only with -DC5VRX_HWX=nicemcu_c5mini (CI job build-hwx); the production
 * firmware never includes this file. Bench support for the NiceMCU ESP32-C5
 * Mini (ESP32-C5HF4, 4 MB flash, 384 KB SRAM, no PSRAM). Bring-up protocol,
 * wiring table and the pre-power verification checklist:
 * docs/hardware/nicemcu-c5mini.md.
 *
 * IQ: the production ULTRAFINE map {1,0,25,2,27,5,3,4} stays unchanged. It is
 * a GPIO-matrix loopback with no external wiring, so the pads only have to
 * exist on the package and be uncommitted on the board: IO24..IO27 must not
 * drive anything (verify; IO23 is the board's user LED, IO28 the BOOT strap).
 * No HWX_IQ_GPIO_NUMS override.
 *
 * DAC: the XIAO baseline D4..D9 = GPIO {23,24,11,12,8,9} does not fit this
 * board: IO23 only drives the LED and IO24 has no pad. Bits 0/1 move to
 * IO6/IO10; IO10 is then DAC bit 1, so the Clock Pin D10 option is refused
 * (HWX_NO_CLOCK_D10; it would drive IO10 as the 40 MHz clock). Bits 2/3
 * assume the header TX/RX pads are GPIO11/12: the board's pinout image
 * mislabels TX as IO14, which is a USB data line. Verify the pads before
 * wiring (checklist in the doc above).
 *
 * Flash: 4 MB, so sdkconfig.defaults and partitions.csv next to this file
 * shrink the app slot and move the flight log; logs written by a XIAO build
 * are not readable at these offsets. No PSRAM: the standard image only, no
 * console J IQ frame sweep.
 */
#pragma once

#define HWX_NAME "NICEMCU_C5MINI"
/* Six-bit DAC, bit 0 (LSB) .. bit 5 (MSB): IO6, IO10, TXD/GPIO11, RXD/GPIO12, IO8, IO9.
 * A bare comma list: every use site supplies its own braces. */
#define HWX_DAC_GPIOS 6, 10, 11, 12, 8, 9
/* IO10 is DAC bit 1: refuse the Clock Pin D10 option (it would drive IO10). */
#define HWX_NO_CLOCK_D10 1
/* Bench screen and console pad labels (GPIO numbers, not XIAO D names). */
#define HWX_DAC_LABELS "6", "10", "11", "12", "8", "9"

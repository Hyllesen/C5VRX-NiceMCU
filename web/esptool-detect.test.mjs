// The vendored esptool-js must identify the ESP32-C5 by its GET_SECURITY_INFO
// chip ID: ESP32-C5 v1.2 (ROM eco3-20250704) answers the magic register with
// 0x30e1706f, which esptool-js 0.6.1 did not know (esptool-js issue #262).
import test from 'node:test';
import assert from 'node:assert/strict';
import { ESPLoader } from './esptool.js';

test('chip ID 23 selects the ESP32-C5 target with its SPI base', async () => {
  const loader = Object.create(ESPLoader.prototype);
  loader.debug = () => {};
  loader.info = () => {};
  loader.getChipId = async () => 23;
  loader.readSecureDownloadMode = async () => false;
  const rom = await loader.identifyChip();
  assert.equal(rom.CHIP_NAME, 'ESP32-C5');
  assert.equal(rom.SPI_REG_BASE, 0x60003000);
});

#!/usr/bin/env python3
"""C5VRX by Twotoz/contributors: hardware experiment pin maps (hwx.h).

Checks every hardware_experiments/<id>/hwx.h against its board's pads and the
firmware hooks; not electrical timing or FPGA capture. The pad set checked is
the XIAO ESP32-C5's; experiments on other boards state their own map.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
# XIAO ESP32-C5 header pads D0..D10 and the back-side JTAG pads MTMS/MTDI/MTCK/MTDO.
XIAO_PADS = {1, 0, 25, 7, 23, 24, 11, 12, 8, 9, 10, 2, 3, 4, 5}
RESERVED = {13, 14, 27, 28}   # USB D-/D+, user LED, BOOT button


def defines(text):
    out = {}
    for name, value in re.findall(r'^#define (HWX_\w+) (.+)$', text, re.M):
        value = value.strip()
        out[name] = [int(v) for v in value.strip('{}').split(',')] if value.startswith('{') else value
    return out


class HardwareExperiments(unittest.TestCase):
    def experiments(self):
        found = sorted(p.parent for p in (ROOT / 'hardware_experiments').glob('*/hwx.h'))
        self.assertTrue(found)
        return found

    def test_ids_and_pads(self):
        for path in self.experiments():
            with self.subTest(path.name):
                self.assertRegex(path.name, r'^[a-z0-9_]+$')
                d = defines((path / 'hwx.h').read_text())
                self.assertIn('HWX_NAME', d)
                pads = list(d.get('HWX_IQ_GPIO_NUMS', []))
                self.assertIn(len(pads), (0, 8))
                self.assertEqual(len(pads), len(set(pads)), 'a pad is used twice')
                self.assertFalse(set(pads) & RESERVED)
                self.assertLessEqual(set(pads), XIAO_PADS)
                if 'HWX_NO_DAC' not in d:
                    self.assertFalse(set(pads) & {23, 24, 11, 12, 8, 9}, 'DAC pads need HWX_NO_DAC')

    def test_fpga_iq_matches_the_tang_constraints(self):
        d = defines((ROOT / 'hardware_experiments/fpga_iq/hwx.h').read_text())
        self.assertEqual(d['HWX_IQ_GPIO_NUMS'], [1, 0, 25, 7, 10, 5, 3, 4])
        self.assertEqual(set(d), {'HWX_NAME', 'HWX_IQ_GPIO_NUMS', 'HWX_NO_DAC', 'HWX_MENU_ON_IQ'})   # as the J4 table: no extras
        cst = (ROOT / 'hardware_experiments/fpga_iq/tang_primer_25k_dock.cst').read_text()
        balls = dict(re.findall(r'IO_LOC "iq\[(\d)\]" (\w+);', cst))
        self.assertEqual(balls, {'0': 'C11', '1': 'C10', '2': 'B11', '3': 'B10',
                                 '4': 'D11', '5': 'D10', '6': 'G11', '7': 'G10'})

    def test_nicemcu_c5mini_board_map(self):
        """NiceMCU ESP32-C5 Mini: no pads for the two LSB DAC bits (IO23 is its
        LED, IO24 unconnected), IO10 is then DAC bit 1 so the clock option must
        be refused, and the IQ loopback map stays the production one."""
        path = ROOT / 'hardware_experiments/nicemcu_c5mini/hwx.h'
        d = defines(path.read_text())
        self.assertEqual(d['HWX_NAME'].strip('"'), 'NICEMCU_C5MINI')
        self.assertEqual([int(v) for v in d['HWX_DAC_GPIOS'].split(',')], [6, 10, 11, 12, 8, 9])
        self.assertIn('HWX_NO_CLOCK_D10', d)
        self.assertNotIn('HWX_IQ_GPIO_NUMS', d)   # loopback map: no external wiring
        labels = re.findall(r'"([^"]*)"', d['HWX_DAC_LABELS'])
        self.assertEqual(labels, ['6', '10', '11', '12', '8', '9'])
        # the board's header GPIOs (pinout diagram): IO0..IO10, IO12, IO14, IO15.
        # GPIO11 is DAC bit 2 on the pad the vendor calls TXD: the pinout image
        # mislabels that pad IO14, a USB line; the pad identity is a pre-power
        # verification item in docs/hardware/nicemcu-c5mini.md, not a repo fact.
        mini = set(range(0, 11)) | {11, 12, 14, 15}
        dac = set(int(v) for v in d['HWX_DAC_GPIOS'].split(','))
        self.assertLessEqual(dac, mini)
        self.assertFalse(dac & {23, 24}, 'the bits this board cannot pad')
        self.assertFalse(dac & {13, 14}, 'USB data lines')
        # the experiment's 4 MB partition table must end at the flash end
        end = 0
        for row in (path.parent / 'partitions.csv').read_text().splitlines():
            if row.startswith('#') or not row.strip():
                continue
            f = [c.strip() for c in row.split(',')]
            end = max(end, int(f[3], 0) + int(f[4], 0))
        self.assertEqual(end, 4 * 1024 * 1024)

    def test_production_never_includes_an_experiment(self):
        rf = (ROOT / 'main/rf.h').read_text()
        self.assertIn('#ifdef C5VRX_HWX\n#include "hwx.h"\n#endif', rf)
        self.assertIn('#define RF_IQ_GPIO_NUMS {1, 0, 25, 2, 27, 5, 3, 4}', rf)
        cmake = (ROOT / 'main/CMakeLists.txt').read_text()
        self.assertIn('if(C5VRX_HWX)', cmake)
        for name in ('transport.c', 'rf.c', 'experimental.c', 'menu.c', 'receiver.c'):
            source = (ROOT / 'main' / name).read_text()
            for hook in re.findall(r'HWX_\w+', source):
                self.assertIn(hook, {'HWX_NO_DAC', 'HWX_MENU_ON_IQ', 'HWX_DAC_GPIOS', 'HWX_NO_CLOCK_D10'}, name)


if __name__ == '__main__':
    unittest.main()

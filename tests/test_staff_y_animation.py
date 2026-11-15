import hashlib, importlib.util, os, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('staff',ROOT/'tools/fix_staff_y_animation.py')
staff=importlib.util.module_from_spec(spec);spec.loader.exec_module(staff)

class StaffBuildTests(unittest.TestCase):
    def test_wrong_rom_rejected(self):
        with self.assertRaises(ValueError):staff.build(b'not the requested ROM')

    def test_integration(self):
        path=os.getenv('FE3_PAN_PREP_ROM')
        if not path:self.skipTest('FE3_PAN_PREP_ROM is required')
        base=Path(path).read_bytes();out,report=staff.build(base)
        self.assertEqual(len(out),len(base))
        self.assertEqual(out[0x1937e:0x19382],base[0x1937e:0x19382])
        self.assertEqual(out[0x3f1100:0x3f1140],base[0x3f1100:0x3f1140])
        self.assertEqual(out[0x1c1ce:0x1c1d2],bytes.fromhex('2280a4fe'))
        self.assertEqual(out[0x7fde:0x7fe0],(sum(out)&65535).to_bytes(2,'little'))
        self.assertEqual(int.from_bytes(out[0x7fdc:0x7fde],'little')^int.from_bytes(out[0x7fde:0x7fe0],'little'),65535)
        self.assertEqual(hashlib.sha256(out).hexdigest(),report['sha256'])
        with self.assertRaises(ValueError):staff.build(out)

if __name__=='__main__':unittest.main()

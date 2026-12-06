"""Fixture metadanych. Pliki w dev są pustymi znacznikami, bez dostępu do sprzętu."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sprawdz_pi import inspect, report, usb_parent


class PreflightTest(unittest.TestCase):
    def put(self, path, value=""):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(value, encoding="utf-8")
        return dest

    def usb(self, entry, vid, pid, product):
        for field, value in (("idVendor", vid), ("idProduct", pid), ("product", product)):
            self.put(f"sys/class/{entry}/device/{field}", value)

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.put("sys/firmware/devicetree/base/model", "Raspberry Pi 4 Model B Rev 1.4\0")
        self.put("etc/os-release", 'ID=debian\nPRETTY_NAME="Debian GNU/Linux"\n')
        self.put("etc/rpi-issue", "Raspberry Pi reference")
        self.usb("tty/ttyACM3", "1a86", "55d3", "fixture serial")
        self.usb("sound/pcmC3D0c", "0000", "0002", "reSpeaker Lite")
        self.put("sys/class/video4linux/v4l-subdev2/name", "imx708 10-001a\n")
        self.put("sys/class/i2c-dev/i2c-1/name", "fixture controller")
        for device in ("ttyACM3", "snd/pcmC3D0c", "v4l-subdev2", "i2c-1"):
            self.put("dev/" + device)
        self.programs = {x: "/fixture/bin/" + x for x in ("vcgencmd", "rpicam-still", "stress-ng")}

    def results(self, machine="aarch64", bits=64):
        return inspect(self.root, machine, bits, self.programs.get, Path.is_file)

    def failures(self, **args):
        return {name for name, ok, _ in self.results(**args) if not ok}

    def test_inventory_and_exit_status(self):
        with redirect_stdout(StringIO()):
            self.assertEqual(report(self.results()), 0)
            for name in ("ttyACM3", "snd/pcmC3D0c", "v4l-subdev2", "i2c-1"):
                node = self.root / "dev" / name
                node.unlink()
                self.assertEqual(report(self.results()), 1, name)
                node.touch()
        # Zwykłe pliki fixture nigdy nie spełniają produkcyjnego sprawdzenia /dev.
        actual = inspect(self.root, "aarch64", 64, self.programs.get)
        self.assertEqual({name for name, ok, _ in actual if not ok}, {"BUS", "Audio", "CSI", "I²C GPIO"})

    def test_wrong_host_and_image(self):
        self.put("sys/firmware/devicetree/base/model", "Raspberry Pi 5 Model B")
        self.assertEqual(self.failures(), {"Model"})
        (self.root / "etc/rpi-issue").unlink()
        self.assertEqual(self.failures(), {"Model", "System"})
        self.put("etc/rpi-issue", "Raspberry Pi reference")
        self.assertIn("System", self.failures(bits=32))
        self.assertIn("System", self.failures(machine="x86_64"))

    def test_wrong_or_ambiguous_peripherals(self):
        self.usb("tty/ttyUSB7", "1a86", "55d3", "fixture serial")
        self.put("dev/ttyUSB7")
        self.usb("sound/pcmC3D0c", "0000", "0004", "other microphone")
        self.put("sys/class/video4linux/v4l-subdev2/name", "imx219 10-0010")
        self.put("dev/video0")
        self.assertEqual(self.failures(), {"BUS", "Audio", "CSI"})

    def test_usb_ancestor_before_hub(self):
        base = "sys/devices/usb1/1-2"
        self.put(base + "/idVendor", "1d6b")
        self.put(base + "/1-2.3/idVendor", "1a86")
        tty = self.root / base / "1-2.3/1-2.3:1.0/tty/ttyACM3"
        self.assertEqual(usb_parent(tty, self.root.resolve() / "sys")[0], "1a86")

    def test_missing_tools_and_legacy_name(self):
        self.programs.clear()
        self.assertEqual(self.failures(), {"Program / chłodzenie", "Program / obciążenie CPU", "Program / zdjęcie CSI"})
        self.programs["libcamera-still"] = "/fixture/bin/libcamera-still"
        self.assertNotIn("Program / zdjęcie CSI", self.failures())


if __name__ == "__main__":
    unittest.main()

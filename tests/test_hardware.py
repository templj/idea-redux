import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from idea_redux.hardware import linux_devices, mac_devices, windows_devices


class InventoryTests(TestCase):
    def test_windows(self):
        records = [
            {
                "DeviceID": r"USB\VID_1234&PID_00AB\private",
                "Name": "Test DAQ",
                "Status": "OK",
                "Manufacturer": "Example",
            }
        ]
        devices = list(windows_devices(json.dumps(records)))
        self.assertEqual(devices[0]["id"], "1234:00ab")
        self.assertNotIn("private", str(devices))

    def test_mac(self):
        devices = list(
            mac_devices(
                '+-o Hub\n"idVendor" = 1\n+-o DAQ\n"idProduct" = 5\n"idVendor" = 42\n"USB Product Name" = "Test DAQ"'
            )
        )
        self.assertEqual(
            devices, [{"id": "002a:0005", "name": "Test DAQ", "vendor": ""}]
        )

    def test_linux(self):
        with TemporaryDirectory() as folder:
            device = Path(folder) / "usb1"
            device.mkdir()
            (device / "idVendor").write_text("1234\n")
            (device / "idProduct").write_text("0005\n")
            self.assertEqual(list(linux_devices(Path(folder)))[0]["id"], "1234:0005")

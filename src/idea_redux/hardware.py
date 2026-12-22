"""Standalone USB inventory. Uses OS metadata only, without vendor drivers."""

import json
import platform
import re
import subprocess
from pathlib import Path


def mac_devices(output):
    for block in output.split("+-o "):
        props = dict(
            re.findall(
                r'"(idVendor|idProduct|USB Product Name|USB Vendor Name)" = (.*)', block
            )
        )
        if "idVendor" in props and "idProduct" in props:
            yield {
                "id": f"{int(props['idVendor']):04x}:{int(props['idProduct']):04x}",
                "name": props.get("USB Product Name", "").strip('"'),
                "vendor": props.get("USB Vendor Name", "").strip('"'),
            }


def linux_devices(root=Path("/sys/bus/usb/devices")):
    for device in root.iterdir():

        def read(key):
            path = device / key
            return path.read_text().strip() if path.exists() else ""

        vendor, product = read("idVendor"), read("idProduct")
        if vendor and product:
            yield {
                "id": f"{vendor}:{product}",
                "name": read("product"),
                "vendor": read("manufacturer"),
            }


def windows_devices(output):
    for device in json.loads(output or "[]"):
        match = re.match(
            r"USB\\VID_([0-9A-F]{4})&PID_([0-9A-F]{4})", device["DeviceID"], re.I
        )
        if match:
            yield {
                "id": ":".join(match.groups()).lower(),
                "name": device["Name"],
                "vendor": device["Manufacturer"],
                "status": device["Status"],
            }


def inventory():
    system = platform.system()
    if system == "Linux":
        return list(linux_devices())
    if system == "Darwin":
        output = subprocess.check_output(
            ["/usr/sbin/ioreg", "-p", "IOUSB", "-l", "-w0"], timeout=15
        )
        return list(mac_devices(output.decode("utf-8", "replace")))
    if system == "Windows":
        script = """
        $ErrorActionPreference = 'Stop'
        [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
        $devices = @(Get-CimInstance Win32_PnPEntity | Where-Object {
            $_.Present -and $_.DeviceID -like 'USB*'
        } | Select-Object DeviceID,Name,Manufacturer,Status)
        ConvertTo-Json -InputObject $devices -Compress
        """
        output = subprocess.check_output(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
            timeout=30,
        )
        return list(windows_devices(output.decode("utf-8-sig").strip()))
    raise ValueError(f"Unsupported platform: {system}")


def main():
    try:
        devices = inventory()
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise SystemExit(f"USB inventory failed: {exc}") from exc
    print(
        json.dumps(
            {
                "system": platform.system(),
                "architecture": platform.machine(),
                "usb_devices": devices,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

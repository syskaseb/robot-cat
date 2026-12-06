"""Odczyt metadanych jądra i obrazu SD. Żaden węzeł /dev nie jest otwierany."""
from pathlib import Path
import platform
import shutil
import struct
import sys


def read(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace").strip("\0\r\n ")
    except OSError:
        return ""


def usb_parent(entry, sysfs):
    # Klasa tty/ALSA prowadzi przez interfejs do urządzenia USB i jego
    # zapisanych deskryptorów. Pierwszy idVendor należy do urządzenia, nie huba.
    device = (entry / "device").resolve()
    for parent in (device, *device.parents):
        if parent == sysfs or sysfs not in parent.parents:
            break
        vid = read(parent / "idVendor")
        if vid:
            return vid.lower(), read(parent / "idProduct"), read(parent / "product"), parent.name
    return None


def inspect(root, machine, bits, which, is_node=Path.is_char_device):
    checks = []

    def row(label, ok, detail):
        checks.append((label, bool(ok), detail))

    model = read(root / "sys/firmware/devicetree/base/model") or read(root / "proc/device-tree/model")
    row("Model", model.split(" Rev ")[0] == "Raspberry Pi 4 Model B", model or "brak modelu Pi")
    release = read(root / "etc/os-release") or read(root / "usr/lib/os-release")
    os_info = {}
    for line in release.splitlines():
        key, sep, value = line.partition("=")
        if sep:
            os_info[key] = value.strip('"\'')
    name = os_info.get("PRETTY_NAME", "")
    os_id = os_info.get("ID", "")
    rpi_image = (os_id == "raspbian" or "raspberry pi os" in name.lower()
                 or (os_id == "debian" and "raspberry pi" in read(root / "etc/rpi-issue").lower()))
    row("System", rpi_image and machine in ("aarch64", "arm64") and bits == 64,
        f"{name or 'system nierozpoznany'}, arch. {machine}, proces {bits}-bit"
        + ("" if rpi_image else " (brak potwierdzenia Raspberry Pi OS)"))

    sysfs = (root / "sys").resolve()
    classes = sysfs / "class"
    dev = root / "dev"
    for label, directory, patterns, description in (
        ("BUS", "tty", ("ttyUSB*", "ttyACM*", "tty[Cc][Hh]*"), "kandydat WCH dla CH343P"),
        ("Audio", "sound", ("pcmC*D*c",), "wejście USB reSpeaker Lite"),
    ):
        found = []
        matches = []
        for pattern in patterns:
            for entry in sorted((classes / directory).glob(pattern)):
                node = (dev if directory == "tty" else dev / "snd") / entry.name
                usb = usb_parent(entry, sysfs)
                if usb and is_node(node):
                    vid, pid, product, port = usb
                    found.append(f"{node} (USB {port}, {vid}:{pid} {product})")
                    if directory == "tty":
                        expected = (vid, pid.lower()) == ("1a86", "55d3")
                    else:
                        expected = all(word in product.lower() for word in ("respeaker", "lite"))
                    if expected:
                        matches.append(node)
        row(label, len(matches) == 1, description + " — " + (", ".join(found) or "brak")
            + (f" (pasujących: {len(matches)})" if found else ""))

    sensors = [entry.name for entry in sorted((classes / "video4linux").glob("v4l-subdev*"))
               if read(entry / "name").split()[:1] == ["imx708"] and is_node(dev / entry.name)]
    row("CSI", len(sensors) == 1, "IMX708 — " + (", ".join(sensors) or "brak zarejestrowanego podurządzenia"))
    adapter = classes / "i2c-dev/i2c-1"
    i2c_visible = adapter.is_dir() and is_node(dev / "i2c-1")
    row("I²C GPIO", i2c_visible, "/dev/i2c-1 — " + (
        (read(adapter / "name") or "adapter zarejestrowany") if i2c_visible else "brak klasy lub węzła adaptera"))

    for stage, names in (("chłodzenie", ("vcgencmd",)), ("obciążenie CPU", ("stress-ng",)),
                         ("zdjęcie CSI", ("rpicam-still", "libcamera-still"))):
        program = next((path for name in names if (path := which(name))), None)
        row("Program / " + stage, program, program or "brak w PATH: " + " lub ".join(names))
    return checks


def report(checks):
    for label, ok, detail in checks:
        print(f"[{'widać' if ok else 'sprawdź'}] {label}: {detail}")
    if all(ok for _, ok, _ in checks):
        print("Spis kompletny. Potwierdź przewód BUS na adapterze. Sprawność i bezruch wymagają osobnych prób.")
        return 0
    print("Spis niepełny lub inna platforma. Brak odbioru.")
    return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Host: {platform.system()} {platform.release()}")
    sys.exit(report(inspect(Path("/"), platform.machine().lower(), struct.calcsize("P") * 8, shutil.which)))

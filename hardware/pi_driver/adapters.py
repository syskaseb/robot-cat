"""Pi 4B transports. Importing the module does not open a device."""
from contextlib import contextmanager, ExitStack
import hashlib
from pathlib import Path
import socket
import sys
import time

from calibration import integer, pca_config, pulse

ARCHIVE = Path(__file__).resolve().parents[1] / "reference/power-platform-2026-09-23/STServo_Python.zip"
SHA = "f39b7a07324b68571071ce8b36a8e1ded4da5215b77b883ea601dc8e7a21172b"


@contextmanager
def owner():
    # Abstract UNIX socket disappears on process death, even across login sessions.
    with socket.socket(socket.AF_UNIX) as lock:
        lock.bind("\0mruczek-physical-servo-driver")
        yield


def sdk_module():
    if hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() != SHA:
        raise ValueError(f"wrong STS SDK archive: {ARCHIVE}")
    prefix = str(ARCHIVE) + "/STServo_Python/stservo-env"
    sys.path.insert(0, prefix)
    try:
        import scservo_sdk
        if not Path(scservo_sdk.__file__).as_posix().startswith(Path(prefix).as_posix() + "/"):
            raise ValueError("another scservo_sdk was imported first")
        return scservo_sdk
    finally:
        sys.path.remove(prefix)


@contextmanager
def open_st(device, baud):
    sdk = sdk_module()
    port = sdk.PortHandler(device)
    try:
        if not port.setBaudRate(baud):
            raise OSError(f"unsupported baud rate {baud}")
        port.ser.write_timeout = 0.1
        yield ST(sdk, sdk.sms_sts(port))
    finally:
        if port.ser is not None:
            port.closePort()


class ST:
    def __init__(self, sdk, handler):
        self.sdk = sdk
        self.h = handler

    def checked(self, reply, ident, operation):
        *values, result, error = reply
        if result != self.sdk.COMM_SUCCESS or error:
            raise OSError(f"ST {ident} {operation}: transport={result}, status=0x{error:02x}")
        return values[0] if values else None

    def identity(self, ident):
        integer(ident, 0, self.sdk.MAX_ID, "unicast ST ID")
        return self.checked(self.h.ping(ident), ident, "PING/model")

    def read(self, ident, reg):
        return self.checked(self.h.read1ByteTxRx(ident, reg), ident, f"read {reg}")

    def position(self, ident):
        return self.checked(self.h.ReadPos(ident), ident, "read encoder")

    def expect(self, ident, model):
        if self.identity(ident) != model:
            raise ValueError(f"ST {ident}: model differs from measured identity")
        if self.read(ident, self.sdk.SMS_STS_MODE) != 0:
            raise ValueError(f"ST {ident}: single-turn position mode required")

    def torque(self, ident, enable):
        reg = self.sdk.SMS_STS_TORQUE_ENABLE
        self.checked(self.h.write1ByteTxRx(ident, reg, int(enable)), ident, "torque")

    def release(self, ident):
        self.torque(ident, False)
        if self.read(ident, self.sdk.SMS_STS_TORQUE_ENABLE) != 0:
            raise OSError(f"ST {ident}: torque-off readback mismatch")

    def goal(self, ident, raw, speed, acc):
        self.checked(self.h.WritePosEx(ident, raw, speed, acc), ident, "goal")

    def sync(self, commands):
        group = self.h.groupSyncWrite
        try:
            for ident, raw, speed, acc in commands:
                if not self.h.SyncWritePosEx(ident, raw, speed, acc):
                    raise OSError(f"duplicate sync-write ID {ident}")
            self.checked((group.txPacket(), 0), "group", "sync TX")
        finally:
            group.clearParam()

    def assign(self, old, new, model):
        integer(new, 0, self.sdk.MAX_ID, "new ID")
        if old == new:
            raise ValueError("new and old ID must differ")
        self.expect(old, model)
        _, status, _ = self.h.ping(new)
        if status != self.sdk.COMM_RX_TIMEOUT:
            raise ValueError(f"new ID {new} occupied or bus fault ({status})")
        self.release(old)
        # A reply to the address-changing write may already use the new ID.
        try:
            self.checked(self.h.unLockEprom(old), old, "EEPROM unlock")
            result, error = self.h.write1ByteTxRx(old, self.sdk.SMS_STS_ID, new)
            if error or result not in (self.sdk.COMM_SUCCESS, self.sdk.COMM_RX_TIMEOUT):
                self.checked((result, error), old, "write ID")
            if self.identity(new) != model:
                raise OSError("address change not confirmed")
        finally:
            # One physically isolated unit only. Relock whichever address answers.
            locked = False
            for addr in (new, old):
                if self.h.ping(addr) == (model, self.sdk.COMM_SUCCESS, 0):
                    self.checked(self.h.LockEprom(addr), addr, "EEPROM lock")
                    if self.read(addr, self.sdk.SMS_STS_LOCK) != 1:
                        raise OSError(f"ST {addr}: EEPROM lock readback mismatch")
                    locked = True
                    break
            if not locked:
                raise OSError("cannot confirm EEPROM lock; isolate and identify the unit")


class PWM:
    """PCA9685 feeds U1. gate(True) drives BCM17 HIGH and inhibits U1."""
    def __init__(self, bus, gate, address, prescale, period_us, sleep=time.sleep):
        pca_config(address, prescale, period_us)
        self.bus, self.gate, self.address = bus, gate, address
        self.prescale, self.period, self.sleep = prescale, period_us, sleep

    def byte(self, reg, value):
        self.bus.write_byte_data(self.address, reg, value)

    def read(self, reg):
        return self.bus.read_byte_data(self.address, reg)

    def off(self):
        # ALL_LED_OFF_H broadcasts FULL_OFF to individual channel registers.
        self.byte(0xFD, 0x10)

    def setup(self):
        self.gate(True)
        if self.read(0x00) & 0x40:
            raise ValueError("PCA EXTCLK selected; verify oscillator and configuration")
        self.off()
        self.byte(0x00, 0x30)  # SLEEP + auto-increment, individual addressing
        self.byte(0xFE, self.prescale)
        self.byte(0x01, 0x04)  # OUTDRV, normal polarity, latch on STOP
        self.byte(0x00, 0x20)
        self.sleep(0.001)
        self.byte(0x00, 0xA0)  # RESTART after oscillator stabilizes
        self.off()
        if (self.read(0) & 0x7F, self.read(1), self.read(0xFE)) != (0x20, 4, self.prescale):
            raise OSError("PCA timing/mode readback mismatch")
        if any(not self.read(0x09 + 4*i) & 0x10 for i in range(16)):
            raise OSError("PCA full-off readback mismatch")

    def check_running(self):
        if (self.read(0x00) & 0x7F, self.read(1), self.read(0xFE)) != (0x20, 4, self.prescale):
            raise OSError("PCA reset or clock configuration changed")

    def write(self, channel, us, verify=False, *, limits):
        integer(channel, 0, 2, "installed PWM channel")
        n = pulse(us, self.period, limits)
        first = 0x06 + 4*channel
        values = [0, 0, n & 255, n >> 8]
        self.bus.write_i2c_block_data(self.address, first, values)
        if verify and [self.read(first+i) for i in range(4)] != values:
            raise OSError(f"PCA CH{channel}: fresh pulse readback mismatch")


@contextmanager
def open_pwm(config):
    import lgpio
    from smbus import SMBus
    with ExitStack() as stack:
        chip = lgpio.gpiochip_open(0)
        stack.callback(lgpio.gpiochip_close, chip)
        lgpio.gpio_claim_output(chip, 17, 1)
        stack.callback(lgpio.gpio_free, chip, 17)
        def gate(high):
            lgpio.gpio_write(chip, 17, int(high))
        bus = SMBus(1)
        stack.callback(bus.close)
        pwm = PWM(bus, gate, **config)
        stack.callback(pwm.off)
        stack.callback(gate, True)
        pwm.setup()
        yield pwm

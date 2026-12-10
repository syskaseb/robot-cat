"""Offline: neither Linux device modules nor ROS are needed."""
import ast
from contextlib import contextmanager, nullcontext
import io
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
from types import ModuleType, SimpleNamespace

import adapters
import drive
from calibration import GROUPS, LEGS, MG, calibration, template
from motion import Session


def measured():
    cfg = template()
    cfg["pca"] = {"address": 64, "prescale": 121, "period_us": 20000}
    for i, (n, row) in enumerate(cfg["axes"].items()):
        # Deliberately reversed scales, non-planned IDs and asymmetric ranges.
        row.update(min_rad=-0.08, max_rad=0.12, start_rad=0, max_rad_s=0.5,
                   raw_at_min=2100 if n in LEGS else 1590,
                   raw_at_max=1900 if n in LEGS else 1490)
        if n in LEGS:
            row.update(id=i+21, model=42, speed=70, acc=5)
    return cfg


class Port:
    """Return real status frames to the archived packet parser."""
    def __init__(self):
        self.is_using = False
        self.frames = []
        self.pending = b""
        self.units = {}
        self.error = 0

    def add(self, ident):
        data = bytearray(80)
        data[3] = 42
        data[56:58] = (2020).to_bytes(2, "little")
        self.units[ident] = data

    def clearPort(self):
        pass

    def setPacketTimeout(self, length):
        pass

    def isPacketTimeout(self):
        return not self.pending

    def readPort(self, length):
        part, self.pending = self.pending[:length], self.pending[length:]
        return part

    def writePort(self, frame):
        frame = bytes(frame)
        assert frame[:2] == b"\xff\xff" and sum(frame[2:]) % 256 == 255
        self.frames.append(frame)
        addr, op, params = frame[2], frame[4], frame[5:-1]
        if addr in self.units:
            data = self.units[addr]
            payload = b""
            if op == 2:
                reg, count = params
                payload = data[reg:reg+count]
            elif op == 3:
                reg = params[0]
                data[reg:reg+len(params)-1] = params[1:]
                if reg == 5:
                    self.units[params[1]] = self.units.pop(addr)
            status = bytes([addr, len(payload)+2, self.error]) + payload
            self.pending = b"\xff\xff" + status + bytes([~sum(status) & 255])
        return len(frame)


class I2C:
    def __init__(self):
        self.reg = bytearray(256)
        self.writes = []

    def read_byte_data(self, addr, reg):
        return self.reg[reg]

    def write_byte_data(self, addr, reg, val):
        self.writes.append((reg, val))
        self.reg[reg] = val
        if reg == 0xFD:
            for c in range(16):
                self.reg[9+c*4] = val

    def write_i2c_block_data(self, addr, reg, values):
        assert self.reg[0] & 0x20
        self.reg[reg:reg+len(values)] = bytes(values)
        self.writes.append((reg, values))


class DriverTest(unittest.TestCase):
    def setUp(self):
        with patch.dict(sys.modules, {"serial": ModuleType("serial")}):
            self.sdk = adapters.sdk_module()
        self.port = Port()
        self.st = adapters.ST(self.sdk, self.sdk.sms_sts(self.port))
        self.bus = I2C()
        self.gate = Mock()
        self.wait = Mock()
        self.pwm = adapters.PWM(self.bus, self.gate, **measured()["pca"], sleep=self.wait)
        self.cfg = measured()
        self.axes = calibration(self.cfg)
        for n in LEGS:
            self.port.add(self.axes[n].address)
        self.time = 1.0
        self.session = Session(self.st, self.pwm, self.axes, lambda: self.time)

    def cli(self, *args):
        with patch.object(drive, "owner", return_value=nullcontext()), \
             patch.object(drive, "open_st", return_value=nullcontext(self.st)), \
             patch.object(drive.time, "sleep"), patch("sys.stdout", new_callable=io.StringIO):
            drive.execute(drive.parser().parse_args(args))

    def arm_session(self):
        self.pwm.setup()
        self.session.idle()
        for g, names in GROUPS.items():
            self.session.update(g, [0.0]*len(names))
        self.session.tick()

    def test_identify_no_write_then_isolated_id_change(self):
        self.cli("identify", "--id", "21", "--port", "fake")
        self.assertEqual([f[4] for f in self.port.frames], [1, 2, 2, 2, 2])
        with self.assertRaises(ValueError):
            self.st.assign(21, 22, 42)
        self.assertTrue(all(f[4] in (1, 2) for f in self.port.frames))
        self.st.assign(21, 63, 42)
        self.assertEqual(self.st.identity(63), 42)
        self.assertEqual(self.port.units[63][55], 1)
        self.assertNotIn(21, self.port.units)

    def test_jog_serialized_and_disabled(self):
        self.cli("jog-st", "--arm", "--port", "fake", "--id", "21", "--model", "42",
                 "--delta", "-7", "--speed", "70", "--acc", "5")
        writes = [list(f[5:-1]) for f in self.port.frames if f[4] == 3]
        self.assertEqual(writes, [[40,0],[41,5,228,7,0,0,70,0],[40,1],
                                  [41,5,221,7,0,0,70,0],[40,0]])

    def test_refuse_wrong_identity_mode_and_error(self):
        with self.assertRaises(ValueError):
            self.st.expect(21, 43)
        self.port.units[21][33] = 1
        with self.assertRaises(ValueError):
            self.st.expect(21, 42)
        with self.assertRaises(OSError):
            self.st.identity(4)
        self.port.error = 32
        with self.assertRaises(OSError):
            self.st.position(21)
        self.assertTrue(all(f[4] != 3 for f in self.port.frames))

    def test_port_setup_and_pca_reset(self):
        serial = ModuleType("serial")
        serial.EIGHTBITS = 8
        serial.Serial = Mock()
        with patch.dict(sys.modules, {"serial": serial}):
            with adapters.open_st("fake-ch343", 1000000) as st:
                self.assertEqual(st.h.portHandler.baudrate, 1000000)
        serial.Serial.assert_called_once_with(port="fake-ch343", baudrate=1000000, bytesize=8, timeout=0)
        serial.Serial.return_value.close.assert_called_once()
        self.arm_session()
        self.bus.reg[0] = 1
        with self.assertRaisesRegex(OSError, "PCA reset"):
            try:
                self.session.tick()
            finally:
                self.session.stop()
        self.gate.assert_called_with(True)

    def test_real_pwm_transport_and_one_channel_cleanup(self):
        # Exercise the actual GPIO claim/release and i2c-1 acquisition entry point.
        gpio = Mock()
        gpio.gpiochip_open.return_value = 7
        self.bus.close = Mock()
        smbus = SimpleNamespace(SMBus=Mock(return_value=self.bus))
        with patch.dict(sys.modules, {"lgpio": gpio, "smbus": smbus}), \
             patch.object(drive, "owner", return_value=nullcontext()), patch.object(drive.time, "sleep"):
            drive.execute(drive.parser().parse_args(
                "pulse-mg --arm --axis HP --address 0x40 --prescale 121 --period-us 20000 "
                "--min-us 1450 --max-us 1550 --pulse-us 1500".split()))
        gpio.gpio_claim_output.assert_called_once_with(7, 17, 1)
        self.assertEqual([c.args[-1] for c in gpio.gpio_write.call_args_list], [1, 0, 1])
        gpio.gpio_free.assert_called_once_with(7, 17)
        smbus.SMBus.assert_called_once_with(1)
        self.assertEqual([x for x in self.bus.writes if isinstance(x[1], list)], [(10,[0,0,51,1])])
        self.assertTrue(all(self.bus.reg[9+4*i] == 16 for i in range(16)))
        self.assertEqual(self.bus.writes[:6], [(253,16),(0,48),(254,121),(1,4),(0,32),(0,160)])

    def test_quantized_pulses_stay_inside_measured_limits(self):
        from calibration import pulse
        limits = (1490, 1590)
        for period in (19988.0, 20000, 20231.7):
            counts = [pulse(i, period, limits) for i in range(1490, 1591)]
            self.assertEqual(counts, sorted(counts))
            self.assertGreaterEqual(counts[0] * period / 4096, 1490)
            self.assertLessEqual(counts[-1] * period / 4096, 1590)
        self.pwm.setup()
        self.pwm.write(0, 1590, limits=limits)
        self.assertEqual(self.bus.writes[-1], (6, [0, 0, 69, 1]))
        self.bus.reg[1] = 0x14
        with self.assertRaises(OSError):
            self.pwm.check_running()

    def test_empty_pwm_window_before_claiming_gpio(self):
        with patch.object(drive, "owner") as owner:
            with self.assertRaisesRegex(ValueError, "No complete PCA tick"):
                drive.execute(drive.parser().parse_args(
                    "pulse-mg --arm --axis HP --address 64 --prescale 121 --period-us 20000 "
                    "--min-us 1500 --max-us 1501 --pulse-us 1500".split()))
            owner.assert_not_called()
        config = measured()
        config["axes"]["HY"].update(raw_at_min=1498, raw_at_max=1501)
        with self.assertRaisesRegex(ValueError, "fewer than two"):
            calibration(config)

    def test_bad_timing_refuses_gate_and_invalid_data_before_io(self):
        self.bus.reg[0] = 0x40
        with self.assertRaises(ValueError):
            self.pwm.setup()
        self.gate.assert_called_once_with(True)
        with patch.object(drive, "owner", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                drive.execute(drive.parser().parse_args(
                    "pulse-mg --arm --axis TY --address 0x40 --prescale 121 --period-us nan "
                    "--min-us 1400 --max-us 1600 --pulse-us 1500".split()))

    def test_idle_sync_order_slew_and_poll(self):
        self.session.idle()
        self.session.update("head", [0.0, 0.0])
        self.session.tick()
        self.assertFalse(self.session.active)
        self.assertTrue(all(v[40] == 0 for v in self.port.units.values()))
        self.pwm.setup()
        self.session.update("leg", [0.10]*12)
        self.session.update("tail", [0.10])
        self.session.tick()
        self.time += 0.04
        self.session.tick()
        sync = [f for f in self.port.frames if f[4] == 0x83]
        self.assertEqual(len(sync), 1)
        self.assertEqual(sync[0][2], 254)
        self.assertEqual(sync[0][5:7], bytes([41, 7]))
        self.assertEqual(list(sync[0][7:-1:8]), list(range(21, 33)))
        self.assertEqual(sync[0][8:15], bytes([5, 208, 7, 0, 0, 70, 0]))
        self.assertEqual(self.port.frames[-1][5:7], bytes([56,2]))
        self.session.stop()
        self.assertTrue(all(v[40] == 0 for v in self.port.units.values()))
        self.gate.assert_called_with(True)

    def test_timeout_feedback_and_best_effort_release(self):
        self.arm_session()
        del self.port.units[21]
        with self.assertRaises(OSError):
            self.session.tick()
        self.time += .36
        with self.assertRaises(TimeoutError):
            self.session.update("leg", [0.0]*12)
        with self.assertRaises(TimeoutError):
            self.session.tick()
        with self.assertRaisesRegex(OSError, "shutdown incomplete"):
            self.session.stop()
        self.assertTrue(all(v[40] == 0 for v in self.port.units.values()))
        self.gate.assert_called_with(True)
        with self.assertRaises(RuntimeError):
            self.session.tick()

    def delay_bus(self, *args, **kwargs):
        self.time += .36

    def test_stalled_clock_read_prevents_output_enable(self):
        with patch.object(self.pwm, "check_running", side_effect=self.delay_bus):
            with self.assertRaises(TimeoutError):
                self.arm_session()
        self.session.stop()
        self.assertNotIn(False, [c.args[0] for c in self.gate.call_args_list])
        self.assertTrue(all(v[40] == 0 for v in self.port.units.values()))

    def test_expired_during_pwm_write_suppresses_remaining_axes_and_sync(self):
        self.arm_session()
        with patch.object(self.pwm, "write", side_effect=self.delay_bus) as write:
            with self.assertRaises(TimeoutError):
                self.session.tick()
        self.assertEqual(write.call_count, 1)
        self.assertFalse(any(f[4] == 0x83 for f in self.port.frames))
        self.session.stop()

    def test_expiry_in_feedback_detected_in_same_tick(self):
        self.arm_session()

        def slow_position(ident):
            self.delay_bus()
            return 2048

        with patch.object(self.st, "position", side_effect=slow_position):
            with self.assertRaises(TimeoutError):
                self.session.tick()
        self.session.stop()

    def test_incomplete_arm_disarms_even_after_uncertain_write(self):
        self.pwm.setup()
        self.session.idle()
        for group, names in GROUPS.items():
            self.session.update(group, [0.0]*len(names))
        original = self.st.torque
        def fail(ident, enable):
            original(ident, enable)
            if ident == 24 and enable:
                raise OSError("lost ACK")
        with patch.object(self.st, "torque", side_effect=fail):
            with self.assertRaises(OSError):
                try:
                    self.session.tick()
                finally:
                    self.session.stop()
        self.assertTrue(all(v[40] == 0 for v in self.port.units.values()))
        self.assertNotIn(False, [c.args[0] for c in self.gate.call_args_list])

    def test_foreground_bridge_entry_to_both_transports_and_fault_exit(self):
        subscriptions = {}
        node = Mock()
        def subscribe(msg_type, topic, callback, qos):
            subscriptions[topic] = callback
        node.create_subscription.side_effect = subscribe
        ros = ModuleType("rclpy")
        ros.init, ros.shutdown, ros.ok = Mock(), Mock(), lambda: True
        def dispatch(node_arg, timeout_sec):
            self.time += 0.045
            for group, names in GROUPS.items():
                values = [0.03]*len(names)
                if self.time > 1.12 and group == "head":
                    values[0] = 100
                subscriptions[f"/{group}_position_controller/commands"](SimpleNamespace(data=values))
        ros.spin_once = dispatch
        modules = {"rclpy": ros, "rclpy.node": SimpleNamespace(Node=Mock(return_value=node)),
                   "rclpy.qos": SimpleNamespace(QoSProfile=Mock(), ReliabilityPolicy=Mock(),
                                                 DurabilityPolicy=Mock()),
                   "std_msgs": ModuleType("std_msgs"), "std_msgs.msg": SimpleNamespace(Float64MultiArray=list)}
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)/"measured.json"
            path.write_text(json.dumps(self.cfg), encoding="utf-8")
            self.pwm.setup()
            with patch.dict(sys.modules, modules), patch("builtins.input", return_value="ARM"), \
                 patch.object(drive, "owner", return_value=nullcontext()), \
                 patch.object(drive, "open_st", return_value=nullcontext(self.st)), \
                 patch.object(drive, "open_pwm", return_value=nullcontext(self.pwm)), \
                 patch.object(drive, "Session", return_value=self.session), \
                 patch("motion.time.monotonic", side_effect=lambda: self.time), patch("sys.stdout", new_callable=io.StringIO):
                with self.assertRaisesRegex(ValueError, "HY:"):
                    drive.execute(drive.parser().parse_args(["bridge", str(path), "--port", "fake", "--arm"]))
        self.assertTrue(any(f[4] == 0x83 for f in self.port.frames))
        self.assertTrue(all(v[40] == 0 for v in self.port.units.values()))
        self.assertEqual(self.gate.call_args_list[-2].args, (False,))
        self.gate.assert_called_with(True)
        self.assertEqual(set(subscriptions), {f"/{g}_position_controller/commands" for g in GROUPS})
        ros.shutdown.assert_called_once()

    def test_reject_incomplete_duplicate_and_invalid_angles(self):
        with self.assertRaises(ValueError):
            calibration(template())
        self.cfg["axes"]["FL3"]["id"] = 21
        with self.assertRaises(ValueError):
            calibration(self.cfg)
        for bad in ([0], [0, float("nan")], [0, 0.13]):
            with self.assertRaises(ValueError):
                self.session.update("head", bad)
        self.assertFalse(self.session.targets)


def source(path):
    root = Path(__file__).resolve().parents[2]
    # The mechanical worktree may have a sparse checkout.
    if (root/path).exists():
        return (root/path).read_text(encoding="utf-8")
    return subprocess.check_output(["git", "show", "HEAD:"+path], cwd=root).decode()


class RosContractTest(unittest.TestCase):
    def test_publisher_array_order_and_generated_teleop(self):
        path = "src/robot_cat_teleop/robot_cat_teleop/"
        teleop = ast.parse(source(path+"keyboard_teleop.py"))
        assignments = {ast.unparse(n.targets[0]): ast.unparse(n.value)
                       for n in ast.walk(teleop) if isinstance(n, ast.Assign)}
        self.assertEqual(assignments["head_msg.data"], "[pan, tilt]")
        self.assertEqual(assignments["tail_msg.data"], "[self._tail.step(dt)]")
        gait = ast.parse(source("src/robot_cat_gait/robot_cat_gait/gait.py"))
        declarations = [s for s in gait.body if isinstance(s, ast.AnnAssign)
                        and s.target.id in ("LEGS", "JOINT_ORDER")]
        env = {}
        exec(compile(ast.Module(declarations, type_ignores=[]), "gait order", "exec"), env)
        yaml = source("src/robot_cat_description/config/controllers.yaml")
        joint_order = [line.split("- ")[1] for line in yaml.splitlines() if line.startswith("      - ")]
        expected = [n[:2].lower()+"_"+("hip","thigh","calf")[int(n[2])-1]+"_joint" for n in LEGS]
        self.assertEqual(list(env["JOINT_ORDER"]), expected)
        self.assertEqual(joint_order, expected+["neck_pan_joint","head_tilt_joint","tail_joint"])
        self.assertEqual(GROUPS["head"]+GROUPS["tail"], ("HY","HP","TY"))
        cfg = measured()
        cfg["axes"]["TY"]["min_rad"] = -0.19
        args = shlex.split(drive.teleop_command(calibration(cfg)))
        params = dict(v.split(":=") for v in args if ":=" in v)
        self.assertEqual(json.loads(params["head_pan_range"]), [-.08,.12])
        self.assertEqual(json.loads(params["head_tilt_range"]), [-.08,.12])
        self.assertEqual(json.loads(params["tail_range"]), [-.19,.12])
        self.assertAlmostEqual(float(params["tail_step"]), .31/7)
        for key in params:
            self.assertIn(f'self.declare_parameter("{key}"', source(path+"keyboard_teleop.py"))

        # Drive the actual ROS-free teleop state machines, even in a sparse worktree.
        with tempfile.TemporaryDirectory() as work:
            package = Path(work)/"teleop_contract"
            package.mkdir()
            for name in ("__init__", "smoothing", "head", "tail"):
                (package/(name+".py")).write_text(source(path+name+".py"), encoding="utf-8")
            with patch.object(sys, "path", [work, *sys.path]):
                from teleop_contract.head import HeadParams, HeadState
                from teleop_contract.tail import TailParams, TailState
                head = HeadState(HeadParams(*json.loads(params["head_pan_range"]),
                                            *json.loads(params["head_tilt_range"]),
                                            max_rate=float(params["head_max_rate"])))
                tail = TailState(TailParams(*json.loads(params["tail_range"]),
                                            step=float(params["tail_step"])))
                axes = calibration(cfg)
                extremes = set()
                for i in range(120):
                    direction = 1 if i < 60 else -1
                    pan, tilt = head.step(.05, direction, -direction)
                    if i % 3 == 0:
                        extremes.add(tail.press())
                    for joint, angle in zip(MG, (pan, tilt, tail.step(.05))):
                        axes[joint].raw(angle)
                self.assertTrue({axes["TY"].lo, axes["TY"].hi} <= extremes)


if __name__ == "__main__":
    unittest.main()

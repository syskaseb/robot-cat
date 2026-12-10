"""Foreground commissioning and joint-command bridge for the physical Pi."""
import argparse
from contextlib import ExitStack
import json
import shlex
from pathlib import Path
import signal
import sys
import time

from adapters import open_pwm, open_st, owner
from calibration import MG, calibration, integer, number, pca_config, pulse, template
from motion import Session, spin


def parser():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("template", help="print blank per-robot JSON to stdout")
    for offline in ("validate", "teleop-command"):
        sub.add_parser(offline).add_argument("config", type=Path)
    identify = sub.add_parser("identify", help="unicast reads of one isolated ST")
    assign = sub.add_parser("assign-id", help="change the EEPROM ID of one isolated ST")
    jog = sub.add_parser("jog-st", help="one short encoder-relative move")
    pwm = sub.add_parser("pulse-mg", help="one bounded pulse train on one JR")
    bridge = sub.add_parser("bridge", help="drive the three existing ROS command groups")
    bridge.add_argument("config", type=Path)
    for cmd in (identify, assign, jog, bridge):
        cmd.add_argument("--port", required=True, help="identified CH343 serial device")
        cmd.add_argument("--baud", type=int, default=1000000)
    for cmd in (identify, assign, jog):
        cmd.add_argument("--id", type=int, required=True)
    for cmd in (assign, jog):
        cmd.add_argument("--model", type=int, required=True, help="model number observed in identify")
    assign.add_argument("--new-id", type=int, required=True)
    assign.add_argument("--isolated", action="store_true", required=True)
    for cmd in (assign, jog, pwm, bridge):
        cmd.add_argument("--arm", action="store_true", required=True, help="authorize physical writes")
    jog.add_argument("--delta", required=True, type=int, help="signed encoder ticks, at most 32")
    jog.add_argument("--speed", required=True, type=int)
    jog.add_argument("--acc", required=True, type=int)
    pwm.add_argument("--axis", required=True, choices=MG)
    pwm.add_argument("--address", type=lambda x: int(x, 0), required=True)
    pwm.add_argument("--prescale", required=True, type=int)
    pwm.add_argument("--period-us", required=True, type=float)
    pwm.add_argument("--min-us", required=True, type=int)
    pwm.add_argument("--max-us", required=True, type=int)
    pwm.add_argument("--pulse-us", required=True, type=int)
    for cmd in (jog, pwm):
        cmd.add_argument("--hold", type=float, default=0.4, help="hold seconds, 0.05..2")
    return p


def teleop_command(axes):
    params = {}
    for name, key in zip(MG, ("head_pan_range", "head_tilt_range", "tail_range")):
        a = axes[name]
        if not a.lo <= 0 <= a.hi:
            raise ValueError(f"{name}: teleop starts at zero outside the calibrated range")
        params[key] = [float(a.lo), float(a.hi)]
    params["tail_step"] = (axes["TY"].hi - axes["TY"].lo) / 7
    params["head_max_rate"] = float(min(axes["HY"].rate, axes["HP"].rate))
    command = ["ros2", "run", "robot_cat_teleop", "keyboard_teleop", "--ros-args"]
    for key, value in params.items():
        command.extend(["-p", f"{key}:={json.dumps(value)}"])
    return shlex.join(command)


def execute(args):
    if args.cmd == "template":
        print(json.dumps(template(), indent=2))
        return
    if args.cmd in ("bridge", "validate", "teleop-command"):
        config = json.loads(args.config.read_text(encoding="utf-8-sig"))
        axes = calibration(config)
        if args.cmd == "teleop-command":
            print(teleop_command(axes))
            return
        if args.cmd == "validate":
            print("Validated calibration for 12 ST and 3 MG. Offline.")
            return
    if hasattr(args, "id"):
        integer(args.id, 0, 252, "unicast ST ID")
    if hasattr(args, "hold") and not 0.05 <= number(args.hold, "hold") <= 2:
        raise ValueError("hold outside 0.05..2 seconds")
    if args.cmd == "jog-st":
        integer(args.delta, -32, 32, "relative encoder step")
        integer(args.speed, 1, 32767, "speed")
        integer(args.acc, 1, 254, "acceleration")
    if args.cmd == "pulse-mg":
        settings = dict(address=args.address, prescale=args.prescale, period_us=args.period_us)
        pca_config(**settings)
        for width in (args.min_us, args.pulse_us, args.max_us):
            pulse(width, args.period_us)
        limits = (args.min_us, args.max_us)
        count = pulse(args.pulse_us, args.period_us, limits)
        print(f"PCA {count} ticks, expected {count * args.period_us / 4096:.3f} us")
    if args.cmd == "bridge":
        # Check the target Python environment before opening the buses.
        from rclpy.node import Node
        from std_msgs.msg import Float64MultiArray
    with ExitStack() as stack:
        stack.enter_context(owner())
        if args.cmd in ("pulse-mg", "bridge"):
            pwm = stack.enter_context(open_pwm(settings if args.cmd == "pulse-mg" else config["pca"]))
        if args.cmd == "pulse-mg":
            pwm.write(MG.index(args.axis), args.pulse_us, verify=True, limits=limits)
            pwm.gate(False)
            time.sleep(args.hold)
            return
        st = stack.enter_context(open_st(args.port, args.baud))
        if args.cmd == "bridge":
            session = Session(st, pwm, axes)
            stack.callback(session.stop)
            session.idle()
            if input("Idle, ST released, U1 inhibited. Type ARM to accept fresh 12/2/1 commands: ") != "ARM":
                raise ValueError("not armed")
            spin(session)
        elif args.cmd == "identify":
            model = st.identity(args.id)
            print(f"ID={args.id} model={model} mode={st.read(args.id, st.sdk.SMS_STS_MODE)} "
                  f"torque={st.read(args.id, st.sdk.SMS_STS_TORQUE_ENABLE)} "
                  f"encoder={st.position(args.id)}")
        elif args.cmd == "assign-id":
            st.assign(args.id, args.new_id, args.model)
            print(f"Locked and confirmed ID {args.new_id}. Verify again after power cycle.")
        else:
            st.expect(args.id, args.model)
            stack.callback(st.release, args.id)
            st.release(args.id)
            current = integer(st.position(args.id), 0, 4095, "single-turn position")
            target = integer(current + args.delta, 0, 4095, "target across encoder seam")
            st.goal(args.id, current, args.speed, args.acc)
            st.torque(args.id, True)
            st.goal(args.id, target, args.speed, args.acc)
            time.sleep(args.hold)
            print(f"start={current} goal={target} observed={st.position(args.id)}")


def terminate(signum, frame):
    raise KeyboardInterrupt


def main():
    args = parser().parse_args()
    signal.signal(signal.SIGTERM, terminate)
    try:
        execute(args)
    except KeyboardInterrupt:
        return 130
    except (EOFError, OSError, ValueError, ImportError, RuntimeError, KeyError, TypeError) as exc:
        print(f"Stopped: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

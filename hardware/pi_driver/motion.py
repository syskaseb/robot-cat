"""One foreground session, monotonic deadlines, no autonomous gait or retry."""
import math
import time
from calibration import GROUPS, LEGS, MG

TIMEOUT = 0.35
PERIOD = 0.04


class Session:
    def __init__(self, st, pwm, axes, clock=time.monotonic):
        self.st, self.pwm, self.axes, self.clock = st, pwm, axes, clock
        self.targets = {}
        self.received = {}
        self.commanded = {}
        self.owned_ids = []
        self.active = self.closed = False
        self.last = None
        self.poll = 0

    def idle(self):
        for name in LEGS:
            a = self.axes[name]
            self.st.expect(a.address, a.model)
            self.owned_ids.append(a.address)
            self.st.release(a.address)

    def update(self, group, angles):
        if self.active and self.clock() - self.received[group] >= TIMEOUT:
            raise TimeoutError(f"{group}: expired stream resumed")
        names = GROUPS[group]
        if len(angles) != len(names):
            raise ValueError(f"{group}: expected {len(names)} joint angles")
        for name, angle in zip(names, angles):
            self.axes[name].raw(angle)  # validate the entire group before accepting any
        self.targets.update(zip(names, angles))
        self.received[group] = self.clock()

    def fresh(self):
        now = self.clock()
        return all(g in self.received and now-self.received[g] < TIMEOUT for g in GROUPS)

    def require_fresh(self):
        if not self.fresh():
            raise TimeoutError("leg/head/tail command expired during bus transaction")

    def start(self):
        for name in LEGS:
            a = self.axes[name]
            raw = self.st.position(a.address)
            self.require_fresh()
            self.commanded[name] = a.radians(raw)
            self.st.goal(a.address, raw, a.speed, a.acc)
        for name in MG:
            a = self.axes[name]
            self.require_fresh()
            self.commanded[name] = a.start
            self.pwm.write(a.address, a.raw(a.start), verify=True, limits=sorted((a.raw_lo, a.raw_hi)))
        for ident in self.owned_ids:
            if not self.fresh():
                raise TimeoutError("command expired during arming")
            self.st.torque(ident, True)
        self.pwm.check_running()
        self.require_fresh()
        self.pwm.gate(False)
        self.require_fresh()
        self.active = True
        self.last = self.clock()

    def tick(self):
        if self.closed:
            raise RuntimeError("session closed")
        if not self.fresh():
            if self.active:
                raise TimeoutError("missing fresh leg/head/tail command")
            return
        if not self.active:
            self.start()
            return
        now = self.clock()
        if now-self.last > TIMEOUT:
            raise TimeoutError("control loop stalled")
        dt = min(now-self.last, PERIOD)
        self.last = now
        self.pwm.check_running()
        self.require_fresh()
        commands = []
        for name, a in self.axes.items():
            previous = self.commanded[name]
            delta = self.targets[name]-previous
            angle = previous + math.copysign(min(abs(delta), a.rate*dt), delta)
            # Directly use the validated endpoint when the step reaches it.
            if abs(delta) <= a.rate*dt:
                angle = self.targets[name]
            self.commanded[name] = angle
            if name in LEGS:
                commands.append((a.address, a.raw(angle), a.speed, a.acc))
            else:
                self.pwm.write(a.address, a.raw(angle), limits=sorted((a.raw_lo, a.raw_hi)))
                self.require_fresh()
        self.st.sync(commands)
        self.require_fresh()
        # SYNC_WRITE has no per-servo ACK. Check one live servo on each tick.
        a = self.axes[LEGS[self.poll]]
        self.poll = (self.poll + 1) % len(LEGS)
        if self.st.read(a.address, self.st.sdk.SMS_STS_TORQUE_ENABLE) != 1:
            raise OSError(f"{a.name}: lost torque/servo reset")
        self.require_fresh()
        a.radians(self.st.position(a.address))
        self.require_fresh()

    def stop(self):
        if self.closed:
            return
        self.active = False
        self.closed = True
        errors = []
        for fn, args in [(self.pwm.gate, (True,)), (self.pwm.off, ())] + [
                (self.st.release, (ident,)) for ident in self.owned_ids]:
            try:
                fn(*args)
            except Exception as exc:
                errors.append(str(exc))
        if errors:
            raise OSError("shutdown incomplete; cut S1/S0: " + ", ".join(errors))


def spin(session):
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
    from std_msgs.msg import Float64MultiArray
    rclpy.init(args=[])
    try:
        node = Node("mruczek_pi_servos")
        try:
            qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                             durability=DurabilityPolicy.VOLATILE)
            for group in GROUPS:
                node.create_subscription(Float64MultiArray, f"/{group}_position_controller/commands",
                                         lambda msg, g=group: session.update(g, msg.data), qos)
            # Physical watchdog always uses wall monotonic time, including on an idle graph.
            due = time.monotonic()
            while rclpy.ok():
                rclpy.spin_once(node, timeout_sec=max(0.0, due-time.monotonic()))
                if rclpy.ok() and time.monotonic() >= due:
                    session.tick()
                    due = time.monotonic()+PERIOD
        finally:
            try:
                session.stop()
            finally:
                node.destroy_node()
    finally:
        if rclpy.ok():
            rclpy.shutdown()

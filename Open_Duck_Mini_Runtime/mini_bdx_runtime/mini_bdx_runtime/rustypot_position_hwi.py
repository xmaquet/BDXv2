import math
import time

import numpy as np
from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.feetech_io import open_feetech_io


class HWI:
    def __init__(self, duck_config: DuckConfig, usb_port: str = "/dev/ttyACM0"):

        self.duck_config = duck_config

        # Order matters here
        self.joints = {
            "left_hip_yaw": 20,
            "left_hip_roll": 21,
            "left_hip_pitch": 22,
            "left_knee": 23,
            "left_ankle": 24,
            "neck_pitch": 30,
            "head_pitch": 31,
            "head_yaw": 32,
            "head_roll": 33,
            # "left_antenna": None,
            # "right_antenna": None,
            "right_hip_yaw": 10,
            "right_hip_roll": 11,
            "right_hip_pitch": 12,
            "right_knee": 13,
            "right_ankle": 14,
        }

        self.zero_pos = {
            "left_hip_yaw": 0,
            "left_hip_roll": 0,
            "left_hip_pitch": 0,
            "left_knee": 0,
            "left_ankle": 0,
            "neck_pitch": 0,
            "head_pitch": 0,
            "head_yaw": 0,
            "head_roll": 0,
            # "left_antenna":0,
            # "right_antenna":0,
            "right_hip_yaw": 0,
            "right_hip_roll": 0,
            "right_hip_pitch": 0,
            "right_knee": 0,
            "right_ankle": 0,
        }

        self.init_pos = {
            "left_hip_yaw": 0.002,
            "left_hip_roll": 0.053,
            "left_hip_pitch": -0.63,
            "left_knee": 1.368,
            "left_ankle": -0.784,
            "neck_pitch": 0.0,
            "head_pitch": 0.0,
            "head_yaw": 0,
            "head_roll": 0,
            # "left_antenna": 0,
            # "right_antenna": 0,
            "right_hip_yaw": -0.003,
            "right_hip_roll": -0.065,
            "right_hip_pitch": 0.635,
            "right_knee": 1.379,
            "right_ankle": -0.796,
        }

        self.joints_offsets = self.duck_config.joints_offset
        self.joints_sign = self.duck_config.joints_sign

        self.kps = np.ones(len(self.joints)) * 32  # default kp
        self.kds = np.ones(len(self.joints)) * 0  # default kd
        self.low_torque_kps = np.ones(len(self.joints)) * 2

        self.io = open_feetech_io(usb_port, 1000000)

    # Rampe vers init_pos (pose marche). Distinct de la rampe consignes 0,6 s retirée (D-031).
    MOVE_KP = 8
    POSE_MOVE_S = 3.0
    POSE_PERIOD_S = 0.05
    KP_RAMP_S = 1.0

    def set_kps(self, kps):
        self.kps = kps
        self.io.set_kps(list(self.joints.values()), self.kps)

    def set_kds(self, kds):
        self.kds = kds
        self.io.set_kds(list(self.joints.values()), self.kds)

    def set_kp(self, id, kp):
        self.io.set_kps([id], [kp])

    @staticmethod
    def ease_cosine(u: float) -> float:
        u = min(1.0, max(0.0, float(u)))
        return 0.5 - 0.5 * math.cos(math.pi * u)

    def goto_positions(
        self,
        joints_positions,
        duration_s: float | None = None,
        period: float | None = None,
        should_stop=None,
    ) -> bool:
        """Rampe cosine depuis le présent jusqu'aux cibles. False si interrompu."""
        duration_s = self.POSE_MOVE_S if duration_s is None else float(duration_s)
        period = self.POSE_PERIOD_S if period is None else float(period)
        names = [n for n in self.joints.keys() if n in joints_positions]
        if duration_s <= 0:
            self.set_position_all(joints_positions)
            return True
        present = self.get_present_positions()
        if present is None:
            self.set_position_all(joints_positions)
            time.sleep(duration_s)
            return True
        present_names = list(self.joints.keys())
        start = {}
        for i, n in enumerate(present_names):
            if n in joints_positions and i < len(present):
                start[n] = float(present[i])
        for n in names:
            if n not in start:
                start[n] = float(joints_positions[n])
        t0 = time.time()
        duration_s = max(0.5, duration_s)
        while True:
            if should_stop is not None and should_stop():
                return False
            u = min(1.0, (time.time() - t0) / duration_s)
            s = self.ease_cosine(u)
            now = {
                n: start[n] + (float(joints_positions[n]) - start[n]) * s
                for n in names
            }
            self.set_position_all(now)
            if u >= 1.0:
                return True
            time.sleep(period)

    def present_dict(self):
        present = self.get_present_positions()
        if present is None:
            return None
        names = list(self.joints.keys())
        return {
            n: float(present[i])
            for i, n in enumerate(names)
            if i < len(present)
        }

    def arm_at_present(self) -> None:
        """Consigne = pose actuelle, puis couple à MOVE_KP. Évite le claquage vers l'ancienne goal."""
        ids = list(self.joints.values())
        pose = self.present_dict()
        if pose is not None:
            self.set_position_all(pose)
            time.sleep(0.05)
        try:
            self.io.enable_torque(ids)
        except Exception:
            pass
        self.io.set_kps(ids, [self.MOVE_KP] * len(ids))
        self.io.set_kds(ids, [0] * len(ids))
        time.sleep(0.1)

    def ramp_kps(self, start_kps, end_kps, duration_s: float | None = None) -> None:
        ids = list(self.joints.values())
        duration_s = self.KP_RAMP_S if duration_s is None else float(duration_s)
        start_kps = [float(x) for x in start_kps]
        end_kps = [float(x) for x in end_kps]
        if duration_s <= 0:
            self.io.set_kps(ids, end_kps)
            self.kps = list(end_kps)
            return
        steps = max(1, int(duration_s / self.POSE_PERIOD_S))
        for i in range(1, steps + 1):
            s = i / steps
            now = [int(round(a + (b - a) * s)) for a, b in zip(start_kps, end_kps)]
            self.io.set_kps(ids, now)
            time.sleep(self.POSE_PERIOD_S)
        end_i = [int(round(x)) for x in end_kps]
        self.io.set_kps(ids, end_i)
        self.kps = list(end_i)

    def turn_on(self, duration_s: float | None = None):
        ids = list(self.joints.values())
        self.arm_at_present()
        print("turn on : hold present")

        reached = self.goto_positions(self.init_pos, duration_s=duration_s)
        print("turn on : init pos reached" if reached else "turn on : init pos interrupted")

        t0 = time.time()
        while time.time() - t0 < 0.4:
            self.set_position_all(self.init_pos)
            time.sleep(self.POSE_PERIOD_S)

        final_kps = list(self.kps)
        self.ramp_kps([self.MOVE_KP] * len(ids), final_kps)
        print("turn on : high kps")

    def turn_off(self):
        self.io.disable_torque(list(self.joints.values()))

    def _joint_sign(self, joint_name: str) -> float:
        return float(self.joints_sign.get(joint_name, 1.0))

    @staticmethod
    def software_velocity(joint_name, vel, signs) -> float:
        """Bus velocity → software frame (same sign as positions)."""
        return float(signs.get(joint_name, 1.0)) * float(vel)

    def _offset_bus(self, joint_name: str) -> float:
        """Offset bus dans (-π, π] — évite consignes > π quand offset EEPROM ≈ π."""
        return self._wrap_pi(self.joints_offsets[joint_name])

    def bus_from_software(self, joint_name: str, software: float) -> float:
        return self._clamp_pi(
            self._joint_sign(joint_name) * software + self._offset_bus(joint_name)
        )

    @staticmethod
    def _wrap_pi(angle: float) -> float:
        return (angle + math.pi) % (2 * math.pi) - math.pi

    @staticmethod
    def _clamp_pi(angle: float) -> float:
        """Sature dans [−π, π]. Ne pas wrapper : π+δ → −π+δ envoie le STS par le long chemin (~360°) et casse les brides."""
        return max(-math.pi, min(math.pi, angle))

    @staticmethod
    def _closest_bus_goal(current_bus: float, target_bus: float) -> float:
        goal = target_bus
        while goal - current_bus > math.pi:
            goal -= 2 * math.pi
        while goal - current_bus < -math.pi:
            goal += 2 * math.pi
        return goal

    def software_from_bus(self, joint_name: str, bus: float) -> float:
        delta = self._wrap_pi(bus - self._offset_bus(joint_name))
        return self._joint_sign(joint_name) * delta

    def read_bus(self, joint_name: str, retries: int = 3) -> float:
        sid = self.joints[joint_name]
        last_err: Exception | None = None
        for _ in range(retries):
            try:
                raw = self.io.read_present_position([sid])
                return float(raw[0] if isinstance(raw, (list, tuple)) else raw)
            except Exception as e:
                last_err = e
                time.sleep(0.05)
        raise RuntimeError(f"read_present_position ID {sid} failed") from last_err

    def _bus_near_offset(self, bus: float, offset: float) -> float:
        """Position bus dans la même branche 2π que l'offset (|Δ| ≤ π)."""
        return offset + self._wrap_pi(bus - offset)

    def bus_goal_for_software(
        self, joint_name: str, software: float, current_bus: float | None = None
    ) -> float:
        offset = self._offset_bus(joint_name)
        sign = self._joint_sign(joint_name)
        goal = offset + sign * software
        if current_bus is not None:
            current = self._bus_near_offset(current_bus, offset)
            while goal - current > math.pi:
                goal -= 2 * math.pi
            while goal - current < -math.pi:
                goal += 2 * math.pi
        return self._clamp_pi(goal)

    def set_position(self, joint_name, pos):
        """
        pos is in radians
        """
        id = self.joints[joint_name]
        current = self.read_bus(joint_name)
        goal = self.bus_goal_for_software(joint_name, pos, current)
        self.io.write_goal_position([id], [goal])
        return current, goal

    def set_position_all(self, joints_positions):
        """
        joints_positions is a dictionary with joint names as keys and joint positions as values
        Warning: expects radians
        """
        joint_names = list(joints_positions.keys())
        ids = [self.joints[joint] for joint in joint_names]
        try:
            present = self.io.read_present_position(ids)
            buses = []
            for joint, cur in zip(joint_names, present):
                software = joints_positions[joint]
                buses.append(
                    self.bus_goal_for_software(joint, software, float(cur))
                )
        except Exception:
            buses = [
                self.bus_from_software(joint, joints_positions[joint])
                for joint in joint_names
            ]

        self.io.write_goal_position(ids, buses)

    def get_present_positions(self, ignore=[]):
        """
        Returns the present positions in radians
        """

        try:
            present_positions = self.io.read_present_position(
                list(self.joints.values())
            )
        except Exception as e:
            print(e)
            return None

        present_positions = [
            self.software_from_bus(joint, pos)
            for joint, pos in zip(self.joints.keys(), present_positions)
            if joint not in ignore
        ]
        return np.array(np.around(present_positions, 3))

    def get_present_velocities(self, rad_s=True, ignore=[]):
        """
        Returns the present velocities in rad/s (default) or rev/min
        """
        try:
            present_velocities = self.io.read_present_velocity(
                list(self.joints.values())
            )
        except Exception as e:
            print(e)
            return None

        present_velocities = [
            self.software_velocity(joint, vel, self.joints_sign)
            for joint, vel in zip(self.joints.keys(), present_velocities)
            if joint not in ignore
        ]

        return np.array(np.around(present_velocities, 3))

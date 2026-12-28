"""Actions Tests accessoires (D-018), alignées sur le banc SSH. Pas de marche."""

from __future__ import annotations

import os
import threading
import time
from typing import Any


class AccessoryTests:
    def __init__(self, sts: Any = None) -> None:
        self.sts = sts
        self._lock = threading.Lock()
        self._eyes: Any = None
        self._projector: Any = None
        self._sounds: Any = None
        self._hwi: Any = None
        self._rest_stop = threading.Event()
        self._rest_thread: threading.Thread | None = None
        self._rest_holding = False
        self._hold_kind = ""
        self.last_result = ""
        self.last_state: dict[str, Any] | None = None
        self._pad_ctrl: Any = None

    def dispatch(self, action: str, sound: str | None = None) -> str:
        try:
            if action == "list_sounds":
                return self._list_sounds()
            if action == "speaker":
                return self._speaker(sound)
            if action in ("rest_pose", "walk_pose"):
                return self._toggle_pose(action)
            if action in ("pad_xbox", "pad_tablet"):
                return self._pad_map("xbox" if action == "pad_xbox" else "tablet")
            fn = {
                "eyes_steady": self._eyes_steady,
                "eyes_blink": self._eyes_blink,
                "projector": self._projector_toggle,
                "antennas_wiggle": self._antennas_wiggle,
                "antennas_pulse": self._antennas_pulse,
            }.get(action)
            if fn is None:
                return f"action inconnue: {action}"
            return fn()
        except Exception as e:
            return f"{action} erreur: {e}"

    def bind_pad(self, ctrl: Any) -> None:
        self._pad_ctrl = ctrl

    def _pad_map(self, mapping: str) -> str:
        if self._pad_ctrl is None or not hasattr(self._pad_ctrl, "set_pad_map"):
            return self._set_state("pad_xbox", False, "Pad : pont non prêt")
        name = self._pad_ctrl.set_pad_map(mapping)
        xbox = name == "xbox"
        if xbox:
            return self._set_state(
                "pad_xbox",
                True,
                "Pad Xbox : stick G/D = latéral, slider = lacet ±1 (labels Piloter faux)",
            )
        return self._set_state(
            "pad_tablet",
            False,
            "Pad tablette : stick G/D = lacet, slider = latéral",
        )

    def release_hw(self) -> None:
        """Libère le Waveshare (marche / démo / halt). Couple OFF."""
        self._rest_stop.set()
        t = self._rest_thread
        if t is not None and t.is_alive():
            t.join(timeout=2.5)
        self._close_hwi(disable_torque=True)
        self._rest_holding = False
        self._hold_kind = ""
        self._rest_thread = None
        if self.sts is not None:
            self.sts.resume()

    def _set_state(self, action: str, active: bool, message: str) -> str:
        self.last_state = {
            "type": "test_state",
            "v": 1,
            "action": action,
            "active": active,
            "message": message,
        }
        return message

    def _ensure_eyes(self):
        if self._eyes is None:
            from mini_bdx_runtime.eyes import Eyes

            self._eyes = Eyes(auto_start=False)
        return self._eyes

    def _ensure_projector(self):
        if self._projector is None:
            from mini_bdx_runtime.projector import Projector

            self._projector = Projector()
        return self._projector

    def _ensure_sounds(self):
        if self._sounds is None:
            from mini_bdx_runtime.sounds import Sounds, default_assets_directory

            self._sounds = Sounds(volume=1.0, sound_directory=default_assets_directory())
        return self._sounds

    def _list_sounds(self) -> str:
        sounds = self._ensure_sounds()
        if getattr(sounds, "ok", False):
            names = sounds.expression_names()
        else:
            names = []
        self.last_state = {"type": "test_catalog", "v": 1, "sounds": names}
        if not names:
            return "Haut-parleur : aucun WAV"
        return f"sons: {len(names)}"

    @staticmethod
    def _pose_label(action: str) -> str:
        return "Attente marche" if action == "walk_pose" else "Repos"

    def _toggle_pose(self, action: str) -> str:
        label = self._pose_label(action)
        if self._rest_holding and self._hold_kind == action:
            self.release_hw()
            return self._set_state(action, False, f"{label} : couple OFF")
        if self._rest_holding or (
            self._rest_thread is not None and self._rest_thread.is_alive()
        ):
            prev = self._hold_kind
            self.release_hw()
            if prev and prev != action:
                self._set_state(prev, False, f"{self._pose_label(prev)} : couple OFF")
        self._rest_stop.clear()
        self._rest_holding = True
        self._hold_kind = action
        self._rest_thread = threading.Thread(
            target=self._run_pose, args=(action,), name=f"test_{action}", daemon=True
        )
        self._rest_thread.start()
        return self._set_state(action, True, f"{label} : mise en position")

    def _run_pose(self, action: str) -> None:
        label = self._pose_label(action)
        try:
            if self.sts is not None:
                self.sts.pause()
                time.sleep(0.4)
            from mini_bdx_runtime.duck_config import DuckConfig
            from mini_bdx_runtime.rustypot_position_hwi import HWI

            cfg = DuckConfig()
            hwi = HWI(cfg)
            self._hwi = hwi
            names = list(hwi.joints.keys())
            ids = list(hwi.joints.values())
            if action == "walk_pose":
                targets = {name: float(hwi.init_pos[name]) for name in names}
                hold_kps = [30] * len(ids)
                hold_kps[5:9] = [8, 8, 8, 8]
            else:
                targets = {name: cfg.rest_software(name) for name in names}
                hold_kps = [16] * len(ids)
            hwi.arm_at_present()
            reached = hwi.goto_positions(
                targets, should_stop=self._rest_stop.is_set
            )
            if not reached or self._rest_stop.is_set():
                return
            hwi.ramp_kps([hwi.MOVE_KP] * len(ids), hold_kps)
            self.last_state = {
                "type": "test_state",
                "v": 1,
                "action": action,
                "active": True,
                "message": f"{label} : couple ON",
            }
            while not self._rest_stop.wait(0.2):
                hwi.set_position_all(targets)
        except Exception as e:
            self.last_state = {
                "type": "test_state",
                "v": 1,
                "action": action,
                "active": False,
                "message": f"{label} : {e}",
            }
            print(f"[ble_test] {action} {e}", flush=True)
        finally:
            self._close_hwi(disable_torque=True)
            self._rest_holding = False
            self._hold_kind = ""
            self._rest_thread = None
            if self.sts is not None:
                self.sts.resume()

    def _close_hwi(self, disable_torque: bool = True) -> None:
        hwi = self._hwi
        self._hwi = None
        if hwi is None:
            return
        if disable_torque:
            try:
                hwi.io.disable_torque(list(hwi.joints.values()))
            except Exception:
                pass
        io = getattr(hwi, "io", None)
        if io is None:
            return
        for name in ("close", "disconnect"):
            fn = getattr(io, name, None)
            if callable(fn):
                try:
                    fn()
                except Exception:
                    pass
                return

    def _eyes_steady(self) -> str:
        with self._lock:
            eyes = self._ensure_eyes()
            if eyes.steady_on and not eyes.is_blinking():
                eyes.set_off()
                return self._set_state("eyes_steady", False, "Yeux : OFF")
            eyes.set_on()
            return self._set_state("eyes_steady", True, "Yeux : ON (fixe)")

    def _eyes_blink(self) -> str:
        with self._lock:
            eyes = self._ensure_eyes()
            if eyes.is_blinking():
                eyes.set_off()
                return self._set_state("eyes_blink", False, "Yeux : clignotement OFF")
            eyes.start_blink()
            return self._set_state("eyes_blink", True, "Yeux : clignotement ON")

    def _projector_toggle(self) -> str:
        with self._lock:
            projector = self._ensure_projector()
            projector.switch()
            etat = "ON" if projector.on else "OFF"
            return self._set_state("projector", projector.on, f"Projecteur : {etat}")

    def _speaker(self, sound: str | None) -> str:
        sounds = self._ensure_sounds()
        if not getattr(sounds, "ok", False):
            return "Haut-parleur indisponible"
        if not sound:
            return "Haut-parleur : fichier manquant"
        name = os.path.basename(str(sound))
        if name not in sounds.sounds:
            return f"Son inconnu : {name}"
        sounds.play(name)
        message = self._set_state("speaker", True, f"Haut-parleur : {name}")
        if self.last_state is not None:
            self.last_state["sound"] = name
        return message

    def _antennas_wiggle(self) -> str:
        threading.Thread(target=self._run_wiggle, daemon=True).start()
        return self._set_state("antennas_wiggle", True, "Antennes : oscillation 2 s")

    def _antennas_pulse(self) -> str:
        threading.Thread(target=self._run_pulse, daemon=True).start()
        return self._set_state("antennas_pulse", True, "Antennes : 90°")

    def _run_wiggle(self) -> None:
        from mini_bdx_runtime.antennas import Antennas

        antennas = Antennas()
        try:
            antennas.oscillate(duration=2.0, frequency=1.0)
        finally:
            antennas.stop()
            self.last_state = {
                "type": "test_state",
                "v": 1,
                "action": "antennas_wiggle",
                "active": False,
                "message": "Antennes : oscillation finie",
            }

    def _run_pulse(self) -> None:
        from mini_bdx_runtime.antennas import Antennas

        antennas = Antennas()
        try:
            antennas.set_center()
        finally:
            antennas.stop()
            self.last_state = {
                "type": "test_state",
                "v": 1,
                "action": "antennas_pulse",
                "active": False,
                "message": "Antennes : 90° fini",
            }

"""Session marche RL : start/stop depuis l’UI (D-031). Pas au boot GATT."""

from __future__ import annotations

import os
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable

RUNTIME_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = RUNTIME_ROOT / "scripts"
ONNX_NAME = "BEST_WALK_ONNX_2.onnx"


def resolve_onnx_path(explicit: str | None = None) -> Path | None:
    """Politique ONNX : chemin forcé, sinon env, puis ~, puis clone BDXv2. Absent de Git."""
    if explicit:
        path = Path(explicit).expanduser()
        return path if path.is_file() else None
    candidates: list[Path] = []
    env = os.environ.get("BDX_ONNX_PATH", "").strip()
    if env:
        candidates.append(Path(env).expanduser())
    home = Path.home()
    candidates.extend(
        [
            home / ONNX_NAME,
            home / "BDXv2" / "Open_Duck_Mini" / ONNX_NAME,
            RUNTIME_ROOT.parent / "Open_Duck_Mini" / ONNX_NAME,
        ]
    )
    seen: set[str] = set()
    for path in candidates:
        key = str(path)
        if key in seen:
            continue
        seen.add(key)
        if path.is_file():
            return path
    return None


def _close_io(obj: Any) -> None:
    if obj is None:
        return
    for holder in (obj, getattr(obj, "io", None), getattr(getattr(obj, "io", None), "_c", None)):
        if holder is None:
            continue
        for name in ("close", "disconnect"):
            fn = getattr(holder, name, None)
            if callable(fn):
                try:
                    fn()
                except Exception:
                    pass
                return


class WalkMode:
    """Un process : le GATT démarre/arrête RLWalk. USB exclusif (D-028)."""

    def __init__(
        self,
        sts: Any = None,
        demo: Any = None,
        controller: Any = None,
        onnx_path: str | None = None,
        launch: Callable[[], None] | None = None,
    ) -> None:
        self.sts = sts
        self.demo = demo
        self.controller = controller
        self.onnx_path = onnx_path
        self._launch = launch
        self.last_state: dict[str, Any] | None = None
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._running = False
        self._phase = "idle"
        self._rl: Any = None
        self._error = ""

    @property
    def running(self) -> bool:
        return self._running

    def set_controller(self, controller: Any) -> None:
        self.controller = controller

    def request(self, obj: dict[str, Any]) -> dict[str, Any]:
        if int(obj.get("v", 0)) != 1:
            return self._ack(False, "status", "walk : version inconnue")
        action = str(obj.get("action", ""))
        if action == "status":
            return self._emit_state()
        if action == "stop":
            self.stop()
            return self._ack(True, "stop", "Marche arrêtée")
        if action == "start":
            with self._lock:
                if self._running:
                    return self._ack(False, "start", "Marche déjà en cours — Arrêter d’abord")
                if self.controller is None:
                    return self._ack(False, "start", "Pad tablette pas prêt")
                if self._launch is None:
                    onnx = resolve_onnx_path(self.onnx_path)
                    if onnx is None:
                        return self._ack(
                            False,
                            "start",
                            "Politique ONNX introuvable (BDX_ONNX_PATH ou BEST_WALK_ONNX_2.onnx)",
                        )
                self._running = True
                self._phase = "start"
                self._error = ""
                self._stop.clear()
            threading.Thread(target=self._run, name="walk_mode", daemon=True).start()
            return self._ack(True, "start", "Marche : couple ON — robot au sol")
        return self._ack(False, action or "?", "Action marche inconnue")

    def stop(self) -> None:
        self._stop.set()
        rl = self._rl
        if rl is not None and hasattr(rl, "request_stop"):
            rl.request_stop()

    def _ack(self, accepted: bool, action: str, message: str) -> dict[str, Any]:
        state = {
            "type": "walk_ack",
            "v": 1,
            "accepted": accepted,
            "action": action,
            "running": self._running,
            "message": message,
        }
        self.last_state = state
        return state

    def _emit_state(self, phase: str | None = None) -> dict[str, Any]:
        if phase is not None:
            self._phase = phase
        state = {
            "type": "walk_state",
            "v": 1,
            "running": self._running,
            "phase": self._phase,
            "message": self._error,
        }
        self.last_state = state
        return state

    def _wait_demo_idle(self, timeout_s: float = 5.0) -> bool:
        if self.demo is None:
            return True
        if not getattr(self.demo, "running", False):
            return True
        self.demo.stop()
        deadline = time.time() + timeout_s
        while getattr(self.demo, "running", False) and time.time() < deadline:
            if self._stop.is_set():
                return False
            time.sleep(0.1)
        return not getattr(self.demo, "running", False)

    def _run(self) -> None:
        self._thread = threading.current_thread()
        try:
            if not self._wait_demo_idle():
                self._error = "Démo pas arrêtée"
                self._ack(False, "start", self._error)
                return
            if self.sts is not None:
                self.sts.pause()
                time.sleep(0.4)
            self._emit_state("run")
            if self._launch is not None:
                self._launch()
            else:
                self._launch_rl_walk()
        except Exception as e:
            self._error = str(e)
            self._ack(False, "start", f"Marche erreur : {e}")
            print(f"[ble_walk] {e}", flush=True)
        finally:
            self._cleanup()
            self._running = False
            self._phase = "idle"
            self._emit_state("idle")
            self._thread = None

    def _launch_rl_walk(self) -> None:
        scripts = str(SCRIPTS_DIR)
        if scripts not in sys.path:
            sys.path.insert(0, scripts)
        from v2_rl_walk_mujoco import RLWalk

        onnx = resolve_onnx_path(self.onnx_path)
        if onnx is None:
            raise FileNotFoundError(ONNX_NAME)
        rl = RLWalk(
            str(onnx),
            commands=True,
            cutoff_frequency=40,
            command_controller=self.controller,
        )
        self._rl = rl
        if self._stop.is_set():
            rl.request_stop()
            return
        self._emit_state("run")
        rl.run()

    def _cleanup(self) -> None:
        rl = self._rl
        self._rl = None
        if rl is not None:
            try:
                if hasattr(rl, "request_stop"):
                    rl.request_stop()
            except Exception:
                pass
            try:
                if hasattr(rl, "shutdown"):
                    rl.shutdown()
            except Exception as e:
                print(f"[ble_walk] shutdown {e}", flush=True)
            _close_io(getattr(rl, "hwi", None))
        if self.sts is not None:
            self.sts.resume()

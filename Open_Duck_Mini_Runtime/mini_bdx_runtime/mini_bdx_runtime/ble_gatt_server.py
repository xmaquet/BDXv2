"""
Serveur GATT Linux (BlueZ) pour l’app Android : mêmes UUID que RobotBlePlugin + docs/protocol.md.

La tablette est le **central BLE** (client GATT), le Raspberry Pi le **périphérique** (serveur).
Liaison **Bluetooth LE directe** (pas besoin de Wi‑Fi entre les deux).

Dépendances : ``pip install -e ".[ble]"`` — groupe ``bluetooth`` recommandé pour éviter sudo.

Voir aussi : README / docs/protocol.md § « Serveur GATT sur la Pi ».
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import threading
import time
from typing import Any

# UUID alignés sur RobotBlePlugin.kt et docs/protocol.md
SERVICE_UUID = "12345678-1234-5678-1234-56789abcdef0"
TX_UUID = "12345678-1234-5678-1234-56789abcdef1"  # Android → robot (write)
RX_UUID = "12345678-1234-5678-1234-56789abcdef2"  # robot → Android (notify / read)


def _try_apply_json_frames(
    buf: bytearray,
    virtual: Any,
    tests: Any = None,
    halt: Any = None,
    wifi: Any = None,
    sysinfo: Any = None,
    demo: Any = None,
    walk: Any = None,
) -> None:
    """Décode UTF-8, extrait un ou plusieurs objets JSON (raw_decode)."""
    if not buf:
        return
    try:
        text = buf.decode("utf-8")
    except UnicodeDecodeError:
        return
    dec = json.JSONDecoder()
    idx = 0
    text = text.lstrip()
    while idx < len(text):
        try:
            obj, end = dec.raw_decode(text, idx)
        except json.JSONDecodeError:
            tail = text[idx:].encode("utf-8")
            buf.clear()
            buf.extend(tail)
            return
        if isinstance(obj, dict):
            if obj.get("type") == "halt" and halt is not None:
                if tests is not None:
                    tests.release_hw()
                if walk is not None:
                    walk.stop()
                if demo is not None:
                    demo.stop()
                ack = halt.request(obj)
                print(f"[ble_gatt] halt → {ack.get('message')}", flush=True)
            elif obj.get("type") == "walk" and walk is not None:
                if tests is not None:
                    tests.release_hw()
                ack = walk.request(obj)
                print(f"[ble_gatt] walk {ack.get('action')} → {ack.get('message', ack.get('type'))}", flush=True)
            elif obj.get("type") == "demo" and demo is not None:
                if tests is not None:
                    tests.release_hw()
                if walk is not None and walk.running:
                    demo.last_state = {
                        "type": "demo_ack",
                        "v": 1,
                        "accepted": False,
                        "action": str(obj.get("action", "")),
                        "preset": "",
                        "message": "Marche en cours — Arrêter d’abord",
                    }
                    print("[ble_gatt] demo ignorée (marche)", flush=True)
                else:
                    ack = demo.request(obj)
                    print(f"[ble_gatt] demo {ack.get('action')} → {ack.get('message', ack.get('type'))}", flush=True)
            elif obj.get("type") == "wifi" and wifi is not None:
                ack = wifi.request(obj)
                print(f"[ble_gatt] wifi {ack.get('action')} → {ack.get('message')}", flush=True)
            elif obj.get("type") == "sys" and sysinfo is not None:
                sysinfo.request(obj)
            elif obj.get("type") == "test" and tests is not None:
                action = str(obj.get("action", ""))
                if action in ("pad_xbox", "pad_tablet"):
                    result = tests.dispatch(action)
                    tests.last_result = result
                    print(f"[ble_gatt] test {action} → {result}", flush=True)
                elif walk is not None and walk.running:
                    tests.last_state = {
                        "type": "test_state",
                        "v": 1,
                        "action": action,
                        "active": False,
                        "message": "Marche en cours — Arrêter d’abord",
                    }
                    print("[ble_gatt] test ignoré (marche)", flush=True)
                elif demo is not None and demo.running:
                    tests.last_state = {
                        "type": "test_state",
                        "v": 1,
                        "action": str(obj.get("action", "")),
                        "active": False,
                        "message": "Démo en cours — Stop d’abord",
                    }
                    print("[ble_gatt] test ignoré (démo)", flush=True)
                else:
                    sound = obj.get("sound")
                    result = tests.dispatch(action, sound=None if sound is None else str(sound))
                    tests.last_result = result
                    print(f"[ble_gatt] test {action} → {result}", flush=True)
            elif int(obj.get("v", 0)) == 1 and "axes" in obj:
                if demo is None or not demo.running:
                    virtual.apply_json(obj)
        idx = end
        while idx < len(text) and text[idx].isspace():
            idx += 1
    buf.clear()


def _spawn_ble_ready_sound() -> None:
    """Signal audio : BLE annoncé, puis résultat Wi‑Fi d’init (défaut NM)."""
    try:
        from mini_bdx_runtime.boot_hello import run_ble_ready_sound, run_wifi_init_sound

        run_ble_ready_sound()
        print("[ble_gatt] BLE ready sound: fin", flush=True)
        run_wifi_init_sound()
        print("[ble_gatt] Wi‑Fi init sound: fin", flush=True)
    except Exception as e:
        print(f"[ble_gatt] BLE/Wi‑Fi ready sound: échec {e}", flush=True)


def _spawn_boot_hello() -> None:
    """Hello dans le même process que le GATT, après pause (GPIO/I2S au boot)."""
    time.sleep(10.0)
    line = "[ble_gatt] hello: début"
    print(line, flush=True)
    try:
        with open("/tmp/bdx-boot-hello.log", "w", encoding="utf-8") as log:
            log.write(line + "\n")
    except Exception:
        pass
    try:
        from mini_bdx_runtime.boot_hello import run_boot_hello

        run_boot_hello()
        print("[ble_gatt] hello: fin", flush=True)
    except Exception as e:
        print(f"[ble_gatt] hello: échec {e}", flush=True)


def main() -> None:
    try:
        from bluez_peripheral.advert import Advertisement
        from bluez_peripheral.agent import NoIoAgent
        # 0.1.7 : Service n’est pas dans bluez_peripheral.gatt.__init__ ; chemins stables depuis la doc officielle.
        from bluez_peripheral.gatt.characteristic import (
            characteristic,
            CharacteristicFlags as CharFlags,
        )
        from bluez_peripheral.gatt.service import Service
        from bluez_peripheral.util import Adapter, get_message_bus
        from dbus_next.errors import InterfaceNotFoundError
    except ImportError as e:
        print(
            "Dépendance BLE manquante : pip install --no-cache-dir -e \".[ble]\"\n"
            f"({e})",
            file=sys.stderr,
        )
        sys.exit(1)

    ap = argparse.ArgumentParser(description="Serveur GATT Open Duck Mini (Android → Pi)")
    ap.add_argument("--name", default="Open Duck Mini", help="Nom affiché en publicité BLE")
    ap.add_argument("--freq", type=float, default=20.0, help="Hz pour AndroidBridgeController")
    ap.add_argument("--head-only", action="store_true", help="only_head_control")
    ap.add_argument(
        "--pad-map",
        choices=("tablet", "xbox"),
        default="tablet",
        help="Mapping locomotion : tablet (produit) ou xbox (essai, mêmes maths que xbox_controller)",
    )
    ap.add_argument("--dump", action="store_true", help="Afficher get_last_command() périodiquement")
    ap.add_argument("--no-hello", action="store_true", help="Ne pas jouer la séquence de démarrage (yeux / antennes / happy1)")
    ap.add_argument("--no-agent", action="store_true", help="Ne pas enregistrer NoIoAgent (si pairing déjà géré)")
    ap.add_argument(
        "--dbus-adapter",
        default=None,
        metavar="PATH",
        help="Chemin D-Bus explicite (ex. /org/bluez/hci0). Sinon : premier objet sous /org/bluez qui expose org.bluez.Adapter1.",
    )
    args = ap.parse_args()

    from mini_bdx_runtime.xbox_bridge import AndroidBridgeController, VirtualJoystickState
    from mini_bdx_runtime.ble_test_actions import AccessoryTests
    from mini_bdx_runtime.ble_halt import SystemHalt
    from mini_bdx_runtime.ble_wifi import RobotWifi
    from mini_bdx_runtime.ble_sys import RobotSys
    from mini_bdx_runtime.ble_demo import DemoMode
    from mini_bdx_runtime.ble_walk import WalkMode
    from mini_bdx_runtime.sts_bus import StsBusMonitor

    shared_virtual = VirtualJoystickState()
    shared_sts = StsBusMonitor(interval_s=30.0)
    shared_tests = AccessoryTests(sts=shared_sts)
    shared_halt = SystemHalt()
    shared_wifi = RobotWifi()
    shared_sys = RobotSys()
    shared_demo = DemoMode(sts=shared_sts)
    shared_walk = WalkMode(sts=shared_sts, demo=shared_demo)

    class RobotDuckGattService(Service):
        """Service unique : TX (write JSON), RX (notify + read)."""

        def __init__(
            self,
            v: VirtualJoystickState,
            tests: AccessoryTests,
            halt: SystemHalt,
            wifi: RobotWifi,
            sysinfo: RobotSys,
            sts: StsBusMonitor,
            demo: DemoMode,
            walk: WalkMode,
        ) -> None:
            self.virtual = v
            self.tests = tests
            self.halt = halt
            self.wifi = wifi
            self.sysinfo = sysinfo
            self.sts = sts
            self.demo = demo
            self.walk = walk
            self._tx_buf = bytearray()
            self._rx_value = b'{"type":"log","level":"info","message":"idle"}'
            super().__init__(SERVICE_UUID, True)

        @characteristic(
            TX_UUID,
            CharFlags.READ | CharFlags.WRITE | CharFlags.WRITE_WITHOUT_RESPONSE,
        )
        def tx_characteristic(self, options):  # noqa: ARG002
            return b""

        @tx_characteristic.setter
        def tx_characteristic(self, value, options):
            data = bytes(value)
            o = options.offset
            if o > 0:
                end = o + len(data)
                if len(self._tx_buf) < end:
                    self._tx_buf.extend(b"\x00" * (end - len(self._tx_buf)))
                self._tx_buf[o:end] = data
            else:
                self._tx_buf.extend(data)
            if len(self._tx_buf) > 65536:
                self._tx_buf.clear()
                return
            _try_apply_json_frames(
                self._tx_buf,
                self.virtual,
                self.tests,
                self.halt,
                self.wifi,
                self.sysinfo,
                self.demo,
                self.walk,
            )

        @characteristic(RX_UUID, CharFlags.NOTIFY | CharFlags.READ)
        def rx_characteristic(self, options):  # noqa: ARG002
            return bytes(self._rx_value)

        def _prepare_rx(self) -> None:
            wifi_msg = self.wifi.pop() if self.wifi is not None else None
            if wifi_msg:
                payload = dict(wifi_msg)
                payload.setdefault("ts_ms", int(time.time() * 1000))
                self._rx_value = json.dumps(payload, separators=(",", ":")).encode("utf-8")
                return
            demo_msg = getattr(self.demo, "last_state", None) if self.demo is not None else None
            if demo_msg:
                self.demo.last_state = None
                payload = dict(demo_msg)
                payload.setdefault("ts_ms", int(time.time() * 1000))
                self._rx_value = json.dumps(payload, separators=(",", ":")).encode("utf-8")
                return
            walk_msg = getattr(self.walk, "last_state", None) if self.walk is not None else None
            if walk_msg:
                self.walk.last_state = None
                payload = dict(walk_msg)
                payload.setdefault("ts_ms", int(time.time() * 1000))
                self._rx_value = json.dumps(payload, separators=(",", ":")).encode("utf-8")
                return
            sys_msg = getattr(self.sysinfo, "last_state", None) if self.sysinfo is not None else None
            if sys_msg:
                self.sysinfo.last_state = None
                payload = dict(sys_msg)
                payload.setdefault("ts_ms", int(time.time() * 1000))
                self._rx_value = json.dumps(payload, separators=(",", ":")).encode("utf-8")
                return
            for src in (self.halt, self.tests):
                state = getattr(src, "last_state", None)
                if state:
                    src.last_state = None
                    if src is self.tests:
                        self.tests.last_result = ""
                    payload = dict(state)
                    payload.setdefault("ts_ms", int(time.time() * 1000))
                    self._rx_value = json.dumps(payload, separators=(",", ":")).encode("utf-8")
                    return
            snap = self.sts.snapshot() if self.sts is not None else None
            if snap:
                payload = dict(snap)
                payload.setdefault("ts_ms", int(time.time() * 1000))
                self._rx_value = json.dumps(payload, separators=(",", ":")).encode("utf-8")
                return
            result = getattr(self.tests, "last_result", "") or ""
            if result:
                self.tests.last_result = ""
                message = result
            else:
                snap = self.virtual.copy_locked()
                if snap.ts_ms == 0 and snap.seq == 0:
                    message = "idle"
                else:
                    message = f"seq={snap.seq}"
            self._rx_value = json.dumps(
                {
                    "type": "log",
                    "level": "info",
                    "ts_ms": int(time.time() * 1000),
                    "message": message,
                },
                separators=(",", ":"),
            ).encode("utf-8")

        def notify_json(self, obj: dict) -> None:
            self._rx_value = json.dumps(obj, separators=(",", ":")).encode("utf-8")

    async def run() -> None:
        bus = await get_message_bus()

        async def _resolve_adapter() -> Adapter:
            # Adapter.get_first() (bluez-peripheral 0.1.7) suppose que tout enfant de /org/bluez est un hci ;
            # BlueZ 5.8x ajoute d’autres nœuds sans org.bluez.Adapter1 → InterfaceNotFoundError.
            if args.dbus_adapter:
                paths = [args.dbus_adapter]
            else:
                root = await bus.introspect("org.bluez", "/org/bluez")
                paths = [f"/org/bluez/{n.name}" for n in root.nodes]
            last: BaseException | None = None
            for path in paths:
                intro = await bus.introspect("org.bluez", path)
                proxy = bus.get_proxy_object("org.bluez", path, intro)
                try:
                    return Adapter(proxy)
                except InterfaceNotFoundError as e:
                    last = e
                    continue
            raise RuntimeError(
                "Aucun adaptateur Bluetooth (org.bluez.Adapter1). "
                "Vérifie : sudo systemctl start bluetooth ; bluetoothctl power on. "
                "Sinon essaie : --dbus-adapter /org/bluez/hci0"
            ) from last

        adapter = await _resolve_adapter()
        try:
            if not await adapter.get_powered():
                await adapter.set_powered(True)
        except Exception as e:
            print(f"[ble_gatt] Impossible d’allumer l’adaptateur ({e}).", file=sys.stderr)

        srv = RobotDuckGattService(
            shared_virtual,
            shared_tests,
            shared_halt,
            shared_wifi,
            shared_sys,
            shared_sts,
            shared_demo,
            shared_walk,
        )
        await srv.register(bus, adapter=adapter)

        if not args.no_agent:
            try:
                agent = NoIoAgent()
                await agent.register(bus)
            except Exception as e:
                print(
                    f"[ble_gatt] NoIoAgent indisponible ({e}) — réessaie avec sudo ou --no-agent",
                    file=sys.stderr,
                )

        advert = Advertisement(
            args.name,
            [SERVICE_UUID],
            appearance=0,
            timeout=0,
            discoverable=True,
        )
        await advert.register(bus, adapter=adapter)

        ctrl = AndroidBridgeController(
            args.freq,
            only_head_control=args.head_only,
            virtual=shared_virtual,
            pad_map=args.pad_map,
        )
        shared_walk.set_controller(ctrl)
        shared_tests.bind_pad(ctrl)

        print(
            "[ble_gatt] Publicité + service enregistrés. Connecte la tablette (scan filtré sur ce service UUID).",
            flush=True,
        )
        threading.Thread(
            target=_spawn_ble_ready_sound, name="ble_ready_sound", daemon=True
        ).start()
        srv._prepare_rx()
        shared_sts.start()

        if not args.no_hello:
            threading.Thread(target=_spawn_boot_hello, name="boot_hello", daemon=True).start()

        if args.dump:

            async def _dump() -> None:
                while True:
                    if shared_walk.running:
                        await asyncio.sleep(0.2)
                        continue
                    line = await asyncio.to_thread(ctrl.get_last_command)
                    print(line, flush=True)
                    await asyncio.sleep(0.1)

            asyncio.create_task(_dump())

        async def _echo_loop() -> None:
            while True:
                pending = (
                    (shared_wifi.pending() if shared_wifi is not None else False)
                    or getattr(shared_sys, "last_state", None)
                    or getattr(shared_demo, "last_state", None)
                    or getattr(shared_demo, "running", False)
                    or getattr(shared_walk, "last_state", None)
                    or getattr(shared_walk, "running", False)
                    or getattr(shared_tests, "last_state", None)
                    or getattr(shared_halt, "last_state", None)
                )
                await asyncio.sleep(0.25 if pending else 1.0)
                srv._prepare_rx()
                try:
                    srv.rx_characteristic.changed(srv._rx_value)
                    if args.dump:
                        print(f"[ble_gatt] notify {len(srv._rx_value)} B", flush=True)
                except Exception as e:
                    print(
                        f"[ble_gatt] notify RX ignoré ({e}) len={len(srv._rx_value)}",
                        file=sys.stderr,
                    )

        asyncio.create_task(_echo_loop())

        try:
            while True:
                await asyncio.sleep(3600)
        except asyncio.CancelledError:
            pass

    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("\n[ble_gatt] Arrêt.", file=sys.stderr)


if __name__ == "__main__":
    main()

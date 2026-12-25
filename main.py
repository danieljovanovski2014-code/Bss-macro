from __future__ import annotations

import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

import pyautogui
from flask import Flask, jsonify, request, send_from_directory

ROOT = Path(__file__).resolve().parent
WEB_DIR = ROOT / "mobile"
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.03

DEFAULT_CONFIG = {
    "pattern": "rectangle",
    "step_seconds": 3.0,
    "side_seconds": 1.0,
    "jump": False,
    "jump_interval": 8.0,
}

class MacroEngine:
    """Simple keyboard-only field pattern runner. No token/image recognition."""
    def __init__(self):
        self.lock = threading.RLock()
        self.config = DEFAULT_CONFIG.copy()
        self.running = False
        self.paused = False
        self.worker = None
        self.status = "Ready"

    def configure(self, values):
        with self.lock:
            if self.running:
                raise ValueError("Stop the macro before changing settings.")
            pattern = values.get("pattern", self.config["pattern"])
            if pattern not in ("rectangle", "zigzag", "forward-back"):
                raise ValueError("Unknown pattern.")
            step = max(0.5, min(15.0, float(values.get("step_seconds", self.config["step_seconds"]))))
            side = max(0.3, min(8.0, float(values.get("side_seconds", self.config["side_seconds"]))))
            jump = bool(values.get("jump", self.config["jump"]))
            interval = max(2.0, min(60.0, float(values.get("jump_interval", self.config["jump_interval"]))))
            self.config = {"pattern": pattern, "step_seconds": step, "side_seconds": side,
                           "jump": jump, "jump_interval": interval}
            return self.snapshot()

    def snapshot(self):
        with self.lock:
            return {"running": self.running, "paused": self.paused,
                    "status": self.status, "config": self.config.copy()}

    def start(self):
        with self.lock:
            if self.running:
                return self.snapshot()
            self.running, self.paused = True, False
            self.status = "Running — focus the Roblox game window"
            self.worker = threading.Thread(target=self._run, daemon=True)
            self.worker.start()
            return self.snapshot()

    def stop(self):
        with self.lock:
            self.running, self.paused = False, False
            self.status = "Stopped"
        self._release_keys()
        return self.snapshot()

    def toggle_pause(self):
        with self.lock:
            if self.running:
                self.paused = not self.paused
                self.status = "Paused" if self.paused else "Running"
            return self.snapshot()

    def _release_keys(self):
        for key in ("w", "a", "s", "d", "space"):
            try:
                pyautogui.keyUp(key)
            except Exception:
                pass

    def _wait(self, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            with self.lock:
                if not self.running:
                    return False
                paused = self.paused
            if paused:
                self._release_keys()
                time.sleep(0.1)
                end += 0.1
            else:
                time.sleep(min(0.08, max(0, end - time.monotonic())))
        return True

    def _move(self, keys, seconds):
        with self.lock:
            if not self.running or self.paused:
                return self.running
        try:
            for key in keys:
                pyautogui.keyDown(key)
            return self._wait(seconds)
        finally:
            self._release_keys()

    def _run(self):
        last_jump = time.monotonic()
        try:
            while True:
                with self.lock:
                    if not self.running:
                        break
                    paused = self.paused
                    cfg = self.config.copy()
                if paused:
                    time.sleep(0.1)
                    continue
                step, side = cfg["step_seconds"], cfg["side_seconds"]
                if cfg["pattern"] == "rectangle":
                    moves = [(("w",), step), (("d",), side), (("s",), step), (("d",), side)]
                elif cfg["pattern"] == "zigzag":
                    moves = [(("w", "a"), step), (("w", "d"), step)]
                else:
                    moves = [(("w",), step), (("s",), step)]
                for keys, duration in moves:
                    if not self._move(keys, duration):
                        return
                    if cfg["jump"] and time.monotonic() - last_jump >= cfg["jump_interval"]:
                        pyautogui.press("space")
                        last_jump = time.monotonic()
        except pyautogui.FailSafeException:
            with self.lock:
                self.running, self.paused, self.status = False, False, "Stopped by mouse-corner failsafe"
        except Exception as exc:
            with self.lock:
                self.running, self.paused, self.status = False, False, f"Error: {exc}"
        finally:
            self._release_keys()
            with self.lock:
                if not self.running and self.status.startswith("Running"):
                    self.status = "Stopped"

engine = MacroEngine()
server = Flask(__name__)

@server.get("/")
def mobile_page():
    return send_from_directory(WEB_DIR, "index.html")

@server.get("/api/status")
def api_status():
    return jsonify(engine.snapshot())

@server.post("/api/start")
def api_start():
    return jsonify(engine.start())

@server.post("/api/stop")
def api_stop():
    return jsonify(engine.stop())

@server.post("/api/pause")
def api_pause():
    return jsonify(engine.toggle_pause())

@server.post("/api/config")
def api_config():
    try:
        return jsonify(engine.configure(request.get_json(silent=True) or {}))
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

class DesktopApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BSS Macro")
        self.geometry("520x500")
        self.minsize(460, 430)
        self.pattern = tk.StringVar(value=DEFAULT_CONFIG["pattern"])
        self.step = tk.DoubleVar(value=DEFAULT_CONFIG["step_seconds"])
        self.side = tk.DoubleVar(value=DEFAULT_CONFIG["side_seconds"])
        self.jump = tk.BooleanVar(value=False)
        self.jump_interval = tk.DoubleVar(value=8.0)
        self.status = tk.StringVar(value="Ready")
        self._build()
        threading.Thread(target=lambda: server.run(host="0.0.0.0", port=8765, threaded=True, use_reloader=False), daemon=True).start()
        self.after(500, self._refresh)

    def _build(self):
        frame = ttk.Frame(self, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="BSS MACRO", font=("Segoe UI", 22, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Simple keyboard field patterns • no token scanning").pack(anchor="w", pady=(0, 16))
        settings = ttk.LabelFrame(frame, text="Field pattern", padding=12)
        settings.pack(fill="x")
        ttk.Label(settings, text="Pattern").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Combobox(settings, textvariable=self.pattern, values=("rectangle", "zigzag", "forward-back"), state="readonly").grid(row=0, column=1, sticky="ew")
        ttk.Label(settings, text="Forward/back duration (seconds)").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Spinbox(settings, from_=0.5, to=15, increment=0.5, textvariable=self.step, width=8).grid(row=1, column=1, sticky="w")
        ttk.Label(settings, text="Side-step duration (seconds)").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Spinbox(settings, from_=0.3, to=8, increment=0.1, textvariable=self.side, width=8).grid(row=2, column=1, sticky="w")
        ttk.Checkbutton(settings, text="Jump periodically", variable=self.jump).grid(row=3, column=0, sticky="w", pady=5)
        ttk.Label(settings, text="Jump interval (seconds)").grid(row=4, column=0, sticky="w", pady=5)
        ttk.Spinbox(settings, from_=2, to=60, increment=1, textvariable=self.jump_interval, width=8).grid(row=4, column=1, sticky="w")
        settings.columnconfigure(1, weight=1)
        buttons = ttk.Frame(frame)
        buttons.pack(fill="x", pady=14)
        ttk.Button(buttons, text="Save settings", command=self.save).pack(side="left")
        ttk.Button(buttons, text="Start", command=self.start).pack(side="left", padx=6)
        ttk.Button(buttons, text="Pause / Resume", command=engine.toggle_pause).pack(side="left")
        ttk.Button(buttons, text="Stop", command=engine.stop).pack(side="left", padx=6)
        ttk.Label(frame, textvariable=self.status, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=5)
        ttk.Separator(frame).pack(fill="x", pady=10)
        ttk.Label(frame, text="Mobile remote control", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        ttk.Label(frame, text="On the same Wi-Fi, open http://PC-IP:8765 on your phone. Find your PC IP with ipconfig.").pack(anchor="w", pady=4)
        ttk.Label(frame, text="Keep the game focused. F8 = stop. Move mouse to top-left corner for emergency stop.").pack(anchor="w", pady=4)

    def save(self):
        try:
            engine.configure({"pattern": self.pattern.get(), "step_seconds": self.step.get(),
                              "side_seconds": self.side.get(), "jump": self.jump.get(),
                              "jump_interval": self.jump_interval.get()})
            self.status.set("Settings saved")
        except Exception as exc:
            messagebox.showerror("Settings", str(exc))

    def start(self):
        self.save()
        engine.start()

    def _refresh(self):
        self.status.set(engine.snapshot()["status"])
        self.after(500, self._refresh)

if __name__ == "__main__":
    app = DesktopApp()
    app.bind("<F8>", lambda _event: engine.stop())
    app.mainloop()

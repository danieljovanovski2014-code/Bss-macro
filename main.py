from __future__ import annotations

import json
import logging
import threading
import time
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

import cv2
import mss
import numpy as np

ROOT = Path(__file__).resolve().parent
TEMPLATE_DIR = ROOT / "token_templates"
PRIORITY_FILE = ROOT / "token_priorities.json"
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")

PRIORITY_LABELS = {
    "1 (Highest)": 1,
    "2 (High)": 2,
    "3 (Normal)": 3,
    "4 (Low)": 4,
    "5 (Lowest)": 5,
    "Ignore": 99,
}


def load_priorities() -> dict[str, int]:
    try:
        raw = json.loads(PRIORITY_FILE.read_text(encoding="utf-8"))
        return {str(k): int(v) for k, v in raw.items()}
    except (OSError, ValueError, TypeError):
        return {}


def save_priorities(priorities: dict[str, int]) -> None:
    PRIORITY_FILE.write_text(
        json.dumps(priorities, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


class TokenScanner:
    def __init__(self, threshold: float = 0.86):
        self.threshold = threshold
        TEMPLATE_DIR.mkdir(exist_ok=True)
        self.priorities = load_priorities()
        self.templates: list[tuple[str, np.ndarray]] = []
        self.reload_templates()

    def reload_templates(self) -> None:
        loaded = []
        for path in sorted(TEMPLATE_DIR.glob("*.png")):
            image = cv2.imread(str(path), cv2.IMREAD_COLOR)
            if image is not None and min(image.shape[:2]) >= 8:
                loaded.append((path.stem, image))
        self.templates = loaded
        for name, _ in loaded:
            self.priorities.setdefault(name, 3)
        save_priorities(self.priorities)

    def set_priority(self, name: str, priority: int) -> None:
        self.priorities[name] = priority
        save_priorities(self.priorities)

    def scan(self):
        if not self.templates:
            return []
        with mss.mss() as sct:
            frame = cv2.cvtColor(
                np.asarray(sct.grab(sct.monitors[1])),
                cv2.COLOR_BGRA2BGR,
            )
        found = []
        for name, template in self.templates:
            priority = self.priorities.get(name, 3)
            if priority == 99:
                continue
            h, w = template.shape[:2]
            if h > frame.shape[0] or w > frame.shape[1]:
                continue
            scores = cv2.matchTemplate(frame, template, cv2.TM_CCOEFF_NORMED)
            for _ in range(8):
                _, score, _, (x, y) = cv2.minMaxLoc(scores)
                if score < self.threshold:
                    break
                found.append((name, float(score), (x + w // 2, y + h // 2), priority))
                x0, y0 = max(0, x - w // 2), max(0, y - h // 2)
                x1, y1 = min(scores.shape[1] - 1, x + w // 2), min(scores.shape[0] - 1, y + h // 2)
                cv2.rectangle(scores, (x0, y0), (x1, y1), -1, -1)
        return sorted(found, key=lambda item: (item[3], -item[1]))[:30]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BSS Macro — Token Scanner")
        self.geometry("820x700")
        self.minsize(720, 560)
        self.scanner = TokenScanner()
        self.running = False
        self.paused = False
        self.priority_vars: dict[str, tk.StringVar] = {}
        self.build()
        self.refresh_priority_list()

    def build(self):
        root = ttk.Frame(self, padding=14)
        root.pack(fill="both", expand=True)
        ttk.Label(root, text="BSS MACRO", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Label(root, text="Token recognition • customizable pickup priorities").pack(anchor="w", pady=(0, 10))

        settings = ttk.LabelFrame(root, text="Detection settings", padding=10)
        settings.pack(fill="x")
        self.threshold = tk.DoubleVar(value=0.86)
        ttk.Label(settings, text="Confidence threshold").grid(row=0, column=0, sticky="w")
        ttk.Scale(settings, from_=0.60, to=0.99, variable=self.threshold, command=self.change).grid(row=0, column=1, sticky="ew", padx=10)
        self.value = ttk.Label(settings, text="0.86")
        self.value.grid(row=0, column=2)
        settings.columnconfigure(1, weight=1)

        priorities = ttk.LabelFrame(root, text="Token priority (1 = highest, Ignore = never report)", padding=10)
        priorities.pack(fill="both", expand=True, pady=(10, 0))
        controls = ttk.Frame(priorities)
        controls.pack(fill="x", pady=(0, 6))
        ttk.Button(controls, text="Reload PNG templates", command=self.reload_templates).pack(side="left")
        ttk.Button(controls, text="Save priorities", command=self.save_all_priorities).pack(side="left", padx=8)
        self.priority_count = ttk.Label(controls, text="")
        self.priority_count.pack(side="right")

        self.priority_canvas = tk.Canvas(priorities, height=190, highlightthickness=0)
        scrollbar = ttk.Scrollbar(priorities, orient="vertical", command=self.priority_canvas.yview)
        self.priority_inner = ttk.Frame(self.priority_canvas)
        self.priority_inner.bind("<Configure>", lambda _e: self.priority_canvas.configure(scrollregion=self.priority_canvas.bbox("all")))
        self.priority_canvas.create_window((0, 0), window=self.priority_inner, anchor="nw")
        self.priority_canvas.configure(yscrollcommand=scrollbar.set)
        self.priority_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        actions = ttk.Frame(root)
        actions.pack(fill="x", pady=10)
        ttk.Button(actions, text="Preview scan", command=self.preview).pack(side="left")
        self.start_button = ttk.Button(actions, text="Start scanning", command=self.toggle)
        self.start_button.pack(side="left", padx=8)
        self.pause_button = ttk.Button(actions, text="Pause", command=self.pause, state="disabled")
        self.pause_button.pack(side="left")
        self.status = tk.StringVar(value=f"Ready • {len(self.scanner.templates)} templates loaded")
        ttk.Label(root, textvariable=self.status).pack(anchor="w", pady=(0, 6))
        self.log = tk.Text(root, height=10, state="disabled", wrap="word")
        self.log.pack(fill="both", expand=True)
        ttk.Label(root, text="F8 start/stop • F9 pause/resume • recognition only; no movement is enabled", foreground="#666").pack(anchor="w", pady=7)
        self.bind("<F8>", lambda _e: self.toggle())
        self.bind("<F9>", lambda _e: self.pause())

    def refresh_priority_list(self):
        for child in self.priority_inner.winfo_children():
            child.destroy()
        self.priority_vars.clear()
        ttk.Label(self.priority_inner, text="Token template", width=34).grid(row=0, column=0, sticky="w", padx=4, pady=3)
        ttk.Label(self.priority_inner, text="Priority").grid(row=0, column=1, sticky="w", padx=4, pady=3)
        for row, (name, _image) in enumerate(self.scanner.templates, start=1):
            ttk.Label(self.priority_inner, text=name).grid(row=row, column=0, sticky="w", padx=4, pady=2)
            current = self.scanner.priorities.get(name, 3)
            label = next((key for key, val in PRIORITY_LABELS.items() if val == current), "3 (Normal)")
            variable = tk.StringVar(value=label)
            self.priority_vars[name] = variable
            ttk.Combobox(
                self.priority_inner,
                textvariable=variable,
                values=list(PRIORITY_LABELS),
                state="readonly",
                width=16,
            ).grid(row=row, column=1, sticky="w", padx=4, pady=2)
        self.priority_count.config(text=f"{len(self.scanner.templates)} token types")
        if not self.scanner.templates:
            ttk.Label(self.priority_inner, text="No templates yet — add one PNG image per token in token_templates/.").grid(row=1, column=0, columnspan=2, sticky="w", padx=4, pady=8)

    def save_all_priorities(self):
        for name, variable in self.priority_vars.items():
            self.scanner.set_priority(name, PRIORITY_LABELS[variable.get()])
        self.logline("Token priorities saved.")
        self.status.set("Priorities saved")

    def reload_templates(self):
        self.save_all_priorities()
        self.scanner.reload_templates()
        self.refresh_priority_list()
        self.status.set(f"Loaded {len(self.scanner.templates)} token templates")

    def change(self, _value=None):
        self.scanner.threshold = self.threshold.get()
        self.value.config(text=f"{self.threshold.get():.2f}")

    def logline(self, text):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def preview(self):
        self.save_all_priorities()
        try:
            hits = self.scanner.scan()
            self.status.set(f"Preview • {len(hits)} candidate(s)")
            for name, score, pos, priority in hits:
                self.logline(f"P{priority}  {name}  confidence={score:.3f}  screen={pos}")
            if not hits:
                self.logline("No matches. Add PNG crops to token_templates/ or adjust the confidence threshold.")
        except Exception as exc:
            messagebox.showerror("Scan error", str(exc))

    def toggle(self):
        if self.running:
            self.running = False
            self.start_button.config(text="Start scanning")
            self.pause_button.config(state="disabled")
            return
        self.save_all_priorities()
        if not self.scanner.templates:
            messagebox.showwarning("No templates", "Add PNG token crops to token_templates/ first.")
            return
        self.running = True
        self.paused = False
        self.start_button.config(text="Stop scanning")
        self.pause_button.config(state="normal", text="Pause")
        threading.Thread(target=self.loop, daemon=True).start()

    def pause(self):
        if self.running:
            self.paused = not self.paused
            self.pause_button.config(text="Resume" if self.paused else "Pause")
            self.status.set("Paused" if self.paused else "Scanning")

    def loop(self):
        while self.running:
            if self.paused:
                time.sleep(0.15)
                continue
            try:
                hits = self.scanner.scan()
                for name, score, pos, priority in hits:
                    self.after(0, self.logline, f"P{priority}  {name}  confidence={score:.3f}  screen={pos}")
                self.after(0, self.status.set, f"Scanning • {len(hits)} candidate(s)")
            except Exception as exc:
                self.after(0, self.logline, f"Scanner error: {exc}")
                self.running = False
            time.sleep(0.3)
        self.after(0, self.status.set, "Scanner stopped")
        self.after(0, self.start_button.config, text="Start scanning")


if __name__ == "__main__":
    App().mainloop()

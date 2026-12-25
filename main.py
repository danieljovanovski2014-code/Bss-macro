from __future__ import annotations
import logging, threading, time
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
import cv2, mss, numpy as np

ROOT = Path(__file__).resolve().parent
TEMPLATE_DIR = ROOT / "token_templates"
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")

class TokenScanner:
    def __init__(self, threshold=0.86):
        self.threshold = threshold
        TEMPLATE_DIR.mkdir(exist_ok=True)
        self.templates = []
        for path in TEMPLATE_DIR.glob("*.png"):
            image = cv2.imread(str(path), cv2.IMREAD_COLOR)
            if image is not None and min(image.shape[:2]) >= 8:
                self.templates.append((path.stem, image))

    def scan(self):
        if not self.templates: return []
        with mss.mss() as sct:
            frame = cv2.cvtColor(np.asarray(sct.grab(sct.monitors[1])), cv2.COLOR_BGRA2BGR)
        found = []
        for name, template in self.templates:
            h, w = template.shape[:2]
            if h > frame.shape[0] or w > frame.shape[1]: continue
            scores = cv2.matchTemplate(frame, template, cv2.TM_CCOEFF_NORMED)
            for _ in range(8):
                _, score, _, (x, y) = cv2.minMaxLoc(scores)
                if score < self.threshold: break
                found.append((name, float(score), (x+w//2, y+h//2)))
                cv2.rectangle(scores, (max(0,x-w//2),max(0,y-h//2)),
                              (min(scores.shape[1]-1,x+w//2),min(scores.shape[0]-1,y+h//2)), -1, -1)
        return sorted(found, key=lambda d:d[1], reverse=True)[:30]

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BSS Macro — Token Scanner")
        self.geometry("720x520")
        self.scanner = TokenScanner()
        self.running = self.paused = False
        self.build()
    def build(self):
        root=ttk.Frame(self,padding=14); root.pack(fill="both",expand=True)
        ttk.Label(root,text="BSS MACRO",font=("Segoe UI",20,"bold")).pack(anchor="w")
        ttk.Label(root,text="Windows token recognition prototype").pack(anchor="w",pady=(0,12))
        box=ttk.LabelFrame(root,text="Detection settings",padding=10); box.pack(fill="x")
        self.threshold=tk.DoubleVar(value=.86)
        ttk.Label(box,text="Confidence threshold").grid(row=0,column=0)
        ttk.Scale(box,from_=.60,to=.99,variable=self.threshold,command=self.change).grid(row=0,column=1,sticky="ew",padx=10)
        self.value=ttk.Label(box,text="0.86"); self.value.grid(row=0,column=2); box.columnconfigure(1,weight=1)
        bar=ttk.Frame(root); bar.pack(fill="x",pady=12)
        ttk.Button(bar,text="Preview scan",command=self.preview).pack(side="left")
        self.start=ttk.Button(bar,text="Start scanning",command=self.toggle); self.start.pack(side="left",padx=8)
        self.pausebtn=ttk.Button(bar,text="Pause",command=self.pause,state="disabled"); self.pausebtn.pack(side="left")
        self.status=tk.StringVar(value=f"Ready • {len(self.scanner.templates)} templates loaded")
        ttk.Label(root,textvariable=self.status).pack(anchor="w",pady=(0,8))
        self.log=tk.Text(root,height=14,state="disabled",wrap="word"); self.log.pack(fill="both",expand=True)
        ttk.Label(root,text="F8 start/stop • F9 pause/resume • detection only; pickup movement is not enabled yet",foreground="#666").pack(anchor="w",pady=8)
        self.bind("<F8>",lambda e:self.toggle()); self.bind("<F9>",lambda e:self.pause())
    def change(self,_=None):
        self.scanner.threshold=self.threshold.get(); self.value.config(text=f"{self.threshold.get():.2f}")
    def logline(self,s):
        self.log.config(state="normal"); self.log.insert("end",s+"\n"); self.log.see("end"); self.log.config(state="disabled")
    def preview(self):
        try:
            hits=self.scanner.scan(); self.status.set(f"Preview • {len(hits)} candidate(s)")
            for name,score,pos in hits: self.logline(f"{name}  confidence={score:.3f}  screen={pos}")
            if not hits: self.logline("No matches. Add PNG crops to token_templates/ and check display scale.")
        except Exception as e: messagebox.showerror("Scan error",str(e))
    def toggle(self):
        if self.running:
            self.running=False; self.start.config(text="Start scanning"); self.pausebtn.config(state="disabled"); return
        if not self.scanner.templates:
            messagebox.showwarning("No templates","Add PNG token crops to token_templates/ first."); return
        self.running=True; self.paused=False; self.start.config(text="Stop scanning"); self.pausebtn.config(state="normal",text="Pause")
        threading.Thread(target=self.loop,daemon=True).start()
    def pause(self):
        if self.running:
            self.paused=not self.paused; self.pausebtn.config(text="Resume" if self.paused else "Pause")
            self.status.set("Paused" if self.paused else "Scanning")
    def loop(self):
        while self.running:
            if self.paused: time.sleep(.15); continue
            try:
                hits=self.scanner.scan()
                for name,score,pos in hits: self.after(0,self.logline,f"{name}  confidence={score:.3f}  screen={pos}")
                self.after(0,self.status.set,f"Scanning • {len(hits)} candidate(s)")
            except Exception as e:
                self.after(0,self.logline,f"Scanner error: {e}"); self.running=False
            time.sleep(.3)
        self.after(0,self.status.set,"Scanner stopped")
        self.after(0,self.start.config,text="Start scanning")
if __name__=="__main__": App().mainloop()

#!/usr/bin/env python3
"""PWE Search Confident: desktop window (Tkinter, ships with Python on Windows).

Runs the same tools as the `pwe` launcher, but with fields, buttons and a results
pane. Use only on people and accounts you are allowed to investigate.
"""
import os
import queue
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pwe  # noqa: E402

RESULTS = Path.home() / "PWE Search Results"
BG, FG, ACCENT = "#10131a", "#e8ecf3", "#3aa0ff"


def build(kind, value):
    """Return (command list, error text)."""
    if kind == "username":
        if not pwe.module_present("sherlock_project"):
            return None, "Sherlock is not installed.\nRun: py -3.12 -m pip install ."
        return [pwe.PY, "-m", "sherlock_project", value, "--no-color"], None
    if kind == "email":
        h = pwe.find_holehe()
        if not h:
            return None, "holehe is not installed.\nRun: py -3.12 -m pip install holehe"
        return [*h, "--no-color", "--no-clear", "--only-used", value], None
    if kind == "phone":
        p = pwe.find_phoneinfoga()
        if not p:
            return None, "PhoneInfoga is not installed.\nPut phoneinfoga.exe in pwe\\tools (see pwe\\README.md)."
        return [*p, "scan", "-n", value], None
    return None, "Unknown search type."


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PWE Search Confident")
        self.geometry("860x600")
        self.configure(bg=BG)
        self.q = queue.Queue()
        self.proc = None
        self.sf_proc = None
        RESULTS.mkdir(exist_ok=True)

        tk.Label(self, text="PWE Search Confident", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=14, pady=(12, 0))
        tk.Label(self, text="Search only for people and accounts you are allowed to investigate.",
                 bg=BG, fg="#8a93a6", font=("Segoe UI", 9)).pack(anchor="w", padx=14)

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="x", padx=14, pady=10)
        self.entries = {}
        for kind, label, hint in (
            ("username", "Username", "e.g. johndoe"),
            ("email", "Email", "e.g. name@example.com"),
            ("phone", "Phone", "with country code, e.g. +15551234567"),
        ):
            f = ttk.Frame(self.tabs, padding=10)
            self.tabs.add(f, text=label)
            ttk.Label(f, text=f"{label}  ({hint})").pack(anchor="w")
            e = ttk.Entry(f, width=60, font=("Segoe UI", 11))
            e.pack(side="left", pady=6)
            e.bind("<Return>", lambda _e, k=kind: self.search(k))
            ttk.Button(f, text="Search", command=lambda k=kind: self.search(k)).pack(side="left", padx=8)
            self.entries[kind] = e

        f = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(f, text="Name / advanced")
        ttk.Label(f, wraplength=760, text=(
            "Name searches use SpiderFoot's web interface. Click Start, then in your browser "
            "choose New Scan, set the target to the person's name, and pick Human Name. "
            "Name results are noisy: treat them as leads to confirm.")).pack(anchor="w")
        ttk.Button(f, text="Start SpiderFoot", command=self.start_spiderfoot).pack(anchor="w", pady=6)

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=14)
        self.status = tk.StringVar(value="Ready.")
        ttk.Label(bar, textvariable=self.status).pack(side="left")
        ttk.Button(bar, text="Open results folder", command=lambda: os.startfile(RESULTS)
                   if hasattr(os, "startfile") else webbrowser.open(RESULTS.as_uri())).pack(side="right")
        ttk.Button(bar, text="Stop", command=self.stop).pack(side="right", padx=6)
        ttk.Button(bar, text="Check tools", command=self.check_tools).pack(side="right")

        self.out = tk.Text(self, bg="#0b0e13", fg=FG, insertbackground=FG, wrap="word",
                           font=("Consolas", 10), relief="flat")
        self.out.pack(fill="both", expand=True, padx=14, pady=10)
        self.after(100, self.pump)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    # --- output plumbing ---
    def log(self, text):
        self.out.insert("end", text)
        self.out.see("end")

    def pump(self):
        try:
            while True:
                self.log(self.q.get_nowait())
        except queue.Empty:
            pass
        self.after(100, self.pump)

    def popen(self, cmd, cwd):
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        return subprocess.Popen([str(c) for c in cmd], cwd=str(cwd), env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                errors="replace", creationflags=flags)

    def search(self, kind):
        value = self.entries[kind].get().strip()
        if not value:
            return
        if self.proc and self.proc.poll() is None:
            messagebox.showinfo("PWE", "A search is already running. Click Stop first.")
            return
        cmd, err = build(kind, value)
        if err:
            messagebox.showerror("PWE Search Confident", err)
            return
        self.out.delete("1.0", "end")
        self.status.set(f"Searching {kind}: {value} ...")
        self.log(f"> {kind}: {value}\n\n")
        self.proc = self.popen(cmd, RESULTS)
        threading.Thread(target=self.reader, args=(self.proc,), daemon=True).start()

    def reader(self, proc):
        for line in proc.stdout:
            self.q.put(line)
        code = proc.wait()
        self.q.put(f"\n[finished, exit code {code}]  Files are saved in: {RESULTS}\n")
        self.status_set("Done.")

    def status_set(self, text):
        self.after(0, lambda: self.status.set(text))

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            self.status.set("Stopped.")

    def check_tools(self):
        self.out.delete("1.0", "end")
        for name, ok in (("Sherlock (username)", pwe.module_present("sherlock_project")),
                         ("holehe (email)", pwe.find_holehe() is not None),
                         ("PhoneInfoga (phone)", pwe.find_phoneinfoga() is not None),
                         ("SpiderFoot (names)", pwe.find_spiderfoot() is not None)):
            self.log(f"{'OK     ' if ok else 'MISSING'}  {name}\n")
        self.log("\nInstall steps for anything missing are in pwe\\README.md\n")

    def start_spiderfoot(self):
        d = pwe.find_spiderfoot()
        if not d:
            messagebox.showerror("PWE Search Confident",
                                 "SpiderFoot is not installed.\nSee pwe\\README.md (git clone into pwe\\tools\\spiderfoot).")
            return
        if not (self.sf_proc and self.sf_proc.poll() is None):
            self.sf_proc = self.popen([pwe.PY, d / "sf.py", "-l", "127.0.0.1:5001"], d)
            threading.Thread(target=self.reader, args=(self.sf_proc,), daemon=True).start()
        self.status.set("SpiderFoot running at http://127.0.0.1:5001")
        self.after(3000, lambda: webbrowser.open("http://127.0.0.1:5001"))

    def on_close(self):
        for p in (self.proc, self.sf_proc):
            if p and p.poll() is None:
                p.terminate()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()


import tkinter as tk
from tkinter import ttk, font as tkfont
import textwrap, sys
from datetime import datetime

# ── engine import ─────────────────────────────────────────────────────────────
from dv_kbs_engine import (
    KBSSession, QUESTION_BLOCKS, RULES,
    QuestionBlock, AssessmentResult,
)



#  COLOUR & FONT PALETTE  —  warm, calm, accessible


BG       = "#FAF8F5"   
PANEL    = "#FFFFFF"
SIDEBAR  = "#F0EDE8"
BORDER   = "#DDD8D0"
TEXT     = "#2C2825"
TEXT_S   = "#6B6560"   
ACCENT   = "#C0392B"   
ACCENT_L = "#F9ECEB"   
GREEN    = "#27AE60"
GREEN_L  = "#EAF7EF"
BLUE     = "#2471A3"
BLUE_L   = "#EBF5FB"
ORANGE   = "#D35400"
ORANGE_L = "#FEF5EC"
YELLOW_L = "#FEFDE7"
PURPLE   = "#6C3483"

# Risk level palette
RISK_COLORS = {
    "critical":   ("#7B241C", "#FADBD8"),   # text, bg
    "high":       ("#784212", "#FDEBD0"),
    "moderate":   ("#7D6608", "#FEF9E7"),
    "low":        ("#1E8449", "#EAFAF1"),
    "protective": ("#1A5276", "#EBF5FB"),
    "monitoring": ("#1E8449", "#EAFAF1"),
}

FONT_FACE  = "Helvetica"
FONT_SERIF = "Georgia"

def F(size, bold=False, italic=False):
    weight = "bold" if bold else "normal"
    slant  = "italic" if italic else "roman"
    return (FONT_FACE, size, weight, slant)

def FS(size, bold=False):
    return (FONT_SERIF, size, "bold" if bold else "normal")



#  REUSABLE WIDGETS


class VScrollFrame(tk.Frame):
    """Frame with a vertical scrollbar."""
    def __init__(self, parent, bg=BG, **kw):
        super().__init__(parent, bg=bg, **kw)
        self._canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self._vsb    = tk.Scrollbar(self, orient="vertical",
                                    command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=self._vsb.set)
        self._vsb.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        self.inner = tk.Frame(self._canvas, bg=bg)
        self._win  = self._canvas.create_window((0, 0), window=self.inner,
                                                 anchor="nw")

        self.inner.bind("<Configure>",
            lambda e: self._canvas.configure(
                scrollregion=self._canvas.bbox("all")))
        self._canvas.bind("<Configure>",
            lambda e: self._canvas.itemconfig(self._win, width=e.width))

        self.bind_all("<MouseWheel>",
            lambda e: self._canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

    def top(self):
        self._canvas.yview_moveto(0.0)

    def bottom(self):
        self._canvas.yview_moveto(1.0)


def HSep(parent, color=BORDER, pady=0):
    f = tk.Frame(parent, bg=color, height=1)
    f.pack(fill="x", pady=pady)
    return f


def card(parent, bg=PANEL, pad=(16, 14), **kw):
    """A card-style frame."""
    outer = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
    inner = tk.Frame(outer, bg=bg, padx=pad[0], pady=pad[1], **kw)
    inner.pack(fill="both", expand=True)
    return outer, inner


def pill_label(parent, text, fg, bg, font=None):
    lbl = tk.Label(parent, text=text, font=font or F(9, bold=True),
                   fg=fg, bg=bg, padx=10, pady=3)
    return lbl



#  MAIN APPLICATION


class SafeGuardApp(tk.Tk):

    TOTAL_BLOCKS = len(QUESTION_BLOCKS)

    def __init__(self):
        super().__init__()
        self.title("SafeGuard — Coursework Demo")
        self.geometry("860x680")
        self.minsize(720, 560)
        self.configure(bg=BG)
        self.resizable(True, True)

        self._session   = KBSSession()
        self._blocks    = QUESTION_BLOCKS[:]
        self._idx       = 0

        # per-block answer state
        self._check_vars: dict        = {}
        self._binary_var: tk.BooleanVar  = tk.BooleanVar()
        self._binary_set: bool           = False  
        self._scale_var:  tk.DoubleVar   = tk.DoubleVar(value=0.0)

        self._binary_error_lbl: tk.Label = None

        self._build_shell()
        self._page_welcome()

    #  SHELL  (header + footer — always visible)

    def _build_shell(self):
        # ── top bar ──────────────────────────────────────────────────────────
        top = tk.Frame(self, bg=ACCENT, padx=22, pady=12)
        top.pack(fill="x")

        tk.Label(top, text="🛡  SafeGuard",
                 font=FS(15, bold=True),
                 bg=ACCENT, fg="white").pack(side="left")

        tk.Label(top, text="Fictional Scenario Demo",
                 font=F(10), bg=ACCENT, fg="#f5b7b1").pack(side="left", padx=16)

        # progress (hidden until assessment starts)
        self._prog_bar_frame = tk.Frame(top, bg=ACCENT)
        self._prog_bar_frame.pack(side="right")

        self._prog_pct = tk.Label(self._prog_bar_frame, text="",
                                  font=F(9), bg=ACCENT, fg="#f5b7b1")
        self._prog_pct.pack(side="right", padx=(6, 0))

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("w.Horizontal.TProgressbar",
                        troughcolor="#9B2335",
                        background="white",
                        bordercolor=ACCENT,
                        lightcolor="white",
                        darkcolor="white",
                        thickness=6)
        self._prog = ttk.Progressbar(self._prog_bar_frame,
                                     style="w.Horizontal.TProgressbar",
                                     orient="horizontal", length=180,
                                     mode="determinate",
                                     maximum=self.TOTAL_BLOCKS)
        self._prog.pack(side="right")

        # ── alert strip (hidden until critical fires) ─────────────────────────
        self._alert = tk.Frame(self, bg="#C0392B", padx=20, pady=8)
        tk.Label(self._alert,
                 text="  Coursework demonstration",
                 font=F(11, bold=True), bg="#C0392B", fg="white").pack(side="left")
        tk.Label(self._alert, text="Egypt: 122  |  National Council for Women: 15115",
                 font=F(10, bold=True), bg="#C0392B", fg="#FADBD8").pack(side="right")

        # ── main content (swapped per page) ──────────────────────────────────
        self._body = tk.Frame(self, bg=BG)
        self._body.pack(fill="both", expand=True)

        # ── footer (always visible) ───────────────────────────────────────────
        foot = tk.Frame(self, bg=SIDEBAR, padx=20, pady=7)
        foot.pack(fill="x", side="bottom")
        tk.Label(foot,
                 text="National Council for Women: 15115   •   Police: 122   "
                      "•   Mental Health: 16328   •   Child Protection: 16000",
                 font=F(9), bg=SIDEBAR, fg=TEXT_S).pack(side="left")
        tk.Label(foot, text="⚠  Support tool — not a substitute for professional help",
                 font=F(9, italic=True), bg=SIDEBAR, fg=TEXT_S).pack(side="right")

    def _clear_body(self):
        for w in self._body.winfo_children():
            w.destroy()

    def _set_progress(self, n):
        self._prog["value"] = n
        if n > 0:
            pct = int(n / self.TOTAL_BLOCKS * 100)
            self._prog_pct.config(text=f"{pct}%")
        else:
            self._prog_pct.config(text="")

    #  PAGE: WELCOME

    def _page_welcome(self):
        self._clear_body()
        self._alert.pack_forget()
        self._set_progress(0)

        sf = VScrollFrame(self._body, bg=BG)
        sf.pack(fill="both", expand=True)
        p = sf.inner

        # hero
        hero = tk.Frame(p, bg=ACCENT_L, padx=0, pady=40)
        hero.pack(fill="x")

        tk.Label(hero, text="🛡", font=("Helvetica", 48), bg=ACCENT_L,
                 fg=ACCENT).pack()
        tk.Label(hero, text="SafeGuard KBS",
                 font=FS(20, bold=True), bg=ACCENT_L, fg=ACCENT).pack(pady=(8, 4))
        tk.Label(hero,
                 text="Explore how a rule engine evaluates a fictional scenario.\n"
                      "Use invented answers only.",
                 font=F(12), bg=ACCENT_L, fg=TEXT,
                 justify="center").pack()

        # info cards
        cards_row = tk.Frame(p, bg=BG)
        cards_row.pack(fill="x", padx=40, pady=30)

        def info_card(parent, icon, title, body):
            f = tk.Frame(parent, bg=PANEL, padx=18, pady=16,
                         relief="flat", bd=0)
            f.pack(side="left", expand=True, fill="both", padx=8)
            tk.Frame(f, bg=BORDER, height=1).pack(fill="x", pady=(0, 10))
            tk.Label(f, text=icon, font=("Helvetica", 22),
                     bg=PANEL, fg=ACCENT).pack()
            tk.Label(f, text=title, font=F(11, bold=True),
                     bg=PANEL, fg=TEXT).pack(pady=(4, 2))
            tk.Label(f, text=body, font=F(10), bg=PANEL, fg=TEXT_S,
                     wraplength=180, justify="center").pack()

        info_card(cards_row, "🔒", "Private",
                  "Your answers stay on this device.\nNothing is stored or sent.")
        info_card(cards_row, "⏱", "~5 minutes",
                  "Short grouped questions.\nNo long forms.")
        info_card(cards_row, "📋", "Rule results",
                  "See the rules matched by your fictional scenario.")

        # reassurance
        note = tk.Frame(p, bg=YELLOW_L, padx=24, pady=14)
        note.pack(fill="x", padx=40, pady=(0, 20))
        tk.Label(note,
                 text="Use fictional answers for this demo. You can "
                      "go back and change any answer before finishing.",
                 font=F(10, italic=True), bg=YELLOW_L, fg=TEXT,
                 justify="left", wraplength=700).pack(anchor="w")

        # start button
        btn_frame = tk.Frame(p, bg=BG)
        btn_frame.pack(pady=(0, 40))
        tk.Button(btn_frame,
                  text="  Begin Assessment  →  ",
                  font=F(13, bold=True),
                  bg=ACCENT, fg="white",
                  relief="flat", padx=28, pady=14,
                  cursor="hand2",
                  activebackground="#A93226",
                  activeforeground="white",
                  command=self._start).pack()
        tk.Label(btn_frame, text="Takes about 3–5 minutes",
                 font=F(9, italic=True), bg=BG, fg=TEXT_S).pack(pady=(6, 0))

    #  PAGE: QUESTION BLOCK

    def _start(self):
        self._session.reset()
        self._idx = 0
        self._show_block(self._blocks[0])

    def _show_block(self, block: QuestionBlock):
        self._clear_body()
        self._set_progress(self._idx)

        # Reset binary state for each new block
        self._binary_set = False
        self._binary_error_lbl = None

        # CLI trace
        print(f"\n{'─'*60}")
        print(f"[BLOCK {self._idx+1}/{self.TOTAL_BLOCKS}] {block.section}")
        print(f"  Type: {block.block_type.upper()}")
        print(f"  Prompt: {block.prompt}")

        # ── layout: left sidebar + right content ──────────────────────────────
        outer = tk.Frame(self._body, bg=BG)
        outer.pack(fill="both", expand=True)

        # sidebar
        sidebar = tk.Frame(outer, bg=SIDEBAR, width=200, padx=20, pady=24)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="Section",
                 font=F(9, bold=True), bg=SIDEBAR, fg=TEXT_S).pack(anchor="w")
        tk.Label(sidebar, text=block.section,
                 font=F(11, bold=True), bg=SIDEBAR, fg=TEXT,
                 wraplength=160, justify="left").pack(anchor="w", pady=(2, 16))

        HSep(sidebar, BORDER, pady=0)

        # section progress list
        sections = list(dict.fromkeys(b.section for b in self._blocks))
        current_section = block.section
        for sec in sections:
            is_cur  = (sec == current_section)
            is_done = sections.index(sec) < sections.index(current_section)
            prefix  = "✓ " if is_done else ("▶ " if is_cur else "  ")
            color   = GREEN if is_done else (ACCENT if is_cur else TEXT_S)
            tk.Label(sidebar,
                     text=prefix + sec.split(" ", 1)[-1],
                     font=F(9, bold=is_cur),
                     bg=SIDEBAR, fg=color,
                     anchor="w", wraplength=155,
                     justify="left").pack(anchor="w", pady=2)

        HSep(sidebar, BORDER, pady=12)
        tk.Label(sidebar, text=f"Question {self._idx+1} of {self.TOTAL_BLOCKS}",
                 font=F(9), bg=SIDEBAR, fg=TEXT_S).pack(anchor="w")

        # ── main content area ─────────────────────────────────────────────────
        sf = VScrollFrame(outer, bg=BG)
        sf.pack(side="left", fill="both", expand=True)
        content = sf.inner

        # section badge
        badge = tk.Frame(content, bg=BG, pady=20)
        badge.pack(fill="x", padx=32)
        tk.Label(badge, text=block.section,
                 font=F(10, bold=True), bg=BG, fg=ACCENT).pack(anchor="w")

        # question text
        tk.Label(content, text=block.prompt,
                 font=FS(14, bold=True), bg=BG, fg=TEXT,
                 wraplength=560, justify="left").pack(anchor="w", padx=32, pady=(0, 6))

        # why-asked hint
        hint = tk.Frame(content, bg=BLUE_L, padx=14, pady=8)
        hint.pack(fill="x", padx=32, pady=(0, 16))
        tk.Label(hint, text="ℹ  " + block.why,
                 font=F(9, italic=True), bg=BLUE_L, fg=BLUE,
                 wraplength=530, justify="left").pack(anchor="w")

        HSep(content, BORDER)

        # ── input widget ──────────────────────────────────────────────────────
        input_frame = tk.Frame(content, bg=BG)
        input_frame.pack(fill="x", padx=32, pady=14)

        if block.block_type == "multi":
            self._widget_multi(input_frame, block)
        elif block.block_type == "binary":
            self._widget_binary(input_frame, block)
        elif block.block_type == "scale":
            self._widget_scale(input_frame, block)

        # ── navigation ────────────────────────────────────────────────────────
        HSep(content, BORDER, pady=4)
        nav = tk.Frame(content, bg=BG, padx=32, pady=16)
        nav.pack(fill="x")

        if self._idx > 0:
            tk.Button(nav, text="← Back",
                      font=F(10), bg=SIDEBAR, fg=TEXT_S,
                      relief="flat", padx=14, pady=8,
                      cursor="hand2",
                      activebackground=BORDER,
                      command=self._go_back).pack(side="left")

        is_last  = (self._idx == len(self._blocks) - 1)
        btn_text = "See My Safety Plan →" if is_last else "Next →"
        btn_bg   = ACCENT if is_last else GREEN

        tk.Button(nav, text=btn_text,
                  font=F(11, bold=True),
                  bg=btn_bg, fg="white",
                  relief="flat", padx=22, pady=10,
                  cursor="hand2",
                  activebackground="#1E8449" if not is_last else "#A93226",
                  activeforeground="white",
                  command=self._next).pack(side="right")

        sf.top()

    #  INPUT WIDGETS

    def _widget_multi(self, parent, block: QuestionBlock):
        """Checkbox group — friendly card-style rows."""
        self._check_vars = {}

        tk.Label(parent,
                 text="Select everything that applies — leave unchecked if nothing applies.",
                 font=F(9, italic=True), bg=BG, fg=TEXT_S).pack(anchor="w", pady=(0, 8))

        for opt in block.options:
            fact = opt["fact"]
            var  = tk.BooleanVar(value=False)
            self._check_vars[fact] = var

            row = tk.Frame(parent, bg=PANEL, padx=14, pady=11, cursor="hand2")
            row.pack(fill="x", pady=3)
            tk.Frame(row, bg=BORDER, height=1).place(x=0, rely=1.0, relwidth=1.0)

            cb = tk.Checkbutton(row, variable=var,
                                bg=PANEL, activebackground=GREEN_L,
                                fg=TEXT, selectcolor=BG,
                                relief="flat", bd=0, cursor="hand2")
            cb.pack(side="left", padx=(0, 6))

            lbl = tk.Label(row, text=opt["label"],
                           font=F(11), bg=PANEL, fg=TEXT,
                           anchor="w", justify="left", wraplength=480)
            lbl.pack(side="left", fill="x", expand=True)

            def _toggle(e, v=var, r=row, c=cb, l=lbl):
                v.set(not v.get())
                new_bg = GREEN_L if v.get() else PANEL
                r.config(bg=new_bg)
                c.config(bg=new_bg)
                l.config(bg=new_bg)

            for w in [row, lbl]:
                w.bind("<Button-1>", _toggle)

        # "None" row
        none_var = tk.BooleanVar(value=False)
        self._check_vars["__none__"] = none_var
        none_row = tk.Frame(parent, bg=BG, padx=14, pady=8, cursor="hand2")
        none_row.pack(fill="x", pady=(6, 0))
        tk.Checkbutton(none_row, variable=none_var,
                       bg=BG, fg=TEXT_S, selectcolor=BG,
                       relief="flat", bd=0).pack(side="left")
        tk.Label(none_row, text="None of the above apply to me",
                 font=F(10, italic=True), bg=BG,
                 fg=TEXT_S, cursor="hand2").pack(side="left", padx=4)

    def _widget_binary(self, parent, block: QuestionBlock):
 
        self._binary_var.set(False)
        self._binary_set = False

        row = tk.Frame(parent, bg=BG)
        row.pack(anchor="w", pady=8)

        self._bin_yes_frame = tk.Frame(row, bg=PANEL, padx=24, pady=16, cursor="hand2")
        self._bin_yes_frame.pack(side="left", padx=(0, 12))
        self._bin_yes_lbl = tk.Label(self._bin_yes_frame, text="✓  Yes",
                                     font=F(13, bold=True), bg=PANEL, fg=TEXT_S)
        self._bin_yes_lbl.pack()
        tk.Label(self._bin_yes_frame, text="This applies to me",
                 font=F(9), bg=PANEL, fg=TEXT_S).pack()

        self._bin_no_frame = tk.Frame(row, bg=PANEL, padx=24, pady=16, cursor="hand2")
        self._bin_no_frame.pack(side="left")
        self._bin_no_lbl = tk.Label(self._bin_no_frame, text="✗  No",
                                    font=F(13, bold=True), bg=PANEL, fg=TEXT_S)
        self._bin_no_lbl.pack()
        tk.Label(self._bin_no_frame, text="This does not apply",
                 font=F(9), bg=PANEL, fg=TEXT_S).pack()

   
        self._binary_error_lbl = tk.Label(
            parent,
            text="⚠  Please select Yes or No before continuing.",
            font=F(10, bold=True), bg=BG, fg=ACCENT
        )
        # Not packed yet — shown in _next() only if needed.

        def _pick_yes(e=None):
            self._binary_var.set(True)
            self._binary_set = True
            # Hide error if it was showing
            if self._binary_error_lbl:
                self._binary_error_lbl.pack_forget()
            self._bin_yes_frame.config(bg=GREEN_L)
            self._bin_yes_lbl.config(bg=GREEN_L, fg=GREEN)
            for w in self._bin_yes_frame.winfo_children():
                w.config(bg=GREEN_L)
            self._bin_no_frame.config(bg=PANEL)
            self._bin_no_lbl.config(bg=PANEL, fg=TEXT_S)
            for w in self._bin_no_frame.winfo_children():
                w.config(bg=PANEL)

        def _pick_no(e=None):
            self._binary_var.set(False)
            self._binary_set = True
            # Hide error if it was showing
            if self._binary_error_lbl:
                self._binary_error_lbl.pack_forget()
            self._bin_no_frame.config(bg=ACCENT_L)
            self._bin_no_lbl.config(bg=ACCENT_L, fg=ACCENT)
            for w in self._bin_no_frame.winfo_children():
                w.config(bg=ACCENT_L)
            self._bin_yes_frame.config(bg=PANEL)
            self._bin_yes_lbl.config(bg=PANEL, fg=TEXT_S)
            for w in self._bin_yes_frame.winfo_children():
                w.config(bg=PANEL)

        for w in [self._bin_yes_frame, self._bin_yes_lbl]:
            w.bind("<Button-1>", _pick_yes)
        for w in [self._bin_no_frame, self._bin_no_lbl]:
            w.bind("<Button-1>", _pick_no)

        for child in self._bin_yes_frame.winfo_children():
            child.bind("<Button-1>", _pick_yes)
        for child in self._bin_no_frame.winfo_children():
            child.bind("<Button-1>", _pick_no)

    def _widget_scale(self, parent, block: QuestionBlock):
        """Labelled slider with gentle level markers."""
        self._scale_var.set(0.0)

        # Labels
        label_row = tk.Frame(parent, bg=BG)
        label_row.pack(fill="x")
        tk.Label(label_row, text="Not at all",
                 font=F(9), bg=BG, fg=TEXT_S).pack(side="left")
        tk.Label(label_row, text="Extremely",
                 font=F(9), bg=BG, fg=TEXT_S).pack(side="right")

        style = ttk.Style(self)
        style.configure("custom.Horizontal.TScale",
                        troughcolor=BORDER,
                        background=BG,
                        sliderlength=28)

        slider = ttk.Scale(parent, from_=0, to=10,
                           orient="horizontal",
                           variable=self._scale_var,
                           style="custom.Horizontal.TScale")
        slider.pack(fill="x", pady=6)

        # Value display card
        val_card = tk.Frame(parent, bg=BLUE_L, padx=14, pady=10)
        val_card.pack(fill="x", pady=(6, 0))
        self._scale_disp = tk.Label(val_card,
                                    text=self._scale_label(0.0),
                                    font=F(11), bg=BLUE_L, fg=BLUE,
                                    wraplength=500, justify="left")
        self._scale_disp.pack(anchor="w")

        def _on_change(*_):
            v = self._scale_var.get()
            if self._scale_disp.winfo_exists():
               self._scale_disp.config(text=self._scale_label(v))
            # print(f"  [SLIDER] {block.scale_var} = {v:.1f}")
            

        self._scale_var.trace_add("write", _on_change)

    def _scale_label(self, v: float) -> str:
        """Convert slider value to a friendly sentence."""
        v = int(round(v))
        if v == 0:   return "0 — This does not apply / Never happens"
        if v <= 2:   return f"{v} — Rarely / Very mildly"
        if v <= 4:   return f"{v} — Occasionally / Somewhat"
        if v <= 6:   return f"{v} — Fairly often / Moderate"
        if v <= 8:   return f"{v} — Often / Severe"
        return       f"{v} — Very frequently / Extremely severe"

    #  NAVIGATION

    def _collect_answer(self):
        block = self._blocks[self._idx]
        if block.block_type == "multi":
            return {f for f, v in self._check_vars.items()
                    if f != "__none__" and v.get()}
        elif block.block_type == "binary":
            return bool(self._binary_var.get())
        elif block.block_type == "scale":
            return float(self._scale_var.get())

    def _next(self):
        block = self._blocks[self._idx]

        if block.block_type == "binary" and not self._binary_set:
            if self._binary_error_lbl is not None:
                self._binary_error_lbl.pack(anchor="w", pady=(8, 0))
            return

        answer = self._collect_answer()

        # CLI log
        if block.block_type == "multi":
            print(f"  [ANSWER] Selected: {answer if answer else '(none)'}")
        elif block.block_type == "binary":
            print(f"  [ANSWER] {answer}")
        elif block.block_type == "scale":
            print(f"  [ANSWER] Crisp value = {answer:.1f}")

        self._session.submit_block(block, answer)
        self._idx += 1

        if self._idx < len(self._blocks):
            self._show_block(self._blocks[self._idx])
        else:
            self._run_inference_and_show()

    def _go_back(self):
        if self._idx > 0:
            self._idx -= 1
            self._show_block(self._blocks[self._idx])

    #  INFERENCE  (full trace also printed to CLI)

    def _run_inference_and_show(self):
      
        print(f"\n{'═'*60}")
        print("RUNNING INFERENCE ENGINE")
        print("Evaluating coursework rules")
        print(f"{'═'*60}")

        result = self._session.run_inference()

        # Full trace to CLI
        print("\n".join(self._session.trace))
        print(f"\n{'═'*60}")
        print(f"VERDICT: {result.verdict_label}")
        print(f"Score:   {result.adjusted_score:.2f}")
        print(f"Critical fired: {result.critical_fired}")
        print(f"Rules proved: {len(result.proved_rules)}")
        for mr in result.meta_rules_applied:
            print(f"  META: {mr}")
        for c in result.conflicts:
            print(f"  CONFLICT: {c}")
        print(f"{'═'*60}\n")

        self._set_progress(self.TOTAL_BLOCKS)
        self._clear_body()
        panel = VScrollFrame(self._body, bg=BG)
        panel.pack(fill="both", expand=True)
        tk.Label(panel.inner, text="Fictional scenario results", font=FS(18, bold=True),
                 bg=BG, fg=TEXT).pack(pady=16)
        summary = (
            f"Prototype band: {result.verdict_tag}\n"
            f"Rule score: {result.adjusted_score:.2f}\n"
            "Matched rules: " + (", ".join(key for key, _ in result.proved_rules) or "None")
        )
        tk.Label(panel.inner, text=summary, font=F(12), bg=BG, fg=TEXT,
                 justify="left", wraplength=620).pack(padx=24, pady=12)
        tk.Button(panel.inner, text="Start a new fictional scenario",
                  command=self._restart).pack(pady=12)

    def _restart(self):
        self._session.reset()
        self._idx = 0
        self._binary_set = False
        self._binary_error_lbl = None
        self._alert.pack_forget()
        self._set_progress(0)
        self._page_welcome()



if __name__ == "__main__":
    print("SafeGuard KBS — starting")

    print("IF-THEN rules loaded")
    print("Inference trace will appear here during the assessment.")
    print("─" * 60)
    app = SafeGuardApp()
    app.mainloop()
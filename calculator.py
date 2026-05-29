import tkinter as tk
import math


# ── Colour palette ──────────────────────────────────────────────────────────
BG          = "#1a1a2e"   # window background
DISPLAY_BG  = "#16213e"   # display area
BTN_NUM     = "#0f3460"   # number buttons
BTN_OP      = "#533483"   # operator buttons  (+  −  ×  ÷)
BTN_FUNC    = "#1a1a2e"   # scientific function buttons
BTN_EQ      = "#e94560"   # equals button
BTN_CLR     = "#c84b31"   # clear / back buttons
BTN_SPECIAL = "#0f3460"   # ( )  π  e  %  +/-
TEXT_LIGHT  = "#eaeaea"
TEXT_DIM    = "#8892b0"
FONT_MAIN   = ("Consolas", 13, "bold")
FONT_DISP   = ("Consolas", 28, "bold")
FONT_EXPR   = ("Consolas", 11)
FONT_SCI    = ("Consolas", 11, "bold")


class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.resizable(False, False)
        self.configure(bg=BG)

        self.expr        = ""   # raw expression being built
        self.just_calced = False

        self._build_display()
        self._build_mode_toggle()
        self._build_sci_panel()
        self._build_basic_grid()

        # keyboard bindings
        self.bind("<Key>",       self._on_key)
        self.bind("<Return>",    lambda e: self.calculate())
        self.bind("<BackSpace>", lambda e: self.backspace())
        self.bind("<Escape>",    lambda e: self.clear_all())

    # ── display ─────────────────────────────────────────────────────────────
    def _build_display(self):
        frame = tk.Frame(self, bg=DISPLAY_BG, pady=10)
        frame.pack(fill="x", padx=0)

        self.expr_label = tk.Label(
            frame, text="", bg=DISPLAY_BG, fg=TEXT_DIM,
            font=FONT_EXPR, anchor="e", padx=14
        )
        self.expr_label.pack(fill="x")

        self.main_label = tk.Label(
            frame, text="0", bg=DISPLAY_BG, fg=TEXT_LIGHT,
            font=FONT_DISP, anchor="e", padx=14, width=18
        )
        self.main_label.pack(fill="x")

    def _set_display(self, value, expr_hint=""):
        self.main_label.config(text=str(value)[:20])
        self.expr_label.config(text=expr_hint)

    # ── mode toggle ─────────────────────────────────────────────────────────
    def _build_mode_toggle(self):
        frame = tk.Frame(self, bg=BG)
        frame.pack(fill="x", padx=8, pady=(6, 0))

        self.mode_var = tk.StringVar(value="basic")

        for label, val in [("Basic", "basic"), ("Scientific", "sci")]:
            rb = tk.Radiobutton(
                frame, text=label, variable=self.mode_var, value=val,
                command=self._toggle_sci,
                bg=BG, fg=TEXT_DIM, selectcolor=BTN_NUM,
                activebackground=BG, activeforeground=TEXT_LIGHT,
                font=("Consolas", 11), indicatoron=False,
                relief="flat", bd=0, padx=16, pady=4,
                highlightthickness=0
            )
            rb.pack(side="left", padx=2)

    def _toggle_sci(self):
        if self.mode_var.get() == "sci":
            self.sci_frame.pack(fill="x", padx=8, pady=(4, 0), before=self.basic_frame)
        else:
            self.sci_frame.pack_forget()

    # ── scientific panel ────────────────────────────────────────────────────
    def _build_sci_panel(self):
        self.sci_frame = tk.Frame(self, bg=BG)
        # NOT packed yet; shown only in sci mode

        sci_buttons = [
            ("sin",  lambda: self._apply_fn("sin")),
            ("cos",  lambda: self._apply_fn("cos")),
            ("tan",  lambda: self._apply_fn("tan")),
            ("log",  lambda: self._apply_fn("log")),
            ("ln",   lambda: self._apply_fn("ln")),
            ("sin⁻¹",lambda: self._apply_fn("asin")),
            ("cos⁻¹",lambda: self._apply_fn("acos")),
            ("tan⁻¹",lambda: self._apply_fn("atan")),
            ("√",    lambda: self._apply_fn("sqrt")),
            ("x²",   lambda: self._apply_fn("sq")),
            ("x³",   lambda: self._apply_fn("cube")),
            ("1/x",  lambda: self._apply_fn("inv")),
            ("|x|",  lambda: self._apply_fn("abs")),
            ("π",    lambda: self._append("π")),
            ("e",    lambda: self._append("e")),
        ]

        cols = 5
        for i, (lbl, cmd) in enumerate(sci_buttons):
            btn = tk.Button(
                self.sci_frame, text=lbl, command=cmd,
                bg=BTN_FUNC, fg=TEXT_DIM, activebackground=BTN_NUM,
                activeforeground=TEXT_LIGHT, font=FONT_SCI,
                relief="flat", bd=0, padx=0, pady=8,
                highlightthickness=0, cursor="hand2"
            )
            btn.grid(row=i // cols, column=i % cols,
                     padx=2, pady=2, sticky="nsew")

        for c in range(cols):
            self.sci_frame.columnconfigure(c, weight=1)

    # ── basic 4×5 button grid ────────────────────────────────────────────────
    def _build_basic_grid(self):
        self.basic_frame = tk.Frame(self, bg=BG)
        self.basic_frame.pack(fill="x", padx=8, pady=8)

        layout = [
            # (label,  bg,        command)
            ("AC",     BTN_CLR,   self.clear_all),
            ("⌫",      BTN_CLR,   self.backspace),
            ("%",      BTN_SPECIAL, self.percent),
            ("÷",      BTN_OP,    lambda: self._append("/")),

            ("7",      BTN_NUM,   lambda: self._append("7")),
            ("8",      BTN_NUM,   lambda: self._append("8")),
            ("9",      BTN_NUM,   lambda: self._append("9")),
            ("×",      BTN_OP,    lambda: self._append("*")),

            ("4",      BTN_NUM,   lambda: self._append("4")),
            ("5",      BTN_NUM,   lambda: self._append("5")),
            ("6",      BTN_NUM,   lambda: self._append("6")),
            ("−",      BTN_OP,    lambda: self._append("-")),

            ("1",      BTN_NUM,   lambda: self._append("1")),
            ("2",      BTN_NUM,   lambda: self._append("2")),
            ("3",      BTN_NUM,   lambda: self._append("3")),
            ("+",      BTN_OP,    lambda: self._append("+")),

            ("+/-",    BTN_SPECIAL, self.toggle_sign),
            ("0",      BTN_NUM,   lambda: self._append("0")),
            (".",      BTN_NUM,   lambda: self._append(".")),
            ("=",      BTN_EQ,    self.calculate),
        ]

        cols = 4
        for i, (lbl, bg, cmd) in enumerate(layout):
            btn = tk.Button(
                self.basic_frame, text=lbl, command=cmd,
                bg=bg, fg=TEXT_LIGHT, activebackground="#ffffff22",
                activeforeground=TEXT_LIGHT, font=FONT_MAIN,
                relief="flat", bd=0, padx=0, pady=14,
                highlightthickness=0, cursor="hand2"
            )
            btn.grid(row=i // cols, column=i % cols,
                     padx=2, pady=2, sticky="nsew")

        for c in range(cols):
            self.basic_frame.columnconfigure(c, weight=1)

    # ── core logic ───────────────────────────────────────────────────────────
    def _append(self, char):
        ops = set("/*+-")
        if self.just_calced and char not in ops:
            self.expr = ""
        self.just_calced = False

        # prevent double decimal within same number segment
        if char == ".":
            segment = self.expr.split("/")[-1].split("*")[-1].split("+")[-1].split("-")[-1]
            if "." in segment:
                return

        self.expr += char
        shown = (self.expr
                 .replace("*", "×")
                 .replace("/", "÷")
                 .replace("-", "−"))
        self._set_display(shown or "0")

    def calculate(self):
        if not self.expr:
            return
        try:
            safe = (self.expr
                    .replace("π", str(math.pi))
                    .replace("e", str(math.e)))
            result = eval(safe, {"__builtins__": {}}, {})
            if not math.isfinite(result):
                raise ZeroDivisionError
            rounded = round(result, 10)
            # drop unnecessary trailing zeros
            if rounded == int(rounded):
                rounded = int(rounded)
            hint = (self.expr
                    .replace("*", "×")
                    .replace("/", "÷")
                    .replace("-", "−")) + " ="
            self._set_display(rounded, hint)
            self.expr = str(rounded)
            self.just_calced = True
        except ZeroDivisionError:
            self._set_display("Error: ÷ by 0")
            self.expr = ""
        except Exception:
            self._set_display("Error")
            self.expr = ""

    def clear_all(self):
        self.expr = ""
        self.just_calced = False
        self._set_display("0")

    def backspace(self):
        self.expr = self.expr[:-1]
        shown = (self.expr
                 .replace("*", "×")
                 .replace("/", "÷")
                 .replace("-", "−"))
        self._set_display(shown or "0")

    def percent(self):
        if not self.expr:
            return
        try:
            val = eval(self.expr, {"__builtins__": {}}, {})
            self.expr = str(val / 100)
            self._set_display(self.expr)
        except Exception:
            pass

    def toggle_sign(self):
        if not self.expr:
            return
        try:
            val = eval(self.expr, {"__builtins__": {}}, {})
            self.expr = str(-val)
            self._set_display(self.expr)
        except Exception:
            pass

    def _apply_fn(self, fn):
        if not self.expr:
            val = 0.0
        else:
            try:
                raw = (self.expr
                       .replace("π", str(math.pi))
                       .replace("e", str(math.e)))
                val = eval(raw, {"__builtins__": {}}, {})
            except Exception:
                self._set_display("Error")
                return

        try:
            deg = val * math.pi / 180   # trig uses degrees
            dispatch = {
                "sin":  math.sin(deg),
                "cos":  math.cos(deg),
                "tan":  math.tan(deg),
                "asin": math.degrees(math.asin(val)),
                "acos": math.degrees(math.acos(val)),
                "atan": math.degrees(math.atan(val)),
                "log":  math.log10(val),
                "ln":   math.log(val),
                "sqrt": math.sqrt(val),
                "sq":   val ** 2,
                "cube": val ** 3,
                "inv":  1 / val,
                "abs":  abs(val),
            }
            result = dispatch[fn]
            if not math.isfinite(result):
                raise ValueError
            rounded = round(result, 10)
            if rounded == int(rounded):
                rounded = int(rounded)
            hint = f"{fn}({val}) ="
            self._set_display(rounded, hint)
            self.expr = str(rounded)
            self.just_calced = True
        except (ValueError, KeyError, ZeroDivisionError):
            self._set_display("Error")
            self.expr = ""

    def _on_key(self, event):
        key = event.char
        if key in "0123456789.+-*/":
            self._append(key)
        elif key == "\r":
            self.calculate()
        elif key == "\x08":
            self.backspace()


if __name__ == "__main__":
    app = Calculator()
    app.mainloop()
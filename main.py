
from history import add_record, set_feedback
from answers import pick_answer, give_feedback
import tkinter as tk
import math
import threading
from answer_manager import AnswerManager
from history_view import HistoryView

from answers import pick_answer
from tts import speak

# ---------------- 화면 설정 ----------------
WIDTH, HEIGHT = 420, 640
BG = "#f6f1fb"
SHELL = "#b39ddb"
SHELL_LIGHT = "#e3d7f7"
SHELL_LINE = "#5e35b1"
BAND = "#7e57c2"
INSIDE = "#f3c6e4"
INSIDE_DEEP = "#d48ac0"
STRING_COLOR = "#4a2c7a"
FONT = "맑은 고딕"

CONCH_X = 210
STRING_TOP = 250
STRING_LEN = 40
PULL_LEN = 120
STEPS = 15
STEP_MS = 50

BODY = [(0, 40), (18, 62), (42, 84), (68, 108), (80, 140), (72, 175),
        (48, 205), (18, 230), (4, 250), (-6, 230), (-34, 205), (-62, 172),
        (-74, 140), (-62, 108), (-38, 84), (-16, 62)]

BANDS = [[(-16, 62), (0, 70), (18, 62)],
         [(-38, 84), (2, 98), (42, 84)],
         [(-62, 108), (4, 126), (68, 108)]]

KNOBS = [-48, -18, 14, 46]

APERTURE = [(10, 128), (48, 138), (64, 166), (54, 198), (28, 224),
            (10, 204), (4, 166)]

APERTURE_DEEP = [(16, 150), (40, 158), (48, 178), (38, 200), (22, 206),
                 (14, 180)]

STRING_TIP = 4


def shift(points, cx):
    return [v for x, y in points for v in (cx + x, y)]


def draw_conch(canvas, cx, tag):
    canvas.create_polygon(shift(BODY, cx), smooth=True, fill=SHELL,
                          outline=SHELL_LINE, width=3, tags=tag)

    canvas.create_line(shift([(-56, 120), (-66, 145), (-58, 172), (-36, 200)], cx),
                       smooth=True, fill=SHELL_LIGHT, width=6,
                       capstyle="round", tags=tag)

    for band in BANDS:
        canvas.create_line(shift(band, cx), smooth=True, fill=BAND,
                           width=3, tags=tag)

    for kx in KNOBS:
        canvas.create_polygon(shift([(kx - 7, 118), (kx, 102), (kx + 7, 118)], cx),
                              fill=SHELL, outline=SHELL_LINE, width=2, tags=tag)

    canvas.create_polygon(shift(APERTURE, cx), smooth=True, fill=INSIDE,
                          outline=SHELL_LINE, width=2, tags=tag)

    canvas.create_polygon(shift(APERTURE_DEEP, cx), smooth=True,
                          fill=INSIDE_DEEP, outline="", tags=tag)

def rotate(canvas, tag, angle):
    """그림을 소라고동 아래 끝을 중심으로 angle도만큼 돌린다. (+면 왼쪽으로 기울어짐)"""
    rad = math.radians(angle)
    c, s = math.cos(rad), math.sin(rad)
    for item in canvas.find_withtag(tag):
        pts = canvas.coords(item)
        new = []
        for i in range(0, len(pts), 2):
            dx = pts[i] - CONCH_X
            dy = pts[i + 1] - 250
            new += [CONCH_X + dx * c + dy * s, 250 - dx * s + dy * c]
        canvas.coords(item, *new)

def nice_button(parent, text, command, color="#7e57c2", hover="#5e35b1"):
    """동글납작 버튼. 색을 고를 수 있고, 마우스를 올리면 진해진다."""
    btn = tk.Button(parent, text=text, command=command,
                    font=(FONT, 11, "bold"), fg="white", bg=color,
                    activebackground=hover, activeforeground="white",
                    relief="flat", bd=0, padx=14, pady=6, cursor="hand2")
    btn.bind("<Enter>", lambda e: btn.config(bg=hover))
    btn.bind("<Leave>", lambda e: btn.config(bg=color))
    return btn

class ConchApp:

    def __init__(self, root):
        self.root = root
        root.title("마법의 소라고동")
        root.geometry(f"{WIDTH}x{HEIGHT}")
        root.configure(bg=BG)
        root.resizable(False, False)

        self.animating = False
        self.popup = None

        self.start_frame = self.build_start_screen()
        self.question_frame = self.build_question_screen()

        self.show(self.start_frame)

    # ---------------- 시작 화면 ----------------

    def build_start_screen(self):
        frame = tk.Frame(self.root, bg=BG)

        tk.Label(frame, text="🐚 마법의 소라고동",
                 font=(FONT, 22, "bold"), fg="#4a2c7a", bg=BG).pack(pady=(24, 0))
        tk.Label(frame, text="무엇이든 물어보세요",
                 font=(FONT, 11), fg="#9575cd", bg=BG).pack()

        canvas = tk.Canvas(frame, width=WIDTH, height=290,
                           bg=BG, highlightthickness=0, cursor="hand2")

        canvas.pack()

        draw_conch(canvas, CONCH_X, "conch")

        canvas.tag_bind("conch", "<Button-1>",
                        lambda e: self.go_question())

        tk.Label(frame, text="✨ 소라고동을 눌러서 시작해 봐 ✨",
                 font=(FONT, 12), fg="#6a5a8a", bg=BG).pack(pady=10)
        row = tk.Frame(frame, bg=BG)
        row.pack(pady=5)
        nice_button(row, "답변 관리",
                    lambda: AnswerManager(self.root)).pack(side="left", padx=6)
        nice_button(row, "질문 기록",
                    lambda: HistoryView(self.root)).pack(side="left", padx=6)

        return frame
    # ---------------- 질문 화면 ----------------

    def build_question_screen(self):
        frame = tk.Frame(self.root, bg=BG)

        tk.Label(frame, text="🐚 마법의 소라고동",
                 font=(FONT, 22, "bold"), fg="#4a2c7a", bg=BG).pack(pady=(24, 0))

        self.canvas = tk.Canvas(frame, width=WIDTH, height=420,
                                bg=BG, highlightthickness=0)

        self.canvas.pack()

        draw_conch(self.canvas, CONCH_X, "conch")

        bottom = STRING_TOP + STRING_LEN

        self.string_line = self.canvas.create_line(
            CONCH_X + STRING_TIP, STRING_TOP,
            CONCH_X + STRING_TIP, bottom,
            fill=STRING_COLOR, width=4, tags="string"
        )

        self.handle = self.canvas.create_oval(
            CONCH_X + STRING_TIP - 12, bottom,
            CONCH_X + STRING_TIP + 12, bottom + 24,
            fill=STRING_COLOR, outline="", tags="string"
        )

        self.canvas.tag_bind("string", "<Button-1>",
                             lambda e: self.pull())

        self.canvas.tag_bind("string", "<Enter>",
                             lambda e: self.canvas.config(cursor="hand2"))

        self.canvas.tag_bind("string", "<Leave>",
                             lambda e: self.canvas.config(cursor=""))

        row = tk.Frame(frame, bg=BG)
        row.pack(pady=5)

        tk.Label(row, text="Q.", font=(FONT, 14),
                 bg=BG).pack(side="left")

        self.entry = tk.Entry(row, width=26, font=(FONT, 12), relief="flat",
                              highlightthickness=2,
                              highlightbackground="#d1c4e9",
                              highlightcolor="#9575cd")
        self.entry.pack(side="left", padx=5, ipady=4)

        self.entry.bind("<Return>", lambda e: self.pull())

        self.message = tk.Label(
            frame,
            text="질문을 쓰고 줄을 클릭해 봐",
            font=(FONT, 11),
            fg="#6a5a8a",
            bg=BG
        )

        self.message.pack(pady=8)

        nice_button(frame, "← 처음으로", lambda: self.show(self.start_frame),
                    "#b39ddb", "#9575cd").pack()

        return frame

    # ---------------- 화면 전환 ----------------

    def show(self, frame):
        for f in (self.start_frame, self.question_frame):
            f.pack_forget()

        frame.pack(fill="both", expand=True)

    def go_question(self):
        self.show(self.question_frame)
        self.entry.focus_set()

    # ---------------- 줄 당기기 ----------------

    def pull(self):
        if self.animating:
            return

        if not self.entry.get().strip():
            self.message.config(text="질문을 먼저 입력해 줘.",
                                fg="#c0392b")
            return

        self.message.config(text="소라고동이 생각하는 중...",
                            fg="#6a5a8a")

        self.animating = True
        self.animate(0)

    def set_string_length(self, length):
        bottom = STRING_TOP + length
        x = CONCH_X + STRING_TIP

        self.canvas.coords(
            self.string_line,
            x, STRING_TOP, x, bottom
        )

        self.canvas.coords(
            self.handle,
            x - 12, bottom, x + 12, bottom + 24
        )

    def animate(self, step):
        if step <= STEPS:
            progress = step / STEPS

        elif step <= STEPS * 2:
            progress = (STEPS * 2 - step) / STEPS

        else:
            self.shake()
            return

        self.set_string_length(
            STRING_LEN + (PULL_LEN - STRING_LEN) * progress
        )

        self.root.after(STEP_MS, self.animate, step + 1)

    # ---------------- 목소리 시작 → 팝업 ----------------

    def start_voice(self):
        """답을 고르고 목소리부터 시작시킨다. 말하기 시작하면 팝업을 띄운다."""
        self.answer = pick_answer()
        add_record(self.entry.get().strip(), self.answer)
        self.voice_started = threading.Event()
        speak(self.answer, self.voice_started)
        self.wait_voice(0)

    def shake(self, count=0, now=0):
        """꼭대기가 12시 ↔ 11시로 왔다 갔다 흔들린다."""
        path = [10, 20, 30, 20, 10, 0] * 3
        if count >= len(path):
            self.start_voice()
            return
        target = path[count]
        rotate(self.canvas, "conch", target - now)
        self.root.after(40, self.shake, count + 1, target)



    def wait_voice(self, waited_ms):
        """목소리가 시작됐는지 0.02초마다 확인한다. (최대 1.5초 기다림)"""
        if self.voice_started.is_set() or waited_ms >= 1500:
            self.show_answer()
            return
        self.root.after(20, self.wait_voice, waited_ms + 20)

    # ---------------- 답변 팝업 ----------------
    def pop(self, i=0):
        """답 글자가 작게 시작해서 커지며 나타난다."""
        sizes = [6, 10, 14, 18, 22, 24, 22, 21, 20]
        if self.popup is None or i >= len(sizes):
            return
        self.answer_label.config(font=(FONT, sizes[i], "bold"))
        self.root.after(30, self.pop, i + 1)

    def show_answer(self):
        popup = tk.Toplevel(self.root)

        popup.title("소라고동의 대답")
        popup.configure(bg=BG)
        popup.resizable(False, False)
        popup.transient(self.root)

        x = self.root.winfo_rootx() + 40
        y = self.root.winfo_rooty() + 150

        popup.geometry(f"340x290+{x}+{y}")

        card = tk.Frame(popup, bg="white",
                        highlightthickness=2, highlightbackground="#b297e6")
        card.pack(fill="both", expand=True, padx=14, pady=14)

        tk.Label(card, text="🐚 소라고동이 말하길...",
                 font=(FONT, 10), fg="#492c7b", bg="white").pack(pady=(14, 0))

        self.answer_label = tk.Label(card, text=self.answer,
                                     font=(FONT, 20, "bold"), fg="#4a2c7a",
                                     bg="white", wraplength=280)
        self.answer_label.pack(expand=True)

        row = tk.Frame(card, bg="white")
        row.pack(pady=(0, 6))
        nice_button(row, "👍 좋아요", lambda: self.feedback(True),
                    "#f48fb1", "#ec407a").pack(side="left", padx=5)
        nice_button(row, "👎 별로예요", lambda: self.feedback(False),
                    "#90caf9", "#42a5f5").pack(side="left", padx=5)

        nice_button(card, "다시하기", self.close_answer).pack(pady=(0, 14))
          
        popup.protocol("WM_DELETE_WINDOW", self.close_answer)

        popup.grab_set()
        self.popup = popup
        self.pop()

    # ---------------- 다시하기 ----------------

    def feedback(self, good):
        """👍/👎를 저장하고 팝업을 닫는다."""
        give_feedback(self.answer, good)
        set_feedback("good" if good else "bad")
        self.close_answer()
    def close_answer(self):
        if self.popup is not None:
            self.popup.grab_release()
            self.popup.destroy()
            self.popup = None

        self.entry.delete(0, "end")

        self.message.config(
            text="질문을 쓰고 줄을 클릭해 봐",
            fg="#6a5a8a"
        )

        self.animating = False
        self.entry.focus_set()


if __name__ == "__main__":
    window = tk.Tk()
    ConchApp(window)
    window.mainloop()

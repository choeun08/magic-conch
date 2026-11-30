import tkinter as tk

from history import load_history

BG = "#f6f1fb"
PURPLE = "#4a2c7a"
FONT = "맑은 고딕"


class HistoryView(tk.Toplevel):
    """지금까지 한 질문과 답을 보여 주는 창."""

    def __init__(self, master):
        super().__init__(master)
        self.title("질문 기록")
        self.geometry("380x480")
        self.configure(bg=BG)

        history = load_history()

        tk.Label(self, text=f"질문 기록 {len(history)}개",
                 font=(FONT, 14, "bold"), fg=PURPLE, bg=BG).pack(pady=(15, 5))

        box = tk.Frame(self, bg=BG)
        box.pack(fill="both", expand=True, padx=15, pady=5)

        scroll = tk.Scrollbar(box)
        scroll.pack(side="right", fill="y")

        self.text = tk.Text(box, font=(FONT, 11), wrap="word",
                            yscrollcommand=scroll.set, bg="white")
        self.text.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.text.yview)

        if not history:
            self.text.insert("end", "아직 기록이 없어요.\n소라고동에게 질문해 보세요!")

        for record in reversed(history):
            self.text.insert("end", f"{record['time']}\n", "time")
            self.text.insert("end", f"Q. {record['question']}\n", "q")
            self.text.insert("end", f"A. {record['answer']}\n\n", "a")

        self.text.tag_config("time", foreground="#999999", font=(FONT, 9))
        self.text.tag_config("a", foreground=PURPLE, font=(FONT, 11, "bold"))
        self.text.config(state="disabled")

        tk.Button(self, text="닫기", font=(FONT, 11), width=10,
                  command=self.destroy).pack(pady=10)

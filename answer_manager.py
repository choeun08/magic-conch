import tkinter as tk
from tkinter import messagebox

from answers import add_answer, delete_answer, load_answers

BG = "#f6f1fb"
PURPLE = "#4a2c7a"
FONT = "맑은 고딕"


class AnswerManager(tk.Toplevel):
    """답변을 보고, 추가하고, 지우는 관리 창"""

    def __init__(self, master):
        super().__init__(master)
        self.title("답변 관리")
        self.geometry("360x480")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.transient(master)

        # 맨 위: 답변 개수
        self.count_label = tk.Label(self, font=(FONT, 13, "bold"), fg=PURPLE, bg=BG)
        self.count_label.pack(pady=(16, 6))

        # 가운데: 답변 목록 + 스크롤바
        box = tk.Frame(self, bg=BG)
        box.pack(fill="both", expand=True, padx=16)
        scroll = tk.Scrollbar(box)
        scroll.pack(side="right", fill="y")
        self.listbox = tk.Listbox(box, font=(FONT, 11), yscrollcommand=scroll.set,
                                  selectbackground="#b39ddb", activestyle="none")
        self.listbox.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.listbox.yview)

        # 아래: 새 답변 입력칸 + 추가 버튼
        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", padx=16, pady=10)
        self.entry = tk.Entry(row, font=(FONT, 11))
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self.add())
        tk.Button(row, text="추가", width=6, command=self.add).pack(side="left", padx=(6, 0))

        # 맨 아래: 삭제 버튼
        tk.Button(self, text="선택한 답변 삭제", command=self.delete).pack(pady=(0, 16))

        self.refresh()
        self.entry.focus_set()

    def refresh(self):
        """파일에서 답변을 다시 읽어서 목록을 새로 그린다."""
        answers = load_answers()
        self.listbox.delete(0, "end")
        for a in answers:
            self.listbox.insert("end", a["text"])
        self.count_label.config(text=f"답변 {len(answers)}개")

    def add(self):
        """입력칸의 글자를 새 답변으로 추가한다."""
        if add_answer(self.entry.get()):
            self.entry.delete(0, "end")
            self.refresh()
            self.listbox.see("end")
        else:
            messagebox.showinfo("답변 관리", "비어 있거나 이미 있는 답변이에요.", parent=self)

    def delete(self):
        """목록에서 고른 답변을 지운다. (한 번 더 물어봄)"""
        selected = self.listbox.curselection()
        if not selected:
            messagebox.showinfo("답변 관리", "지울 답변을 먼저 골라 주세요.", parent=self)
            return
        text = self.listbox.get(selected[0])
        if not messagebox.askyesno("답변 관리", f"'{text}'\n이 답변을 지울까요?", parent=self):
            return
        if delete_answer(text):
            self.refresh()
        else:
            messagebox.showinfo("답변 관리", "답변은 최소 1개는 있어야 해요.", parent=self)
import random

from storage import load_json, save_json

FILE = "answers.json"

# 처음 실행할 때 쓰는 기본 답변 (파일이 없을 때만 사용)
DEFAULT_ANSWERS = [
    "이걸 안 해?",
    "얼른 해",
    "당근 빠따지",
    "줴줴이야.",
    "한 번 해봐 난 책임 못 져.",
    "그건 아니지.",
    "그건 네가 알아서 해.",
    "다시 질문해.",
    "에반데?",
    "때가 되면 다 알게 돼.",
    "엄...",
    "하던가 말던가.",
]


def load_answers():
    """답변 목록을 파일에서 읽는다. 파일이 없으면 기본 답변으로 만든다."""
    answers = load_json(FILE, None)
    if answers is None:
        answers = [{"text": t, "weight": 1.0} for t in DEFAULT_ANSWERS]
        save_json(FILE, answers)
    return answers


def pick_answer():
    """점수(weight)가 높은 답변일수록 잘 뽑히게 하나를 고른다."""
    answers = load_answers()
    weights = [a["weight"] for a in answers]
    return random.choices(answers, weights=weights)[0]["text"]
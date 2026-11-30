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
    # --- 긍정 ---
    "고민은 배송만 늦출 뿐.",
    "이건 무조건 해야 돼.",
    "눈 딱 감고 해봐.",
    "그래, 그거야 그거!",
    "야 그건 말이 필요 없지.",
    "하면 되지, 뭐가 문제야.",
    "내 촉으로는 잘 풀려.",
    "오, 그거 괜찮은데?",
    "지금이 딱 타이밍이야.",
    "걱정 마, 어떻게든 돼.",
    "해봐, 밑져야 본전이잖아.",
    "그건 거의 정답이지.",

    # --- 부정 ---
    "아니, 그건 아니야.",
    "그거 하면 나중에 나 찾아온다.",
    "야, 정신 차려.",
    "그건 말도 안 되지.",
    "내가 너라면 안 한다.",
    "하지 마, 진심이야.",
    "그건 좀 많이 별로야.",
    "꿈도 꾸지 마.",
    "지금은 아니야.",
    "굳이? 굳이 왜?",
    "그 길은 가시밭길이야.",
    "에이, 그건 좀 아니다.",

    # --- 애매함 / 회피 ---
    "그건 나도 처음 들어보는데?",
    "답은 네 안에 있어... 아마도.",
    "글쎄, 될 수도 있고 안 될 수도 있고.",
    "그걸 나한테 물으면 어떡해.",
    "잘 모르겠으면 일단 기다려.",
    "그날 기분 따라 달라질걸?",
    "나중에 다시 물어봐.",
    "운에 맡겨.",
    "그건 상황 봐서 해야지.",
    "답이 없는 게 답이야.",
    "알려줘도 안 믿을 거잖아.",
    "음... 그건 비밀이야.",

    # --- 장난 / 능청 ---
    "배고파서 생각이 안 나.",
    "지금 바다 소리 듣느라 바빠.",
    "그걸 꼭 말로 해야 알아?",
    "이미 답 알면서 왜 물어봐.",
    "소라고동은 오늘 퇴근했습니다.",
    "그 질문은 유료야.",
    "내 귀에 파도 소리밖에 안 들려.",
    "야 그런 건 친구한테 물어봐.",
    "또 물어? 아까 말했잖아.",
    "손가락 걸고 말하는데, 몰라.",
    "하루만 더 생각해 봐.",
    "질문이 너무 어려워서 패스.",
    "일단 숨부터 크게 쉬어.",
    "커피 한잔하고 다시 와.",
    "그건 나보다 네가 더 잘 알걸?",
    "음, 오늘 운세는 별로야.",
    "뭐든 해봐야 알지.",
    "행운을 빈다, 진심으로.",
    "질문이 좋네. 근데 답은 없어.",
    "그냥 네 마음 가는 대로 해.",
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


def add_answer(text):
    """새 답변을 추가한다. 빈 글자나 이미 있는 답변은 추가하지 않는다."""
    text = text.strip()
    answers = load_answers()
    if not text or any(a["text"] == text for a in answers):
        return False
    answers.append({"text": text, "weight": 1.0})
    save_json(FILE, answers)
    return True


def delete_answer(text):
    """답변을 지운다. 답변이 1개만 남으면 지우지 않는다."""
    answers = load_answers()
    if len(answers) <= 1:
        return False
    answers = [a for a in answers if a["text"] != text]
    save_json(FILE, answers)
    return True

def give_feedback(text, good):
    """👍면 그 답의 무게를 올리고, 👎면 내린다. (0.2 ~ 5.0 사이)"""
    answers = load_answers()
    for a in answers:
        if a["text"] == text:
            if good:
                a["weight"] = min(a["weight"] * 1.5, 5.0)
            else:
                a["weight"] = max(a["weight"] * 0.5, 0.2)
    save_json(FILE, answers)
from datetime import datetime

from storage import load_json, save_json

FILE = "history.json"


def load_history():
    """지금까지의 질문 기록을 모두 읽는다."""
    return load_json(FILE, [])


def add_record(question, answer):
    """질문 하나를 기록에 추가하고 파일에 저장한다."""
    history = load_history()
    history.append({
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "question": question,
        "answer": answer,
        "feedback": None,   # 6단계에서 👍/👎를 여기에 저장할 예정
    })
    save_json(FILE, history)
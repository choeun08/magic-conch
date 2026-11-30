"""무작위성 시험: 여러 번 뽑아서, 답변별 횟수가 무게(weight)에 맞게 나오는지 확인"""
from collections import Counter

from answers import load_answers, pick_answer

N = 20000
answers = load_answers()
total = sum(a["weight"] for a in answers)
counts = Counter(pick_answer() for _ in range(N))

fail = 0
for a in answers:
    expected = N * a["weight"] / total
    c = counts[a["text"]]
    ok = abs(c - expected) <= expected * 0.3
    if not ok:
        fail += 1
    print(f"{a['text']:<20} 무게 {a['weight']:>4.2f}  기대 {expected:6.1f}  실제 {c:>5}  {'OK' if ok else 'FAIL'}")

print(f"\n답변 {len(answers)}개 중 FAIL {fail}개")
# 06 3장 성장 규칙 구현 + 11 확정값 비교
AGE_06 = {"EARLY": [1.6, 1.2, 0.8, 0.5, 0.3, 0.2], "STANDARD": [1.3, 1.2, 1.0, 0.7, 0.4, 0.2], "LATE": [0.9, 1.0, 1.2, 1.1, 0.7, 0.4]}
AGE_11 = {"EARLY": [1.8, 1.3, 0.7, 0.4, 0.25, 0.15], "STANDARD": [1.3, 1.2, 1.0, 0.7, 0.4, 0.2], "LATE": [0.7, 0.9, 1.3, 1.3, 0.8, 0.4]}
def age_mul(table, gt, age):
    i = 0 if age < 20 else 1 if age < 30 else 2 if age < 40 else 3 if age < 50 else 4 if age < 60 else 5
    return table[gt][i]
def need(v, pot):
    b = 40 + v + 2 * max(0, v - 70)
    return b * (4 + 3 * (v - pot)) if v >= pot else b
DECAY_START = {"valor": {"EARLY": 40, "STANDARD": 45, "LATE": 50}, "command": {"EARLY": 55, "STANDARD": 60, "LATE": 62}, "mind": {"EARLY": 65, "STANDARD": 65, "LATE": 65}}
def decay(kind, gt, age, trained, con=50):
    st = DECAY_START[kind][gt]
    if kind == "valor": st += 2 if con >= 70 else (-2 if con <= 30 else 0)
    if age < st: return 0
    cap, div = {"valor": (3, 7), "command": (2, 8), "mind": (2, 8)}[kind]
    d = min(cap, 1 + (age - st) // div)
    return d // 2 if trained else d
def career(v0, pot, gt, yearly, start_age=18, end_age=70, table=AGE_06, kind="mind", train_from=None, talent=100, record=(20, 25, 30, 40, 50, 60, 70)):
    """yearly(age) → 그해 기본 경험 합(나이·재능 배율 전)"""
    v = v0; exp = 0.0; out = {}
    for age in range(start_age, end_age + 1):
        if age > start_age:
            # 연초 쇠퇴: 지난해 얻은 경험으로 단련 판정
            v = max(1, v - decay(kind, gt, age, last_year >= 60))
        got = yearly(age) * age_mul(table, gt, age) * talent / 100
        last_year = got; exp += got
        while v < 100 and exp >= need(v, pot):
            exp -= need(v, pot); v += 1
        if v >= 100: exp = 0
        if age in record: out[age] = v
    return out

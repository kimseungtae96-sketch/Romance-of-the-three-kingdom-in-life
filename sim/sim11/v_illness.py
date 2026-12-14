# 11 v1.1 11.1: 06 6.2 병 진행 확률(“낮은 확률”) 값 검증 — 병 한 번에 죽을 확률
import random
ILL = {"MINOR": (5, 15), "MIASMA": (15, 30), "WOUND_FEVER": (10, 20), "PLAGUE": (20, 40)}
P_SEV  = {"MINOR": 0.005, "MIASMA": 0.02, "WOUND_FEVER": 0.02, "PLAGUE": 0.04}   # 경증 → 중증 (하루, 요양 중 0)
P_GRAVE = {"MINOR": 0.005, "MIASMA": 0.01, "WOUND_FEVER": 0.015, "PLAGUE": 0.03} # 중증 → 위독 (하루)
P_BACK = 0.10          # 요양·치료 중 중증 → 경증 (하루)
def one(rng, kind, hp, rest_when_severe, infirmary, rest_always=False):
    days = rng.randint(*ILL[kind]); sev = 0
    half = 0.5 if infirmary else 1.0
    while days > 0:
        resting = rest_always or (rest_when_severe and sev >= 1)
        if sev == 0 and not resting and rng.random() < P_SEV[kind]: sev = 1
        elif sev == 1:
            if rng.random() < P_GRAVE[kind] * (half if resting else 1): sev = 2
            elif resting and rng.random() < P_BACK: sev = 0
        if sev == 1: hp -= 1
        if sev == 2: hp -= 3
        if hp <= 0: return 1
        days -= 1 + (1 if (infirmary and resting) else 0)
    return 0
def rate(kind, hp, rest_when_severe, infirmary, rest_always=False, n=40000, seed=5):
    rng = random.Random(seed); return sum(one(rng, kind, hp, rest_when_severe, infirmary, rest_always) for _ in range(n)) / n
print("| 병 | 30세(건강 100), 앓으며 계속 활동 | 65세(건강 75), 계속 활동 | 65세, 중증이 되면 요양 | 65세, 중증이 되면 의원 요양 | 75세(건강 65), 계속 활동 |\n|---|---|---|---|---|---|")
for k in ILL:
    print(f"| {k} | {rate(k,100,False,False):.1%} | {rate(k,75,False,False):.1%} | {rate(k,75,True,False):.1%} | {rate(k,75,True,True):.1%} | {rate(k,65,False,False):.1%} |")

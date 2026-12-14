# 11 문서 7장 일기토 검증 (05 7.5 대조표 그대로)
import random, sys

K_DUEL = float(sys.argv[1]) if len(sys.argv) > 1 else 16
K_RATIO = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
K_EXPOSED = 1.5
DECISION = 0.15
# (내 배율, 내 기세 변화) ; 'X' = 무방비 적용, None 기세 = 0으로
P, G, F, R, FIN = "POWER", "GUARD", "FEINT", "ROAR", "FINISHER"
T = {
 P: {P:(0.6,0), G:(0,-20), F:(1.2,20), R:(1.2,20,'X'), FIN:(0,-10)},
 G: {P:(0.8,20), G:(0,0), F:(0,-20), R:(0,0), FIN:(0,0)},
 F: {P:(0,-10), G:(1.0,20), F:(0,0), R:(1.0,20,'X'), FIN:(0,-10)},
 R: {P:(0,40), G:(0,40), F:(0,40), R:(0,40), FIN:(0,40)},
 FIN:{P:(2.0,None), G:(1.0,None), F:(2.0,None), R:(2.0,None,'X'), FIN:(1.0,None)},
}

def hp0(v, con=50, health=100):
    return (70 + 0.3 * v + 0.1 * (con - 50)) * (0.6 + 0.4 * health / 100)

def pick(mom, rng, style):
    if mom >= 100 and rng.random() < 0.7: return FIN
    if style == "brave": return rng.choices([P, G, F, R], [4, 2, 2, 2])[0]
    if style == "careful": return rng.choices([P, G, F, R], [2, 4, 2, 1])[0]
    return rng.choice([P, G, F, R])

def duel(va, vb, rng, sa="rand", sb="rand", atk_a=1.0, atk_b=1.0):
    ha, hb = hp0(va), hp0(vb); HA, HB = ha, hb
    ma = mb = 0
    for rnd in range(1, 11):
        a, b = pick(ma, rng, sa), pick(mb, rng, sb)
        ea, eb = T[a][b], T[b][a]
        def d(e, vm, vo, mom, atk):
            if e[0] == 0: return 0
            mul = e[0] * (K_EXPOSED if len(e) > 2 else 1)
            mb_ = 1 + min(mom, 100) / 250 if e[1] is not None else 1
            return K_DUEL * mul * (vm / vo) ** K_RATIO * mb_ * atk * rng.uniform(0.85, 1.15)
        da, db = d(ea, va, vb, ma, atk_a), d(eb, vb, va, mb, atk_b)
        hb -= da; ha -= db
        ma = 0 if ea[1] is None else max(0, min(100, ma + ea[1]))
        mb = 0 if eb[1] is None else max(0, min(100, mb + eb[1]))
        if ha <= 0 or hb <= 0:
            if ha <= 0 and hb <= 0: return 0, "KO2", rnd
            return (1 if hb <= 0 else -1), "KO", rnd
    diff = ha / HA - hb / HB
    if diff >= DECISION: return 1, "DEC", 10
    if diff <= -DECISION: return -1, "DEC", 10
    return 0, "DRAW", 10

def run(va, vb, n=20000, sa="rand", sb="rand", atk_a=1.0, seed=7):
    rng = random.Random(seed)
    w = l = ko = 0; rounds = 0
    for _ in range(n):
        r, k, rd = duel(va, vb, rng, sa, sb, atk_a)
        w += r > 0; l += r < 0; ko += k.startswith("KO"); rounds += rd
    return w / n, l / n, ko / n, rounds / n

if __name__ == "__main__":
    print(f"K_DUEL={K_DUEL} K_RATIO={K_RATIO}")
    for va, vb in [(70,70),(90,90),(75,70),(80,70),(90,80),(90,70),(90,60),(100,90),(100,80),(60,40)]:
        w, l, ko, r = run(va, vb)
        print(f"무용 {va:3d} vs {vb:3d}: 승 {w:5.1%} 패 {l:5.1%} 무 {1-w-l:5.1%} | 쓰러짐 {ko:5.1%} | 평균 {r:4.1f}합")
    w, l, ko, r = run(80, 80, atk_a=1.10); print(f"80 vs 80, 천근력(duel.attack 중 ×1.10): 승 {w:5.1%} 패 {l:5.1%}")
    w, l, ko, r = run(80, 80, atk_a=1.20); print(f"80 vs 80, duel.attack 대 ×1.20: 승 {w:5.1%} 패 {l:5.1%}")
    w, l, ko, r = run(80, 80, sa="brave", sb="careful"); print(f"80 vs 80, 용맹형 vs 신중형: 승 {w:5.1%} 패 {l:5.1%} 쓰러짐 {ko:5.1%}")

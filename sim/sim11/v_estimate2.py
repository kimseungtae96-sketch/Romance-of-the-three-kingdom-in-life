# estimate(): 항목별 지수 로지스틱 회귀 → 전력 지수 P = 병력^a × e^(g·지휘) × 배율^d × 훈련·사기 항
import sys, math, random; sys.path.insert(0, ".")
from field import *
rng = random.Random(12); data = []
def feats(A, B, fr, ter):
    f = FRONTAGE[fr]
    front = lambda u: min(u.troops, f)
    depth = lambda u: 1 + max(0, u.troops - f) / max(1, min(u.troops, f))
    tdef = lambda u: (1 / 0.85 if (u.high and ter == "HILL") else 1.0) * (1 / 0.85 if ter == "MOUNTAIN" else 1.0)
    mul = lambda u: APT[u.apt] * TER[u.troop][ter] * u.ta / u.td
    trn = lambda u: (0.7 + 0.006 * u.training) / (1.15 - 0.003 * u.training)
    mor = lambda u: 0.5 + 0.007 * u.morale
    return [math.log(front(A) / front(B)), math.log(depth(A) / depth(B)), (A.L - B.L) / 10, math.log(mul(A) * tdef(A) / (mul(B) * tdef(B))), math.log(trn(A) / trn(B)), math.log(mor(A) / mor(B)), (A.wit - B.wit) / 10]
for i in range(8000):
    fr = rng.choice(["VERY_WIDE", "WIDE", "NORMAL", "NARROW", "VERY_NARROW"]); ter = {"VERY_WIDE": "PLAIN", "WIDE": "DESERT", "NORMAL": "HILL", "NARROW": "FOREST", "VERY_NARROW": "MOUNTAIN"}[fr]
    mk = lambda: Unit(rng.randint(40, 95), rng.choice([3000, 5000, 8000, 10000, 15000, 20000]), troop=rng.choice(["INFANTRY", "INFANTRY", "CAVALRY", "ARCHER"]),
                      morale=rng.randint(50, 90), training=rng.randint(30, 90), apt=rng.choice([0, 1, 1, 2, 3]), wit=rng.randint(40, 95), trait_atk=rng.choice([1, 1, 1.1]))
    A, B = mk(), mk(); A.high = rng.random() < 0.3; x = feats(A, B, fr, ter); r, _ = fight(A, B, rng, terrain=ter, frontage=fr)
    data.append((x, 1.0 if r > 0 else 0.0 if r < 0 else 0.5))
w = [0.0] * 7; lr = 0.5
for it in range(3000):
    g = [0.0] * 7
    for x, y in data:
        p = 1 / (1 + math.exp(-sum(wi * xi for wi, xi in zip(w, x))))
        for j in range(7): g[j] += (p - y) * x[j]
    w = [wi - lr * gj / len(data) for wi, gj in zip(w, g)]
print("계수: ln정면", round(w[0], 2), "ln깊이", round(w[1], 2), "지휘/10", round(w[2], 3), "ln배율", round(w[3], 2), "ln훈련", round(w[4], 2), "ln사기", round(w[5], 2), "책략/10", round(w[6], 3))
ll = 0; ok = 0
for x, y in data:
    p = 1 / (1 + math.exp(-sum(wi * xi for wi, xi in zip(w, x)))); ll += -(y * math.log(p + 1e-9) + (1 - y) * math.log(1 - p + 1e-9)); ok += (p > 0.5) == (y > 0.5)
print("평균 로그손실", ll / len(data), "적중", ok / len(data))
# v1.1: 문서 식(11 3.13 계수 9.2·0.3·0.74·3.9·4.2·6.6·0.28)을 이번 데이터에 그대로 넣은 성능
wd = [9.2, 0.3, 0.74, 3.9, 4.2, 6.6, 0.28]; ll = 0; ok = 0
for x, y in data:
    p = 1 / (1 + math.exp(-sum(wi * xi for wi, xi in zip(wd, x)))); ll += -(y * math.log(p + 1e-9) + (1 - y) * math.log(1 - p + 1e-9)); ok += (p > 0.5) == (y > 0.5)
print("문서 식(v1.0 계수) 평균 로그손실", ll / len(data), "적중", ok / len(data))
from v_field import CASES
print("| 사례 | 공식 예측 | 시뮬레이션 |\n|---|---|---|")
for name, a, b, kw in CASES:
    fr = kw.get("frontage", "VERY_WIDE"); ter = kw.get("terrain", "PLAIN")
    A_, B_ = a(), b(); x = feats(A_, B_, fr, ter); p = 1 / (1 + math.exp(-sum(wi * xi for wi, xi in zip(w, x))))
    r = run(a, b, n=1500, **kw)
    print(f"| {name} | {p:.0%} | {r['win']:.0%} |")

# estimate_debate(): P(신청자 우세승 이상) 로지스틱 적합 (화제 없음)
import sys, math, random; sys.path.insert(0, ".")
from debate import *
rng = random.Random(4); rows = []
for i in range(1500):
    a = dict(wit=rng.randint(40, 95), cha=rng.randint(40, 95)); b = dict(wit=rng.randint(40, 95), cha=rng.randint(40, 95))
    st = rng.choice([-20, -10, 0, 0, 10, 20])
    r = run(a, b, n=300, seed=i, start=st)
    y = r[2] + r[1]; yl = r[-2] + r[-1]
    rows.append(([math.log(a["wit"] / b["wit"]), math.log(a["cha"] / b["cha"]), st / 10], y, yl))
def fit(idx):
    w = [0.0, 0.0, 0.0]; b0 = 0.0
    for it in range(4000):
        g = [0.0, 0.0, 0.0]; gb = 0.0
        for x, y, yl in rows:
            t = (y, yl)[idx]
            p = 1 / (1 + math.exp(-(b0 + sum(wi * xi for wi, xi in zip(w, x)))))
            for j in range(3): g[j] += (p - t) * x[j]
            gb += p - t
        w = [wi - 1.0 * gj / len(rows) for wi, gj in zip(w, g)]; b0 -= 1.0 * gb / len(rows)
    return b0, w
b0, w = fit(0)
print("우세승 이상: b0", round(b0, 3), "ln책략비", round(w[0], 2), "ln인망비", round(w[1], 2), "시작/10", round(w[2], 3))
err = [abs(1 / (1 + math.exp(-(b0 + sum(wi * xi for wi, xi in zip(w, x))))) - y) for x, y, _ in rows]
print("평균 절대 오차", sum(err) / len(err), "최대", max(err))
for a, b, st in [((70, 70), (70, 70), 0), ((80, 70), (70, 70), 0), ((90, 60), (60, 60), 0), ((60, 90), (60, 60), 0), ((95, 50), (50, 95), 0), ((70, 70), (70, 70), 20), ((70, 70), (70, 70), -10)]:
    x = [math.log(a[0] / b[0]), math.log(a[1] / b[1]), st / 10]
    print(a, b, st, round(1 / (1 + math.exp(-(b0 + sum(wi * xi for wi, xi in zip(w, x))))), 3))

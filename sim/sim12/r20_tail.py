# R20 — v0.2.3 모델에서 G5 꼬리(60년 전 통일)가 두꺼워진 원인 조사 (12 문서 6.4 F7 표 출처, v0.2.4)
# 실행: python -X utf8 -I r20_tail.py   (입력: seeds80.py 가 남긴 _seeds80_k.json, 결과: out_r20.md)
# 같은 시드 1~80 을 D13(가상 인물 11 등장값) 없는 모델과 있는 모델로 돌린 연도별 지표를 비교한다. 새로 돌리지 않는다.
import json, statistics

M_OFF, M_ON = "D12 만 (수락 σ)", "**v0.2.3 모델 (D12 + D13)**"
M_BASE = "v0.2.2 모델"


def med(xs):
    return statistics.median(xs) if xs else float("nan")


def early(r):
    return r["unified"] is not None and r["unified"] < 60


def feats(r):
    k = r["k"]
    f = {}
    for y in (10, 20, 30, 40):
        f[f"독립 {y}년"] = k["indep"][y] if k["factions"][y] else 1
        f[f"최대 세력 몫 {y}년"] = k["leader_share"][y]
    f["능력 65+ 10년"] = k["q65"][10]
    f["능력 65+ 30년"] = k["q65"][30]
    f["가상 인물 몫 30년"] = k["fict"][30]
    f["원정/년 0~30"] = sum(k["campaigns"][:30]) / 30
    f["원정 실패율 0~30"] = sum(k["fails"][:30]) / max(1, sum(k["campaigns"][:30]))
    f["소유 변경/년 0~30"] = sum(k["changes"][:30]) / 30
    f["독립·거병 0~30"] = sum(k["secede"][:30]) + sum(k["uprise"][:30])
    f["복속 해제 0~30"] = sum(k["vassal_free"][:30])
    f["병합 0~60"] = sum(k["annex"][:60])
    f["최대 세력 몫 30→50년 증가"] = k["leader_share"][50] - k["leader_share"][30]
    return f


def main():
    d = json.load(open("_seeds80_k.json", encoding="utf-8"))
    out = ["# R20 G5 꼬리 원인 (v_world, 시드 1~80)\n", "## F7. 60년 전 통일 시드의 특징 (R20)\n",
           "같은 시드 1~80. 'D13 없음' = D12 만(수락 σ, 가상 인물 등장 즉시 전성기), 'D13 있음' = v0.2.3 채택 모델. 칸 = 중앙값\n"]
    rows = {m: [feats(r) for r in d[m]] for m in (M_OFF, M_ON)}
    ear = {m: [feats(r) for r in d[m] if early(r)] for m in (M_OFF, M_ON)}
    rest = {m: [feats(r) for r in d[m] if not early(r)] for m in (M_OFF, M_ON)}
    keys = list(rows[M_ON][0])
    out += ["| 지표 | D13 없음 · 전체 | D13 있음 · 전체 | D13 없음 · 60년 전 통일 | D13 있음 · 60년 전 통일 | D13 있음 · 나머지 |",
            "|---|---|---|---|---|---|"]
    fmt = lambda k, v: f"{v:.0%}" if ("몫" in k or "율" in k or "65+" in k) else f"{v:.1f}" if isinstance(v, float) else f"{v}"
    for k in keys:
        cells = [med([f[k] for f in rows[M_OFF]]), med([f[k] for f in rows[M_ON]]), med([f[k] for f in ear[M_OFF]]),
                 med([f[k] for f in ear[M_ON]]), med([f[k] for f in rest[M_ON]])]
        out.append(f"| {k} | " + " | ".join(fmt(k, c) for c in cells) + " |")
    out.append(f"\n시드 수: D13 없음 60년 전 통일 {len(ear[M_OFF])}/80, D13 있음 {len(ear[M_ON])}/80\n")
    # 같은 시드 짝: 어느 시드가 새로 꼬리에 들어갔나
    on = {i + 1: r for i, r in enumerate(d[M_ON])}
    off = {i + 1: r for i, r in enumerate(d[M_OFF])}
    both = [s for s in on if early(on[s]) and early(off[s])]
    new = [s for s in on if early(on[s]) and not early(off[s])]
    gone = [s for s in on if early(off[s]) and not early(on[s])]
    out.append(f"같은 시드 짝: 둘 다 60년 전 통일 {len(both)}개 {both}, D13 을 넣자 새로 60년 전 통일 {len(new)}개 {new}, "
               f"D13 을 넣자 60년 전 통일에서 빠짐 {len(gone)}개 {gone}\n")
    out += ["| 시드 | D13 없음 통일 | D13 있음 통일 | 독립 20년 (없음 → 있음) | 최대 세력 몫 30년 (없음 → 있음) | 능력 65+ 30년 (없음 → 있음) |",
            "|---|---|---|---|---|---|"]
    for s in sorted(set(both + new + gone)):
        a, b = feats(off[s]), feats(on[s])
        out.append(f"| {s} | {off[s]['unified'] or '—'} | {on[s]['unified'] or '—'} | {a['독립 20년']} → {b['독립 20년']} | "
                   f"{a['최대 세력 몫 30년']:.0%} → {b['최대 세력 몫 30년']:.0%} | {a['능력 65+ 30년']:.0%} → {b['능력 65+ 30년']:.0%} |")
    open("out_r20.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()

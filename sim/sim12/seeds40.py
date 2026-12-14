# 채택값 40시드 분포 — 12 문서 6.4 F3 의 출처. 실행: python -X utf8 -I seeds40.py
import sys, statistics
sys.path.insert(0, ".")
import v_world as VW
import econ

CASES = [("채택 (v0.2.3 모델: 11 v1.2 자존 식 · 수락 σ · 가상 인물 11 등장값, 값은 v0.2.2 그대로)", {}, {}),
         ("참고: v0.2.2 모델", VW.VARIANTS["v022"], {}),
         ("대안: v0.2.3 모델 · 전력비 1.8", {}, {"DIP_ANNEX_POWER_RATIO": 1.8}),
         ("G4 후보 (R11): 군단 상한 도시 6개당", {}, {"PER_CORPS_MAX": {**econ.V["PER_CORPS_MAX"], "CITIES_PER_CORPS": 6}}),
         ("G4 후보 (R11): 원거리 충성 W_L_INST.FAR 0", {}, {"W_L_INST": {**econ.V["W_L_INST"], "FAR": 0}})]


def main():
    out = ["# 40시드 분포 (v_world)\n", "## F3. 채택값 주변 40시드 분포\n",
           "시드 1~40. 통일 연도는 통일된 시드만(작은 순). G5 = 60년 안 통일 비율\n",
           "| 경우 | 60년 독립 중앙 (25%~75%) | 60년 3~5 시드 | 100년 독립 중앙 | 100년 1~3 시드 | 60년 안 통일 | 50년 안 통일 | 통일 연도 | 출분/년 중앙 | 정체 5년 구간 |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for name, wm, v in CASES:
        ws = VW.run_many(40, wm, v)
        i60 = [w.k["indep"][60] if w.k["factions"][60] else 1 for w in ws]
        i99 = [w.k["indep"][99] if w.k["factions"][99] else 1 for w in ws]
        uy = sorted(w.unified for w in ws if w.unified is not None)
        dfr = [sum(w.k["defect"][:100]) / 100 / max(1, statistics.mean(w.k["affiliated"][1:100])) for w in ws]
        st = sum(sum(1 for s in range(0, (w.unified or 100) - 4, 5) if sum(w.k["changes"][s:s + 5]) == 0) for w in ws)
        out.append(f"| {name} | {statistics.median(i60):.0f} ({VW.pct(i60, .25)}~{VW.pct(i60, .75)}) | {sum(1 for x in i60 if 3 <= x <= 5)}/40 | "
                   f"{statistics.median(i99):.0f} | {sum(1 for x in i99 if 1 <= x <= 3)}/40 | {sum(1 for y in uy if y < 60)}/40 | {sum(1 for y in uy if y < 50)}/40 | {' · '.join(map(str, uy))} | "
                   f"{statistics.median(dfr):.2%} | {st} |")
        print(out[-1], flush=True)
    open("out_seeds40.md", "w", encoding="utf-8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()

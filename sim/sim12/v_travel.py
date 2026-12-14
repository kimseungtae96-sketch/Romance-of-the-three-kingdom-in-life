# 이동 일수 표 — 12 문서 6.2 의 출처. 03 4.2 공식에 12 값을 넣어 계산
import sys, math
sys.path.insert(0, ".")
from econ import V, MX, size_mult

CLASS = {"SOLO": "FOOT", "UNIT_INFANTRY": "FOOT", "UNIT_ARCHER": "FOOT", "UNIT_CAVALRY": "MOUNTED", "UNIT_SIEGE": "HEAVY",
         "TRANSPORT": "HEAVY", "COURIER": "COURIER", "COURIER_URGENT": "COURIER", "REPORT": "COURIER", "RUMOR": "COURIER",
         "UNIT_NAVY": "NAVAL"}


def speed(prof, road, terr, season="AUTUMN", mode="NORMAL", troops=0, extra=1.0):
    rm = MX["MV_ROAD_MULT"][road][CLASS[prof]]
    if rm == "✕":
        return 0.0
    tm = 1.0 if CLASS[prof] == "NAVAL" else MX["MV_TERRAIN_MULT"][terr][CLASS[prof]]
    sm = MX["MV_SEASON_MULT"][road][season] * MX["MV_SEASON_TERRAIN"].get(terr, {}).get(season, 1.0)
    v = V["MV_BASE_SPEED"][prof] * rm * tm * sm * V["MV_MODE_MULT"][mode] * extra
    if troops:
        v *= size_mult(troops)
    return v


def days(li, *a, **k):
    v = speed(*a, **k)
    return math.inf if v <= 0 else li / v


ROUTES = [
    ("이웃 도시 · 일반 길 · 평지 250리", [(250, "ROAD", "PLAIN")]),
    ("이웃 도시 · 대로 · 평지 250리", [(250, "HIGHWAY", "PLAIN")]),
    ("이웃 도시 · 산길 · 산지 180리", [(180, "TRAIL", "MOUNTAIN")]),
    ("잔도 120리 (촉의 길)", [(120, "PLANK", "MOUNTAIN")]),
    ("장거리 · 도시 6개 건너 (대로 2·일반 3·산길 1, 1,400리)", [(250, "HIGHWAY", "PLAIN"), (250, "HIGHWAY", "PLAIN"), (250, "ROAD", "HILL"),
                                                     (250, "ROAD", "PLAIN"), (220, "ROAD", "RIVER"), (180, "TRAIL", "MOUNTAIN")]),
]
PROFS = [("SOLO", {}), ("SOLO 서두름", dict(mode="HASTE")), ("UNIT_INFANTRY 1만", dict(troops=10000)),
         ("UNIT_INFANTRY 3만", dict(troops=30000)), ("UNIT_CAVALRY 1만", dict(troops=10000)),
         ("UNIT_SIEGE 1만", dict(troops=10000)), ("TRANSPORT", {}), ("COURIER", {}), ("COURIER 역참", dict(extra=V["MV_RELAY_MULT"])),
         ("COURIER_URGENT", {}), ("RUMOR", {})]


def main():
    out = ["# v_travel 결과 (12 문서 6.2) — 가을, 보통 모드, 일 단위(소수 첫째 자리)\n"]
    hdr = "| 경로 | " + " | ".join(p for p, _ in PROFS) + " |"
    out += [hdr, "|" + "---|" * (len(PROFS) + 1)]
    for name, legs in ROUTES:
        cells = []
        for p, kw in PROFS:
            prof = p.split()[0]
            d = sum(days(li, prof, road, terr, **kw) for li, road, terr in legs)
            cells.append("불가" if math.isinf(d) else f"{d:.1f}")
        out.append(f"| {name} | " + " | ".join(cells) + " |")
    out.append("\n## B. 계절 영향 (보병 1만, 이웃 도시 일반 길 250리 / 산길 180리)\n")
    out.append("| 계절 | 일반 길·평지 | 산길·산지 | 습지 일반 길 |")
    out.append("|---|---|---|---|")
    for s in ["SPRING", "SUMMER", "AUTUMN", "WINTER"]:
        out.append(f"| {s} | {days(250, 'UNIT_INFANTRY', 'ROAD', 'PLAIN', season=s, troops=10000):.1f} | "
                   f"{days(180, 'UNIT_INFANTRY', 'TRAIL', 'MOUNTAIN', season=s, troops=10000):.1f} | "
                   f"{days(250, 'UNIT_INFANTRY', 'ROAD', 'MARSH', season=s, troops=10000):.1f} |")
    out.append("\n## C. 산적 습격 확률 (개인, 보통 이동, 03 5.6 식 · 산채 없음 · 진압 없음)\n")
    out.append("| 경로 | 치안 80 | 치안 50 | 치안 20 |")
    out.append("|---|---|---|---|")
    for name, legs in ROUTES:
        row = []
        for order in (80, 50, 20):
            q = 1.0
            for li, road, terr in legs:
                d = days(li, "SOLO", road, terr)
                p = V["MV_BANDIT_BASE"][road] * V["MV_BANDIT_TERRAIN"][terr] * V["MV_BANDIT_SEASON"]["AUTUMN"] * (1 + V["W_BANDIT_ORDER"] * (1 - order / 100))
                q *= (1 - p) ** d
            row.append(f"{1 - q:.1%}")
        out.append(f"| {name} | " + " | ".join(row) + " |")
    # v0.2: 세력 소속 습격자(03 5.6 road_attacker) 배율과 위험 등급(09 5.6 · RISK_GRADE)
    g = V["RISK_GRADE"]
    grade = lambda r: "上" if r >= g["HIGH_FROM"] else "中" if r >= g["MID_FROM"] else "下"
    out.append("\n## D. 습격자 배율 · 위험 등급 (개인, 보통 이동, 치안 50, 가을)\n")
    out.append(f"등급 경계: 下 < {g['MID_FROM']:.0%} ≤ 中 < {g['HIGH_FROM']:.0%} ≤ 上 (route_risk = 경로 전체 습격 확률)\n")
    out.append("| 경로 | 평소 | UP ×" + f"{V['MV_ATTACKER_RISK_MULT']['UP']:g}" + " | SURGE ×" + f"{V['MV_ATTACKER_RISK_MULT']['SURGE']:g}" + " |")
    out.append("|---|---|---|---|")
    for name, legs in ROUTES:
        row = []
        for mult in (1.0, V["MV_ATTACKER_RISK_MULT"]["UP"], V["MV_ATTACKER_RISK_MULT"]["SURGE"]):
            q = 1.0
            for li, road, terr in legs:
                d = days(li, "SOLO", road, terr)
                p = min(1.0, mult * V["MV_BANDIT_BASE"][road] * V["MV_BANDIT_TERRAIN"][terr] * V["MV_BANDIT_SEASON"]["AUTUMN"] * (1 + V["W_BANDIT_ORDER"] * 0.5))
                q *= (1 - p) ** d
            row.append(f"{1 - q:.1%} {grade(1 - q)}")
        out.append(f"| {name} | " + " | ".join(row) + " |")
    out.append("\n## E. 이웃 도시 길이 범위의 이동 일수 (03 R-03-8: 개인 2~8일 · 보병 4~15일 의도, 가을 보통 모드)\n")
    out.append("| 길 길이 | 길 | 개인 | 보병 1만 | 의도 안 |")
    out.append("|---|---|---|---|---|")
    for key in ("MIN", "MEDIAN", "MAX"):
        li = V["MAP_NEIGHBOR_LI"][key]
        for road, terr in (("HIGHWAY", "PLAIN"), ("ROAD", "PLAIN"), ("TRAIL", "MOUNTAIN")):
            ds, di = days(li, "SOLO", road, terr), days(li, "UNIT_INFANTRY", road, terr, troops=10000)
            ok = "예" if 2 <= ds <= 8 and 4 <= di <= 15 else "아니오"
            out.append(f"| {key} {li}리 | {road}·{terr} | {ds:.1f} | {di:.1f} | {ok} |")
    out.append("\n## E2. 길 종류별 이웃 도시 길이 MAP_NEIGHBOR_LI_ROAD (v0.2.3, 03 R-03-19 · L16 — v0.2.4 지형 배율 상한)\n")
    out.append("03 L16 상한 (03 v0.4.1, 12 P16 수용): cap = MAP_NEIGHBOR_LI_ROAD[길].MAX × MV_TERRAIN_MULT[지형][FOOT] ÷ MV_TERRAIN_MULT[기준 지형][FOOT]. 기준 지형 = 대로·일반 길은 평지(PLAIN), 산길·잔도는 산지(MOUNTAIN). 아래 표는 기준 지형, 가을 보통 모드\n")
    out.append("| 길 | 기준 지형 | MIN 리 | 개인 | 보병 1만 | MAX 리 | 개인 | 보병 1만 | 의도 안 | 보병 15일 거리(리) |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for road, terr in (("HIGHWAY", "PLAIN"), ("ROAD", "PLAIN"), ("TRAIL", "MOUNTAIN"), ("PLANK", "MOUNTAIN")):
        lo, hi = V["MAP_NEIGHBOR_LI_ROAD"][road]["MIN"], V["MAP_NEIGHBOR_LI_ROAD"][road]["MAX"]
        d = [days(x, "SOLO", road, terr) for x in (lo, hi)] + [days(x, "UNIT_INFANTRY", road, terr, troops=10000) for x in (lo, hi)]
        ok = "예" if all(2 <= x <= 8 for x in d[:2]) and all(4 <= x <= 15 for x in d[2:]) else "아니오"
        reach = 15 * speed("UNIT_INFANTRY", road, terr, troops=10000)
        out.append(f"| {road} | {terr} | {lo} | {d[0]:.1f} | {d[2]:.1f} | {hi} | {d[1]:.1f} | {d[3]:.1f} | {ok} | {reach:.0f} |")
    from checks import l16_cap
    terrs = list(MX["MV_TERRAIN_MULT"])
    out.append("\n지형만 바꾼 경우 — 03 L16 상한 cap(리) / 보병 1만 15일 거리(리), 가을 보통. 모든 칸에서 cap ≤ 15일 거리(6.0 K53)\n")
    out.append("| 길 | 기준 지형 | " + " | ".join(terrs) + " | 15일 거리 − cap |")
    out.append("|---|---|" + "---|" * len(terrs) + "---|")
    for road in ("HIGHWAY", "ROAD", "TRAIL", "PLANK"):
        cells, gaps = [], []
        for terr in terrs:
            cap, reach = l16_cap(road, terr), 15 * speed("UNIT_INFANTRY", road, terr, troops=10000)
            cells.append(f"{cap:.0f} / {reach:.0f}")
            gaps.append(reach - cap)
        base = {"HIGHWAY": "PLAIN", "ROAD": "PLAIN"}.get(road, "MOUNTAIN")
        out.append(f"| {road} | {base} | " + " | ".join(cells) + f" | {min(gaps):+.0f} ~ {max(gaps):+.0f}리 |")
    open("out_travel.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()

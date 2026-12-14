# 전투 AI 문턱 계산 — 12 문서 6.3 E 의 출처. 02 10.7.1·10.7.4·10.7.5 식에 12 값을 넣어 손익분기점을 구한다.
# 실행: python -X utf8 -I v_battle.py   (결과: out_battle.md)
# 가정: 평범한 장수 u_honor·S_honor = 0.5·0.5, h_safety = 0.9(안위 충족 94 근처, 6.3 A), 임무 기한 여유 0.
import sys
sys.path.insert(0, ".")
from econ import V

H_SAFE, HONOR = 0.9, 0.25
NOTO07 = {"XS": 2, "S": 5, "M": 15, "L": 40, "XL": 100}   # 07 v0.2 6.1 악명 등급값 (07 소유)


def noto_cost(d):
    # 02 v0.4 9.2.1 공통 환산식 (12 N8)
    return min(1.0, d / V["NOTO_COST_REF"])


def noto_u(d, fid):
    return V["W_NOTO"] * noto_cost(d) * (1 + V["W_NOTO_FID"] * fid)


NC_KILL = noto_cost(NOTO07["XS"])   # 07 6.1: 일기토 승리 뒤 베기 = 악명 XS
PERS = [("평범 (공격 1.0 · 휴식 1.0)", 1.0, 1.0), ("용맹 (공격 1.3 · 휴식 0.8)", 1.3, 0.8), ("신중 (공격 0.7 · 휴식 1.2)", 0.7, 1.2)]


def engage_p(agg, rest, order):
    # U_engage = W_B_WIN·(p − 0.5) + W_B_ORDER·order + W_B_GLORY·HONOR + agg
    # U_avoid  = W_B_SAFE·H_SAFE·(1 − p) + rest
    a, s = V["W_B_WIN"], V["W_B_SAFE"] * H_SAFE
    p = (s + rest + 0.5 * a - V["W_B_ORDER"] * order - V["W_B_GLORY"] * HONOR - agg) / (a + s)
    return max(0.0, min(1.0, p))


def retreat_p(pride, fid, hold_order, C, defender):
    # U_retreat > T_RETREAT 인 승률 추정의 위쪽 끝 (02 10.7.4 에 비교 대상이 없어 12 가 T_RETREAT 를 제안, 7.1 P14)
    s = V["W_RT_SAFE"] * H_SAFE
    k = V["T_RETREAT"] + V["W_RT_ORDER"] * hold_order * C + V["W_RT_PRIDE"] * pride + V["W_RT_FID"] * fid * defender
    return max(0.0, 1 - k / s)


def pursue_u(weak, honor_u, agg, ambush, ra=0.94):
    # U_pursue = W_PU_WIN·후미 약함 + W_PU_GLORY·u_honor + Pers(AGGRESSION) − W_PU_RISK·매복 의심·RA, T_PURSUE 와 비교 (7.1 P14)
    return V["W_PU_WIN"] * weak + V["W_PU_GLORY"] * honor_u + agg - V["W_PU_RISK"] * ambush * ra


def sally_p(wall, relief, food, duty=1.0, agg=1.0):
    # U_sally ≥ U_hold: W_SG_WIN·(p − 0.5) + agg + W_SG_GLORY·u_honor ≥ W_SG_WALL·wall + W_SG_RELIEF·relief + duty + W_SG_FOOD·food
    hold = V["W_SG_WALL"] * wall + V["W_SG_RELIEF"] * relief + duty + V["W_SG_FOOD"] * food
    p = 0.5 + (hold - agg - V["W_SG_GLORY"] * 0.5) / V["W_SG_WIN"]
    return max(0.0, min(1.0, p))


def agg_max():
    # Pers(AGGRESSION) 이론 최대: 태그 축 모두 끝(p̂ ±1) + 가치관 가중 (02 6.2)
    import v_agent as A
    w = A.TAGW["AGGRESSION"]["축 가중"]
    return 1 + w * len(A.SIGN["AGGRESSION"]) + V["W_IDEAL"] * max(A.IDEAL_SIGN["AGGRESSION"].values())


def arch_agg():
    # 02 3.5 성격 원형 8종의 Pers(AGGRESSION) (v_agent 원형 중심값)
    import v_agent as A, random
    out = []
    for a in A.ARCH:
        o = A.Off(0, a, random.Random(0))
        o.p = dict(A.ARCH[a][0])
        out.append((a, o.pers(["AGGRESSION"])))
    return out


def r22_intent():
    """02 A22 · 13.7 의도 검사와 6.3 E 설계 의도. (이름, 통과) 목록"""
    nk = NC_KILL
    g_t = V["T_GRUDGE"]
    res = []
    k, c, r, _ = duel(0, None, agg_max(), nk, 0, 0, 1.0, 30, 0, 0)
    res.append(("A22: 원한 0 · 방침 없음 · 인재 부족도 0 · 공격 친화 이론 최대 → 사로잡기 > 베기", c > k, k, c, r))
    base = dict(noto=nk, talent=0.5, fame=500, virtue=1.0, aff=30, bond=0, debt=0)
    k, c, r, _ = duel(g_t, None, 1.0, **base)
    res.append((f"원한 합 {g_t}(T_GRUDGE) · 평범 → 베기", k > max(c, r), k, c, r))
    k, c, r, _ = duel(0, "KILL", 1.0, **base)
    res.append(("'베어라' 방침 · 평범 → 베기", k > max(c, r), k, c, r))
    k, c, r, _ = duel(0, None, 1.0, nk, 0.5, 500, 1.0, 70, 1.0, 0)
    res.append(("의형제(유대 1.0) · 호감 70 → 놓아주기", r > max(k, c), k, c, r))
    k, c, r, _ = duel(0, None, 1.0, nk, 0.5, 500, 1.3, 30, 0, 1.0)
    res.append(("은혜 갚기(빚 1) · 덕행 친화 1.3 → 놓아주기", r > max(k, c), k, c, r))
    return res


def duel(grudge, order, agg, noto, talent, fame, virtue, aff, bond, debt):
    k = V["W_DK_GRUDGE"] * grudge / 100 + V["W_DK_ORDER"] * (order == "KILL") + agg - V["W_DK_NOTO"] * noto
    c = V["W_DK_TALENT"] * talent * fame / 1000 + V["W_DK_ORDER"] * (order == "CAPTURE") + V["W_DK_DEFAULT"]
    r = V["W_DK_VIRTUE"] * virtue + V["W_DK_AFF"] * aff / 100 + V["W_DK_BOND"] * bond + V["W_DK_DEBT"] * debt
    best = max((("베기", k), ("사로잡기", c), ("놓아주기", r)), key=lambda x: x[1])[0]
    return k, c, r, best


def main():
    out = ["# v_battle 결과 (12 문서 6.3 E)\n", "## E. 전투 AI 문턱 (02 10.7, 손익분기 계산)\n",
           f"가정: u_honor·S_honor = {HONOR}, h_safety = {H_SAFE}, 임무 기한 여유 0. 값 = 그 승률 추정(estimate_field) 이상이면 교전\n",
           "| 성격 | 교전 문턱 (명령 없음) | 교전 문턱 (임무 목표) |", "|---|---|---|"]
    for name, agg, rest in PERS:
        out.append(f"| {name} | {engage_p(agg, rest, 0):.2f} | {engage_p(agg, rest, 1):.2f} |")
    out += [f"\n퇴각: 승률 추정이 이 값 아래면 U_retreat > T_RETREAT({V['T_RETREAT']}) (사기·군량 항 0)\n",
            "| 경우 | 퇴각 시작 승률 |", "|---|---|"]
    for name, args in (("평범, 사수 임무 없음", (0, 0, 0, 0.5, 0)), ("자존 높음(p̂ 0.6)", (0.6, 0, 0, 0.5, 0)),
                       ("사수 임무 · 순응도 C 0.5", (0, 0, 1, 0.5, 0)), ("수비측 · 의리 높음(p̂ 0.6)", (0, 0.6, 0, 0.5, 1)),
                       ("사수 임무 · C 0.5 · 수비 · 의리 0.6 · 자존 0.6", (0.6, 0.6, 1, 0.5, 1))):
        pass
    for name, args in (("평범, 사수 임무 없음", (0, 0, 0, 0.5, 0)), ("자존 높음(p̂ 0.6)", (0.6, 0, 0, 0.5, 0)),
                       ("사수 임무 · 순응도 C 0.5", (0, 0, 1, 0.5, 0)), ("수비측 · 의리 높음(p̂ 0.6)", (0, 0.6, 0, 0.5, 1)),
                       ("사수 임무 · C 0.5 · 수비 · 의리 0.6 · 자존 0.6", (0.6, 0.6, 1, 0.5, 1))):
        out.append(f"| {name} | {retreat_p(*args):.2f} |")
    out += [f"\n추격: U_pursue 와 T_PURSUE({V['T_PURSUE']}) 비교 (u_honor 0.5, RA 0.94)\n",
            "| 성격 | 후미 멀쩡 · 매복 의심 없음 | 후미 무너짐 · 의심 없음 | 후미 무너짐 · 매복 의심 0.5 |", "|---|---|---|---|"]
    for name, agg, _ in PERS:
        cells = []
        for weak, amb in ((0, 0), (1, 0), (1, 0.5)):
            u = pursue_u(weak, 0.5, agg, amb)
            cells.append(f"{u:.2f} {'추격' if u > V['T_PURSUE'] else '멈춤'}")
        out.append(f"| {name} | " + " | ".join(cells) + " |")
    out += ["\n수비 자세: 출격 부대 승률 추정이 이 값 이상이면 출격 (u_honor 0.5, 공격·직무 친화 1.0)\n",
            "| 성벽 잔존 | 원군 소식 없음 · 군량 여유 0.5 | 원군 소식 있음 · 군량 여유 0.5 | 원군 없음 · 군량 바닥 |", "|---|---|---|---|"]
    for wall in (1.0, 0.6, 0.3, 0.0):
        out.append(f"| {wall:.0%} | {sally_p(wall, 0, 0.5):.2f} | {sally_p(wall, 1, 0.5):.2f} | {sally_p(wall, 0, 0):.2f} |")
    out += [f"\n결투 결말 (R22, 생사 결투 아님): 인재 부족도 0.5, 패자 명성 500, 악명 비용 noto_cost(XS) = {NC_KILL:.3f}, 공격 친화 1.0 기준\n",
            "| 경우 | U 베기 | U 사로잡기 | U 놓아주기 | 고름 |", "|---|---|---|---|---|"]
    cases = [("원한·방침 없음", dict(grudge=0, order=None, agg=1.0, noto=NC_KILL, talent=0.5, fame=500, virtue=1.0, aff=30, bond=0, debt=0)),
             ("공격적 성격(공격 1.3)", dict(grudge=0, order=None, agg=1.3, noto=NC_KILL, talent=0.5, fame=500, virtue=1.0, aff=30, bond=0, debt=0)),
             ("원한 합 60 (T_GRUDGE)", dict(grudge=60, order=None, agg=1.0, noto=NC_KILL, talent=0.5, fame=500, virtue=1.0, aff=30, bond=0, debt=0)),
             ("상급자 방침 베어라", dict(grudge=0, order="KILL", agg=1.0, noto=NC_KILL, talent=0.5, fame=500, virtue=1.0, aff=30, bond=0, debt=0)),
             ("유대 있는 상대(의형제 1.0) · 호감 70", dict(grudge=0, order=None, agg=1.0, noto=NC_KILL, talent=0.5, fame=500, virtue=1.0, aff=70, bond=1.0, debt=0)),
             ("은혜 갚기(빚 1) · 덕행 친화 1.3", dict(grudge=0, order=None, agg=1.0, noto=NC_KILL, talent=0.5, fame=500, virtue=1.3, aff=30, bond=0, debt=1.0))]
    for name, kw in cases:
        k, c, r, b = duel(**kw)
        out.append(f"| {name} | {k:.2f} | {c:.2f} | {r:.2f} | {b} |")
    am = agg_max()
    out += [f"\nR22 의도 검사 (02 A22 · 13.7 · R-02-30, v0.2.4): 원한 0 · 방침 없음 · 인재 부족도 0 에서 성격만 바꿈. 공격 친화 이론 최대 {am:.2f} = 야망 · 용맹 · 자존 100, 신중 0, 가치관 패도. "
            f"'원한 몇부터 베나' = 인재 부족도 0.5 · 패자 명성 500 · 방침 없음에서 U_kill 이 U_capture 를 넘는 원한 합(T_GRUDGE {V['T_GRUDGE']})\n",
            "| 성격 | 공격 친화 | U 베기 | U 사로잡기 | 차 (사로잡기 − 베기) | 판정 | 원한 몇부터 베나 |", "|---|---|---|---|---|---|---|"]
    rows = arch_agg() + [("공격 친화 이론 최대", am)]
    for name, agg in rows:
        k, c, r, _ = duel(0, None, agg, NC_KILL, 0, 0, 1.0, 30, 0, 0)
        kk, cc, _, _ = duel(0, None, agg, NC_KILL, 0.5, 500, 1.0, 30, 0, 0)
        g = max(0.0, (cc - kk) / V["W_DK_GRUDGE"] * 100)
        out.append(f"| {name} | {agg:.2f} | {k:.2f} | {c:.2f} | {c - k:+.2f} | {'사로잡기' if c > k else '**베기**'} | {g:.0f} |")
    out += ["\n결투 결말 의도 (6.0 K57 · K58)\n", "| 의도 | U 베기 | U 사로잡기 | U 놓아주기 | 판정 |", "|---|---|---|---|---|"]
    for name, ok, k, c, r in r22_intent():
        out.append(f"| {name} | {k:.2f} | {c:.2f} | {r:.2f} | {'통과' if ok else '**위반**'} |")
    out += [f"\n악명 비용의 효용 환산 (02 v0.4 9.2.1, v0.2.2): noto_cost = min(1, 악명/{V['NOTO_COST_REF']}), NotoU = W_NOTO {V['W_NOTO']} · noto_cost · (1 + W_NOTO_FID {V['W_NOTO_FID']} · p̂_fidelity⁺). 결투·처형은 W_DK_NOTO {V['W_DK_NOTO']} · noto_cost\n",
            "| 행동 (07 6.1 악명) | 악명 | noto_cost | 감점 (의리 50 이하) | 감점 (의리 100) |", "|---|---|---|---|---|"]
    acts = [("결투 승리 뒤 베기 (XS)", NOTO07["XS"], "DK"), ("포로 처형 (S)", NOTO07["S"], "DK"), ("명사 포로 처형 (M)", NOTO07["M"], "DK"),
            ("종속국 독립 선언 (S)", NOTO07["S"], "N"), ("동맹 파기 · 정전 위반 (M)", NOTO07["M"], "N"),
            (f"연합 중도 이탈 (M × {V['DIP_COALITION_LEAVE_MULT']}, L 이하)", min(NOTO07["L"], NOTO07["M"] * V["DIP_COALITION_LEAVE_MULT"]), "N"),
            ("맹주의 연합 이탈 (L)", NOTO07["L"], "N"), ("주군 살해 (XL)", NOTO07["XL"], "N")]
    for name, d, kind in acts:
        if kind == "DK":
            lo = hi = V["W_DK_NOTO"] * noto_cost(d)
        else:
            lo, hi = noto_u(d, 0), noto_u(d, 1)
        out.append(f"| {name} | {d:g} | {noto_cost(d):.3f} | {lo:.2f} | {hi:.2f} |")
    out.append(f"\n02 13.7 제약: W_COAL.LOSS {V['W_COAL']['LOSS']} < 연합 이탈 감점(의리 50 이하) {noto_u(min(NOTO07['L'], NOTO07['M'] * V['DIP_COALITION_LEAVE_MULT']), 0):.3f}")
    open("out_battle.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()

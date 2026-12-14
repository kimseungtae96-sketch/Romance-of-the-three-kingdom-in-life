# 11 v1.2 — 05 v0.3 C19 답: ① 물 위 화공(상대 수군) 가산 키 후보와 적벽형 성공률 ② 수비측 역공 재사용 대기 후보
# 실행: python -X utf8 -I v_c19.py → out_c19.md
import sys
sys.path.insert(0, ".")
import misc11 as M
from siege import run, City, AUnit

out = ["# 05 C19 검증 (`v_c19.py`)\n"]

# ① 물 위 화공
out.append("## ① 물 위 화공 — 상대가 수군 부대일 때 (야전 `FIRE`, 지형 = 수로라 지형 보정 0)\n")
out.append("| 장면 | `SCH_F_VS_NAVY` 0 | 0.10 (확정) | 0.20 |")
out.append("|---|---|---|---|")
cases = [("W1 책략 90 대 80, 겨울, 08 계기(`event_boost`) — 적벽형", 90, 80, "WINTER", True),
         ("W2 W1 에서 계기 없음", 90, 80, "WINTER", False),
         ("W3 책략 70 대 70, 가을, 계기 없음", 70, 70, "AUTUMN", False),
         ("W4 책략 70 대 70, 여름, 계기 없음", 70, 70, "SUMMER", False),
         ("(비교) 땅 위 화공: 책략 70 대 70, 숲, 가을", 70, 70, "AUTUMN", None)]
for name, a, d, season, trig in cases:
    vals = []
    for v in (0.0, 0.10, 0.20):
        M.SCH_F_VS_NAVY = v
        if trig is None:
            vals.append(M.p_scheme("FIRE", a, d, "FIELD", dict(terrain="FOREST", season=season)))
        else:
            vals.append(M.p_scheme("FIRE", a, d, "FIELD", dict(season=season, event_boost=trig, target_is_navy=True)))
    out.append(f"| {name} | " + " | ".join(f"{x:.0%}" for x in vals) + " |")
M.SCH_F_VS_NAVY = 0.10
out.append("")

# ② 역공 대기
out.append("## ② 수비측 역공(`COUNTERFIRE`) 재사용 대기 — 중성 강공 P1 (공격 2.5만: 발석차 4천·충차 3천·보병 1.8만), 2,000판\n")
out.append("수비측은 쓸 수 있는 날마다 역공을 고른다(가장 공격적인 정책). 성공하면 대상 병기 부대 3일간 구조물 피해 0 · 병력 10% 손실(11 4.3).\n")
out.append("| 역공 정책 (수비 책략 대 공격 총대장 책략, 계절) | 대기 (성공 뒤 / 실패 뒤) | 함락률 | 평균 일수 | 공격측 손실 | 판당 역공 성공 |")
out.append("|---|---|---|---|---|---|")
def army():
    return [AUnit("CATAPULT", 4000, L=75), AUnit("RAM", 3000, L=70), AUnit("INFANTRY", 18000, L=80, valor=80)]
rows = [("역공 없음 (v1.1 P1)", None, "—")]
for wit, awit, season, lab in ((70, 70, "SPRING", "70 대 70, 봄"), (85, 65, "AUTUMN", "85 대 65, 가을")):
    for cd in ((1, 1), (3, 1), (5, 2)):
        rows.append((f"{lab}", (wit, awit, season, cd[0], cd[1]), ("대기 없음 (확정 — 05 v0.3 그대로)" if cd == (1, 1) else f"{cd[0]}일 / {cd[1]}일")))
for name, ctr, cdl in rows:
    r = run(lambda: City(), army, "assault", n=2000, seed=5, counter=ctr)
    ns = sum(len(lg.get("COUNTER", [])) for lg in r["logs"]) / len(r["logs"])
    out.append(f"| {name} | {cdl} | {r['fall']:.0%} | {r['days']:.0f} | {r['att_loss']:.0%} | {ns:.1f} |")
out.append("")
text = "\n".join(out) + "\n"
open("out_c19.md", "w", encoding="utf-8").write(text)
print(text)

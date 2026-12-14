# gen_params11 결과

문서 `11_수치_능력치_전투.md` · 코드 블록 표시 100개(짝수) · 키 216개 (숫자 160 · 종류별 객체 29 · 문자열 메모 4)

## 같은 키가 다른 값으로 두 번 나온 곳

| 키 | 앞 값 | 뒤 값 | 앞 위치 | 뒤 위치 |
|---|---|---|---|---|
| 없음 | | | | |

## 04 15장 11 소유 키 대조

04 15장 소유 열이 11 인 키 169개 중 JSON 에 없는 키 0개: 없음

글로만 정한 키(JSON 밖, 코어가 코드로 옮김): `SCH_EFF` — 11.7 성공 효과 열(종류별 글) — 코어는 종류별 코드로 옮긴다; `SCH_PREP_FULL` — 11.7 식: SCH_PREP_FULL[kind] = SCH_PREP_MAX[kind]; `SCH_F_STAT` — 3.11 식: 책략, RALLY 만 인망; `SCH_COST[BRIBE]` — 11.7 표: 제시액(그때 고른 금액) — 고정 비용이 없다

## 12 소유 키 인용 (JSON 에 넣지 않음)

`DOM_K`, `PER_WATCH_MAX`

## params12.json 과의 관계 (12 8.1)

두 파일 `values`·`matrices` 에 같은 키(멈춤): 없음

12 `cited`(owner 11) 대조: `FAME_NORM`, `MV_STAY_DETECT`, `M_LAX_MIN`, `M_SLOTH`, `STAT_NORM` — 모두 11 값과 같음

영문 코드로 못 바꾼 라벨(멈춤): 없음

## 종류별 객체의 enum (meta.enum · meta.absent)

enum 문제(멈춤): 없음

| 키 | enum | 객체에 없는 01 멤버 (absent) |
|---|---|---|
| `ADV` | local | — |
| `CHK_P0` | NodeType|SiteType | SITE, JUNCTION, HIDEOUT |
| `FICT_TYPE_W` | local | — |
| `ILL_P_GRAVE` | Illness | FRAILTY |
| `ILL_P_RECOVER` | Illness | FRAILTY |
| `ILL_P_SEVERE` | Illness | FRAILTY |
| `LEG_SOURCE` | TitleSource | — |
| `LEG_TITLE` | RulerTitle | — |
| `MERIT_BASE` | local | — |
| `MERIT_EVT` | local | — |
| `PEAK_AGE` | GrowthType | — |
| `POST_BONUS` | local | — |
| `SCH_COST` | SchemeKind | BRIBE |
| `SCH_E0` | SchemeKind | WAYLAY, COUNTER |
| `SCH_F_ENGINE` | SiegeEngine | — |
| `SCH_F_EVENT` | FieldScheme | DISRUPT, FEINT_RETREAT, RALLY, AMBUSH |
| `SCH_F_SEASON` | FieldScheme → Season | DISRUPT, FEINT_RETREAT, RALLY, AMBUSH |
| `SCH_F_TERRAIN` | FieldScheme → Terrain | DISRUPT, FEINT_RETREAT, RALLY, FLOOD, AMBUSH |
| `SCH_F_TRAIN_OWN` | FieldScheme | FIRE, DISRUPT, RALLY, FLOOD, AMBUSH |
| `SCH_F_TRAIN_TGT` | FieldScheme | FIRE, FEINT_RETREAT, RALLY, FLOOD, AMBUSH |
| `SCH_F_WALL` | FieldScheme | FEINT_RETREAT, RALLY, AMBUSH |
| `SCH_MERIT` | SchemeKind | — |
| `SCH_P0` | FieldScheme|SchemeKind | WAYLAY, COUNTER |
| `SCH_PREP_MAX` | SchemeKind | WAYLAY, COUNTER |
| `SCH_PREP_MIN` | SchemeKind | WAYLAY, COUNTER |
| `SCH_W_WIT_F` | FieldScheme | — |
| `SIEGE_SCH_COOLDOWN` | FieldScheme | FEINT_RETREAT, RALLY, AMBUSH |
| `SIEGE_SCH_FAIL_COOLDOWN` | FieldScheme | FEINT_RETREAT, RALLY, AMBUSH |
| `SRCH_P0` | local | — |

## 문자열 메모 (코어는 키 이름으로 코드를 찾고 값 문자열은 쓰지 않는다 — 12 8장 규칙)

| 키 | 절 | 값 |
|---|---|---|
| `R_PARLEY_REQ` | 4.8 | max(인망, 책략) ≥ 60 |
| `BANDIT_GRADE_RISK` | 10.3 | 0.005 · 0.015 (하루 위험도) |
| `BANDIT_MOB` | 10.3 | LOW 30 · 20 / MID 80 · 30 / HIGH 200 · 40 / ATTACKER_UP 300 · 60 / ATTACKER_SURG |
| `MERIT_GRADE` | 11.10 | S < 20 ≤ M < 50 ≤ L |

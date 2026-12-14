# 11 문서 5장 장수 운명 (탈출 → 포획 → 전사 → 중상 탈출 → 부상) 검증 — v1.1: 05 v0.2 6.2, 탈출로 없음 분기
import random, sys
sys.path.insert(0, ".")
from field import clamp

INTENSITY = {"DESTROYED": 1.0, "ROUT_FAIL": 1.0, "STREET": 1.2, "FIRE": 1.3, "FALL": 0.8}
POLICY = {"CAPTURE": 0.20, "ANY": 0.0, "SLAY": -0.30}
TER_ESC = {"PLAIN": -0.05, "HILL": 0.0, "MOUNTAIN": 0.10, "FOREST": 0.10, "MARSH": 0.0, "RIVER": 0.0, "DESERT": -0.05, "CITY": 0.0}

def p_escape(valor, horse=0.0, trait=0.0, terrain="PLAIN", enemy_cav=False, injury=None, siege=None):
    p = 0.45 + 0.01 * (valor - 60) + horse + trait + TER_ESC[terrain] - (0.10 if enemy_cav else 0) \
        - {None: 0, "LIGHT": 0.10, "SERIOUS": 0.25}[injury] - {None: 0, "SIEGE": 0.10, "BLOCKADE": 0.20}[siege]
    return clamp(p, 0.05, 0.95)

def p_capture(valor, policy="ANY"):
    return clamp(0.55 + POLICY[policy] - 0.004 * (valor - 60), 0.10, 0.90)

KILL_POLICY = {"CAPTURE": -0.05, "ANY": 0.0, "SLAY": 0.15}
def p_kill(kind, courage=50, fidelity=50, con=50, injury=None, policy="ANY"):
    p = 0.20 * INTENSITY[kind] + KILL_POLICY[policy] + 0.003 * (courage - 50) + 0.002 * (fidelity - 50) - 0.002 * (con - 50) \
        + (0.10 if injury == "SERIOUS" else 0)
    return clamp(p, 0.02, 0.60)

INJ_AFTER = [("NONE", 0.45), ("LIGHT", 0.37), ("SERIOUS", 0.15), ("CRITICAL", 0.03)]

def fate(rng, valor, kind="DESTROYED", policy="ANY", no_exit=False, **kw):
    """no_exit: 탈출 방향 길이 없음(05 6.2) → 탈출·중상 탈출 불가, 그 몫은 포획."""
    esc_kw = {k: kw[k] for k in ("horse", "trait", "terrain", "enemy_cav", "injury", "siege") if k in kw}
    if not no_exit and rng.random() < p_escape(valor, **esc_kw): return "ESCAPE"
    if rng.random() < p_capture(valor, policy): return "CAPTURED"
    kill_kw = {k: kw[k] for k in ("courage", "fidelity", "con", "injury") if k in kw}
    if rng.random() < p_kill(kind, policy=policy, **kill_kw): return "KILLED"
    return "CAPTURED" if no_exit else "ESCAPE_WOUNDED"   # 포획도 전사도 아니면 중상을 입고 탈출

def run(n=40000, seed=9, **kw):
    rng = random.Random(seed); c = {}
    for _ in range(n):
        r = fate(rng, **kw); c[r] = c.get(r, 0) + 1
    return {k: c.get(k, 0) / n for k in ("ESCAPE", "ESCAPE_WOUNDED", "CAPTURED", "KILLED")}

# 11 v1.2 병합판 자존 식을 넣은 뒤의 값 비교 (12 문서 6.4 F4 표 출처, v0.2.2) — 실행: python -X utf8 -I sweep_pride.py [시드 수]   (결과: out_pride.md)
import sys
sys.path.insert(0, ".")
import v_world as VW
from sweep_annex import summ

M = {"ANNEX_PRIDE_FORM": "model"}   # VARIANTS["v022"] 위에 덮음
CASES = [   # (이름, WM 바꿈, V 바꿈)
    ("v0.2.1 근사 식 재현 (자존 ±0.25)", M, {}),
    ("11 식 · v0.2.1 값 그대로", {}, {}),
    ("11 식 · T_VASSAL_FREE_RATIO 1.2", {}, {"T_VASSAL_FREE_RATIO": 1.2}),
    ("11 식 · T_VASSAL_FREE_RATIO 1.1", {}, {"T_VASSAL_FREE_RATIO": 1.1}),
    ("11 식 · 상한 0.30", {}, {"DIP_ANNEX_LORD_SHARE_MAX": 0.30}),
    ("11 식 · 전력비 1.8", {}, {"DIP_ANNEX_POWER_RATIO": 1.8}),
    ("11 식 · T_VASSAL_FREE_RATIO 1.2 · 상한 0.30", {}, {"T_VASSAL_FREE_RATIO": 1.2, "DIP_ANNEX_LORD_SHARE_MAX": 0.30}),
]


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    out = ["# 병합판 자존 식 교체 뒤 값 비교 (v_world, 시드 %d개)\n\n## F4. 11 v1.2 자존 식 · 독립 문턱 · 병합 상한 비교\n\n시드 1~n. 11 식 = 11 v1.2 11.3 `−DIP_W_ANNEX_PRIDE·(0.6·야망 + 0.4·자존)/100`. 값 이름이 없는 칸은 v0.2.1 채택값(상한 0.25 · ALT 0.45 · 전력비 2.0 · 독립 문턱 1.35)\n" % n,
           "| 경우 | 30년 독립(중앙) | 60년 독립 중앙 (25%~75%) | 60년 3~5 시드 | 100년 독립(중앙) | 60년 안 통일 | 가장 이른 통일 | 소유 변경/년 | 정체 5년 구간 | 출분/년 중앙 | 병합 수(중앙) | 거부율 내정 · 출진 |",
           "|" + "---|" * 12]
    for name, wm, v in CASES:
        ws = VW.run_many(n, {**VW.VARIANTS["v022"], **wm}, v)   # v0.2.3: F4 는 v0.2.2 판단 기록 — 그때 모델(덧셈 수락 · 등장 즉시 전성기)에 고정
        out.append(f"| {name} | {summ(ws)} |")
        print(out[-1], flush=True)
    open("out_pride.md", "w", encoding="utf-8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()

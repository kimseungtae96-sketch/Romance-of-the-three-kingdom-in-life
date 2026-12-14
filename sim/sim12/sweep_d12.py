# 11 v1.2 D12(병합 수락을 효용 σ 로) · D13(가상 인물 등장값) 비교 (12 문서 6.4 F5 표 출처, v0.2.3)
# 실행: python -X utf8 -I sweep_d12.py [시드 수]   (결과: out_d12.md)
import sys, statistics
sys.path.insert(0, ".")
import v_world as VW
from sweep_annex import summ

CASES = [   # (이름, WM 바꿈)
    ("v0.2.2 모델 (확률 덧셈 · 등장 즉시 전성기)", VW.VARIANTS["v022"]),
    ("D12 만: 수락 σ", {"FICT_DEBUT": "model"}),
    ("D13 만: 가상 인물 11 등장값", {"ANNEX_ACC_FORM": "add"}),
    ("**v0.2.3 모델: D12 + D13**", {}),
]


def quality(ws):
    med = lambda key, y: statistics.median(w.k[key][y] for w in ws)
    return (f"{med('q65', 30):.0%} · {med('q65', 60):.0%} · {med('q65', 99):.0%} | {med('fict', 99):.0%} | "
            f"{min(min(w.k['officers'][1:100]) for w in ws)}~{max(max(w.k['officers'][1:100]) for w in ws)}")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    out = ["# 11 v1.2 D12 · D13 반영 비교 (v_world, 시드 %d개)\n\n## F5. 병합 수락 단위 · 가상 인물 등장값 비교\n\n"
           "시드 1~%d, 값은 모두 v0.2.2 채택값. 능력 65+ = 네 능력 중 최고가 65 이상인 활동 장수 비율(30 · 60 · 99년 중앙). "
           "11 등장값 인물 = 99년 활동 장수 중 11 v1.2 등장값(잠재 상한 89 · 전성기까지 성장)으로 만든 인물 비율 — 앞 두 모델도 99년 활동 장수는 거의 모두 연초 생성 인물이지만 등장 즉시 전성기라 0%% 로 찍힌다. 활동 장수 = 1~99년 시드 최소~최대\n" % (n, n),
           "| 경우 | 30년 독립(중앙) | 60년 독립 중앙 (25%~75%) | 60년 3~5 시드 | 100년 독립(중앙) | 60년 안 통일 | 가장 이른 통일 | 소유 변경/년 | 정체 5년 구간 | 출분/년 중앙 | 병합 수(중앙) | 거부율 내정 · 출진 | 능력 65+ (30·60·99년) | 11 등장값 인물 99년 | 활동 장수 |",
           "|" + "---|" * 15]
    for name, wm in CASES:
        ws = VW.run_many(n, wm)
        out.append(f"| {name} | {summ(ws)} | {quality(ws)} |")
        print(out[-1], flush=True)
    open("out_d12.md", "w", encoding="utf-8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()

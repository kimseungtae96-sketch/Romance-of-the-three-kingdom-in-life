import sys; sys.path.insert(0, ".")
from debate import *
D = dict
cases = [
 ("책략 70·인망 70 대 같음", D(wit=70, cha=70), D(wit=70, cha=70), {}),
 ("책략 80·인망 70 대 70·70", D(wit=80, cha=70), D(wit=70, cha=70), {}),
 ("책략 90·인망 60 대 60·60", D(wit=90, cha=60), D(wit=60, cha=60), {}),
 ("책략 60·인망 90 대 60·60", D(wit=60, cha=90), D(wit=60, cha=60), {}),
 ("책략 95·인망 50 대 50·95", D(wit=95, cha=50), D(wit=50, cha=95), {}),
 ("70·70, 화제=감화 (양쪽 공개)", D(wit=70, cha=70), D(wit=70, cha=70), dict(topic=H)),
 ("70·70, 시작 보정 +20 (명성 우위·호감)", D(wit=70, cha=70), D(wit=70, cha=70), dict(start=20)),
 ("70·70, 상대 본거지 (시작 −10)", D(wit=70, cha=70), D(wit=70, cha=70), dict(start=-10)),
 ("70·70 현하변(debate.attack 중 ×1.10)", D(wit=70, cha=70, atk=1.10), D(wit=70, cha=70), {}),
 ("70·70 대 부동심(debate.defense 중)", D(wit=70, cha=70), D(wit=70, cha=70, dfn=1.10, rage_res=0.15), {}),
 ("90 영리형 대 90 무작위", D(wit=90, cha=70, style="smart"), D(wit=90, cha=70), {}),
 ("70 영리형 대 70 고집형(자존 90)", D(wit=70, cha=70, style="smart"), D(wit=70, cha=70, style="stubborn", pride=90, prudence=20), {}),
 ("70·70 명분+가치관 일치", D(wit=70, cha=70, ideal="HAN", style=None), D(wit=70, cha=70, ideal="HAN"), dict(topic=C)),
]
print("| 사례 (A 대 B) | A 완승 | A 우세승 | 무승부 | B 우세승 | B 완승 |\n|---|---|---|---|---|---|")
for name, a, b, kw in cases:
    r = run(a, b, **kw)
    print(f"| {name} | {r[2]:.0%} | {r[1]:.0%} | {r[0]:.0%} | {r[-1]:.0%} | {r[-2]:.0%} |")

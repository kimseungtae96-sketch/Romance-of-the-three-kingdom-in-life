# 11 문서의 키 표 → params11.json (12 8장 JSON 규칙과 같은 모양, format "params11")
# 11은 문서 표가 값의 단일 출처다. 문서 표만 고치고 이 스크립트를 다시 돌린다(JSON 을 손으로 고치지 않는다).
# 실행: python -X utf8 -I gen_params11.py  → params11.json, out_params11.md
# 멈추는 경우: 코드 블록 표시가 홀수 · 같은 키가 서로 다른 값 · params12.json 과 키 중복 · 표 열 수 불일치
import sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.join(HERE, "..", "..", "설계서", "11_수치_능력치_전투.md")
P12 = os.path.join(HERE, "..", "sim12", "params12.json")


def doc_version():
    """머리말 상태 칸의 '확정값 vX.Y.Z' 를 JSON version 으로 쓴다(손으로 맞출 일을 없앰)"""
    with open(DOC, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"\| 상태 \| 확정값 v([0-9.]+)", line)
            if m:
                return m.group(1)
    sys.exit("머리말 상태 칸에서 판 번호를 찾지 못함")


VERSION = doc_version()
# 문서 표의 한글 라벨 → 01 enum 코드(12 8.1 K64: JSON 키는 영문 식별자). '·' 로 묶인 라벨은 같은 값을 둘 다에
LABEL = {"봄": "SPRING", "여름": "SUMMER", "가을": "AUTUMN", "겨울": "WINTER",                 # 01 Season
         "숲": "FOREST", "구릉": "HILL", "평지": "PLAIN", "그 밖": "DEFAULT",                   # 01 Terrain
         "등성루": "TOWER", "파문차": "RAM", "발석차": "CATAPULT",                             # 01 SiegeEngine
         "도시": "CITY", "관문": "GATE", "요새": "FORT", "나루": "FERRY", "항구": "PORT",        # 01 NodeType · SiteType
         "마을": "VILLAGE", "부락": "TRIBAL", "은거지": "SECLUSION",  # 11 자체 코드: seclusion_ok 노드(01 SiteType 아님)
         "조숙": "EARLY", "보통": "STANDARD", "만성": "LATE",                                   # 01 GrowthType
         "유리": "FAVORABLE", "대등": "EVEN", "불리": "UNFAVORABLE",                             # 11 3.3 상성
         "장수형": "COMMANDER", "맹장형": "WARRIOR", "참모형": "STRATEGIST", "목민형": "ADMINISTRATOR",
         "사절형": "DIPLOMAT", "범용형": "GENERALIST",                                          # 11 2.4 유형
         "두령": "CHIEF", "태수": "PREFECT", "자사": "INSPECTOR", "주목": "GOVERNOR_GENERAL",     # 01 RulerTitle
         "공": "DUKE", "왕": "KING", "황제": "EMPEROR",
         "수여": "GRANTED", "자칭": "SELF", "참칭": "USURPED"}                                  # 04 title_source
QUOTED12 = {"DOM_K", "PER_WATCH_MAX"}   # 12 소유 키를 11 이 계산 근거로 인용한 것 — params11 에 넣지 않는다

# 종류별 객체의 칸 이름이 어느 enum 인가(서하린 V21 요청 — 로더가 시작할 때 칸 이름을 C# enum 으로 바꾸고 오타를 잡는다).
# 문자열 = 한 단계, 목록 = 단계마다(바깥 → 안). "A|B" = 두 enum 의 합. "local" = 01 enum 이 아닌 11 자체 칸 이름(코드 상수와 대조).
# 칸 이름 DEFAULT 는 예약어: "표에 없는 나머지 칸 모두". 01 enum 의 멤버 중 객체에 없는 칸은 meta.absent 에 적는다(그 칸을 읽는 코드가 없어야 함).
ENUM = {"ADV": "local", "CHK_P0": "NodeType|SiteType", "FICT_TYPE_W": "local",
        "ILL_P_GRAVE": "Illness", "ILL_P_RECOVER": "Illness", "ILL_P_SEVERE": "Illness",
        "LEG_SOURCE": "TitleSource", "LEG_TITLE": "RulerTitle", "MERIT_BASE": "local", "MERIT_EVT": "local",
        "PEAK_AGE": "GrowthType", "POST_BONUS": "local",
        "SCH_COST": "SchemeKind", "SCH_E0": "SchemeKind", "SCH_MERIT": "SchemeKind",
        "SCH_PREP_MAX": "SchemeKind", "SCH_PREP_MIN": "SchemeKind", "SCH_P0": "FieldScheme|SchemeKind",
        "SCH_F_ENGINE": "SiegeEngine", "SCH_F_EVENT": "FieldScheme", "SCH_F_SEASON": ["FieldScheme", "Season"],
        "SCH_F_TERRAIN": ["FieldScheme", "Terrain"], "SCH_F_TRAIN_OWN": "FieldScheme", "SCH_F_TRAIN_TGT": "FieldScheme",
        "SCH_F_WALL": "FieldScheme", "SCH_W_WIT_F": "FieldScheme",
        "SIEGE_SCH_COOLDOWN": "FieldScheme", "SIEGE_SCH_FAIL_COOLDOWN": "FieldScheme", "SRCH_P0": "local"}


def enums01():
    """01 enum 표의 멤버(같은 이름이 여러 판이면 마지막 행, 첫 문장만 — 뒤의 설명 속 코드는 빼고)"""
    E = {}
    for l in open(os.path.join(HERE, "..", "..", "설계서", "01_핵심루프_세계모델.md"), encoding="utf-8"):
        m = re.match(r"\| `([A-Z][A-Za-z]+)`[^|]*\| (.*?) \|", l)
        if m:
            codes = re.findall(r"`([A-Z][A-Z0-9_]+)`", re.split(r"\. ", m.group(2))[0])
            if codes:
                E[m.group(1)] = codes
    return E


def enum_check(values, meta):
    """meta 에 enum · absent 를 달고, 문제 목록을 돌려준다"""
    E, bad = enums01(), []
    for k, v in values.items():
        if not isinstance(v, dict):
            continue
        spec = ENUM.get(k)
        if spec is None:
            bad.append(f"`{k}` enum 지정 없음"); continue
        meta[k]["enum"] = spec
        levels = spec if isinstance(spec, list) else [spec]
        objs, absent = [v], []
        for lv in levels:
            nxt = []
            if lv != "local":
                members = [c for n in lv.split("|") for c in E.get(n, [])]
                if not members:
                    bad.append(f"`{k}` 01 에 enum `{lv}` 없음")
                for o in objs:
                    for c in o:
                        if c != "DEFAULT" and c not in members:
                            bad.append(f"`{k}` 칸 `{c}` 가 `{lv}` 에 없음")
                    if "DEFAULT" not in o:
                        absent += [c for c in members if c not in o and c not in absent]
            for o in objs:
                nxt += [x for x in o.values() if isinstance(x, dict)]
            objs = nxt
        if absent:
            meta[k]["absent"] = absent
    return bad


def to_code(d):
    """dict 라벨을 enum 코드로. 못 바꾸는 라벨이 있으면 None"""
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            v = to_code(v)
            if v is None:
                return None
        base = re.sub(r"\(.*\)", "", k).strip()
        if re.fullmatch(r"[A-Z][A-Z0-9_]*", base):
            out[base] = v; continue
        names = [LABEL.get(x.strip()) for x in base.split("·")]
        if None in names:
            return None
        for n in names:
            out[n] = v
    return out
KEY = re.compile(r"^[A-Z][A-Z0-9_]*[A-Z0-9](\[[A-Za-z_]+\])?$")
NUM = r"[+-]?\d+(?:\.\d+)?"
UNIT = r"(?:%|금|일|명|건|배|단계|회|리|개|년|곳|/ ?단계|/ ?건|/ ?명|/ ?일|/ ?회)?"


def clean(v):
    v = v.replace("**", "").replace("−", "-").replace("–", "-").strip()
    v = re.sub(r"(\d),(\d{3})", r"\1\2", v)
    v = re.sub(r"`", "", v)
    return v.strip()


def num(s):
    """'0.05 / 단계 (확률 단위)' → 0.05, '6%' → 0.06. 숫자로 시작하지 않으면 None"""
    s = re.sub(r"\s*\(.*\)\s*$", "", s).strip()
    m = re.fullmatch(rf"({NUM})\s*({UNIT})", s)
    if not m:
        return None
    x = float(m.group(1))
    if m.group(2) == "%":
        x = round(x / 100, 6)
    return int(x) if x == int(x) and "." not in m.group(1) and m.group(2) != "%" else x


def parse_value(v):
    v = clean(v)
    x = num(v)
    if x is not None:
        return x, "num"
    m = re.fullmatch(rf"[가-힣]+\s*(?:≥\s*)?({NUM})", v)          # '책략 60' · '책략 ≥ 60' → 60 (문턱)
    if m:
        return num(m.group(1)), "num"
    parts = [p.strip() for p in re.split(r"\s+[·/]\s+|,\s+", v) if p.strip()]
    d = {}
    for p in parts:
        m = re.fullmatch(rf"(.+?)\s+({NUM}\s*{UNIT})", re.sub(r"\s*\(.*\)\s*$", "", p))
        if not m or num(m.group(2)) is None:
            return v, "memo"
        d[m.group(1).strip()] = num(m.group(2))
    return (d, "dict") if len(d) >= 2 else (v, "memo")


def cells(line):
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def clean_keep_ticks(v):
    v = v.replace("**", "").replace("−", "-").strip()
    return re.sub(r"(\d),(\d{3})", r"\1\2", v)


def norm_key(row):
    """'K[ENUM]' 스칼라 → K {ENUM: 값}, 'K[kind]' 같은 소문자 자리표시 → K"""
    k, pv, kind, note = row
    m = re.fullmatch(r"([A-Z][A-Z0-9_]*)\[([A-Za-z_]+)\]", k)
    if not m:
        return row
    base, sub = m.groups()
    if sub.isupper():
        return base, {sub: pv}, "dict", note
    return base, pv, kind, note


def keys_in(cell):
    """첫 칸의 키 목록. '`A_MIN` · `_MAX`' 같은 줄임은 앞 키의 마지막 마디를 바꿔 편다. 키 밖 글자가 괄호 말고 있으면 키 행이 아니다"""
    toks = re.findall(r"`([^`]+)`", cell)
    rest = re.sub(r"`[^`]+`", "", cell)
    while re.search(r"\([^()]*\)", rest):
        rest = re.sub(r"\([^()]*\)", "", rest)
    rest = rest.replace("·", "").strip()
    out = []
    for t in toks:
        if t.startswith("_") and out:
            t = out[-1].rsplit("_", 1)[0] + t
        if KEY.match(t):
            out.append(t)
    return (out if not rest else []), toks


def rows_of(header, cs):
    """한 표 행 → [(키, 값, 종류, 메모)]"""
    res = []
    h1 = header[1] if len(header) > 1 else ""
    # (가) 키 | 값 [| 키 | 값 ...] — 값 열이 여러 번 나오면 짝마다
    if h1.startswith("값"):
        pairs = [(j, j + 1) for j in range(0, len(header) - 1) if header[j + 1].startswith("값") and not header[j].startswith("값")]
        for kj, vj in pairs:
            keys, _ = keys_in(cs[kj])
            if not keys:
                continue
            raw = cs[vj]
            vals = [raw] if len(keys) == 1 else re.split(r"\s+·\s+", clean(raw))
            if len(vals) != len(keys):
                vals = [raw] * len(keys)
            note = clean(cs[vj + 1]) if vj + 1 < len(cs) and not header[vj + 1:vj + 2] == ["키"] else ""
            for k, v in zip(keys, vals):
                pv, kind = parse_value(v)
                res.append((k, pv, kind, note))
        return res
    # (나) 종류 | `KEY1` | `KEY2` ... — 열 머리가 키: KEY[행 이름] = 값
    colkeys = [(j, re.findall(r"`([^`]+)`", h)) for j, h in enumerate(header)]
    colkeys = [(j, t[0]) for j, t in colkeys if j > 0 and t and KEY.match(t[0]) and "_" in t[0]]
    if colkeys and not header[0].startswith("키"):
        lab = re.findall(r"`([^`]+)`", cs[0])
        label = lab[0] if lab else clean(cs[0])
        for j, h in enumerate(header):                                  # 머리 '`A`~`B`' + 값 'a~b' → A·B 따로
            two = re.findall(r"`([A-Z][A-Z0-9_]*)`", h)
            m = re.fullmatch(rf"({NUM})\s*~\s*({NUM})", clean(cs[j])) if j < len(cs) else None
            if len(two) == 2 and "~" in h and m:
                res.append((two[0], {label: num(m.group(1))}, "dict", ""))
                res.append((two[1], {label: num(m.group(2))}, "dict", ""))
        colkeys = [(j, k) for j, k in colkeys if not ("~" in header[j])]
        for j, k in colkeys:
            pv, kind = parse_value(cs[j])
            if kind == "num":
                res.append((k, {label: pv}, "dict", ""))
        return res
    # (다) `KEY` | `ENUM1` 이름 | `ENUM2` 이름 ... — 첫 칸이 키, 열 머리가 종류
    keys, _ = keys_in(cs[0])
    enums = [(j, re.findall(r"`([^`]+)`", h)) for j, h in enumerate(header)]
    enums = [(j, t[0]) for j, t in enums if j > 0 and t]
    if len(keys) == 1 and len(enums) >= 2:
        d = {}
        for j, e in enums:
            pv, kind = parse_value(cs[j])
            if kind == "num":
                d[e] = pv
        if len(d) >= 2:
            res.append((keys[0], d, "dict", ""))
    return res


def main():
    lines = open(DOC, encoding="utf-8").read().split("\n")
    fences = sum(1 for l in lines if re.match(r"^\s*```", l))
    if fences % 2:
        sys.exit(f"멈춤: 코드 블록 표시 {fences}개(홀수)")
    values, meta, conflicts, memo, section, inside = {}, {}, [], [], "", False
    header = None
    for i, l in enumerate(lines, 1):
        if re.match(r"^\s*```", l):
            inside = not inside; continue
        if inside:
            continue
        if l.startswith("#"):
            section = l.lstrip("#").strip().split(" ")[0]; header = None; continue
        if not l.startswith("|"):
            header = None; continue
        cs = cells(l)
        if header is None:
            header = cs; continue
        if set("".join(cs)) <= set("-: "):
            continue
        if len(cs) != len(header):
            sys.exit(f"멈춤: {i}행 표 열 수 {len(cs)} ≠ 머리 {len(header)}")
        found = rows_of(header, cs)
        got = {k for k, *_ in found}
        for j, c in enumerate(cs[1:], 1):                               # (라) 칸 안의 '`KEY` 값' — 표 밖 글에 묻힌 값
            if section.split(".")[0] in ("0", "12", "13", "14") or not section[:1].isdigit():
                break                                                   # 요약·재현·제안·전제 표의 글은 값의 출처가 아니다
            for m in re.finditer(rf"`([A-Z][A-Z0-9_]*[A-Z0-9])`\s*(?:=\s*)?(?:월\s*)?({NUM})\s*({UNIT})(?!\d)(?!\.\d)", clean_keep_ticks(c)):
                k = m.group(1)
                if "_" in k and k not in got:
                    found.append((k, num(m.group(2) + m.group(3)), "inline", ""))
        for k, pv, kind, note in map(norm_key, found):
            if kind == "inline" and k in values:
                continue                                               # 표에 정식 행이 있으면 그 값을 쓴다
            if k in values and values[k] != pv:
                if isinstance(values[k], dict) and isinstance(pv, dict) and all(values[k].get(x, v) == v for x, v in pv.items()):
                    values[k].update(pv); continue                 # 같은 키의 종류별 값이 표 두 개에 나뉨
                conflicts.append((k, values[k], pv, meta[k]["src"], f"11 {section} ({i}행)"))
                continue
            values[k] = pv
            meta[k] = {"table": section, "owner": "11", "src": f"11 {section} ({i}행)", "kind": kind, "note": note}
            if kind == "memo":
                memo.append((k, pv, section))
    badlab = []
    for k in list(values):
        if isinstance(values[k], dict) and k not in QUOTED12:
            c = to_code(values[k])
            if c is None:
                badlab.append(k)
            else:
                values[k] = c
    p12 = json.load(open(P12, encoding="utf-8"))
    both = {**p12["values"], **p12["matrices"]}
    quoted = sorted(k for k in values if k in QUOTED12)
    for k in quoted:                                                   # 12 소유 키를 11 이 인용만 한 것 — JSON 에 넣지 않는다
        values.pop(k); meta.pop(k)
        memo[:] = [m for m in memo if m[0] != k]
    enum_bad = enum_check(values, meta)
    # 04 15장에서 소유 열이 11 인 키가 모두 들어갔는가
    own04 = set()
    for l in open(os.path.join(HERE, "..", "..", "설계서", "04_내정_인사_외교_계략.md"), encoding="utf-8"):
        cs = cells(l) if l.startswith("|") else []
        if len(cs) >= 3 and re.match(r"^11\b", cs[-1]):
            for t in re.findall(r"`([^`]+)`", cs[1]):
                if KEY.match(t.split("[")[0] if "[" in t else t) or KEY.match(t):
                    own04.add(t)
    def present(k):
        b = k.split("[")[0]
        return k in values or b in values or any(v.startswith(b + "[") for v in values)
    TEXT_ONLY = {"SCH_EFF": "11.7 성공 효과 열(종류별 글) — 코어는 종류별 코드로 옮긴다",
                 "SCH_PREP_FULL": "11.7 식: SCH_PREP_FULL[kind] = SCH_PREP_MAX[kind]",
                 "SCH_F_STAT": "3.11 식: 책략, RALLY 만 인망",
                 "SCH_COST[BRIBE]": "11.7 표: 제시액(그때 고른 금액) — 고정 비용이 없다"}
    missing04 = sorted(k for k in own04 if "_" in k and not present(k) and k not in TEXT_ONLY)
    dup = sorted(set(values) & set(both))                               # 12 8.1: 같은 키가 두 파일에 있으면 코어가 시작하지 않는다
    cited_bad = []                                                      # 12 cited(owner 11) 값이 11 값과 다르면 멈춤
    for k, c in p12.get("cited", {}).items():
        if c.get("owner") != "11":
            continue
        if isinstance(c["value"], dict):                                 # 12 8.1: cited 는 평평한 키 하나로만 대조(묶음 대조 경로 없음)
            cited_bad.append((k, c["value"], "객체 값 cited — 평평한 키로 나눠야 함")); continue
        mine = values.get(k)
        if mine != c["value"]:
            cited_bad.append((k, c["value"], mine))
    same = sorted(p12.get("cited", {}))
    report = ["# gen_params11 결과\n", f"문서 `11_수치_능력치_전투.md` · 코드 블록 표시 {fences}개(짝수) · 키 {len(values)}개 "
              f"(숫자 {sum(m['kind'] == 'num' for m in meta.values())} · 종류별 객체 {sum(m['kind'] == 'dict' for m in meta.values())} · 문자열 메모 {len(memo)})\n"]
    report += ["## 같은 키가 다른 값으로 두 번 나온 곳\n", "| 키 | 앞 값 | 뒤 값 | 앞 위치 | 뒤 위치 |", "|---|---|---|---|---|"]
    report += [f"| `{k}` | {a} | {b} | {s1} | {s2} |" for k, a, b, s1, s2 in conflicts] or ["| 없음 | | | | |"]
    report += ["", f"## 04 15장 11 소유 키 대조\n", f"04 15장 소유 열이 11 인 키 {len(own04)}개 중 JSON 에 없는 키 {len(missing04)}개: "
               + (", ".join(f"`{k}`" for k in missing04) if missing04 else "없음"), "",
               "글로만 정한 키(JSON 밖, 코어가 코드로 옮김): " + "; ".join(f"`{k}` — {v}" for k, v in TEXT_ONLY.items()), "",
               "## 12 소유 키 인용 (JSON 에 넣지 않음)\n", ", ".join(f"`{k}`" for k in quoted) or "없음"]
    report += ["", "## params12.json 과의 관계 (12 8.1)\n", "두 파일 `values`·`matrices` 에 같은 키(멈춤): " + (", ".join(f"`{k}`" for k in dup) if dup else "없음"),
               "", "12 `cited`(owner 11) 대조: " + ", ".join(f"`{k}`" for k in same) + (" — 모두 11 값과 같음" if not cited_bad else
               " — 다름: " + "; ".join(f"`{k}` 12 {a} ≠ 11 {b}" for k, a, b in cited_bad)), "",
               "영문 코드로 못 바꾼 라벨(멈춤): " + (", ".join(f"`{k}`" for k in badlab) if badlab else "없음"), "",
               "## 종류별 객체의 enum (meta.enum · meta.absent)\n", "enum 문제(멈춤): " + ("; ".join(enum_bad) if enum_bad else "없음"), "",
               "| 키 | enum | 객체에 없는 01 멤버 (absent) |", "|---|---|---|"] + [
               f"| `{k}` | {' → '.join(m['enum']) if isinstance(m['enum'], list) else m['enum']} | {', '.join(m.get('absent', [])) or '—'} |"
               for k, m in sorted(meta.items()) if "enum" in m] + ["",
               "## 문자열 메모 (코어는 키 이름으로 코드를 찾고 값 문자열은 쓰지 않는다 — 12 8장 규칙)\n",
               "| 키 | 절 | 값 |", "|---|---|---|"]
    report += [f"| `{k}` | {s} | {str(v)[:80]} |" for k, v, s in memo]
    open(os.path.join(HERE, "out_params11.md"), "w", encoding="utf-8").write("\n".join(report) + "\n")
    if conflicts or dup or missing04 or cited_bad or badlab or enum_bad:
        print("\n".join(report[:40]))
        sys.exit(f"멈춤: 값 충돌 {len(conflicts)} · 12 와 키 중복 {len(dup)} · cited 불일치 {len(cited_bad)} · 라벨 {len(badlab)} · 04 11 소유 키 누락 {len(missing04)} · enum {len(enum_bad)} (out_params11.md)")
    data = {"format": "params11", "version": VERSION, "values": dict(sorted(values.items())), "matrices": {},
            "meta": dict(sorted(meta.items()))}
    json.dump(data, open(os.path.join(HERE, "params11.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(report[1].strip())


if __name__ == "__main__":
    main()

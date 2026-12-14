# 12 문서와 params12.json 을 만든다.
# 실행: python -X utf8 -I gen_doc.py
#   doc12_template.md 의 <!--T:표id--> 자리에 params12.py 표를, <!--O:파일:제목--> 자리에 검증 결과 절을 넣는다.
#   결과: ../../설계서/12_수치_경제_AI점수표.md , params12.json
import sys, json, re, os
sys.path.insert(0, ".")
from params12 import ROWS, MATS

DOC = os.path.join("..", "..", "설계서", "12_수치_경제_AI점수표.md")


def fmt(v):
    if isinstance(v, bool):
        return "예" if v else "아니오"
    if isinstance(v, float):
        s = f"{v:.6f}".rstrip("0").rstrip(".")
        return s if s else "0"
    if isinstance(v, int):
        return f"{v:,}" if abs(v) >= 10000 else str(v)
    if isinstance(v, dict):
        return " · ".join(f"{k} {fmt(x) if not isinstance(x, dict) else '{' + ', '.join(f'{a} {fmt(b)}' for a, b in x.items()) + '}'}"
                          for k, x in v.items())
    if isinstance(v, (list, tuple)):
        return ", ".join(fmt(x) for x in v)
    return str(v)


def cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def render_rows(rows):
    out = ["| 키 | 값 | 단위 | 처음 쓴 곳 | 근거 · 제약 |", "|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| `{r['key']}` | {cell(fmt(r['value']))} | {cell(r['unit'])} | {cell(r['src'])} | {cell(r['note'])} |")
    return out


def render_mat(m):
    cols = []
    for row in m["rows"].values():
        for c in row:
            if c not in cols:
                cols.append(c)
    jk = f" · JSON 키 `{m['jkey']}`" if m["jkey"] != m["key"] else ""
    head = f"**`{m['key']}`**{jk} — 단위: {m['unit'] or '—'} · 처음 쓴 곳: {m['src'] or '—'}" + (f" · {m['note']}" if m["note"] else "")
    out = [head, "", "| 행 \\ 열 | " + " | ".join(cell(c) for c in cols) + " |", "|" + "---|" * (len(cols) + 1)]
    for rk, row in m["rows"].items():
        out.append(f"| {cell(rk)} | " + " | ".join(cell(fmt(row.get(c, "—"))) for c in cols) + " |")
    return out


def table_block(tid):
    rows = [r for r in ROWS if r["table"] == tid]
    mats = [m for m in MATS if m["table"] == tid]
    if not rows and not mats:
        raise SystemExit(f"표 id 없음: {tid}")
    out = []
    if rows:
        out += render_rows(rows)
    for m in mats:
        if out:
            out.append("")
        out += render_mat(m)
    return "\n".join(out)


def out_section(fname, title):
    lines = open(fname, encoding="utf-8").read().splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("#") and l.lstrip("#").strip().startswith(title)), None)
    if start is None:
        raise SystemExit(f"결과 절 없음: {fname} {title}")
    lvl = len(lines[start]) - len(lines[start].lstrip("#"))
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith("#") and len(lines[j]) - len(lines[j].lstrip("#")) <= lvl:
            end = j
            break
    body = [("**" + l.lstrip("#").strip() + "**") if l.startswith("#") else l for l in lines[start + 1:end]]
    while body and not body[0].strip():
        body.pop(0)
    while body and not body[-1].strip():
        body.pop()
    return "\n".join(body)


def wm_table():
    """v_world.py 의 WM(검증 모델 가정) 사전을 주석과 함께 표로"""
    src = open("v_world.py", encoding="utf-8").read()
    body = src[src.index("WM = {") + 6: src.index("\n}\n", src.index("WM = {"))]
    out = ["| 가정 키 | 값 | 뜻 · 근거 |", "|---|---|---|"]
    for line in body.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        code, _, com = line.partition("#")
        for m in re.finditer(r'"([A-Z_0-9]+)":\s*(\{[^}]*\}|\([^)]*\)|[^,]+)', code):
            out.append(f"| `{m.group(1)}` | {cell(m.group(2).strip())} | {cell(com.strip())} |")
    return "\n".join(out)


def alias_table(checks):
    """8.2 묶음 이름표 — checks.ALIAS_GROUPS 와 행렬 행 이름 별칭에서 만든다"""
    rows = {r["key"]: r for r in ROWS}
    out = ["| 묶음 (JSON 경로) | 다른 문서의 이름 | 칸 | 처음 쓴 곳 |", "|---|---|---|---|"]
    for g, pre in checks.ALIAS_GROUPS.items():
        r = rows[g]
        out.append(f"| `{g}.<칸>` | `{pre}<칸>` | {cell(' · '.join(r['value']))} | {cell(r['src'])} |")
    for m in MATS:
        if m["jkey"] in checks.ALIAS_ROWKEY_MATS:
            rk = [k for k in m["rows"] if re.fullmatch(r"[A-Z][A-Z0-9_]*", k)]
            out.append(f"| `{m['jkey']}.<행>` | 행 이름 그대로 | {cell(' · '.join(rk))} | {cell(m['src'])} |")
    return "\n".join(out)


def x08_table(checks):
    """04 15장 W_L_<칸> 8개 → JSON 경로 · 값"""
    _, al, _ = checks.json_index()
    v = {r["key"]: r["value"] for r in ROWS}["W_L_INST"]
    out = ["| 04 키 | `params12.json` 경로 | 값 (충성 점) | 별칭으로 찾음 |", "|---|---|---|---|"]
    for c, x in v.items():
        out.append(f"| `W_L_{c}` | `W_L_INST.{c}` | {fmt(x)} | {'예' if al.get('W_L_' + c) == 'W_L_INST.' + c else '**아니오**'} |")
    return "\n".join(out)


def alias_scan_table(checks):
    """8.2 끝 — 02 · 04 문서의 <묶음>_<칸> 이름 집계(K66). 기준은 checks.alias_scan 주석"""
    out = ["| 문서 | 서로 다른 이름 | 키로 풀림 | 별칭으로 풀림 | 안 풀림 |", "|---|---|---|---|---|"]
    for d, (n, k, a, bad) in checks.alias_scan().items():
        out.append(f"| {d.rstrip('_')} | {n} | {k} | {a} | {len(bad)}{(' — ' + ', '.join(bad)) if bad else ''} |")
    return "\n".join(out)


def jkey_table():
    out = ["| 문서 표 제목 | JSON 키 |", "|---|---|"]
    for m in MATS:
        if m["jkey"] != m["key"]:
            out.append(f"| {cell(m['key'])} | `{m['jkey']}` |")
    return "\n".join(out)


def check_tables(text):
    """모든 마크다운 표의 열 수가 머리줄과 같은지 검사"""
    bad = []
    lines = text.splitlines()
    i = 0
    in_code = False
    while i < len(lines):
        if lines[i].startswith("```"):
            in_code = not in_code
        if not in_code and lines[i].startswith("|") and i + 1 < len(lines) and re.match(r"^\|(\s*:?-+:?\s*\|)+\s*$", lines[i + 1]):
            n = len(re.findall(r"(?<!\\)\|", lines[i])) - 1
            j = i + 1
            while j < len(lines) and lines[j].startswith("|"):
                m = len(re.findall(r"(?<!\\)\|", lines[j])) - 1
                if m != n:
                    bad.append((j + 1, n, m, lines[j][:60]))
                j += 1
            i = j
            continue
        i += 1
    return bad


def main():
    tpl = open("doc12_template.md", encoding="utf-8").read()
    used = re.findall(r"<!--T:([a-z_]+)-->", tpl)
    ids = []
    for r in ROWS + MATS:
        if r["table"] not in ids:
            ids.append(r["table"])
    missing = [t for t in ids if t not in used]
    dup = sorted({t for t in used if used.count(t) > 1})
    if missing or dup:
        raise SystemExit(f"표 자리 문제 — 빠짐 {missing}, 중복 {dup}")
    doc = re.sub(r"<!--T:([a-z_]+)-->", lambda m: table_block(m.group(1)), tpl)
    doc = re.sub(r"<!--O:([^:]+):([^>]+)-->", lambda m: out_section(m.group(1), m.group(2).strip()), doc)
    doc = doc.replace("<!--WM-->", wm_table())
    import checks
    doc = doc.replace("<!--C:checks-->", checks.table())
    doc = doc.replace("<!--ALIASTAB-->", alias_table(checks)).replace("<!--X08TAB-->", x08_table(checks)).replace("<!--JKEYTAB-->", jkey_table()).replace("<!--ALIASSCAN-->", alias_scan_table(checks))
    if any(not c[2] for c in checks.CHECKS):
        raise SystemExit("구조 제약 위반 — checks.py 확인")
    keys = [r["key"] for r in ROWS] + [m["key"] for m in MATS]
    dupk = sorted({k for k in keys if keys.count(k) > 1})
    if dupk:
        raise SystemExit(f"키 중복: {dupk}")
    jkeys, aliases, probs = checks.json_index()
    if probs:
        raise SystemExit(f"JSON 키 · 별칭 문제: {probs}")
    bad = check_tables(doc)
    if bad:
        for b in bad[:20]:
            print("열 수 불일치", b)
        raise SystemExit("표 검사 실패")
    open(DOC, "w", encoding="utf-8", newline="\n").write(doc)
    ver = re.search(r"버전[^\n]*?(\d+(?:\.\d+)+)", tpl)
    # (v0.2.5, 8장) owner 11 = 11 확정값 인용 → values 가 아니라 cited 에. 코어는 cited 를 값으로 읽지 않고 params11.json 과 대조만 한다
    data = {
        "format": "params12", "version": ver.group(1) if ver else "0.1",
        "values": {r["key"]: r["value"] for r in ROWS if r["owner"] != "11"},
        "matrices": {m["jkey"]: m["rows"] for m in MATS if m["owner"] != "11"},
        "cited": checks.cited_entries(),
        "aliases": aliases,
        "meta": {**{r["key"]: {"table": r["table"], "owner": r["owner"], "unit": r["unit"], "src": r["src"], "note": r["note"]} for r in ROWS},
                 **{m["jkey"]: {"table": m["table"], "owner": m["owner"], "doc_key": m["key"], "unit": m["unit"], "src": m["src"], "note": m["note"]} for m in MATS}},
    }
    json.dump(data, open("params12.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n_tab = sum(1 for l in doc.splitlines() if re.match(r"^\|(\s*:?-+:?\s*\|)+\s*$", l))
    print(f"문서 {DOC}: {len(doc.splitlines())}줄, 표 {n_tab}개, 값 행 {len(ROWS)}, 행렬 {len(MATS)} — 열 수 검사 통과")
    print("params12.json 키", len(data["values"]) + len(data["matrices"]), "(values", len(data["values"]), "· matrices", len(data["matrices"]),
          ") · cited", len(data["cited"]), "· aliases", len(data["aliases"]))


if __name__ == "__main__":
    main()

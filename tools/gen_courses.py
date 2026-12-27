#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
神奈川大学 MIKATA: 公開シラバス収集データ -> courses-light.js / courses-rich-*.js / plan-meta.js
入力: ~/workspace/kanagawa-research/data/list_*.json (一覧 12,466件)
      ~/workspace/kanagawa-research/data/details/<所属>/<code>.html.gz (詳細HTML)
出力: このスクリプトの親ディレクトリ (kanagawa-app/ = repo root) に生成。
突合数字は標準出力 + gen-report.json。詳細が無い科目は本文を空のままにする
(ダミー本文は書かない)。
"""
import collections, glob, gzip, html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
DATA = os.path.expanduser("~/workspace/kanagawa-research/data")
DAYIDX = {"月": 0, "火": 1, "水": 2, "木": 3, "金": 4, "土": 5}
# 開講所属 -> キャンパス (調査メモ syllabus-survey-2026-12-09.md の判定。
# 大学院は学部キャンパスに準じる推定を含むため、確信のない所属は空にする)
CAMPUS = {
    "110": "横浜", "120": "横浜", "160": "横浜", "140": "横浜", "180": "横浜",
    "310": "横浜", "320": "横浜", "330": "横浜", "N10": "横浜", "N13": "横浜",
    "N16": "横浜", "N20": "横浜",
    "150": "みなとみらい", "130": "みなとみらい", "170": "みなとみらい",
    "N11": "みなとみらい", "N14": "みなとみらい", "N17": "みなとみらい",
}

def clean(x):
    x = re.sub(r"<br\s*/?>", "\n", x or "")
    x = re.sub(r"<[^>]+>", "", x)
    x = html.unescape(x)
    x = re.sub(r"[ \t　]+", " ", x)
    return "\n".join(l.strip() for l in x.split("\n") if l.strip()).strip()

def ja_part(v):
    """'日本語／English' 形式の先頭 (日本語) 部分。"""
    return (v or "").split("／")[0].strip()

def parse_detail(aff, code):
    for suf in (".html.gz", ".en.html.gz"):
        p = os.path.join(DATA, "details", aff, code + suf)
        if os.path.exists(p) and os.path.getsize(p) > 500:
            h = gzip.open(p, "rt", encoding="utf-8", errors="replace").read()
            h = re.sub(r"<!--.*?-->", "", h, flags=re.S)
            fields = {}
            for k, v in re.findall(r"<th[^>]*>(.*?)</th>\s*<td[^>]*>(.*?)</td>", h, flags=re.S):
                key = clean(k).split("\n")[0].strip()
                val = clean(v)
                # 自由記述欄は複数あるので連結する
                if key in fields and val:
                    fields[key] = (fields[key] + "\n" + val).strip()
                elif key not in fields:
                    fields[key] = val
            # 授業計画詳細: No. / 回 / 主題 / 学習方法 / 予習復習 の表
            plan = []
            i = h.find("授業計画詳細情報")
            if i >= 0:
                for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", h[i:], flags=re.S):
                    tds = [clean(t) for t in re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S)]
                    if len(tds) >= 3 and re.fullmatch(r"\d+", tds[0] or ""):
                        title = tds[2]
                        body = tds[3] if len(tds) > 3 else ""
                        text = title + ((" — " + body) if body and body != title else "")
                        if text:
                            plan.append([int(tds[0]), text])
            fields["_plan"] = plan
            fields["_en_only"] = suf.startswith(".en")
            return fields
    return None

_FW = str.maketrans("０１２３４５６７８９", "0123456789")
def parse_grading(text):
    """評価テキストから [[項目,'',%],...]。合計が概ね100でなければ None
    (原文は note に残す)。"""
    if not text:
        return None
    t = text.translate(_FW).replace("％", "%")
    items = []
    for seg in re.split(r"[、,。\n;；/／]", t):
        m = re.match(r"^\s*(.{1,24}?)\s*[:：]?\s*(\d+(?:\.\d+)?)\s*%\s*$", seg)
        if m and re.search(r"[ぁ-んァ-ヶ一-龠A-Za-z]", m.group(1)):
            pct = float(m.group(2))
            if 0 < pct <= 100:
                items.append([m.group(1).strip(" ・-"), "", int(pct) if pct == int(pct) else pct])
    if len(items) >= 2 and 90 <= sum(i[2] for i in items) <= 110:
        return items
    return None

def parse_slots(yobi):
    """'月1' / '火2,木4' / '木2,3' / '時間外' -> [(day, period), ...]"""
    yobi = (yobi or "").strip()
    if not yobi or yobi == "時間外":
        return [(-1, 0)]
    slots, day = [], None
    for part in yobi.split(","):
        part = part.strip()
        if part == "時間外":
            slots.append((-1, 0)); continue
        m = re.fullmatch(r"([月火水木金土])(\d+)", part)
        if m:
            day = DAYIDX[m.group(1)]; slots.append((day, int(m.group(2)))); continue
        m = re.fullmatch(r"(\d+)", part)
        if m and day is not None:
            slots.append((day, int(m.group(1)))); continue
        slots.append((-1, 0))
    return slots or [(-1, 0)]

def main():
    rows = []
    for fn in sorted(glob.glob(os.path.join(DATA, "list_*.json"))):
        if fn.endswith("list_summary.json"):
            continue
        d = json.load(open(fn, encoding="utf-8"))
        for r in d["rows"]:
            rows.append((d["code"], d["name"], r))
    total = len(rows)
    assert len(set(r["code"] for _, _, r in rows)) == total, "code 重複"

    light, rich_by_code = [], {}
    stats = collections.Counter()
    missing_detail = []
    for aff, aff_name, r in rows:
        code = r["code"]
        det = parse_detail(aff, code)
        if det is None:
            missing_detail.append({"affiliation": aff, "code": code, "name": r["name"]})
            det = {}
        else:
            stats["detail_en_only" if det.get("_en_only") else "detail_ja"] += 1
        terms = (["spring", "autumn"] if r["gakki"] == "前学期・後学期"
                 else ["spring"] if r["gakki"] == "前学期" else ["autumn"])
        room = ja_part(det.get("講堂", ""))
        credits = 0
        m = re.search(r"(\d+(?:\.\d+)?)", det.get("単位数", ""))
        if m:
            v = float(m.group(1)); credits = int(v) if v == int(v) else v
        en = ""
        name_det = det.get("開講科目名", "")
        if "／" in name_det:
            en = name_det.split("／", 1)[1].strip()
        base = {
            "code": code, "title": r["name"], "en": en,
            "fac": aff_name, "teacher": r["teacher"], "room": room,
            "credits": credits, "color": "#E8F3F6",
            "lottery": r.get("lottery") == "○", "numbering": "",
            "level": "", "form": ja_part(det.get("授業種別", "")),
            "check": "pass", "cat": aff_name,
        }
        for term in terms:
            for day, period in parse_slots(r["yobi_jigen"]):
                c = dict(base, term=term, day=day, period=period)
                light.append(c)
            # rich は code×term で1件 (先頭スロットの day/period)
            day0, per0 = parse_slots(r["yobi_jigen"])[0]
            rich = dict(base, term=term, day=day0, period=per0,
                        campus=CAMPUS.get(aff, ""))
            note_parts = []
            def add(label, val):
                if val: note_parts.append(f"{label}: {val}")
            add("副題", det.get("副題", ""))
            add("到達目標", det.get("到達目標", ""))
            add("授業内容", det.get("授業内容", ""))
            add("授業方針", det.get("授業方針", ""))
            add("授業運営", det.get("授業運営", ""))
            add("授業実施の形態", det.get("授業実施の形態", ""))
            eval_text = "\n".join(x for x in [det.get("評価方法", ""),
                                              det.get("自由記述欄（評価方法）", "")] if x)
            grading = parse_grading(eval_text)
            if eval_text and grading is None:
                add("評価方法", eval_text)
            add("フィードバックの方法", det.get("フィードバックの方法", ""))
            add("オフィスアワー", det.get("オフィスアワー", ""))
            add("自由記述欄", det.get("自由記述欄", ""))
            textbook = det.get("使用書", "")
            if det.get("参考書"):
                textbook = (textbook + "\n参考書: " + det["参考書"]).strip()
            rich.update({
                "checkNote": ("神奈川大学 公開シラバス（2026年度）の掲載値です。"
                              "教室（講堂）は前期=7月・後期=12月まで暫定とシラバスに注記があります。"
                              if det else
                              "神奈川大学 公開シラバス一覧（2026年度）の掲載値です。"
                              "詳細ページを取得できなかったため、シラバス本文・教室は収録していません。"),
                "grading": grading or [], "textbook": textbook,
                "plan": det.get("_plan", []), "note": "\n".join(note_parts),
            })
            rich_by_code.setdefault(code, []).append(rich)
            if grading: stats["grading_parsed_records"] += 1
            if rich["plan"]: stats["plan_records"] += 1
            if room: stats["room_records"] += 1
        if room: stats["room_codes"] += 1
        if credits: stats["credits_codes"] += 1

    # light dedup (code×term×day×period×room×title)
    seen, light_out = set(), []
    for c in sorted(light, key=lambda c: (c["code"], c["term"], c["day"], c["period"])):
        k = (c["code"], c["term"], c["day"], c["period"], c["room"], c["title"])
        if k not in seen:
            seen.add(k); light_out.append(c)
    with open(os.path.join(OUT, "courses-light.js"), "w", encoding="utf-8") as f:
        f.write("window.__LIGHT = " + json.dumps(light_out, ensure_ascii=False) + ";\n")

    rich_all = [r for code in sorted(rich_by_code) for r in rich_by_code[code]]
    chunks, cur, cur_codes = [], [], set()
    for r in rich_all:
        if len(cur) >= 700 and r["code"] not in cur_codes:
            chunks.append(cur); cur, cur_codes = [], set()
        cur.append(r); cur_codes.add(r["code"])
    if cur: chunks.append(cur)
    code_file = {}
    for i, part in enumerate(chunks, 1):
        for r in part: code_file[r["code"]] = i
        with open(os.path.join(OUT, f"courses-rich-{i}.js"), "w", encoding="utf-8") as f:
            f.write(f"window.__RC{i} = " + json.dumps(part, ensure_ascii=False) + ";\n")
    with open(os.path.join(OUT, "code_file_map.json"), "w", encoding="utf-8") as f:
        json.dump(code_file, f, ensure_ascii=False)

    pm = {}
    for r in rich_all:
        n = len(r["plan"]) if r["plan"] else 15
        pm[f'{r["code"]}|{r["term"]}|{r["teacher"]}'] = {
            "conf": "rule", "items": ",".join(f"s{i}" for i in range(1, n + 1))}
    with open(os.path.join(OUT, "plan-meta.js"), "w", encoding="utf-8") as f:
        f.write("window.__PLANMETA = " + json.dumps(pm, ensure_ascii=False) + ";\n")

    report = {
        "source_rows": total,
        "source_unique_codes": total,
        "detail_ja": stats["detail_ja"], "detail_en_only": stats["detail_en_only"],
        "missing_detail": missing_detail,
        "light_slots": len(light_out),
        "light_unique_codes": len(set(c["code"] for c in light_out)),
        "missing_codes_vs_source": sorted(set(r["code"] for _, _, r in rows)
                                          - set(c["code"] for c in light_out)),
        "rich_records": len(rich_all), "rich_files": len(chunks),
        "planmeta_keys": len(pm),
        "room_codes": stats["room_codes"], "credits_codes": stats["credits_codes"],
        "grading_parsed_records": stats["grading_parsed_records"],
        "plan_records": stats["plan_records"],
        "period_counts": dict(sorted(collections.Counter(
            c["period"] for c in light_out).items())),
        "term_counts": dict(collections.Counter(c["term"] for c in light_out)),
    }
    with open(os.path.join(OUT, "gen-report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()

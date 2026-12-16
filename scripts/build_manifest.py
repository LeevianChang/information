#!/usr/bin/env python3
"""校验 data/briefs/*.json,并重新生成 data/manifest.json(网页的日期索引)。

用法:  python3 scripts/build_manifest.py
出错时以非零状态退出,并说明是哪个文件、哪个字段有问题。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRIEFS = ROOT / "data" / "briefs"
MANIFEST = ROOT / "data" / "manifest.json"
SECTION_IDS = {"news", "models", "research"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def fail(path, msg):
    sys.exit(f"[错误] {path.name}: {msg}")


def validate(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        fail(path, f"不是合法 JSON:{e}")
    date = data.get("date", "")
    if not DATE_RE.match(date) or path.stem != date:
        fail(path, "date 字段必须是 YYYY-MM-DD,且与文件名一致")
    hl = data.get("highlights")
    if hl is not None and (not isinstance(hl, list) or not all(isinstance(x, str) and x.strip() for x in hl)):
        fail(path, "highlights 必须是非空字符串组成的数组")
    if not str(data.get("summary", "")).strip() and not hl:
        fail(path, "缺少 summary 或 highlights(今日要点)")
    sections = data.get("sections")
    if not isinstance(sections, list) or not sections:
        fail(path, "sections 必须是非空数组")
    count = 0
    for s in sections:
        if s.get("id") not in SECTION_IDS:
            fail(path, f"栏目 id 必须是 {sorted(SECTION_IDS)} 之一,收到 {s.get('id')!r}")
        for it in s.get("items", []):
            if not it.get("title") or not it.get("body"):
                fail(path, f"栏目 {s['id']} 有条目缺少 title 或 body")
            for src in it.get("sources", []):
                if not str(src.get("url", "")).startswith(("http://", "https://")):
                    fail(path, f"条目「{it['title']}」的来源链接无效")
            count += 1
    if count == 0:
        fail(path, "没有任何条目")
    return {
        "date": date,
        "summary": data.get("summary") or ";".join(hl),
        "count": count,
        "lead": sections[0]["items"][0]["title"] if sections[0].get("items") else "",
    }


def main():
    entries = [validate(p) for p in sorted(BRIEFS.glob("*.json"))]
    entries.sort(key=lambda e: e["date"], reverse=True)
    MANIFEST.write_text(
        json.dumps({"briefs": entries}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"已生成 manifest.json,共 {len(entries)} 期,最新 {entries[0]['date'] if entries else '无'}")


if __name__ == "__main__":
    main()

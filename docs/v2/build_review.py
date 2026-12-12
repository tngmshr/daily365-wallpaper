"""候補表 v2 を本人確認用のページ（docs/v2/review/）にまとめる。

使い方: python docs/v2/build_review.py
出力: docs/v2/review/index.html（テンプレートはそのまま）と docs/v2/review/data.json
"""
import csv
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "review"

# 商品名・企業名が前に出る日（本人に特に見てもらう）
PRODUCT_DAYS = {"02-24", "03-28", "06-24", "11-11"}


def load_rows():
    rows = []
    for m in range(1, 13):
        text = (HERE / f"candidates-{m:02d}.csv").read_text(encoding="utf-8").lstrip("﻿")
        rows += list(csv.DictReader(io.StringIO(text)))
    return rows


def main():
    rows = load_rows()
    cal = json.loads((ROOT / "assets/data/calendar.json").read_text(encoding="utf-8"))
    cur = {e["date"]: e for e in cal["entries"]}
    cur[cal["leap_day"]["date"]] = cal["leap_day"]
    status = json.loads((HERE / "url_check.json").read_text(encoding="utf-8"))
    out = []
    for r in rows:
        d = r["date"]
        c = cur.get(d, {})
        st = status.get(d)
        flags = []
        if d in PRODUCT_DAYS:
            flags.append("商品名")
        if r["decision"] == "replace" and st not in (None, 200, "kept-botblock"):
            flags.append("出典要確認")
        if r["source_url"].startswith("http://"):
            flags.append("http")
        out.append({
            "d": d, "dec": r["decision"], "cat": r["category"],
            "ct": c.get("title", r["current_title"]), "cs": c.get("summary", ""),
            "cw": c.get("work_tip", ""),
            "nt": r["new_title"], "why": r["reason"], "hk": r["hitokoto"],
            "sl": r["source_label"], "su": r["source_url"], "sty": r["source_type"],
            "st": st, "a1": r["alt1"], "a1u": r["alt1_source_url"],
            "a2": r["alt2"], "a2u": r["alt2_source_url"], "fl": flags,
        })
    OUT.mkdir(exist_ok=True)
    (OUT / "data.json").write_text(
        "[\n" + ",\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n]\n",
        encoding="utf-8")
    print(f"{len(out)} 行を書き出し: {OUT / 'data.json'}")


if __name__ == "__main__":
    main()

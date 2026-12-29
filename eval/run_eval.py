from __future__ import annotations

import csv
import json
from pathlib import Path

from backend.app import load_sample_docs
from backend.generate import REFUSAL, answer
from backend.ingest import tokenize

ROOT = Path(__file__).resolve().parents[1]


def token_f1(pred: str, expected: str) -> float:
    p, e = set(tokenize(pred)), set(tokenize(expected))
    if not p or not e:
        return 0.0
    prec = len(p & e) / len(p)
    rec = len(p & e) / len(e)
    if prec + rec == 0:
        return 0.0
    return 2 * prec * rec / (prec + rec)


def main() -> None:
    load_sample_docs()
    items = json.loads((ROOT / "eval" / "testset.json").read_text())
    rows = []
    judged = []
    for item in items:
        out = answer(item["question"], k=4)
        sources = out["sources"]
        gold_ok = False
        if item["gold_filename"] is None:
            gold_ok = out["answer"].startswith("I don't know")
        else:
            gold_ok = any(
                s["filename"] == item["gold_filename"] and s["page"] == item["gold_page"]
                for s in sources
            )
        f1 = token_f1(out["answer"], item["expected"])
        if item["gold_filename"] is None:
            f1 = 1.0 if out["answer"] == REFUSAL or out["answer"].startswith("I don't know") else 0.0
        judged.append(f1)
        rows.append(
            {
                "id": item["id"],
                "question": item["question"],
                "gold_ok_at_4": gold_ok,
                "token_f1": round(f1, 4),
                "mode": out["mode"],
            }
        )
    n = len(items)
    answerable = [r for r, i in zip(rows, items, strict=True) if i["gold_filename"] is not None]
    unanswerable = [r for r, i in zip(rows, items, strict=True) if i["gold_filename"] is None]
    summary = {
        "n": n,
        "answerable": len(answerable),
        "page_found_at_4": round(sum(r["gold_ok_at_4"] for r in answerable) / len(answerable), 4),
        "unanswerable": len(unanswerable),
        "refused_correctly": round(sum(r["gold_ok_at_4"] for r in unanswerable) / len(unanswerable), 4),
        "avg_token_f1": round(sum(judged) / n, 4),
        "note": "No LLM key: generation score is token-F1 vs expected (not LLM-as-judge).",
    }
    (ROOT / "eval" / "results.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=2))
    with (ROOT / "eval" / "results.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    md = ["# DocMind eval results\n", f"- n = {n}", f"- page found in top 4 = {summary['page_found_at_4']} of {summary['answerable']} answerable", f"- refused = {summary['refused_correctly']} of {summary['unanswerable']} unanswerable", f"- avg token-F1 = {summary['avg_token_f1']}", "", "| id | gold@4 | F1 | mode |", "|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['id']} | {r['gold_ok_at_4']} | {r['token_f1']} | {r['mode']} |")
    (ROOT / "eval" / "results.md").write_text("\n".join(md) + "\n")
    print(summary)


if __name__ == "__main__":
    main()

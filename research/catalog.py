"""Search the public research notes, or rebuild the Markdown index."""
import argparse
import json
import re
from datetime import date
from pathlib import Path

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("terms", nargs="*", help="全語を含む記録を検索")
parser.add_argument("--full", action="store_true", help="一致した詳細レポートを全文表示")
mode = parser.add_mutually_exclusive_group()
mode.add_argument("--build", action="store_true")
mode.add_argument("--check", action="store_true")
mode.add_argument("--due", type=date.fromisoformat, metavar="YYYY-MM-DD")
args = parser.parse_args()
rows = json.loads((root / "records.json").read_text(encoding="utf8"))
tasks = (root.parent / "TASKS.md").read_text(encoding="utf8")
seen = set()
reports = {}
for r in rows:
    ident = r["id"]
    if not re.fullmatch(r"R[0-9]{3,}", ident) or ident in seen:
        raise ValueError(ident)
    seen.add(ident)
    if r["report"] != f"reports/{ident}.md":
        raise ValueError(ident)
    body = (root / r["report"]).read_text(encoding="utf8")
    reports[ident] = body
    if not body.startswith(f"# {ident}　{r['title']}\n") or not f"資料確認 {r['checked']}" in body:
        raise ValueError(f"{ident}: title/date mismatch")
    for number, source in enumerate(r["sources"], 1):
        if f'[{number}]: {source["url"]}\n' not in body or f']({source["url"]})' not in body:
            raise ValueError(f"{ident}: source {number}")
    if not all(r[k] for k in "title task tags checked review status sources fact proposal limit next".split()):
        raise ValueError(ident)
    if f'| {r["task"]} |' not in tasks or date.fromisoformat(r["review"]) < date.fromisoformat(r["checked"]):
        raise ValueError(ident)
    for source in r["sources"]:
        if not source["url"].startswith("https://") or not source["name"]:
            raise ValueError(ident)

def render(r):
    sources = " / ".join(f'[{s["name"]}]({s["url"]})' for s in r["sources"])
    return f"""## {r['id']}

### [{r['title']}](./{r['report']})

**[詳細レポートを読む]({r['report']})**

{r['task']} · {r['status']} · 確認 {r['checked']} · 再確認目安 {r['review']}

**資料の内容**　{r['fact']}

**工房での応用案**　{r['proposal']}

**注意点**　{r['limit']}

**次の検証**　{r['next']}

出典　{sources}

検索語　{' / '.join(r['tags'])}
"""

if args.build or args.check:
    index = root / "README.md"
    links = "\n".join(f"- [{r['id']}　{r['title']}]({r['report']}) · {r['task']} · {r['status']}" for r in rows)
    doc = "# 外部調査レポート集\n\n各タイトルから調査本文に進めます。下部は検索用の要約です。\n\n[管理手順](guide.md) · [AI用データ](records.json) · [タスク](../TASKS.md)\n\n再確認目安は工房向けの提案日です。企画の採否は未定です。\n\n" + links + "\n\n" + "\n".join(map(render, rows))
    if args.build:
        index.write_text(doc, encoding="utf8")
    elif doc != index.read_text(encoding="utf8"):
        raise SystemExit("索引が古いため --build を実行してください")
    print(f"{len(rows)} records OK")
else:
    for r in rows:
        if args.due and date.fromisoformat(r["review"]) > args.due:
            continue
        if all(t.casefold() in (json.dumps(r, ensure_ascii=False) + reports[r["id"]]).casefold() for t in args.terms):
            print(reports[r["id"]] if args.full else render(r))

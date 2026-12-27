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
    # Reports predating the team template retain their original headings.
    if ident == "R008" or int(ident[1:]) >= 13:
        headings = re.findall(r"^## +(.+)$", body, re.M)
        if (not headings or not re.fullmatch(r"(?:1[.．、]? *)?背景とこの資料の目的", headings[0])
                or not any("次のアクション" in h for h in headings[1:-1])
                or "参照資料" not in headings[-1]):
            raise ValueError(f"{ident}: 背景とこの資料の目的 → 次のアクション → 参照資料 の順に節を設けてください")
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

[関連をたどる](topics/{r['topic']}.md#{r['id'].lower()})

**[詳細レポートを読む]({r['report']})**

{r['task']} · {r['status']} · 確認 {r['checked']} · 再確認目安 {r['review']}

**資料の内容**　{r['fact']}

**工房での応用案**　{r['proposal']}

**注意点**　{r['limit']}

**次の検証**　{r['next']}

出典　{sources}

検索語　{' / '.join(r['tags'])}
"""

def publish():
    by_id = {r["id"]: r for r in rows}
    edges = {k: {} for k in by_id}
    groups = {}
    for r in rows:
        key = r['id']
        topic = r['topic']
        if not re.fullmatch(r'[一-龥ぁ-んァ-ヶA-Za-z0-9ー]+', topic) or not r['why'].strip():
            raise ValueError(key)
        groups.setdefault(topic, []).append(r)
        s = r["scores"]
        if len(s) != 5 or any(type(n) is not int or not 0 <= n <= 3 for n in s):
            raise ValueError(key)
        r['_rank'] = sum(n*w for n,w in zip(s,[4,3,2,2,3]))
        for other, reason in r['links'].items():
            if other not in edges or other == key or other in edges[key] or not reason.strip():
                raise ValueError((key,other))
            edges[key][other] = edges[other][key] = reason

    def save(path, lines):
        path = root / path
        content = '\n'.join(lines).rstrip() + '\n'
        if args.build:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf8")
        elif path.read_text(encoding="utf8") != content:
            raise SystemExit(f"{path} を再生成してください")

    def link(r, prefix=''):
        return f"[{r['id']}　{r['title']}]({prefix}{r['report']})"

    def rank(r):
        return r['_rank'], r['checked'], r['id']

    selected = []
    topics = set()
    for r in sorted(rows, key=rank, reverse=True):
        if r['_rank'] < 27 or r['status'] != '参考資料' or r['topic'] in topics or r['scores'][2] < 2:
            continue
        selected.append(r)
        topics.add(r['topic'])
        if len(selected) == 3:
            break
    lines = ["# 工房でいま読む資料", "", f"全{len(rows)}件から分野別に最大3件。最新の資料確認日 {max(r['checked'] for r in rows)}。点数は工房向けの暫定評価。", ""]
    if not selected:
        lines += ["該当なし。分野別に全件を確認できます。", ""]
    for i,r in enumerate(selected,1):
        lines += [f"## {i}　{link(r)}", "",r['why'], "", "**次の一手**　"+r['next'], "",f"[関連を読む](topics/{r['topic']}.md#{r['id'].lower()}) · {r['_rank']}/42", ""]
    lines += ["## 分野から探す", ""]
    for name, subset in groups.items():
        lines.append(f"- [{name}（{len(subset)}件）](topics/{name}.md)")
        detail = [f"# {name}｜関連資料", "", "[注目記事](../brief.md) · [全件](../README.md) · [選定方法](../guide.md)", ""]
        for r in sorted(subset,key=rank,reverse=True):
            detail += ["## "+r["id"], "",link(r,'../'), "",r["why"], "",f"{r['status']} · {r['checked']} · {r['_rank']}/42 · 内訳 "+' / '.join(map(str,r['scores'])), ""]
            for other,why in edges[r["id"]].items():
                z = by_id[other]
                detail.append(f"- {why} → [{other} {z['title']}]({z['topic']}.md#{other.lower()})")
            detail.append("")
        save(f"topics/{name}.md",detail)
    save("brief.md", lines+["","[全件と出典](README.md) · [選定方法](guide.md)"])
    for r in rows:
        r.pop('_rank')

if args.build or args.check:
    publish()
    index = root / "README.md"
    links = "\n".join(f"- [{r['id']}　{r['title']}]({r['report']}) · {r['task']} · {r['status']}" for r in rows)
    doc = "# 外部調査レポート集\n\n[今読む3件と分野別の関連図](brief.md)\n\n各タイトルから調査本文に進めます。下部は検索用の要約です。\n\n[管理手順](guide.md) · [執筆テンプレート](report-template.md) · [AI用データ](records.json) · [タスク](../TASKS.md)\n\n再確認目安は工房向けの提案日です。企画の採否は未定です。\n\n" + links + "\n\n" + "\n".join(map(render, rows))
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

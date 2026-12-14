"""Local, project-scoped retrieval. No prompt storage or network I/O."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FAIL = "首次失败先暂停重复操作，比较当前条件与历史记录，取得新证据再试。"


def lookup(query, root=ROOT, failure=False, demo=False):
    query = query.casefold()
    lines = []
    if failure or any(w in query for w in ("失败", "报错", "又错", "failed")):
        lines.append(FAIL)
    catalog = root / ("examples" if demo else "private") / "cards.json"
    if not demo and Path(__file__).resolve().parent.name == "AI-Wiki-Kit-2.2":
        catalog = root / "AI-Wiki-Kit-2.2/cards.json"
    if catalog.is_file() and catalog.resolve().is_relative_to(root):
        matches = []
        for card in json.loads(catalog.read_text(encoding="utf-8")):
            if card["status"] not in ("working", "verified", "needs_review"):
                continue
            score = sum(1 for k in set(card["keywords"]) if k and k.casefold() in query)
            path = (root / card["source"]).resolve()
            if score and path.is_relative_to(root) and path.is_file() and path.suffix == ".md":
                matches.append((score, str(path.relative_to(root)), card["status"]))
        for _, name, status in sorted(matches, reverse=True)[:3]:
            lines.append(f"候选资料 [{status}] {name}，核对范围和最近更正后再用。")
    if not lines or lines == [FAIL]:
        lines.append("没有直接命中，先查本项目索引和近期交接。")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("query", nargs="?", default="")
    parser.add_argument("--failure", action="store_true")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--hook", action="store_true")
    args = parser.parse_args()
    if not args.hook:
        print(lookup(args.query, failure=args.failure, demo=args.demo))
        return
    event = json.load(sys.stdin)
    cwd = Path(event.get("cwd") or ".")
    if event.get("hook_event_name") != "UserPromptSubmit" or not cwd.is_absolute():
        return
    if not cwd.resolve().is_relative_to(ROOT):
        return
    hint = lookup(event.get("prompt", "")[-3000:])
    if "候选资料" in hint or FAIL in hint:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit", "additionalContext": hint
        }}, ensure_ascii=False))


if __name__ == "__main__":
    main()

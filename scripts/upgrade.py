"""AI Wiki Kit 2.2. Add one isolated directory and a rule pointer."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

KIT = Path(__file__).resolve().parents[1]
NAME = "AI-Wiki-Kit-2.2"
MARK = "## AI Wiki Kit 2.2.0"
PATCH = (f"\n\n{MARK}\n在已有规则与授权范围内，接续任务、询问历史和首次失败时，"
         f"先读 [{NAME}/入口.md]({NAME}/入口.md)。遇到冲突保留原规则。\n").encode()


def read_rules(p):
    if p.is_symlink() or (p.exists() and (not p.is_file() or p.stat().st_nlink > 1)):
        raise ValueError("规则文件类型异常，停止")
    if not p.exists():
        return None
    data = p.read_bytes()
    data.decode("utf-8")
    if b"\0" in data:
        raise ValueError("规则文件不是普通文本")
    return data


def payload():
    files = {p.name: p.read_bytes() for p in (KIT / "templates").glob("*.md")}
    files["recall.py"] = (KIT / "scripts/recall.py").read_bytes()
    files["入口.md"] = (KIT / "docs/入口.md").read_bytes()
    files["cards.json"] = b"[]\n"
    files[".gitignore"] = b"cards.json\n"
    return files


def verify(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("工具目录异常")
    for name, expected in payload().items():
        p = folder / name
        if p.is_symlink() or not p.is_file():
            raise ValueError("需要核查文件 " + name)
        if name == "cards.json":
            if not isinstance(json.loads(p.read_text(encoding="utf-8")), list):
                raise ValueError("清单应为数组")
        elif p.read_bytes() != expected:
            raise ValueError("发现本地改动，保留并停止 " + name)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def upgrade(root, mode="preview", backup=None):
    if root.is_symlink():
        raise ValueError("请使用实际目录")
    root = root.resolve(strict=True)
    if not root.is_dir() or root in (KIT, Path.home(), Path(root.anchor)) or KIT in root.parents or root in KIT.parents:
        raise ValueError("请选择独立的 Wiki 目录，工具源码放在库外")
    agent, folder = root / "AGENTS.md", root / NAME
    old = read_rules(agent)
    original = old or b""
    if mode == "rollback":
        backup = backup.resolve(strict=True)
        if any((backup / x).is_symlink() for x in ("AGENTS.before", "manifest.json")):
            raise ValueError("备份文件不能是链接")
        if backup.parent != root.parent or not backup.name.startswith(".wiki-backup-"):
            raise ValueError("备份位置不匹配")
        info = json.loads((backup / "manifest.json").read_text(encoding="utf-8"))
        before = (backup / "AGENTS.before").read_bytes()
        if (info["root"] != str(root) or digest(before) != info["sha256"]
                or old != before + PATCH or (not info["existed"] and before)):
            raise ValueError("备份或规则已变化，请保留现场并人工核对")
        verify(folder)
        saved = backup / NAME
        if saved.exists() or saved.is_symlink():
            raise ValueError("已有回滚副本")
        folder.rename(saved)
        try:
            if read_rules(agent) != old:
                raise ValueError("并发修改，停止")
            if info["existed"]:
                restore = backup / "restore.tmp"
                with restore.open("xb") as f:
                    f.write(before)
                shutil.copystat(backup / "AGENTS.before", restore)
                os.replace(restore, agent)
            else:
                agent.unlink()
        except Exception:
            saved.rename(folder)
            raise
        print("已恢复原规则，工具目录与新增清单保留在", saved)
        return
    if folder.exists() or folder.is_symlink() or MARK.encode() in original:
        verify(folder)
        if PATCH not in original:
            raise ValueError("已有同名目录或入口不完整，请人工核对")
        print("2.2 入口和工具已存在，未重复写入")
        return
    if mode == "check":
        raise ValueError("尚未安装")
    files = payload()
    print("目标", root, "追加规则入口并新建", NAME, sorted(files))
    if mode != "apply":
        print("只读预览", PATCH.decode())
        return
    backup = Path(tempfile.mkdtemp(prefix=".wiki-backup-", dir=root.parent))
    print("库外改前快照", backup)
    copy = backup / "AGENTS.before"
    copy.write_bytes(original)
    if old is not None:
        shutil.copystat(agent, copy)
    if copy.read_bytes() != original:
        raise ValueError("备份验证失败")
    (backup / "manifest.json").write_text(json.dumps(dict(
        root=str(root), existed=old is not None, sha256=digest(original))), encoding="utf-8")
    stage = backup / "stage"
    stage.mkdir()
    for name, data in files.items():
        (stage / name).write_bytes(data)
    verify(stage)
    if read_rules(agent) != old or folder.exists() or folder.is_symlink():
        raise ValueError("目标已变化")
    folder.mkdir()
    try:
        for p in stage.iterdir():
            p.rename(folder / p.name)
        verify(folder)
        if read_rules(agent) != old:
            raise ValueError("规则已变化")
        with agent.open("xb" if old is None else "ab") as f:
            f.write(PATCH)
    except Exception:
        folder.rename(backup / "incomplete")
        raise
    if read_rules(agent) != original + PATCH:
        raise ValueError("写后核对失败，保留快照并人工核查")
    print("已完成，原笔记与索引未改动")
    return backup


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("target", type=Path)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--apply", action="store_true")
    actions.add_argument("--check", action="store_true")
    actions.add_argument("--rollback", type=Path)
    args = parser.parse_args()
    mode = "rollback" if args.rollback else "apply" if args.apply else "check" if args.check else "preview"
    try:
        upgrade(args.target, mode, args.rollback)
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))

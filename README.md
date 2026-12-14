# AI Wiki Kit

> 摘要：用 Markdown 保存经验，让 AI 在重试前找到上次的证据。
> 状态：在用　｜　维护：人工

“上个月导出报表也遇到过乱码，当时怎么解决的？”

这个工具包把工作记录、资料索引和失败回查放在同一个目录里。可以只用 Markdown，也可以让支持本地命令的 AI 按关键词定位相关页面。脚本仅使用 Python 3.9+ 标准库。

## 一分钟试用

下载仓库并在根目录运行以下命令。示例完全虚构，运行时无需 API 密钥。

```bash
python3 scripts/recall.py --demo "月报导出又失败了"
python3 scripts/test_recall.py
python3 scripts/wiki体检.py
```

第一条命令会提醒你暂停重复操作，并指向[导出复盘](examples/导出复盘.md)。打开它可以看到当时的样本、验证方法和失效条件。换个问题试试，未命中会回到[索引](00-首页/索引.md)。

## 接入自己的项目

- **新库** · 下载源码到独立的私有目录。让助手先读 [AGENTS.md](AGENTS.md)，再按索引找到相关材料。
- **已有库** · 按[原位升级指南](UPGRADE.md)合并规则。先在副本验证，保留原有索引、笔记与权限。
- **经验检索** · 在私有副本内把 [cards.json](examples/cards.json) 复制到 `private/cards.json`，改成你自己的关键词和相对路径。每个项目独立维护。去掉 `--demo` 后仅读取本库私有清单。
- **首次失败** · 运行 `python3 scripts/recall.py --failure "导出"`。核实目标、日期与近期更正，确认有什么变化再试。

状态可用 verified、working、needs_review 和 deprecated。检索最多返回三条匹配的 Markdown 路径，排除过期、缺失和越界文件。候选路径只作定位。真实结论仍需核对原始证据。

## 可选的 Codex 提示

将以下配置合并到受信任项目的 `.codex/hooks.json`，将占位路径替换成该私有副本的绝对路径，审核后再启用。只在本库或子目录提交提示时匹配。工具报错后需由助手按规则执行失败回查。

```json
{
  "hooks": {
    "UserPromptSubmit": [{
      "hooks": [{
        "type": "command",
        "command": "python3 -I \"/absolute/path/to/wiki/scripts/recall.py\" --hook",
        "timeout": 3
      }]
    }]
  }
}
```

脚本本身不联网、不记录提示词。命中后文件名会进入 AI 上下文。只在适合交给该助手的项目内使用。文件名也应脱敏。忽略规则不能代替文件权限，公开仓库不存放真实日志、客户资料、口令或内部地址。

## 维护

用[经验卡](templates/经验卡.md)记录条件与证据，用[会议模板](03-工作记录/会议记录模板.md)区分结论和待办。登记变更前可运行以下预览。确认后追加 `--apply` 才会写入索引和日志。

```bash
python3 scripts/wiki收尾.py --title "导出复核" --type 内容新增 --result 成功 --what "记录验证条件" --group 工作记录 --files "examples/导出复盘.md" --ai assistant --basis "示例演练"
```

[更新记录](CHANGELOG.md) · [MIT License](LICENSE)

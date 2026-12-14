# 个人项目与长期记忆

> 摘要：用可维护的关键词清单让不同窗口定位同一份经验。
> 状态：在用　｜　维护：人工

[返回首页](../README.md) · [第一次使用](start.md) · [开发者指南](developer.md)

## 让一句话找到自己的记录

在新的私有副本中创建 `private/`。把[示例复盘](../examples/导出复盘.md)复制为 `private/report.md`。新建 `private/cards.json`，填入下面的数组。如果已经有清单，先备份，再追加其中的对象。

```json
[
  {
    "title": "月报导出校验",
    "keywords": ["月报", "报表", "乱码", "表格打开全是问号"],
    "source": "private/report.md",
    "status": "working"
  }
]
```

在根目录运行以下命令。

```bash
python3 scripts/recall.py "表格打开全是问号"
python3 scripts/recall.py --failure "报表"
```

两次都应看到 `private/report.md`。第二次还应出现停止重复操作的提示。把状态改成 deprecated 后再试，候选应消失。演示结束后还原，或用实际获准保存的经验替换。

## 维护时最容易漏掉的三件事

- **已记录却找不到。** 普通索引给人和助手阅读，脚本只查 JSON 关键词。把你实际问过的说法加进 keywords。文件改名后同步更新 source。
- **找到的经验过期了。** 给旧卡标 deprecated，另建新卡记录改变的条件。working 表示暂时可用，verified 表示已有验证，needs_review 仍会返回，必须核实后使用。
- **多个项目都叫“报表”。** 各自在独立副本运行。要迁移经验，先抽象成验证步骤，再用新项目的样本重测。不要把旧项目的参数和授权复制过去。

需要随输入自动提示时看 [[developer]]。不写脚本的问答方式见 [[start]]。

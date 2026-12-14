# 开发者指南

> 摘要：核对检索算法、Hook 输入输出和回归测试。
> 状态：在用　｜　维护：人工

[返回首页](../README.md) · [源码](../scripts/recall.py) · [测试](../scripts/test_recall.py)

## 一次查询做了什么

1. 脚本以自身上两级目录作为项目根目录。默认读取 `private/cards.json`，命令行选项 `--demo` 切换到 `examples/cards.json`。
2. 逐条检查状态。允许 verified、working 和 needs_review，忽略其他状态。日期不会自动改变状态。
3. 将查询与关键词做大小写归一，用子串匹配计分。同一个关键词重复出现不加分。标题和正文不参与匹配。
4. 校验路径，保留解析后仍在项目内、存在且以 .md 结尾的文件。按匹配数降序取前三条。同一路径若登记多次，可能重复返回。
5. 普通命令行输出路径与状态。传入 --failure 或命中“失败”“报错”“又错”“failed”时增加重试提醒。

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

处理器只响应 `UserPromptSubmit`，要求 cwd 为项目内的绝对路径，使用输入的末尾 3000 个字符。未命中且无失败提醒时不输出。命中后返回 `hookSpecificOutput.additionalContext`，后续是否读原页由助手和授权决定。

## 本地验证

在仓库根目录运行。示例使用 macOS 或 Linux 的 shell。

```bash
python3 scripts/test_recall.py
python3 scripts/recall.py --demo "月报导出又失败了"
python3 scripts/recall.py --demo "采购预算"
python3 scripts/wiki体检.py
```

第一条检查演示结果、越界与缺失文件、Hook 的目录限制。后两次检索应分别出现复盘路径和无命中提示。体检检查索引和链接，不能验证事实真伪。检查完成后，按 [[team]] 中的步骤试跑一次交接。

## 接其他工具

具备本地执行权限的助手可用参数数组调用脚本，设置工作目录并读取标准输出。避免把用户原文拼进 shell 命令。只有文件读取能力的助手可从索引手动定位。扩展匹配算法时，保留目录和状态过滤，补充同义词误命中、旧版本和目录越界用例。

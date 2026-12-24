# 独立试做记录

2026-12-23，OpenAI Codex CLI 新建临时会话。启动信息标识为 model: gpt-6.3-astra。单轮试做，未读历史记忆，禁用联网搜索与子代理。工作目录为另建 Git 仓库，只提供 instruction.md 和 environment/project/ 内的起始文件，使用已安装的 Python、pytest 与 Ruff。未给参考补丁、裁判和隐藏测试。试做完成后另行打分，未根据评分调整回答。

- prompt.txt 是任务提示。输入文件清单见 SHA256SUMS 中的题面与起始工程。
- output.txt 是 CLI 导出的最终回答原文。answer.patch 是试做后现场导出的 Git 差异，保留工作区行尾差异，所以部分文件显示为整段更换。
- report.json 为实际机器评分，与 evidence/trial/report.json 对应。试做者自测 12 项为 5 项公开和 7 项新增。独立复评另有 31 项隐藏检查。7 项新增在原版中 5 条断言失败，2 条通过，负对照符合预期。
- 用 python judge.py trial 复跑已存补丁，无需调用模型。比较 runs/trial/report.json 的 points、blockers、actual 和各组失败列表即可。时间戳、耗时、内存地址和平台换行可能不同。单次满分不能推断模型总体通过率。

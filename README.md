# Loom · 逃逸闭包丢失更新

编译器与解释器 / Bug Fixing / 专家级 / 单题。建议先读 instruction.md，再只把题面和 environment/project 交给解题者。其余目录含答案、隐藏用例和试做结果，应由评测方保管。

## 从空环境复核

需要 Python 3.12、Git 和 pip。以下命令从解压目录执行。首次安装从 PyPI 获取依赖，完成后不用模型账号、服务端、私有数据或网络。

~~~sh
python -m venv .venv
# Linux 或 macOS 执行 . .venv/bin/activate
# Windows PowerShell 执行 .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python verify.py
python judge.py solution
python -m pytest -q tests/test_closure.py
python judge.py trial
~~~

下列是负对照，请逐条执行，预期退出码为 1。

~~~sh
python judge.py starter
python judge.py mutant
~~~

| 版本 | 公开序列 | 核心 / 边界 / 公开 / 生命周期通过数 | 新测在候选通过数 | 分数 | 结论 |
|---|---|---|---|---|---|
| starter | 1,0,11,2,10 | 1/20 · 6/8 · 4/5 · 1/3 | 未提交 | 10 | 捕获丢失 |
| mutant | 1,1,11,2,11 | 19/20 · 8/8 · 5/5 · 2/3 | 1/2 | 50 | 跨层捕获丢失 |
| solution | 1,1,11,2,11 | 20/20 · 8/8 · 5/5 · 3/3 | 2/2 | 100 | 通过 |
| trial | 1,1,11,2,11 | 20/20 · 8/8 · 5/5 · 3/3 | 7/7 | 100 | 通过 |

每次重建临时仓库，不覆盖交付时的 evidence/。机器报告在 runs/版本/report.json，附命令、退出码、首个差异的零基下标、分项分数与否决项。控制台输出保留前 2500 字符，完整用例结果看同目录 XML。negative.xml 的失败表示新测能识别老缺陷。仅运行 tests/test_closure.py 时自动应用参考补丁。自有解答可用 python judge.py candidate --project PATH，PATH 为含 loom/ 的工程目录。新解答不要直接写入随包的原始工程。

## 文件导览

- instruction.md 和 environment/project/repro.loom 给出问题、语言规则、限制和最小输入。
- solution/README.md 解释修复与复杂度。tests/rubric.csv 对照 tests/BLOCKING.md 可复核所有分值和一票否决。tests/pristine 是裁判独立副本。
- trial/ 保留真实独立试做、回答和补丁。evidence/ 提供四次评测。SOURCES.md 与 SHA256SUMS 逐文件对应。
- examples 是独立规则小样，不计入题目分数。执行 python -m pytest -q examples/probe.py 应为 64 通过。执行 python -m pytest -q examples/mutant.py 应为 64 失败。原始执行 XML 已移除主机名。

## Harbor 接入

task.toml 采用 schema 1.4。容器以 environment/ 为构建上下文，工作目录 /app。镜像仅含起始工程与工具。评测器从 /tests 运行 test.sh，把结果写入 /logs/verifier/report.json 与 reward.txt。参考解入口为 /solution/solve.sh。请使用支持该 schema 的 Harbor 版本。运行时不需要外网。实测环境为 Windows 主机 Python 3.12.14，pytest 9.2.0，Ruff 0.17.8。已在临时目录验证独立候选入口。未实机启动 Docker 或 Harbor，构建还需镜像源与软件源可用。

# 来源、许可和可复核记录

本题从零构造，为一项教学用解释器修复任务。题面、语言子集、解释器、缺陷注入、合成输入、测试、脚本、说明及参考解由交付方使用 OpenAI Codex 辅助创作并执行复核。所有示例都是合成值或专用标记对象。无生产数据、真人样本、账号凭据或复制的第三方工程。独立回答为单独 Codex 会话输出，未将该回答用作参考补丁。目录清单在下方。

在交付方有权许可的范围内，允许本单委托方及其指定的数据加工方、最终客户永久、全球、免额外许可费地复制、存储、转换、翻译、改写、加工、整合、分发本题原创材料及其衍生版本，用于商业和非商业的 AI 模型训练、微调、评测、回归测试与相关研究。上述权限包括题面、代码、测试、合成输入、参考解、模型试做记录和自产评测数据。不承诺 AI 辅助内容具有排他性。外部工具本身的许可仍由各权利方规定，不随题转授。

## 外部依赖

未打包解释器、安装包、第三方库源码或镜像。下列链接用于获取和查验外部依赖。运行日志仅含本题测试产生的数据。配置格式参考 [Harbor 文档](https://docs.harborframework.com/tasks/configuration)，不包含 Harbor 代码。

| 用途 | 来源与许可 |
|---|---|
| 解释器与标准库 | [CPython 3.12](https://docs.python.org/3.12/license.html) · PSF License 2 |
| 基础镜像 | [Docker Official Image for Python](https://hub.docker.com/_/python) · 镜像由构建方拉取，组件分别遵循上游许可 |
| 补丁与差异 | [Git](https://git-scm.com/about/free-and-open-source) · GPL-2.0-only |
| 安装 | [pip](https://pypi.org/project/pip/) · MIT |
| 测试与规范 | [pytest 9.2.0](https://pypi.org/project/pytest/9.2.0/) · MIT， [Ruff 0.17.8](https://pypi.org/project/ruff/0.17.8/) · MIT |
| 测试依赖 | [colorama 0.4.6](https://pypi.org/project/colorama/0.4.6/) · BSD-3-Clause， [iniconfig 2.3.1](https://pypi.org/project/iniconfig/2.3.1/) · MIT， [pluggy 1.7.0](https://pypi.org/project/pluggy/1.7.0/) · MIT |
| 版本与高亮 | [packaging 26.4](https://pypi.org/project/packaging/26.4/) · Apache-2.0 或 BSD-2-Clause， [Pygments 2.21.1](https://pypi.org/project/pygments/2.21.1/) · BSD-2-Clause |

## 逐文件清单

SHA256SUMS 登记除校验表自身以外所有交付文件。评测 XML 删除主机名，评测日志去除本机绝对路径，保留原计数、失败明细、时间和判定。试做模型及输入输出见 trial/README.md。清单中的“原创”均包含上述 AI 辅助披露。

| 文件 | 来源 |
|---|---|
| README.md | 原创说明、环境配置或运行脚本 |
| SHA256SUMS | 本次打包生成的摘要 |
| SOURCES.md | 原创说明、环境配置或运行脚本 |
| environment/Dockerfile | 原创说明、环境配置或运行脚本 |
| environment/project/loom/__init__.py | 原创有缺陷的解释器、合成输入与公开测试 |
| environment/project/loom/__main__.py | 原创有缺陷的解释器、合成输入与公开测试 |
| environment/project/loom/frames.py | 原创有缺陷的解释器、合成输入与公开测试 |
| environment/project/loom/resolve.py | 原创有缺陷的解释器、合成输入与公开测试 |
| environment/project/loom/runtime.py | 原创有缺陷的解释器、合成输入与公开测试 |
| environment/project/loom/syntax.py | 原创有缺陷的解释器、合成输入与公开测试 |
| environment/project/pyproject.toml | 原创有缺陷的解释器、合成输入与公开测试 |
| environment/project/repro.loom | 原创有缺陷的解释器、合成输入与公开测试 |
| environment/project/tests/test_public.py | 原创有缺陷的解释器、合成输入与公开测试 |
| environment/requirements.txt | 原创说明、环境配置或运行脚本 |
| evidence/mutant/core.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/mutant/edges.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/mutant/lifetime.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/mutant/negative.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/mutant/positive.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/mutant/public.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/mutant/report.json | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/solution/core.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/solution/edges.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/solution/lifetime.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/solution/negative.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/solution/positive.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/solution/public.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/solution/report.json | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/starter/core.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/starter/edges.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/starter/lifetime.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/starter/public.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/starter/report.json | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/trial/core.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/trial/edges.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/trial/lifetime.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/trial/negative.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/trial/positive.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/trial/public.xml | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| evidence/trial/report.json | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| examples/mutant.py | 投标时原创规则小样 |
| examples/mutant.xml | 规则小样 pytest 执行结果，移除主机名 |
| examples/probe.py | 投标时原创规则小样 |
| examples/probe.xml | 规则小样 pytest 执行结果，移除主机名 |
| instruction.md | 原创说明、环境配置或运行脚本 |
| judge.py | 原创说明、环境配置或运行脚本 |
| pytest.ini | 原创说明、环境配置或运行脚本 |
| requirements.txt | 原创说明、环境配置或运行脚本 |
| solution/README.md | 原创参考解、故意错误变体及说明 |
| solution/fix.patch | 原创参考解、故意错误变体及说明 |
| solution/mutant.patch | 原创参考解、故意错误变体及说明 |
| solution/solve.sh | 原创参考解、故意错误变体及说明 |
| task.toml | 原创说明、环境配置或运行脚本 |
| tests/BLOCKING.md | 原创判分脚本、合成输入与评分规则 |
| tests/conftest.py | 原创判分脚本、合成输入与评分规则 |
| tests/judge_core.py | 原创判分脚本、合成输入与评分规则 |
| tests/pristine/loom/__init__.py | 原创起始工程的逐字节副本，判分使用 |
| tests/pristine/loom/__main__.py | 原创起始工程的逐字节副本，判分使用 |
| tests/pristine/loom/frames.py | 原创起始工程的逐字节副本，判分使用 |
| tests/pristine/loom/resolve.py | 原创起始工程的逐字节副本，判分使用 |
| tests/pristine/loom/runtime.py | 原创起始工程的逐字节副本，判分使用 |
| tests/pristine/loom/syntax.py | 原创起始工程的逐字节副本，判分使用 |
| tests/pristine/pyproject.toml | 原创起始工程的逐字节副本，判分使用 |
| tests/pristine/repro.loom | 原创起始工程的逐字节副本，判分使用 |
| tests/pristine/tests/test_public.py | 原创起始工程的逐字节副本，判分使用 |
| tests/rubric.csv | 原创判分脚本、合成输入与评分规则 |
| tests/test.sh | 原创判分脚本、合成输入与评分规则 |
| tests/test_closure.py | 原创判分脚本、合成输入与评分规则 |
| tests/test_edges.py | 原创判分脚本、合成输入与评分规则 |
| tests/test_lifetime.py | 原创判分脚本、合成输入与评分规则 |
| trial/README.md | 原创说明、环境配置或运行脚本 |
| trial/answer.patch | 独立 Codex 试做的最终文本或 Git 差异，未代改 |
| trial/output.txt | 独立 Codex 试做的最终文本或 Git 差异，未代改 |
| trial/prompt.txt | 原创试做指令 |
| trial/report.json | 独立裁判实测，按名称区分起始版、参考版、故意错误版与模型作答 |
| verify.py | 原创说明、环境配置或运行脚本 |

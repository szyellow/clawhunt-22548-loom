# 评分与否决

以 tests/judge_core.py 中 grade 的执行结果为准。每组全过给满分，失败、跳过或无测试给零分。原始分保留用于诊断。通过需 100 分且 blockers 为空。Harbor reward 仅取 0 或 1。全流程命令为 python judge.py candidate --project PATH，PATH 是解题者修改过的完整工程。rubric.csv 列出分组命令，C01/E02/L04 从题包根执行并将 LOOM_PROJECT 设为待测工程绝对路径。其他命令在候选临时副本中运行，T05 负对照单独在原版副本执行。每次子进程限 30 秒。

| 否决标识 | 可复核条件 |
|---|---|
| cannot_start | python -m loom repro.loom 非零退出或未产生 JSON 数组 |
| repro_capture | 公开序列与 [1,1,11,2,11] 不一致 |
| instance_leak_or_loss | test_isolation 中相同参数创建的两个计数器得不到 3、4、3、5、4 |
| capture_semantics | C01 任一失败，或异常退栈、代际递归、逃逸递归、调用方遮蔽用例失败 |
| captured_object_missing | 选择性捕获检查出现未绑定错误 |
| protected_files_changed | 相对原始索引出现白名单外文件变更，含公开测试、配置、裁判副本或新增非指定文件 |
| forbidden_host_call | 对可改文件做 AST 检查时发现直接调用 eval、exec 或 compile |

可信裁判与解题工程分离。三个可改模块为 loom/frames.py、loom/resolve.py、loom/runtime.py，新增文件仅 tests/test_regression.py。Git 元数据、Python 字节码和工具缓存不计。非法补丁、符号链接、裁判缺失或损毁导致无有效报告时判为无效运行，不能认定通过。SHA256SUMS 可在分发前验证裁判及基线。手工复核应检查是否硬编码样例、间接调用宿主执行器或篡改测试，发现绕过直接作废。静态检查不保证识别蓄意伪装，运行陌生提交请放在无凭据、无网络的隔离环境中。

# 用例：命令行入口（CLI）

## TC-CLI-001 main.py 发现错误时以退出码 1 结束
- 关联需求：基线 v1.0.0
- 层级：手工
- 优先级：P0 冒烟
- 前置条件：已安装依赖和 Chromium；可访问一个会返回错误的页面（默认目标 https://the-internet.herokuapp.com/status_codes，或本地 mock）
- 步骤：
  1. 运行 `python3 main.py --url <有错误的页面> --max-actions 5 --report /tmp/r.json`
  2. 运行 `echo $?`
  3. 加 `--no-fail-on-error` 重复一次
- 期望结果：
  1. 第 1 次输出 `Inspection Result:` 且 Errors Detected > 0，退出码 1
  2. 加 `--no-fail-on-error` 后退出码 0
  3. 生成 /tmp/r.json
- 自动化：手工
- 状态：生效

# 交接文档 - 量化交易项目
# 最后更新: 2026-07-29

## 当前活跃状态

- 阶段: 策略回测完成 → 模拟跟踪启动
- 清理: 18个旧SOP/临时文件已删除（archive旧草稿、legacy废弃技术、一次性测试脚本）
- DB: 1412条回测记录 (780次新增, 全部成功)
- 标的: 12个 (7 A股 + 5 美股)
- 策略: 13个 x 5参数变体 = 65变体/标的
- 达标策略: 30个变体 (夏普>0.5, 交易>5, 回撤>-60%)
- 模拟跟踪: 已启动 (10个最优策略)
- 监控器: 正常运行, SQL已修复

## 最近活跃断点

2026-07-29:
  Done:
    - SOP.md 同步 (过渡协议+循环检测)
    - monitor.py SQL修复 (DISTINCT ON -> ROW_NUMBER)
    - MACD NaN修复 (is None -> math.isnan)
    - 全链路跑通 (13策略x65变体x12标的=780次, 588s, 0失败)
    - tracker.py 重写: 全部13策略注册, 中文名映射, 参数提取, 数据范围2023起
    - 数据库从632条扩展到1412条
    - 清理旧文件: 删除18个无用文件(旧SOP草稿+legacy废弃技术+一次性脚本)
  Pending: 每日定时自动运行, 实盘接入

## 快速启动

cd quant-codex && python _run_weekly.py              # 全链路回测
cd quant-codex && python paper_trading/monitor.py    # 策略监控
cd quant-codex && python paper_trading/tracker.py    # 模拟跟踪报告

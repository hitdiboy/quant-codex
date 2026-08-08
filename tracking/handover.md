# 交接文档 — 量化交易项目
# 最后更新: 2026-08-08

## 当前活跃状态

- 阶段: 龙首阴v35开发完成（板块轮动+MACD/KDJ+动态加仓）
- 策略版本: v35（板块轮动过滤增强、MACD/KDJ双重过滤、五档动态仓位）
- 板块限定: 创业板300 + 中小板002 + 科创板688
- 数据缓存: 5116只A股parquet（data/cache/）
- 策略池: 34个基础 + 1个自定义龙首阴（v35）

## 最近活跃断点

2026-08-08:
  Done:
    - 龙首阴v35：三方向优化一次性实现
      - 板块轮动增强：各板块独立指数（399006/399005/000688），条件加强为收盘>MA20且MA5>MA20
      - MACD/KDJ辅助确认：DIF>DEA+MACD柱>0 + K>D+K>20
      - 动态加仓优化：五档仓位（85/70/55/40分档），按信号评分动态分配
    - 快速扫描测试完成（纯numpy，35秒扫2337只）
    - 入口信号过滤对比：
      * 创业板：798→288（-64%弱信号）
      * 科创板：30→151（科创板参数调整后放宽）
      * 中小板：495→312（-37%）
  Pending:
    - 入场后表现跟踪（快速统计入场后N天内涨幅/胜率）
    - 全量回测跑完整绩效指标（当前回测引擎太慢，需优化）
    - 更多自定义策略加入策略池
    - 每日定时自动化流水线

## 快速启动

cd C:\Users\Administrator\Codex-Workspace\quant-codex
python -c "from strategies.custom.strategy_001_dragon_first_yin import DragonFirstYin; print('v35 OK:', DragonFirstYin.description)"
python _scan_fast.py        # 快速信号扫描（纯numpy）
python full_dragon.py       # 龙首阴全量回测（较慢）

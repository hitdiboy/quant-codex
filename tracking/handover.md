# 交接文档 — 量化交易项目
# 最后更新: 2026-08-07

## 当前活跃状态

- 阶段: 龙首阴监控已接入腾讯实时行情
- 实时数据源: 腾讯行情API（qt.gtimg.cn），替代不可用的东财push接口
- 监控模式: --realtime 每30分钟盘中自动更新，15:05收盘最终更新
- 定时任务: 
  - "龙首阴盘中跟踪" 每日9:30启动/每30分重复/持续6小时
  - "龙首阴实时跟踪" 每日15:05收盘更新
- 持仓状态: 49只持仓实时跟踪，2已平仓（硬止损-8%）
- 数据缓存: data/cache/ + data/cache/cn/ 双目录兼容
- 策略版本: v14（移动止损版），板块限定(300+002+688)
- 策略池: 34个基础 + 1个自定义龙首阴

## 最近活跃断点

2026-08-07:
  Done:
    - 创建腾讯实时行情接口 data/fetch/tencent_realtime.py
    - 重写 dragon_monitor.py，新增 --realtime 模式
    - 设置 Windows 定时任务（盘中+收盘自动更新）
    - 修复读取双缓存目录兼容性
  Pending:
    - 龙首阴策略持续迭代优化
    - 入场质量提升（加确认条件，缩量企稳才入场）
    - 板块差异化处理
    - 更多自定义策略加入策略池
    - _run_weekly.py 全链路定时执行

## 快速启动

cd C:\Users\Administrator\Codex-Workspace\quant-codex
python paper_trading/dragon_monitor.py --realtime    # 实时更新持仓
python paper_trading/dragon_monitor.py --scan         # 扫描新信号
python paper_trading/dragon_monitor.py --track        # 缓存数据跟踪
python full_dragon.py                                 # 龙首阴全量回测
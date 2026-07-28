# 标的配置
#
# 按市场分类，每个条目：代码、名称、交易所、是否活跃
# 后续从配置文件中加载，此处先写死样板

# 沪深300成分股样板（仅示例，完整列表需从AKShare加载）
A_SHARES_SAMPLE = [
    {"code": "000300", "name": "沪深300", "exchange": "SZ", "type": "index"},
    {"code": "600519", "name": "贵州茅台", "exchange": "SH", "type": "stock"},
    {"code": "000858", "name": "五粮液", "exchange": "SZ", "type": "stock"},
]

# A股主要指数
A_INDICES = {
    "000300": "沪深300",
    "000001": "上证指数",
    "399001": "深证成指",
    "399006": "创业板指",
}

# ETF样板
A_ETF_SAMPLE = [
    {"code": "510300", "name": "沪深300ETF", "exchange": "SH"},
    {"code": "510050", "name": "上证50ETF", "exchange": "SH"},
    {"code": "159915", "name": "创业板ETF", "exchange": "SZ"},
]

# 港股
HK_INDICES = {
    "HSI": "恒生指数",
    "HSTECH": "恒生科技指数",
}

# 美股
US_INDICES = {
    "SPY": "S&P 500 ETF",
    "QQQ": "NASDAQ 100 ETF",
}

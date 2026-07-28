import pandas as pd
from strategies._base import BaseStrategy


class MLSelection(BaseStrategy):
    name = "ML选股"
    description = "LightGBM预测收益，正值买入负值卖出"

    model = None
    lookback = 60

    def init(self):
        self.pred = None

    def next(self):
        if len(self.data) < self.lookback:
            return

        df = pd.DataFrame({
            "Close": self.data.Close[-self.lookback:],
            "High": self.data.High[-self.lookback:],
            "Low": self.data.Low[-self.lookback:],
            "Volume": self.data.Volume[-self.lookback:],
        })
        from data.factors.pipeline import prepare, predict
        features = prepare(df)
        if len(features) == 0:
            return
        pred = predict(self.model, features.iloc[-1:]).iloc[0]

        if pred > 0 and not self.position:
            self.buy()
        elif pred < 0 and self.position:
            self.sell()

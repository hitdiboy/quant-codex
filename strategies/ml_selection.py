import pandas as pd
from strategies._base import BaseStrategy


class MLSelection(BaseStrategy):
    name = "ML选股"
    description = "LightGBM预测收益，正值买入负值卖出"

    model = None
    lookback = 60

    def init(self):
        from data.factors.pipeline import prepare, predict as _predict
        _df = pd.DataFrame({
            "Close": self.data.Close,
            "High": self.data.High,
            "Low": self.data.Low,
            "Volume": self.data.Volume,
        }, index=self.data.index)
        try:
            _features = prepare(_df)
            if len(_features) == 0 or self.model is None:
                self.pred_map = {}
                return
            _preds = _predict(self.model, _features)
            self.pred_map = dict(zip(_features.index, _preds))
        except Exception:
            self.pred_map = {}

    def next(self):
        if not self.pred_map:
            return
        pred = self.pred_map.get(self.data.index[-1])
        if pred is None:
            return
        if pred > 0 and not self.position:
            self.buy()
        elif pred < 0 and self.position:
            self.sell()

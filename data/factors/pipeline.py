# ML 因子管道：特征工程 → LightGBM 训练 → 预测

import pandas as pd
import lightgbm as lgb
from data.factors.technical import compute_all

def prepare(data):
    factors = compute_all(data)
    factors = factors.ffill().bfill().dropna()
    return factors

def make_label(data, forward=5):
    fwd = data["Close"].pct_change(forward).shift(-forward)
    return fwd

def train(features, labels, train_ratio=0.7):
    split = int(len(features) * train_ratio)
    X_train, X_test = features.iloc[:split], features.iloc[split:]
    y_train, y_test = labels.iloc[:split], labels.iloc[split:]

    model = lgb.LGBMRegressor(
        n_estimators=200, learning_rate=0.05, max_depth=5,
        num_leaves=31, random_state=42, verbose=-1)
    model.fit(X_train, y_train,
              eval_set=[(X_test, y_test)],
              callbacks=[lgb.early_stopping(10)])

    imp = pd.DataFrame({
        "feature": features.columns,
        "gain": model.booster_.feature_importance(importance_type="gain"),
        "split": model.booster_.feature_importance(importance_type="split"),
    }).sort_values("gain", ascending=False)

    return {"model": model, "importance": imp, "X_test": X_test, "y_test": y_test}

def predict(model, features):
    pred = model.predict(features)
    return pd.Series(pred, index=features.index, name="pred_return")

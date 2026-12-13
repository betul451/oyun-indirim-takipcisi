
from model.xgboost_model import xgboost_egit


def test_xgboost_modeli():
    model = xgboost_egit()

    assert model is not None
    assert hasattr(model, "predict")

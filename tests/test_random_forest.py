
from model.random_forest import random_forest_egit


def test_random_forest_modeli():
    model = random_forest_egit()

    assert model is not None
    assert hasattr(model, "predict")

from model.lojistik_regresyon import lojistik_regresyon_egit


def test_lojistik_regresyon_modeli():
    model = lojistik_regresyon_egit()

    assert model is not None
    assert hasattr(model, "predict")
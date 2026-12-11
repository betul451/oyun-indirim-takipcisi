import pytest
from model.tahmin import tahmin


def test_gecerli_appid():
    onerı, guven = tahmin(1245620)

    assert onerı in ("Al", "Bekle")
    assert isinstance(guven, float)
    assert 0 <= guven <= 1


def test_gecersiz_appid():
    with pytest.raises(ValueError):
        tahmin(-1)
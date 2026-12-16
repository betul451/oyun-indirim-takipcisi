
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from model.veri_hazirlama import (
    OZELLIKLER,
    veri_dosyasini_yukle,
    veriyi_egitim_dogrulama_test_olarak_bol
)


ESIK = 0.60


def tahmin(appid: int) -> tuple[str, float]:
    """
    Oyun için Random Forest ile Al/Bekle önerisi
    ve tahmin olasılığını döndürür.
    """

    veri = veri_dosyasini_yukle()

    oyun = veri[veri["appid"] == appid]

    if oyun.empty:
        raise ValueError(
            f"{appid} appid değerine sahip oyun bulunamadı."
        )

    # Oyunun en güncel kaydını al.
    oyun = oyun.sort_values("tarih").iloc[[-1]]

    (
        X_egitim, X_dogrulama, X_test,
        y_egitim, y_dogrulama, y_test
    ) = veriyi_egitim_dogrulama_test_olarak_bol()

    # Random Forest modelini eğit.
    model = RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_egitim, y_egitim)

    # Bekle (1) olasılığını hesapla.
    olasilik_bekle = model.predict_proba(
        oyun[OZELLIKLER]
    )[0][list(model.classes_).index(1)]

    # 0.60 eşiğine göre karar ver.
    if olasilik_bekle >= ESIK:
        onerilen_karar = "Bekle"
        guven = float(olasilik_bekle)
    else:
        onerilen_karar = "Al"
        guven = float(1 - olasilik_bekle)

    return onerilen_karar, guven


if __name__ == "__main__":
    try:
        karar, guven = tahmin(1245620)

        print("OYUN İNDİRİM TAHMİNİ")
        print("-" * 35)
        print("Öneri:", karar)
        print(f"Tahmin olasılığı: %{guven * 100:.2f}")

    except ValueError as hata:
        print(hata)

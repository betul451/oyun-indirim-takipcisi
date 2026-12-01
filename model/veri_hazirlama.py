
from pathlib import Path

import pandas as pd


OZELLIKLER = [
    "mevcut_fiyat",
    "mevcut_indirim",
    "min_fiyat",
    "max_fiyat",
    "fiyat_orani",
    "ort_indirim",
    "indirim_sayisi",
    "son_indirimden_gecen_gun",
    "ort_indirim_araligi",
    "ay",
    "haftanin_gunu"
]

HEDEF = "hedef_indirim"
TEST_ORANI = 0.20
UFUK = 30


def veriyi_yukle_ve_bol() -> tuple[
    pd.DataFrame, pd.DataFrame, pd.Series, pd.Series
]:
    """Veriyi yükler, tarihe göre sıralar ve 30 günlük boşlukla ayırır."""

    dosya_yolu = (
        Path(__file__).resolve().parents[1]
        / "steam-fiyat"
        / "veri"
        / "ozellikler.csv"
    )

    veri = pd.read_csv(dosya_yolu)

    veri["tarih"] = pd.to_datetime(veri["tarih"])
    veri = veri.sort_values("tarih")

    benzersiz_tarihler = sorted(veri["tarih"].unique())

    bolme_noktasi = int(
        len(benzersiz_tarihler) * (1 - TEST_ORANI)
    )

    test_baslangic_tarihi = pd.Timestamp(
        benzersiz_tarihler[bolme_noktasi]
    )

    egitim_son_tarih = (
        test_baslangic_tarihi - pd.Timedelta(days=UFUK)
    )

    egitim_verisi = veri[
        veri["tarih"] < egitim_son_tarih
    ]

    test_verisi = veri[
        veri["tarih"] >= test_baslangic_tarihi
    ]

    X_egitim = egitim_verisi[OZELLIKLER]
    X_test = test_verisi[OZELLIKLER]

    y_egitim = egitim_verisi[HEDEF]
    y_test = test_verisi[HEDEF]

    return X_egitim, X_test, y_egitim, y_test


if __name__ == "__main__":
    X_egitim, X_test, y_egitim, y_test = (
        veriyi_yukle_ve_bol()
    )

    print("Eğitim özellikleri:", X_egitim.shape)
    print("Test özellikleri:", X_test.shape)
    print("Eğitim hedefleri:", y_egitim.shape)
    print("Test hedefleri:", y_test.shape)
    print("Özellik sayısı:", len(OZELLIKLER))

    print("\nEğitim hedef dağılımı:")
    print(y_egitim.value_counts())

    print("\nTest hedef dağılımı:")
    print(y_test.value_counts())

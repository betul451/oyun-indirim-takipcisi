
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
DOGRULAMA_ORANI = 0.20
UFUK = 30


def veri_dosyasini_yukle() -> pd.DataFrame:
    """Özellik verisini yükler ve tarihe göre sıralar."""

    dosya_yolu = (
        Path(__file__).resolve().parents[1]
        / "steam-fiyat"
        / "veri"
        / "ozellikler.csv"
    )

    veri = pd.read_csv(dosya_yolu)
    veri["tarih"] = pd.to_datetime(veri["tarih"])

    return veri.sort_values("tarih")


def veriyi_yukle_ve_bol() -> tuple[
    pd.DataFrame, pd.DataFrame, pd.Series, pd.Series
]:
    """Veriyi kronolojik olarak eğitim ve test kümelerine ayırır."""

    veri = veri_dosyasini_yukle()

    tarihler = sorted(veri["tarih"].unique())

    bolme_noktasi = int(
        len(tarihler) * (1 - TEST_ORANI)
    )

    test_baslangic = pd.Timestamp(tarihler[bolme_noktasi])
    egitim_son = test_baslangic - pd.Timedelta(days=UFUK)

    egitim = veri[veri["tarih"] < egitim_son]
    test = veri[veri["tarih"] >= test_baslangic]

    return (
        egitim[OZELLIKLER],
        test[OZELLIKLER],
        egitim[HEDEF],
        test[HEDEF]
    )


def veriyi_egitim_dogrulama_test_olarak_bol() -> tuple[
    pd.DataFrame,
    pd.DataFrame,
    pd.DataFrame,
    pd.Series,
    pd.Series,
    pd.Series
]:
    """Veriyi kronolojik olarak eğitim, doğrulama ve test kümelerine ayırır."""

    veri = veri_dosyasini_yukle()

    tarihler = sorted(veri["tarih"].unique())

    # Önce son %20'lik test bölümünü ayır.
    test_noktasi = int(
        len(tarihler) * (1 - TEST_ORANI)
    )

    test_baslangic = pd.Timestamp(tarihler[test_noktasi])

    # Test başlangıcından önce 30 günlük boşluk bırak.
    egitim_dogrulama = veri[
        veri["tarih"] < test_baslangic - pd.Timedelta(days=UFUK)
    ]

    egitim_tarihleri = sorted(
        egitim_dogrulama["tarih"].unique()
    )

    # Eğitim ve doğrulama kümelerini ayır.
    dogrulama_noktasi = int(
        len(egitim_tarihleri) * (1 - DOGRULAMA_ORANI)
    )

    dogrulama_baslangic = pd.Timestamp(
        egitim_tarihleri[dogrulama_noktasi]
    )

    # Doğrulama başlangıcından önce de 30 günlük boşluk bırak.
    egitim_son = (
        dogrulama_baslangic - pd.Timedelta(days=UFUK)
    )

    egitim = egitim_dogrulama[
        egitim_dogrulama["tarih"] < egitim_son
    ]

    dogrulama = egitim_dogrulama[
        egitim_dogrulama["tarih"] >= dogrulama_baslangic
    ]

    test = veri[
        veri["tarih"] >= test_baslangic
    ]

    return (
        egitim[OZELLIKLER],
        dogrulama[OZELLIKLER],
        test[OZELLIKLER],
        egitim[HEDEF],
        dogrulama[HEDEF],
        test[HEDEF]
    )


if __name__ == "__main__":
    X_egitim, X_test, y_egitim, y_test = veriyi_yukle_ve_bol()

    print("Eğitim özellikleri:", X_egitim.shape)
    print("Test özellikleri:", X_test.shape)
    print("Eğitim hedefleri:", y_egitim.shape)
    print("Test hedefleri:", y_test.shape)

    sonuc = veriyi_egitim_dogrulama_test_olarak_bol()

    print("\nEĞİTİM - DOĞRULAMA - TEST DAĞILIMI")
    print("Eğitim:", sonuc[0].shape)
    print("Doğrulama:", sonuc[1].shape)
    print("Test:", sonuc[2].shape)

    print("\nEğitim hedef dağılımı:")
    print(sonuc[3].value_counts())

    print("\nDoğrulama hedef dağılımı:")
    print(sonuc[4].value_counts())

    print("\nTest hedef dağılımı:")
    print(sonuc[5].value_counts())

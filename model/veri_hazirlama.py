
from pathlib import Path
import pandas as pd


# Modelin kullanacağı özellik sütunları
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

# Tahmin edilecek hedef sütun
HEDEF = "hedef_indirim"


def veriyi_yukle_ve_bol() -> tuple[
    pd.DataFrame, pd.DataFrame, pd.Series, pd.Series
]:
    """Veriyi yükler, tarihe göre sıralar ve eğitim-test olarak ayırır."""

    dosya_yolu = (
        Path(__file__).resolve().parents[1]
        / "steam-fiyat"
        / "veri"
        / "ozellikler.csv"
    )

    veri = pd.read_csv(dosya_yolu)

    # Tarih sütununu tarih tipine dönüştür
    veri["tarih"] = pd.to_datetime(veri["tarih"])

    # Verileri eskiden yeniye sırala
    veri = veri.sort_values("tarih")

    # Benzersiz tarihlere göre %80 eğitim, %20 test
    benzersiz_tarihler = sorted(veri["tarih"].unique())

    bolme_noktasi = int(len(benzersiz_tarihler) * 0.80)
    egitim_son_tarih = benzersiz_tarihler[bolme_noktasi]

    egitim_verisi = veri[veri["tarih"] < egitim_son_tarih]
    test_verisi = veri[veri["tarih"] >= egitim_son_tarih]

    # X: Modelin öğreneceği özellikler
    X_egitim = egitim_verisi[OZELLIKLER]
    X_test = test_verisi[OZELLIKLER]

    # y: Modelin tahmin edeceği hedef
    y_egitim = egitim_verisi[HEDEF]
    y_test = test_verisi[HEDEF]

    return X_egitim, X_test, y_egitim, y_test


if __name__ == "__main__":

    X_egitim, X_test, y_egitim, y_test = veriyi_yukle_ve_bol()

    print("Eğitim özellikleri:", X_egitim.shape)
    print("Test özellikleri:", X_test.shape)

    print("Eğitim hedefleri:", y_egitim.shape)
    print("Test hedefleri:", y_test.shape)

    print("Özellik sayısı:", len(OZELLIKLER))

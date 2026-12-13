import os
import numpy as np
import pandas as pd
from pathlib import Path
VERI_KLASORU = Path(__file__).resolve().parents[1] / "veri"


def test_dosyalar_mevcut_ve_dolu() -> None:
    """temiz_veri.csv ve ozellikler.csv dosyalarinin varligini kontrol eder."""
    for yol in [
    VERI_KLASORU / "temiz_veri.csv",
    VERI_KLASORU / "ozellikler.csv"
               ]:
        assert os.path.exists(yol), f"{yol} bulunamadi!"
        df = pd.read_csv(yol)
        assert len(df) > 0, f"{yol} bos!"


def test_ozellik_sutunlari_ve_gecerli_degerler() -> None:
    """ozellikler.csv dosyasinda temel sutunlarin oldugunu ve NaN/inf icermedigini dogrular."""
    df = pd.read_csv(VERI_KLASORU / "ozellikler.csv")
    beklenen = [
        "appid",
        "isim",
        "tarih",
        "mevcut_fiyat",
        "fiyat_orani",
        "ay",
        "hedef_indirim",
    ]
    for sutun in beklenen:
        assert sutun in df.columns, f"Eksik sutun: {sutun}"

    assert not df.isna().any().any(), "Ozellik tablosunda NaN (bos) deger var!"
    sayisal = df.select_dtypes(include=[np.number])
    assert not np.isinf(sayisal.to_numpy()).any(), "Sonsuz (inf) deger tespit edildi!"


def test_fiyat_ve_indirim_araliklari() -> None:
    """Negatif fiyat veya 0-100 disinda indirim yuzdesi olmadigini kontrol eder."""
    df = pd.read_csv(VERI_KLASORU / "temiz_veri.csv")
    assert (df["fiyat"] >= 0).all(), "Negatif fiyat tespit edildi!"
    assert df["indirim_yuzde"].between(0, 100).all(), "Gecersiz indirim yuzdesi var!"

from pathlib import Path

import pandas as pd

from model.veri_hazirlama import veriyi_yukle_ve_bol


VERI_YOLU = (
    Path(__file__).resolve().parents[1]
    / "steam-fiyat"
    / "veri"
    / "ozellikler.csv"
)


def tahmin(appid: int) -> tuple[str, float]:
    """Oyun için geçici Al/Bekle önerisi ve güven oranı döndürür."""

    veri = pd.read_csv(VERI_YOLU)

    oyun = veri[veri["appid"] == appid]

    if oyun.empty:
        raise ValueError(f"{appid} appid değerine sahip oyun bulunamadı.")

    # Model yalnızca eğitim dönemindeki veriden öğrenir.
    

    _, _, y_egitim, _ = veriyi_yukle_ve_bol()

    sinif_oranlari = y_egitim.value_counts(normalize=True)
    tahmin_sinifi = int(sinif_oranlari.idxmax())
    guven = float(sinif_oranlari.max())

    oneriler = {
        0: "Al",
        1: "Bekle"
    }

    return oneriler[tahmin_sinifi], guven


if __name__ == "__main__":
    print(tahmin(1245620))

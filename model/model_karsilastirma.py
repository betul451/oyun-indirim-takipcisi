
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

from model.veri_hazirlama import veriyi_yukle_ve_bol
from model.lojistik_regresyon import lojistik_regresyon_egit
from model.random_forest import random_forest_egit
from model.xgboost_model import xgboost_egit


def modelleri_karsilastir():
    """Üç modeli aynı test verisi üzerinde karşılaştırır."""

    X_egitim, X_test, y_egitim, y_test = veriyi_yukle_ve_bol()

    modeller = {
        "Lojistik Regresyon": lojistik_regresyon_egit(),
        "Random Forest": random_forest_egit(),
        "XGBoost": xgboost_egit()
    }

    sonuclar = []

    for isim, model in modeller.items():
        tahminler = model.predict(X_test)

        sonuclar.append({
            "Model": isim,
            "Accuracy": accuracy_score(y_test, tahminler),
            "Al Precision": precision_score(
                y_test, tahminler, pos_label=0, zero_division=0
            ),
            "Al Recall": recall_score(
                y_test, tahminler, pos_label=0, zero_division=0
            ),
            "Al F1": f1_score(
                y_test, tahminler, pos_label=0, zero_division=0
            ),
            "Bekle F1": f1_score(
                y_test, tahminler, pos_label=1, zero_division=0
            )
        })

    tablo = pd.DataFrame(sonuclar)

    print("\nMODEL KARŞILAŞTIRMA TABLOSU")
    print("=" * 80)
    print(tablo.to_string(index=False, float_format=lambda x: f"{x:.4f}"))

    return tablo


if __name__ == "__main__":
    modelleri_karsilastir()

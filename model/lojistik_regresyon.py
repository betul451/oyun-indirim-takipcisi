
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from model.veri_hazirlama import veriyi_yukle_ve_bol


def lojistik_regresyon_egit():
    """Lojistik Regresyon modelini eğitir ve test eder."""

    X_egitim, X_test, y_egitim, y_test = (
        veriyi_yukle_ve_bol()
    )

    model = Pipeline([
        ("olceklendirici", StandardScaler()),
        ("siniflandirici", LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        ))
    ])

    model.fit(X_egitim, y_egitim)

    tahminler = model.predict(X_test)

    print("LOJİSTİK REGRESYON SONUÇLARI")
    print("-" * 40)

    print("Accuracy:", accuracy_score(y_test, tahminler))

    print("\nSınıf bazlı sonuçlar:")
    print(classification_report(
        y_test,
        tahminler,
        labels=[0, 1],
        target_names=["Al", "Bekle"],
        zero_division=0
    ))

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, tahminler))

    return model


if __name__ == "__main__":
    lojistik_regresyon_egit()

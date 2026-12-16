
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from model.veri_hazirlama import veriyi_yukle_ve_bol


def random_forest_egit():
    """Random Forest modelini eğitir ve test eder."""

    X_egitim, X_test, y_egitim, y_test = (
        veriyi_yukle_ve_bol()
    )

    model = RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_egitim, y_egitim)
    tahminler = model.predict(X_test)

    print("RANDOM FOREST SONUÇLARI")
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
    random_forest_egit()

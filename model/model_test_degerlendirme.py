
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from model.veri_hazirlama import (
    veriyi_egitim_dogrulama_test_olarak_bol
)


ESIK = 0.60


def test_degerlendirme():

    (
        X_egitim, X_dogrulama, X_test,
        y_egitim, y_dogrulama, y_test
    ) = veriyi_egitim_dogrulama_test_olarak_bol()

    model = RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_egitim, y_egitim)

    olasiliklar = model.predict_proba(X_test)[:, 1]

    tahminler = (olasiliklar >= ESIK).astype(int)

    print("\nRANDOM FOREST TEST DEGERLENDIRMESI")
    print("-" * 60)

    print(f"Secilen esik: {ESIK}")
    print(f"Accuracy: {accuracy_score(y_test, tahminler):.4f}")

    print("\nSiniflandirma Raporu:")
    print(
        classification_report(
            y_test,
            tahminler,
            labels=[0, 1],
            target_names=["Al", "Bekle"],
            zero_division=0
        )
    )

    print("Karisiklik Matrisi:")
    print(confusion_matrix(y_test, tahminler, labels=[0, 1]))


if __name__ == "__main__":
    test_degerlendirme()

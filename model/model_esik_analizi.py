
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score
)

from model.veri_hazirlama import (
    veriyi_egitim_dogrulama_test_olarak_bol
)


def esik_analizi():
    """Random Forest karar eşiğini doğrulama verisinde analiz eder."""

    (
        X_egitim,
        X_dogrulama,
        X_test,
        y_egitim,
        y_dogrulama,
        y_test
    ) = veriyi_egitim_dogrulama_test_olarak_bol()

    model = RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_egitim, y_egitim)

    olasiliklar = model.predict_proba(X_dogrulama)[:, 1]

    print("\nRANDOM FOREST DOĞRULAMA EŞİĞİ ANALİZİ")
    print("-" * 80)

    print(
        f"{'Eşik':<10}{'Al Precision':<18}"
        f"{'Al Recall':<15}{'Al F1':<12}{'Bekle Recall':<15}"
    )

    for esik in [
        0.30, 0.35, 0.40, 0.45, 0.50,
        0.55, 0.60, 0.65, 0.70, 0.75, 0.80
    ]:
        tahminler = (olasiliklar >= esik).astype(int)

        al_precision = precision_score(
            y_dogrulama, tahminler,
            pos_label=0, zero_division=0
        )

        al_recall = recall_score(
            y_dogrulama, tahminler,
            pos_label=0, zero_division=0
        )

        al_f1 = f1_score(
            y_dogrulama, tahminler,
            pos_label=0, zero_division=0
        )

        bekle_recall = recall_score(
            y_dogrulama, tahminler,
            pos_label=1, zero_division=0
        )

        print(
            f"{esik:<10.2f}{al_precision:<18.4f}"
            f"{al_recall:<15.4f}{al_f1:<12.4f}"
            f"{bekle_recall:<15.4f}"
        )


if __name__ == "__main__":
    esik_analizi()

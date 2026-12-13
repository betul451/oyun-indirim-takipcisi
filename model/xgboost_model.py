
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from model.veri_hazirlama import veriyi_yukle_ve_bol


def xgboost_egit():
    """XGBoost modelini eğitir ve test eder."""

    X_egitim, X_test, y_egitim, y_test = (
        veriyi_yukle_ve_bol()
    )

    model = XGBClassifier(
        n_estimators=300,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="binary:logistic",
        eval_metric="logloss",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_egitim, y_egitim)
    tahminler = model.predict(X_test)

    print("XGBOOST SONUÇLARI")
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
    xgboost_egit()

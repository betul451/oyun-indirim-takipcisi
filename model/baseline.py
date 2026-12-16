
from sklearn.metrics import (
    accuracy_score,
    classification_report,
)

from model.veri_hazirlama import veriyi_yukle_ve_bol


def baseline_degerlendir():
    """Her zaman Al tahmini yapan baseline modelini değerlendirir."""

    _, X_test, _, y_test = veriyi_yukle_ve_bol()

    # Her test örneği için 0 (Al) tahmini yap.
    tahminler = [0] * len(y_test)

    print("Baseline Model: Her zaman Al")

    print(
        "\nAccuracy:",
        accuracy_score(y_test, tahminler)
    )

    print("\nSınıf bazlı sonuçlar:")

    print(
        classification_report(
            y_test,
            tahminler,
            labels=[0, 1],
            target_names=["Al", "Bekle"],
            zero_division=0
        )
    )


if __name__ == "__main__":
    baseline_degerlendir()

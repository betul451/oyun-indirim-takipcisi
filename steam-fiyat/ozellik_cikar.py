import pandas as pd
import numpy as np

UFUK = 30  # Önümüzdeki 30 gün içinde indirim olacak mı?
ESIK = 10  # En az %10 ve üzeri indirimler hedef alınsın


def main():
    df = pd.read_csv("veri/temiz_veri.csv")
    print("Tespit edilen sütunlar:", list(df.columns))

    # Sütun isimlerini otomatik eşleştir
    indirim_sutunu = next((c for c in df.columns if "indirim" in c.lower()), None)
    fiyat_sutunu = next(
        (c for c in df.columns if c.lower() in ["fiyat", "son_fiyat", "guncel_fiyat"]),
        "fiyat",
    )
    isim_sutunu = next(
        (c for c in df.columns if c.lower() in ["isim", "oyun_adi", "ad", "name"]), None
    )

    df["tarih"] = pd.to_datetime(df["tarih"])
    df = df.sort_values(["appid", "tarih"]).reset_index(drop=True)

    satirlar = []

    for appid, grup in df.groupby("appid"):
        grup = grup.reset_index(drop=True)
        n = len(grup)
        if n < 5:
            continue

        indirim_gunleri = grup[grup[indirim_sutunu] >= ESIK]["tarih"].values

        for i in range(n):
            bugun = grup.loc[i, "tarih"]
            fiyat = grup.loc[i, fiyat_sutunu]
            indirim = grup.loc[i, indirim_sutunu]

            gecmis = grup.iloc[: i + 1]
            min_fiyat = gecmis[fiyat_sutunu].min()
            max_fiyat = gecmis[fiyat_sutunu].max()
            ort_indirim = gecmis[indirim_sutunu].mean()
            indirim_sayisi = (gecmis[indirim_sutunu] >= ESIK).sum()

            onceki_indirimler = indirim_gunleri[indirim_gunleri < np.datetime64(bugun)]
            if len(onceki_indirimler) > 0:
                son_indirim = pd.Timestamp(onceki_indirimler[-1])
                gecen_gun = (bugun - son_indirim).days
            else:
                gecen_gun = 999

            if len(onceki_indirimler) >= 2:
                farklar = (
                    np.diff(onceki_indirimler).astype("timedelta64[D]").astype(int)
                )
                farklar = farklar[farklar > 7]
                ort_aralik = float(np.mean(farklar)) if len(farklar) > 0 else 90.0
            else:
                ort_aralik = 90.0

            gelecek = grup[
                (grup["tarih"] > bugun)
                & (grup["tarih"] <= bugun + pd.Timedelta(days=UFUK))
            ]
            if (grup["tarih"].max() - bugun).days < UFUK:
                continue

            hedef = 1 if (gelecek[indirim_sutunu] >= ESIK).any() else 0

            satir = {
                "appid": appid,
                "isim": grup.loc[i, isim_sutunu] if isim_sutunu else str(appid),
                "tarih": bugun.strftime("%Y-%m-%d"),
                "mevcut_fiyat": fiyat,
                "mevcut_indirim": indirim,
                "min_fiyat": min_fiyat,
                "max_fiyat": max_fiyat,
                "fiyat_orani": round(fiyat / max_fiyat, 3) if max_fiyat > 0 else 1.0,
                "ort_indirim": round(ort_indirim, 2),
                "indirim_sayisi": int(indirim_sayisi),
                "son_indirimden_gecen_gun": int(gecen_gun),
                "ort_indirim_araligi": round(ort_aralik, 1),
                "ay": bugun.month,
                "haftanin_gunu": bugun.dayofweek,
                "hedef_indirim": hedef,
            }
            satirlar.append(satir)

    sonuc = pd.DataFrame(satirlar)
    sonuc.to_csv("veri/ozellikler.csv", index=False, encoding="utf-8")
    print(f"Bitti! {len(sonuc)} satır üretildi: veri/ozellikler.csv")
    print(sonuc["hedef_indirim"].value_counts())


if __name__ == "__main__":
    main()

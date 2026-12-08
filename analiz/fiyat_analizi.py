"""Steam Türkiye mağazasının günlük fiyat grafiklerini oluşturur."""

import logging
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from analiz.veri_okuyucu import tum_fiyatlar

GRAFIK_KLASORU = Path(__file__).resolve().parent / "grafikler"
STEAM_MAVI = "#66c0f4"


def grafik_ac(baslik: str, x_etiket: str, y_etiket: str) -> tuple[Figure, Axes]:
    """Ortak Steam temasına sahip bir grafik hazırlar."""
    fig, ax = plt.subplots(figsize=(10, 5), facecolor="#171a21")
    ax.set_facecolor("#1b2838")
    ax.set_title(baslik, color="white", fontweight="bold")
    ax.set_xlabel(x_etiket, color="#c7d5e0")
    ax.set_ylabel(y_etiket, color="#c7d5e0")
    ax.grid(True, linestyle="--", alpha=0.2)
    return fig, ax


def grafik_kaydet(fig: Figure, dosya_adi: str) -> None:
    """Grafiği PNG olarak kaydeder ve bellekteki figürü kapatır."""
    try:
        fig.tight_layout()
        fig.savefig(GRAFIK_KLASORU / dosya_adi, dpi=300)
    finally:
        plt.close(fig)


def fiyat_grafigi(veri: pd.DataFrame) -> None:
    """En çok kaydı olan beş oyunun fiyat geçmişini çizer."""
    fig, ax = grafik_ac("Örnek oyunların fiyat geçmişi", "Tarih", "Fiyat (USD)")
    appidler = veri["appid"].value_counts().head(5).index
    for appid in appidler:
        oyun = veri[veri["appid"] == appid].sort_values("tarih")
        isim = oyun["isim"].iloc[-1]
        ax.plot(oyun["tarih"], oyun["fiyat"], label=f"{isim} ({appid})")
    if len(appidler):
        ax.legend(fontsize=8)
    fig.autofmt_xdate()
    grafik_kaydet(fig, "1_fiyat_degisimi.png")


def indirim_dagilimi(indirimli: pd.DataFrame) -> None:
    """İndirimli günlük kayıtların yüzde dağılımını çizer."""
    fig, ax = grafik_ac("İndirim yüzdesi dağılımı", "İndirim (%)", "Günlük kayıt sayısı")
    if indirimli.empty:
        ax.text(0.5, 0.5, "İndirimli kayıt yok", transform=ax.transAxes, ha="center")
    else:
        ax.hist(indirimli["indirim_yuzde"], bins=range(0, 111, 10), color=STEAM_MAVI)
    grafik_kaydet(fig, "2_indirim_yuzdesi_dagilimi.png")


def indirim_gunleri(indirimli: pd.DataFrame) -> None:
    """En fazla indirimli gün kaydı bulunan sekiz oyunu çizer."""
    fig, ax = grafik_ac("En çok indirimde kalan oyunlar", "İndirimli gün sayısı", "Oyun")
    gunler = indirimli.groupby("appid")["tarih"].nunique().nlargest(8).sort_values()
    isimler = indirimli.groupby("appid")["isim"].last()
    if gunler.empty:
        ax.text(0.5, 0.5, "İndirimli kayıt yok", transform=ax.transAxes, ha="center")
    else:
        etiketler = [f"{isimler.loc[i]} ({i})" for i in gunler.index]
        ax.barh(etiketler, gunler.values, color=STEAM_MAVI)
    grafik_kaydet(fig, "3_indirim_sikligi.png")


def aylik_indirimler(indirimli: pd.DataFrame) -> None:
    """Aylara göre indirimli günlük kayıt sayısını çizer."""
    fig, ax = grafik_ac("Aylık indirim yoğunluğu", "Yıl - Ay", "İndirimli kayıt sayısı")
    aylik = indirimli["tarih"].dt.strftime("%Y-%m").value_counts().sort_index()
    if aylik.empty:
        ax.text(0.5, 0.5, "İndirimli kayıt yok", transform=ax.transAxes, ha="center")
    else:
        ax.bar(aylik.index, aylik.values, color="#4ebd6e")
    grafik_kaydet(fig, "4_mevsimsel_indirimler.png")


def main() -> int:
    """Veriyi okuyup dört grafiği oluşturur."""
    try:
        veri = tum_fiyatlar()
        veri = veri.loc[
            veri["durum"].eq("Ücretli")
            & veri["tarih"].notna()
            & veri["fiyat"].ge(0)
            & veri["normal_fiyat"].gt(0)
            & veri["indirim_yuzde"].between(0, 100)
        ].copy()
        if veri.empty:
            logging.warning("Analiz için geçerli ücretli kayıt bulunamadı.")
            return 1
        GRAFIK_KLASORU.mkdir(parents=True, exist_ok=True)
        indirimli = veri.loc[veri["indirim_yuzde"] > 0]
        with plt.style.context("dark_background"):
            fiyat_grafigi(veri)
            indirim_dagilimi(indirimli)
            indirim_gunleri(indirimli)
            aylik_indirimler(indirimli)
        print(f"Analiz tamamlandı: {len(veri)} geçerli ücretli kayıt.")
        print(f"4 grafik kaydedildi: {GRAFIK_KLASORU}")
        return 0
    except (OSError, sqlite3.Error, pd.errors.DatabaseError, ValueError) as hata:
        logging.error("Analiz tamamlanamadı: %s", hata)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

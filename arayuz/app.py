"""Steam fiyat takipçisinin Streamlit kullanıcı arayüzü."""

import logging
import sqlite3

import pandas as pd
import streamlit as st

from analiz.veri_okuyucu import fiyat_gecmisi, oyun_ara

LOGGER = logging.getLogger(__name__)


def sayfa_ayarlari() -> None:
    """Sayfa başlığını ve mevcut Steam temasını ayarlar."""
    st.set_page_config(
        page_title="Steam Fiyat Takipçisi",
        page_icon="🎮",
        layout="centered",
    )
    st.markdown(
        """
        <style>
            .stApp { background-color: #171a21; color: #c7d5e0; }
            h1, h2, h3, h4, h5, h6 { color: #ffffff !important; }
            [data-testid="stMetricValue"] { color: #66c0f4 !important; }
            footer {visibility: hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def fiyat_metni(fiyat: float) -> str:
    """Geçerli fiyatı USD olarak, eksik fiyatı çizgi olarak gösterir."""
    if pd.isna(fiyat) or not 0 <= fiyat < float("inf"):
        return "—"
    return f"${fiyat:.2f}"


def oyun_sec(aranan: str) -> int | None:
    """Arama sonuçlarından benzersiz bir oyun kimliği seçtirir."""
    oyunlar = oyun_ara(aranan)
    if oyunlar.empty:
        st.warning("Aramanıza uygun oyun bulunamadı.")
        return None

    isimler = {
        int(satir.appid): f"{satir.isim} (AppID: {satir.appid})"
        for satir in oyunlar.itertuples(index=False)
    }
    return st.selectbox(
        "İncelemek istediğiniz oyunu seçin:",
        options=list(isimler),
        format_func=isimler.__getitem__,
        index=0 if len(isimler) == 1 else None,
        placeholder="Bir oyun seçin",
    )


def fiyat_bilgileri(veri: pd.DataFrame) -> None:
    """En son kaydın fiyatını ve veri durumunu gösterir."""
    son = veri.iloc[-1]
    durum = str(son["durum"]).strip().casefold()
    st.subheader(str(son["isim"]))
    st.caption(
        f"Son kayıt: {son['tarih']:%d.%m.%Y} | Türkiye | USD"
    )

    if durum == "ücretsiz":
        st.info("Son kayda göre oyun ücretsiz.")
    elif durum != "ücretli":
        st.warning("Son kayıtta satış fiyatı bulunmuyor.")
    elif pd.isna(son["fiyat"]) or not 0 < son["fiyat"] < float("inf"):
        st.warning("Son kayıttaki satış fiyatı geçersiz.")
    else:
        col1, col2 = st.columns(2)
        col1.metric("Son Kayıttaki Satış Fiyatı", fiyat_metni(son["fiyat"]))
        col2.metric("Normal Fiyat", fiyat_metni(son["normal_fiyat"]))
        indirim = son["indirim_yuzde"]
        if pd.notna(indirim) and 0 < indirim <= 100:
            st.success(f"Son kayıttaki indirim: %{indirim:g}")

    st.info("Al/Bekle tahmini: Model henüz arayüze bağlanmadı.")


def fiyat_grafigi(veri: pd.DataFrame) -> None:
    """Yalnızca geçerli ücretli fiyat kayıtlarını grafikte gösterir."""
    st.subheader("📈 Fiyat Geçmişi")
    uygun = (
        veri["durum"].astype(str).str.strip().str.casefold().eq("ücretli")
        & veri["fiyat"].gt(0)
        & veri["fiyat"].lt(float("inf"))
    )
    grafik = veri[["tarih", "fiyat"]].copy()
    grafik.loc[~uygun, "fiyat"] = float("nan")
    if not uygun.any():
        st.info("Grafik için geçerli ücretli fiyat kaydı bulunamadı.")
        return
    st.line_chart(grafik.set_index("tarih"))
    st.caption(
        "Ücretsiz ve fiyatı bulunmayan kayıtlar grafikte kullanılmaz."
    )


def main() -> None:
    """Kullanıcı etkileşimini ve hata yönetimini yürütür."""
    sayfa_ayarlari()
    st.title("🎮 Steam Fiyat Analizi")
    st.caption("Fiyat geçmişi ve Al/Bekle karar destek sistemi")
    st.divider()

    aranan = st.text_input(
        "🔍 İncelemek istediğiniz oyunu arayın:",
        placeholder="Örn: Elden Ring, Call of Duty...",
    )
    if not aranan.strip():
        st.info("Başlamak için bir oyun adı yazın.")
        return

    try:
        appid = oyun_sec(aranan)
        if appid is None:
            return

        veri = fiyat_gecmisi(appid)
        veri = veri.dropna(subset=["tarih"]).sort_values("tarih")
        if veri.empty:
            st.warning("Seçilen oyuna ait geçerli tarihli kayıt bulunamadı.")
            return

        fiyat_bilgileri(veri)
        st.divider()
        fiyat_grafigi(veri)
        with st.expander("🛠️ Geliştirici Modu (Veri Tablosunu Göster)"):
            st.dataframe(veri)
    except (OSError, sqlite3.Error, pd.errors.DatabaseError, ValueError):
        LOGGER.exception("Oyun fiyat bilgileri okunamadı.")
        st.error("Fiyat bilgileri okunamadı. Veri dosyasını kontrol edin.")


if __name__ == "__main__":
    main()

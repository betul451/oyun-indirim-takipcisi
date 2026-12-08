
"""Steam fiyat veritabanına salt okunur erişim."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

DB_YOLU = (
    Path(__file__).resolve().parents[1]
    / "steam-fiyat" / "steam_fiyat_v2.db"
)


def baglanti_ac(db_yolu: Path = DB_YOLU) -> sqlite3.Connection:
    """Var olan SQLite dosyasını yazma izni olmadan açar."""
    if not db_yolu.is_file():
        raise FileNotFoundError(
            f"Veritabanı bulunamadı: {db_yolu}"
        )

    uri = db_yolu.resolve().as_uri() + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def oyun_ara(
    aranan: str,
    db_yolu: Path = DB_YOLU,
) -> pd.DataFrame:
    """Türkiye mağazasındaki eşleşen oyunları AppID ile listeler."""
    aranan = aranan.strip()

    if not aranan:
        return pd.DataFrame(columns=["appid", "isim"])

    # LIKE joker karakterlerini normal metin olarak ara.
    aranan = aranan.replace("!", "!!").replace("%", "!%")
    aranan = aranan.replace("_", "!_")

    sorgu = """
        SELECT appid, MAX(isim) AS isim
        FROM fiyat
        WHERE bolge = ? AND para_birimi = ?
          AND isim LIKE ? ESCAPE '!' COLLATE NOCASE
        GROUP BY appid
        ORDER BY isim COLLATE NOCASE, appid
    """

    with closing(baglanti_ac(db_yolu)) as baglanti:
        return pd.read_sql_query(
            sorgu,
            baglanti,
            params=("tr", "USD", f"%{aranan}%")
        )


def fiyat_gecmisi(
    appid: int,
    db_yolu: Path = DB_YOLU,
) -> pd.DataFrame:
    """Tek oyunun tüm durumlarını tarih sırasıyla döndürür."""
    if isinstance(appid, bool) or not isinstance(appid, int) or appid <= 0:
        raise ValueError("AppID pozitif bir tam sayı olmalıdır.")

    sorgu = """
        SELECT appid, isim, tarih, fiyat, normal_fiyat,
               indirim_yuzde, durum, bolge, para_birimi
        FROM fiyat
        WHERE appid = ? AND bolge = ? AND para_birimi = ?
        ORDER BY tarih
    """

    with closing(baglanti_ac(db_yolu)) as baglanti:
        veri = pd.read_sql_query(
            sorgu,
            baglanti,
            params=(appid, "tr", "USD")
        )

    veri["tarih"] = pd.to_datetime(
        veri["tarih"], errors="coerce"
    )

    for kolon in ("fiyat", "normal_fiyat", "indirim_yuzde"):
        veri[kolon] = pd.to_numeric(
            veri[kolon], errors="coerce"
        )

    return veri

def tum_fiyatlar(db_yolu: Path = DB_YOLU) -> pd.DataFrame:
    """Türkiye mağazasındaki USD fiyat kayıtlarını döndürür."""
    sorgu = """
        SELECT appid, isim, tarih, fiyat, normal_fiyat,
               indirim_yuzde, durum, bolge, para_birimi
        FROM fiyat
        WHERE bolge = ? AND para_birimi = ?
        ORDER BY appid, tarih
    """

    with closing(baglanti_ac(db_yolu)) as baglanti:
        veri = pd.read_sql_query(
            sorgu, baglanti, params=("tr", "USD")
        )

    veri["tarih"] = pd.to_datetime(
        veri["tarih"], errors="coerce"
    )

    for kolon in ("fiyat", "normal_fiyat", "indirim_yuzde"):
        veri[kolon] = pd.to_numeric(
            veri[kolon], errors="coerce"
        )

    return veri
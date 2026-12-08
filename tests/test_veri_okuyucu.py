
"""Veri okuyucu modülünün birim testleri."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from analiz.veri_okuyucu import (
    baglanti_ac,
    fiyat_gecmisi,
    oyun_ara,
)


@pytest.fixture
def test_db(tmp_path: Path) -> Path:
    """Her test için geçici bir veritabanı oluşturur."""
    db_yolu = tmp_path / "test.db"

    with closing(sqlite3.connect(db_yolu)) as baglanti:
        baglanti.execute("""
            CREATE TABLE fiyat (
                appid INTEGER,
                isim TEXT,
                tarih TEXT,
                fiyat REAL,
                normal_fiyat REAL,
                indirim_yuzde INTEGER,
                durum TEXT,
                bolge TEXT,
                para_birimi TEXT
            )
        """)

        kayitlar = [
            (1, "Test Oyunu", "2026-11-02", 20, 40, 50,
             "ucretli", "tr", "USD"),
            (1, "Test Oyunu", "2026-11-01", 40, 40, 0,
             "ucretli", "tr", "USD"),
            (2, "Test Oyunu 2", "2026-11-01", 30, 30, 0,
             "ucretli", "tr", "USD"),
            (3, "Test Oyunu 3", "2026-11-01", 10, 10, 0,
             "ucretli", "us", "USD"),
        ]

        baglanti.executemany(
            "INSERT INTO fiyat VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            kayitlar,
        )
        baglanti.commit()

    return db_yolu


def test_oyun_ara(test_db: Path) -> None:
    sonuc = oyun_ara("test oyunu", test_db)
    assert sonuc["appid"].tolist() == [1, 2]


def test_bos_arama(test_db: Path) -> None:
    assert oyun_ara("   ", test_db).empty


def test_olmayan_oyun(test_db: Path) -> None:
    assert oyun_ara("Olmayan oyun", test_db).empty


def test_joker_karakter(test_db: Path) -> None:
    assert oyun_ara("%", test_db).empty


def test_fiyat_gecmisi(test_db: Path) -> None:
    sonuc = fiyat_gecmisi(1, test_db)

    assert len(sonuc) == 2
    assert sonuc["appid"].tolist() == [1, 1]
    assert sonuc["fiyat"].tolist() == [40.0, 20.0]
    assert sonuc["tarih"].is_monotonic_increasing


def test_olmayan_appid(test_db: Path) -> None:
    assert fiyat_gecmisi(999, test_db).empty


def test_gecersiz_appid(test_db: Path) -> None:
    with pytest.raises(ValueError):
        fiyat_gecmisi(-1, test_db)


def test_veritabani_bulunamadi(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        baglanti_ac(tmp_path / "olmayan.db")


def test_salt_okunur_baglanti(test_db: Path) -> None:
    with closing(baglanti_ac(test_db)) as baglanti:
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            baglanti.execute("DELETE FROM fiyat")

def test_tum_fiyatlar(test_db: Path) -> None:
    from analiz.veri_okuyucu import tum_fiyatlar

    sonuc = tum_fiyatlar(test_db)

    assert len(sonuc) == 3
    assert sonuc["appid"].tolist() == [1, 1, 2]
    assert sonuc["bolge"].eq("tr").all()
    assert sonuc["para_birimi"].eq("USD").all()
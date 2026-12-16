# Steam İndirim Takipçisi: "Al / Bekle" Fiyat Tahmin Sistemi

YMS 301 Python ile Programlama Dönem Projesi • Kayseri Üniversitesi • 2026–2027 Güz

**Ekip:** Betül (Veri Hattı & Otomasyon), Azra (Makine Öğrenmesi & Tahmin Modeli), Enes (Keşifçi Analiz & Streamlit Arayüzü)

Steam mağazasındaki 300 popüler ücretli oyunun fiyatını her gün otomatik toplayan, IsThereAnyDeal (ITAD) geçmiş fiyat verisiyle birleştiren ve makine öğrenmesiyle bir oyun için **"Şimdi Al / İndirimi Bekle"** önerisi üreten bir fiyat analiz projesidir.

> **Not:** Bu proje eğitim amaçlıdır. Üretilen öneriler alışveriş veya yatırım tavsiyesi değildir.

---

## İçindekiler

1. [Özellikler](#özellikler)
2. [Klasör Yapısı](#klasör-yapısı)
3. [Kurulum](#kurulum)
4. [Kullanım](#kullanım)
5. [Veri Hattı](#veri-hattı)
6. [Makine Öğrenmesi Modeli](#makine-öğrenmesi-modeli)
7. [Otomasyon (GitHub Actions)](#otomasyon-github-actions)
8. [Testler](#testler)
9. [Bilinen Sınırlılıklar](#bilinen-sınırlılıklar)
10. [Ekip ve Dallar](#ekip-ve-dallar)

---

## Özellikler

* **Günlük veri toplama:** `steam_toplayici_v2.py`, Steam `appdetails` API'sinden fiyat, normal fiyat ve indirim yüzdesini çeker; SQLite veritabanına (`steam_fiyat_v2.db`) yazar. Hata durumunda otomatik yeniden deneme (retry + backoff) yapar.
* **Geçmiş fiyat entegrasyonu:** ITAD API'sinden oyunların geçmiş fiyat değişimleri çekilir ve günlük verilerle birleştirilir.
* **Zaman serisi özellik üretimi:** Fiyat oranı, son indirimden geçen gün, ortalama indirim aralığı, takvim özellikleri gibi 11 özellik üretilir.
* **Al / Bekle sınıflandırması:** Önümüzdeki 30 gün içinde en az %10 indirim gelip gelmeyeceği tahmin edilir. Üç algoritma karşılaştırılmıştır: Lojistik Regresyon, Random Forest, XGBoost.
* **Keşifçi veri analizi:** Fiyat değişimi, indirim dağılımı, indirim sıklığı ve aylık indirim yoğunluğu grafikleri üretilir.
* **Streamlit arayüzü:** Oyun adıyla arama, güncel fiyat metrikleri ve fiyat geçmişi grafiği.
* **Otomasyon:** GitHub Actions ile her gün veri toplanıp veritabanı repoya kaydedilir.

---

## Klasör Yapısı

```text
oyun-indirim-takipcisi/
├── .github/workflows/
│   └── gunluk.yml                  # Günlük otomatik veri toplama (GitHub Actions)
├── steam-fiyat/                    # Veri hattı (scriptler bu klasörün içinden çalıştırılır)
│   ├── oyun_listesi_olustur.py  # SteamSpy'dan 300 ücretli oyunluk liste üretir -> oyunlar.csv
│   ├── oyunlar.csv                 # Takip edilen oyunlar (appid, isim)
│   ├── steam_toplayici_v2.py       # Günlük Steam fiyat toplayıcı -> steam_fiyat_v2.db
│   ├── steam_fiyat_v2.db           # SQLite veritabanı (botun topladığı günlük fiyatlar)
│   ├── itad_gecmis_cek.py          # ITAD geçmiş fiyat çekici -> veri/gecmis_itad_us.csv
│   ├── temizle.py                  # Bot + ITAD verisini temizleyip birleştirir -> veri/temiz_veri.csv
│   ├── ozellik_cikar.py            # Özellik tablosu üretir -> veri/ozellikler.csv
│   ├── veri/                       # Ham, temiz ve özellik CSV dosyaları
│   ├── tests/test_veri.py          # Veri bütünlüğü testleri
│   └── toplayici.log               # Toplayıcı çalışma günlüğü
├── model/                          # Makine öğrenmesi modülleri
│   ├── veri_hazirlama.py           # Kronolojik eğitim/doğrulama/test ayırma (30 gün boşluklu)
│   ├── baseline.py                 # "Her zaman Al" baseline modeli
│   ├── lojistik_regresyon.py       # Lojistik Regresyon
│   ├── random_forest.py            # Random Forest
│   ├── xgboost_model.py            # XGBoost
│   ├── model_karsilastirma.py      # Üç modelin karşılaştırma tablosu
│   ├── model_esik_analizi.py       # Random Forest karar eşiği analizi (doğrulama verisi)
│   ├── model_test_degerlendirme.py # Seçilen eşikle nihai test değerlendirmesi
│   └── tahmin.py                   # appid -> Al / Bekle önerisi
├── analiz/
│   ├── fiyat_analizi.py            # Keşifçi veri analizi (4 grafik üretir)
│   └── grafikler/                  # Üretilen grafikler (PNG)
├── arayuz/
│   └── app.py                      # Streamlit web arayüzü
├── docs/
│   └── model_raporu.md             # Model yöntem seçim ve sonuç raporu
├── tests/                          # Model testleri (pytest)
└── README.md
```

---

## Kurulum

**Gereksinimler:** Python 3.12 (GitHub Actions bu sürümle çalışır) ve `pip`.

```bash
# 1. Repoyu klonlayın
git clone <repo-adresi>
cd oyun-indirim-takipcisi

# 2. Sanal ortam oluşturun (önerilir)
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Bağımlılıkları kurun
pip install -r requirements.txt
```

**ITAD API anahtarı (yalnızca geçmiş veriyi yeniden çekmek için):** `itad_gecmis_cek.py` anahtarı `ITAD_KEY` ortam değişkeninden okur.

```bash
export ITAD_KEY="anahtarınız"    # Windows (PowerShell): $env:ITAD_KEY="anahtarınız"
```

> Repoda hazır `steam_fiyat_v2.db` ve `steam-fiyat/veri/*.csv` dosyaları bulunduğu için modeli, analizi ve arayüzü çalıştırmak için API anahtarına gerek yoktur.

---

## Kullanım

Aşağıdaki komutların hepsi **proje kök klasöründen** çalıştırılır; veri hattı scriptleri hariç (onlar `steam-fiyat/` içinden çalıştırılır, bkz. [Veri Hattı](#veri-hattı)).

### Al / Bekle tahmini

```bash
python -m model.tahmin
```

Örnek çıktı:

```text
OYUN İNDİRİM TAHMİNİ
-----------------------------------
Öneri: Al
Tahmin olasılığı: %69.73
```

Varsayılan olarak Elden Ring (`appid=1245620`) için çalışır. Farklı bir oyun için Python içinden:

```python
from model.tahmin import tahmin
karar, guven = tahmin(1091500)   # Cyberpunk 2077
```

### Model eğitimi ve karşılaştırma

```bash
python -m model.model_karsilastirma        # 3 modelin karşılaştırma tablosu
python -m model.model_esik_analizi         # Random Forest eşik analizi (doğrulama verisi)
python -m model.model_test_degerlendirme   # Nihai test sonuçları (eşik = 0.60)
python -m model.random_forest              # Tek model: lojistik_regresyon, xgboost_model da aynı şekilde
python -m model.baseline                   # Baseline ("her zaman Al")
```

### Keşifçi veri analizi

```bash
python analiz/fiyat_analizi.py
```

Grafikler `analiz/grafikler/` klasörüne kaydedilir.

### Streamlit arayüzü

```bash
streamlit run arayuz/app.py
```

Tarayıcıda açılan sayfada oyun adı yazılarak güncel fiyat, normal fiyat, indirim oranı ve fiyat geçmişi grafiği görüntülenir.

---

## Veri Hattı

Tüm scriptler `steam-fiyat/` klasörünün içinden çalıştırılmalıdır (dosya yolları göreli).

```bash
cd steam-fiyat
```

| Sıra | Komut | Ne yapar | Çıktı |
|---|---|---|---|
| 1 | `python oyun_listesi_olustur.py` | SteamSpy'dan popüler ücretli oyunlardan 300 tanesini seçer | `oyunlar.csv` |
| 2 | `python steam_toplayici_v2.py` | Her oyun için güncel fiyatı çeker, rapor yazar | `steam_fiyat_v2.db` |
| 3 | `python itad_gecmis_cek.py` | ITAD'dan geçmiş fiyat değişimlerini çeker (`ITAD_KEY` gerekir) | `veri/gecmis_itad_us.csv` |
| 4 | `python temizle.py` | Bot ve ITAD verisini günlük seriye çevirip birleştirir | `veri/temiz_veri.csv` |
| 5 | `python ozellik_cikar.py` | Model için özellik tablosu ve hedef değişkeni üretir | `veri/ozellikler.csv` |

> `temizle.py`, ITAD verisini `veri/gecmis_itad.csv` adıyla bekler. 3. adımın çıktısı `gecmis_itad_us.csv` olarak yazıldığı için dosyayı bu isimle kopyalayın/yeniden adlandırın ya da `temizle.py` içindeki `ITAD_CSV` değişkenini güncelleyin.

**Toplayıcı seçenekleri:**

```bash
python steam_toplayici_v2.py --rapor       # toplama yapmadan sadece son kayıtların raporunu yaz
python steam_toplayici_v2.py --cc us       # başka mağaza bölgesi
python steam_toplayici_v2.py --kur 36.5    # USD -> TL kuru verilirse fiyat_tl de yazılır
```

**Veritabanı şeması (`fiyat` tablosu):** `appid`, `isim`, `tarih`, `bolge`, `fiyat`, `normal_fiyat`, `indirim_yuzde`, `para_birimi`, `durum` (`Ücretli` / `Ücretsiz` / `Fiyat yok`), `fiyat_tl`. `(appid, tarih, bolge)` üçlüsü benzersizdir.

**Temizleme kuralları:** Yalnızca `Ücretli` kayıtlar alınır; fiyatı veya normal fiyatı 0 olan ve indirimi 0–100 dışında kalan satırlar elenir; tek para birimi tutulur.

---

## Makine Öğrenmesi Modeli

**Problem:** İkili sınıflandırma. Hedef değişken `hedef_indirim`:

* **Al (0):** Sonraki 30 gün içinde en az %10 indirim beklenmiyor.
* **Bekle (1):** Sonraki 30 gün içinde en az %10 indirim bekleniyor.

**Özellikler (11 adet):** `mevcut_fiyat`, `mevcut_indirim`, `min_fiyat`, `max_fiyat`, `fiyat_orani`, `ort_indirim`, `indirim_sayisi`, `son_indirimden_gecen_gun`, `ort_indirim_araligi`, `ay`, `haftanin_gunu`.

**Veri bölme:** Rastgele bölme yerine kronolojik bölme kullanılır. Eğitim, doğrulama ve test kümeleri arasında 30 günlük boşluk (purge gap) bırakılarak gelecek verisinin eğitime sızması engellenir.

| Veri kümesi | Örnek sayısı |
|---|---:|
| Eğitim | 2.421 |
| Doğrulama | 2.690 |
| Test | 5.741 |

**Model karşılaştırması** (varsayılan 0.50 eşiği, doğruluk):

| Model | Accuracy |
|---|---:|
| Lojistik Regresyon | 0.6112 |
| Random Forest | 0.6405 |
| XGBoost | 0.6293 |

Random Forest (300 ağaç, `class_weight="balanced"`) seçilmiş, karar eşiği doğrulama verisinde 0.30–0.80 aralığında taranarak **0.60** belirlenmiştir.

**Nihai test sonuçları** (Random Forest, eşik 0.60):

| Metrik | Al | Bekle |
|---|---:|---:|
| Precision | 0.44 | 0.70 |
| Recall | 0.71 | 0.44 |
| F1-score | 0.55 | 0.54 |

Genel doğruluk: **0.5426**. Ayrıntılı analiz, karışıklık matrisi ve yorumlar için [`docs/model_raporu.md`](docs/model_raporu.md) dosyasına bakın.

---

## Otomasyon (GitHub Actions)

`.github/workflows/gunluk.yml` her gün **06:15 UTC (09:15 Türkiye saati)** çalışır ve ayrıca Actions sekmesinden elle de başlatılabilir (`workflow_dispatch`).

1. Repoyu çeker, Python 3.12 kurar, `requests` kütüphanesini yükler.
2. `steam-fiyat/steam_toplayici_v2.py` ile günlük fiyatları toplar.
3. Veritabanı değiştiyse `steam_fiyat_v2.db` dosyasını `fiyat-botu` kullanıcısıyla commit'leyip repoya push'lar.

---

## Testler

```bash
# Model testleri (kök klasörden)
python -m pytest tests

# Veri bütünlüğü testleri
python -m pytest steam-fiyat/tests
```

* `tests/` altındaki testler modellerin eğitilebildiğini ve `tahmin()` fonksiyonunun geçerli çıktı verdiğini (`"Al"` / `"Bekle"`, 0–1 arası güven, geçersiz `appid` için `ValueError`) kontrol eder. Modeller her testte yeniden eğitildiği için biraz zaman alabilir.
* `steam-fiyat/tests/test_veri.py`; `temiz_veri.csv` ve `ozellikler.csv` dosyalarının varlığını, boş/NaN/inf değer içermediğini, fiyat ve indirim aralıklarının geçerli olduğunu doğrular.

---

## Bilinen Sınırlılıklar
* **Model performansı sınırlıdır:** Test doğruluğu yaklaşık %54'tür; model "Al" sınıfını iyi yakalarken "Bekle" örneklerinin önemli bölümünü yanlış sınıflandırır. Doğrulama ve test kümelerindeki sınıf dağılımı farklıdır (doğrulamada 259, testte 2.233 "Al" örneği).
* **Veri süresi kısadır:** Günlük bot verisi Ekim 2026'da birikmeye başlamıştır; geçmiş dönem ITAD verisiyle tamamlanmaktadır.
* **Fiyatlar USD cinsindendir:** Veritabanı ve arayüz dolar cinsinden fiyat gösterir; ITAD geçmişi `US` bölgesinden çekilir.
* **Model her tahminde yeniden eğitilir:** `tahmin()` kaydedilmiş bir model dosyası yerine her çağrıda Random Forest'ı baştan eğitir.


---

## Ekip ve Dallar

| Kişi | Sorumluluk | Dal |
|---|---|---|
| Betül | Veri hattı ve otomasyon | `betul-veri` |
| Azra | Makine öğrenmesi ve tahmin modeli | `model-egitimi` |
| Enes | Keşifçi analiz ve Streamlit arayüzü | `enes-analiz-arayuz` |

Ana geliştirme dalı `main`'dir; özellikler kendi dallarında geliştirilip `main`'e birleştirilir.
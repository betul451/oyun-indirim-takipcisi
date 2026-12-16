# Steam İndirim Takipçisi – Makine Öğrenmesi Model Raporu

## 1. Projenin Amacı

Bu çalışmanın amacı, Steam oyunlarının geçmiş fiyat ve indirim verilerini kullanarak gelecekte indirim gerçekleşme ihtimalini tahmin eden bir makine öğrenmesi sistemi geliştirmektir.

Sistem, kullanıcılara oyunları mevcut fiyatından satın almaları veya olası indirimi beklemeleri konusunda öneri sunmayı hedeflemektedir.

Tahmin problemi ikili sınıflandırma olarak ele alınmıştır:

- **Al (0):** Sonraki 30 gün içerisinde en az %10 indirim beklenmemektedir.
- **Bekle (1):** Sonraki 30 gün içerisinde en az %10 indirim beklenmektedir.

## 2. Veri Seti ve Özellikler

Model eğitiminde `ozellikler.csv` dosyası kullanılmıştır.

Modelin tahmin yapabilmesi için aşağıdaki özellikler kullanılmıştır:

- `mevcut_fiyat`
- `mevcut_indirim`
- `min_fiyat`
- `max_fiyat`
- `fiyat_orani`
- `ort_indirim`
- `indirim_sayisi`
- `son_indirimden_gecen_gun`
- `ort_indirim_araligi`
- `ay`
- `haftanin_gunu`

`appid`, `isim` ve `tarih` alanları model girdisi olarak kullanılmamıştır. Bu alanlar oyun kimliği ve kronolojik veri ayrımı gibi işlemlerde değerlendirilmiştir.

## 3. Kullanılan Algoritmalar

Çalışmada üç farklı makine öğrenmesi algoritması karşılaştırılmıştır.

### 3.1. Lojistik Regresyon

Lojistik Regresyon, ikili sınıflandırma problemlerinde kullanılan bir algoritmadır. Modelde StandardScaler ile özellikler ölçeklendirilmiş ve sınıf dengesizliğini dikkate almak için `class_weight="balanced"` parametresi kullanılmıştır.

### 3.2. Random Forest

Random Forest, birden fazla karar ağacının sonuçlarını birleştirerek tahmin yapan topluluk öğrenmesi algoritmasıdır.

Modelde 300 karar ağacı kullanılmış, sınıf dengesizliğini dikkate almak için `class_weight="balanced"` parametresi tercih edilmiştir.

### 3.3. XGBoost

XGBoost, ardışık karar ağaçları oluşturarak önceki ağaçların hatalarını azaltmayı amaçlayan bir boosting algoritmasıdır.

Modelde 300 ağaç, 0.05 öğrenme oranı ve 6 maksimum derinlik kullanılmıştır.

## 4. Veri Bölme ve Değerlendirme Yöntemi

Verilerin rastgele ayrılması yerine kronolojik bölme yöntemi kullanılmıştır. Böylece gelecekteki verilerin eğitim sürecine sızması engellenmeye çalışılmıştır.

Eğitim, doğrulama ve test kümeleri oluşturulurken veri kümeleri arasında 30 günlük boşluk (purge gap) bırakılmıştır.

Kullanılan veri bölme sonucunda:

| Veri kümesi | Örnek sayısı |
|---|---:|
| Eğitim | 2.421 |
| Doğrulama | 2.690 |
| Test | 5.741 |

Model karşılaştırması ve eşik seçimi eğitim/doğrulama verileri üzerinden yapılmıştır. Nihai değerlendirme için test verisi ayrı tutulmuştur.

## 5. Model Karşılaştırma Sonuçları

Modeller varsayılan 0.50 karar eşiğiyle değerlendirilmiştir.

| Model | Accuracy |
|---|---:|
| Lojistik Regresyon | 0.6112 |
| Random Forest | 0.6405 |
| XGBoost | 0.6293 |

Karşılaştırma sonucunda en yüksek doğruluk değerini Random Forest modeli elde etmiştir.

Ancak yalnızca doğruluk değeri yeterli görülmemiş; Al ve Bekle sınıflarının precision, recall ve F1 skorları da incelenmiştir.

## 6. Eşik Değeri Analizi

Random Forest modelinin karar eşiğini belirlemek amacıyla doğrulama verisi üzerinde 0.30 ile 0.80 arasında farklı eşik değerleri denenmiştir.

Al sınıfının F1 skorunu en yüksek yapan eşik değeri 0.60 olarak belirlenmiştir.

Bu eşikte doğrulama sonuçları:

| Metrik | Değer |
|---|---:|
| Al Precision | 0.1229 |
| Al Recall | 0.8456 |
| Al F1 | 0.2146 |
| Bekle Recall | 0.3571 |

Belirlenen 0.60 eşik değeri nihai test değerlendirmesinde değiştirilmeden kullanılmıştır.

## 7. Nihai Test Sonuçları

Random Forest modeli 0.60 eşik değeriyle daha önce kullanılmamış test verisi üzerinde değerlendirilmiştir.

| Metrik | Al | Bekle |
|---|---:|---:|
| Precision | 0.44 | 0.70 |
| Recall | 0.71 | 0.44 |
| F1-score | 0.55 | 0.54 |

Genel doğruluk (Accuracy): **0.5426**

Karışıklık matrisi:

| | Tahmin Al | Tahmin Bekle |
|---|---:|---:|
| Gerçek Al | 1587 | 646 |
| Gerçek Bekle | 1980 | 1528 |

Sonuçlara göre model gerçek Al örneklerinin %71'ini yakalamıştır. Bununla birlikte Bekle sınıfındaki örneklerin önemli bir bölümünü yanlışlıkla Al olarak sınıflandırmıştır.

## 8. Tahmin Servisi

Modelin gerçek tahminlerde kullanılabilmesi için `model/tahmin.py` dosyası geliştirilmiştir.

Tahmin servisi:

1. Oyun verisini `appid` üzerinden bulur.
2. Oyunun en güncel kaydını alır.
3. Random Forest modelini eğitim verisiyle eğitir.
4. Oyunun Bekle sınıfına ait olma olasılığını hesaplar.
5. 0.60 karar eşiğine göre Al veya Bekle önerisi üretir.

Örnek çalıştırma:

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

## 9. Sınırlılıklar ve Gelecek Çalışmalar

Modelin performansı veri dağılımına ve geçmiş fiyat davranışlarına bağlıdır.

Doğrulama ve test kümelerindeki sınıf dağılımlarının farklı olması, model performansını etkilemiş olabilir. Özellikle doğrulama kümesinde Al sınıfı 259 örnekten oluşurken test kümesinde 2233 örnek bulunmaktadır.

Gelecek çalışmalarda:

- Daha fazla geçmiş fiyat verisi toplanabilir.
- Sınıf dengesizliği üzerinde farklı yöntemler denenebilir.
- Hiperparametre optimizasyonu yapılabilir.
- Farklı karar eşikleri iş hedeflerine göre karşılaştırılabilir.
- Tahmin servisi kullanıcı arayüzüyle bütünleştirilebilir.

## 10. Sonuç

Bu çalışmada Steam oyunlarının fiyat ve indirim geçmişinden yararlanarak Al/Bekle önerisi üreten üç farklı sınıflandırma algoritması geliştirilmiş ve karşılaştırılmıştır.

Varsayılan eşikte en yüksek doğruluk Random Forest modelinde elde edilmiştir. Doğrulama verisi üzerinde yapılan eşik analizi sonucunda 0.60 değeri seçilmiş ve bu eşik test verisinde değerlendirilmiştir.

Sonuçlar, modelin Al sınıfını yakalama konusunda belirli bir başarı gösterdiğini ancak iki sınıf arasındaki tahmin dengesinin geliştirilmesi gerektiğini ortaya koymuştur.
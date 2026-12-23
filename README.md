# Elektrik dağıtım şebekesi için orman yangını risk haritası – 2026 pilot

Bu proje, bir elektrik dağıtım şirketinin hizmet bölgesinde (İzmir yarımadası, yaklaşık 1.089 km²) 2026 yangın sezonu için hazırlanmış orman yangını risk modelinin pilot çıktısıdır. Amaç, enerji hatlarının geçtiği alanlarda yangın riskini 100 m çözünürlükte göstererek bakım, budama ve sezon öncesi saha çalışmalarının önceliklendirilmesine altlık sağlamaktır.

Model iklim, arazi, bitki örtüsü ve insan etkisi değişkenlerini birlikte değerlendirir. Her hücreye 0–1 arasında bir risk skoru verir ve alanı beş risk sınıfına ayırır. Sonuçlar tablet, telefon ve masaüstünde açılabilen etkileşimli bir haritada sunulur.

## Açmak

- `index.html` dosyasını tarayıcıda açın. Veriler sayfanın içinde gömülü olduğu için ayrıca sunucu gerekmez. Sadece harita kütüphanesi (Leaflet) için internet bağlantısı gerekir.
- GitHub Pages açıksa sayfa `https://<kullanıcı>.github.io/<repo>/` adresinden de görüntülenir.

## İçerik

| Dosya | Açıklama |
|---|---|
| `index.html` | Harita ve özet grafikler (tek dosya, veri gömülü) |
| `data/risk_verisi.json` | Sayfadaki verinin ayrı kopyası |
| `scripts/hazirla.py` | Risk rasterını ve sınıf poligonlarını web verisine dönüştüren betik |

## Sayfada neler var

- **Harita:** 5 risk sınıfı ya da sürekli risk skoru (0–1). Bir noktaya dokununca skor ve sınıf görünür.
- **Sınıf alanları:** Modellenen 1.089 km²'nin 243 km²'si (%22) en yüksek risk sınıfında.
- **Değişken önemi:** İklim değişkenleri (yağış anomalisi, yaz rüzgârı, kış-bahar yağışı, su açığı, yaz maks. sıcaklığı) modelin yaklaşık %55'ini oluşturuyor.

## Şebeke işletmesi için kullanım

- Yüksek riskli koridorlarda hat bakımı ve bitki örtüsü yönetimi (budama, temizlik) önceliklendirmesi
- Sezon öncesi saha denetimlerinin planlanması
- Yangın sezonunda ekip ve ekipmanın yüksek riskli bölgelere yönlendirilmesi
- Gerektiğinde önleyici enerji kesintisi kararlarına destek

## Yöntem notu

Risk yüzeyi yumuşatılmış hâliyle, yaklaşık 100 m çözünürlükte. Sınıf eşikleri (skor): 0,571 / 0,620 / 0,679 / 0,755. Altlık harita kullanılmadı; mavi alanlar deniz ve model dışı alanlardır.

## Veriyi yeniden üretmek

```bash
pip install rasterio pyshp shapely pyproj pillow numpy
python scripts/hazirla.py <girdi_adı> data/risk_verisi.json
```

`<girdi_adı>.tif` (risk skoru) ve aynı ada sahip shapefile (`sinif` alanı ile risk sınıfı) gereklidir.

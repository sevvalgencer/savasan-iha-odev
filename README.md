# Savaşan İHA Avcı Drone Takım Ödevi

## Görev 1: Bozuk GNSS verisini temizleme
Bu görev, sıçramalı ve kopuk GNSS ölçümlerini temizleyip gerçek hedef rotasına ne kadar yaklaştığını ölçmeyi amaçlar. Tüm kod `01_gnss_cleaning/gnss_cleaning.ipynb` notebookundadır.

### Gereksinimler
Python 3.10 veya üzeri (proje 3.12 ile test edildi)
pandas, numpy, matplotlib, ipykernel

### Kurulum
Proje kökünde:
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### Çalıştırma
1. VS Code ile proje klasörünü açın.
2. `01_gnss_cleaning/gnss_cleaning.ipynb` dosyasını açın.
3. Kernel olarak `.venv` ortamını seçin.
4. Restart & Run All ile tüm hücreleri baştan çalıştırın.


### Çıktılar
Çalıştırma sonunda `01_gnss_cleaning/outputs/` klasörüne iki grafik kaydedilir:
- `ham_rota.png`: gerçek rota ve ham GNSS ölçümleri
- `temiz_rota.png`: gerçek rota, ham GNSS ve temizlenmiş rota

### Algoritma özeti
1. Veri okuma: CSV pandas ile okunur, boş değerler sayılır.
2. Sıçrama tespiti: Her geçerli ölçüm, son kabul edilen geçerli noktayla
   karşılaştırılır. Mesafe, aradaki süreyle orantılı 30 m eşiğini aşarsa ölçüm elenir. Elenen ölçüm referans olmaz.
3. Boşlukları doldurma: Boş ve elenen ölçümler, zaman ekseninde doğrusal interpolasyonl
   (`interpolate(method="index")`) doldurulur.
4. Değerlendirme: Ham ve temizlenmiş rotanın gerçek rotaya ortalama mesafesi hesaplanır.

### Video

### GitHub

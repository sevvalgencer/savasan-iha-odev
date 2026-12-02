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
.venv\Scripts\activate       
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


## Görev 3: Basit 2D Yakalama ve Sınır Kontrolü
Drone (0, 0) noktasından başlıyor ve sabit hızla hareket eden bir hedefi takip ediyor. İki senaryo simüle edildi: dairesel hedefin yakalanması ve kaçan hedefte sınır kontrolü. Tüm kod `C:\savasan-iha-odev\03_basit_2D_yakalama_sınır_kontrolu\simulasyon.py` notebookundadır.

### Gereksinimler
Python 3.10 veya üzeri (proje 3.12 ile test edildi)
matplotlib, ffmpeg 

### Çalıştırma
`simulasyon.py` dosyasını çalıştırın. Sırasıyla:
1. İki senaryo hesaplanır, sonuçlar terminale yazılır.
2. Yan yana animasyon `outputs/simulasyon.mp4` olarak kaydedilir.
3. Her senaryonun son durum resmi `outputs/` içine yazılır.
4. Animasyon penceresi açılır. Kapatınca program biter.
Çıktılar her zaman scriptin yanındaki `outputs` klasörüne kaydedilir.

### Ayarlar
dt = 0,1 s (ödev örneği)
drone_hiz = 7 m/s (benim seçim)
vurus_mesafe = 1 m (ödev örneği)
saha = 50 m, x ve y E [-50, 50] (ödev örneği)
bitis_zamani = 12 s (benim seçim)
hedef_hiz = 5 m/s (benim seçim)
yaricap = 30 m (benim seçim)
baslangic_x = 20 m (benim seçim)
kacma_hizi = 15 m/s (benim seçim)

Drone hızı: Dairesel hedefte drone'un hedeften hızlı olması gerekiyor. 5 m/s'de yakalama olmadı. 7 m/s'de vuruş 5,8 saniyede gerçekleşti.

Bitiş süresi: Döngü olayda zaten erken duruyor (5,8 s ve 7,2 s). 12 saniye, hiçbir olay gerçekleşmezse döngünün sonsuza gitmesini önleyen bir sınır.

### Senaryolar
- Dairesel hedef: Yarıçap 30 m, w = 5 / 30 rad/s. Konum: x = 30 * cos(wt), y = 30 * sin(wt). Drone her adımda en fazla 0,7 m ilerliyor. 5,8 saniyede vuruş.
- Kaçan hedef: Hedef x = 20 + 15t konumunda uzaklaşıyor. Drone x = 7t konumunda ilerliyor. 7,2 saniyede sınır ihlali, drone x = 50,4 m.

### Zorlandığım yerler
1. İki senaryo tek animasyonda. Olay adımları farklı (58 ve 72). Her panel kendi olay karesinde duruyor, toplam kare sayısı en uzun senaryoya göre ayarlandı.
2. Liste uzunlukları. Drone ve hedef listelerinin aynı karede eşleşmesi için hedef listesinin başına başlangıç noktasını ekledim.

## Sonuçlar
Senaryo 1: Vuruş, 5,8 saniyede. Drone konumu (17,71 ; 24,12).
Senaryo 2: Sınır ihlali, 7,2 saniyede. Drone konumu (50,4 ; 0).

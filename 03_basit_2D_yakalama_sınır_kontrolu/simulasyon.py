import math
import os
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.animation import FuncAnimation, FFMpegWriter

os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs("outputs", exist_ok=True)

# AYARLAR
dt = 0.1             # zaman adımı 
drone_hiz = 7.0      # drone hızı 
vurus_mesafe = 1.0   # bu mesafenin altına inerse vuruş
saha = 50.0          # saha x ve y için -50 ile 50 arasında
bitis_zamani = 12.0  # en fazla kaç saniye simüle edilecek

# Senaryo 1 (dairesel hedef)
hedef_hiz = 5.0      # hedefin hızı 
yaricap = 30.0       # dairesel yörüngenin yarıçapı 
omega = hedef_hiz / yaricap   # açısal hız 

# Senaryo 2 (kaçan düz hedef)
baslangic_x = 20.0   # hedefin başlangıç x konumu 
kacma_hizi = 15.0    # hedefin x yönündeki hızı 


# 1) HESAPLAMA: bir senaryonun tüm konumlarını hesaplar
def hesapla(senaryo):
    t = 0.0
    drone_x = 0.0
    drone_y = 0.0

    drone_xler = [drone_x]
    drone_yler = [drone_y]
    hedef_xler = []
    hedef_yler = []

    vuruldu = False
    ihlal = False
    vurus_zamani = 0.0
    ihlal_zamani = 0.0

    while t < bitis_zamani:
        t = t + dt

        # Hedefin yeni konumu
        if senaryo == 1:
            hedef_x = yaricap * math.cos(omega * t)
            hedef_y = yaricap * math.sin(omega * t)
        else:
            hedef_x = baslangic_x + kacma_hizi * t
            hedef_y = 0.0

        # Drone hedefe doğru ilerler
        fark_x = hedef_x - drone_x
        fark_y = hedef_y - drone_y
        mesafe = math.sqrt(fark_x * fark_x + fark_y * fark_y) # pisagor
        if mesafe > 0:
            adim = min(drone_hiz * dt, mesafe)
            drone_x = drone_x + adim * fark_x / mesafe   # yön ve yeni konum
            drone_y = drone_y + adim * fark_y / mesafe

        drone_xler.append(drone_x)
        drone_yler.append(drone_y)
        hedef_xler.append(hedef_x)
        hedef_yler.append(hedef_y)

        # Vuruş kontrolü
        yeni_fark_x = hedef_x - drone_x
        yeni_fark_y = hedef_y - drone_y
        yeni_mesafe = math.sqrt(yeni_fark_x * yeni_fark_x + yeni_fark_y * yeni_fark_y)
        if yeni_mesafe < vurus_mesafe and not vuruldu:
            vuruldu = True
            vurus_zamani = t
            break

        # Sınır kontrolü
        if (abs(drone_x) > saha or abs(drone_y) > saha) and not ihlal:
            ihlal = True
            ihlal_zamani = t
            break

    # Hedef listesinin başına başlangıç noktasını ekle
    if senaryo == 1:
        hedef_xler.insert(0, yaricap)
    else:
        hedef_xler.insert(0, baslangic_x)
    hedef_yler.insert(0, 0.0)

    return {
        "senaryo": senaryo,
        "drone_xler": drone_xler, "drone_yler": drone_yler,
        "hedef_xler": hedef_xler, "hedef_yler": hedef_yler,
        "vuruldu": vuruldu, "vurus_zamani": vurus_zamani,
        "ihlal": ihlal, "ihlal_zamani": ihlal_zamani,
    }



# 2) SON DURUM RESMİ (PNG)
def statik_ciz(s):
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.add_patch(Rectangle((-saha, -saha), 2 * saha, 2 * saha,
                           fill=False, edgecolor="black", label="Uçuş sahası"))
    ax.plot(s["hedef_xler"], s["hedef_yler"], "g--", label="Hedef yolu")
    ax.plot(s["drone_xler"], s["drone_yler"], "b-", label="Drone yolu")
    ax.plot(0, 0, "ko", label="Başlangıç")
    if s["vuruldu"]:
        ax.plot(s["drone_xler"][-1], s["drone_yler"][-1], "r*",
                markersize=18, label="Vuruş")
    if s["ihlal"]:
        k = int(round(s["ihlal_zamani"] / dt))
        ax.plot(s["drone_xler"][k], s["drone_yler"][k], "mX",
                markersize=14, label="Sınır ihlali")
    ax.set_xlim(-saha - 10, saha + 60)
    ax.set_ylim(-saha - 10, saha + 10)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title(f"Senaryo {s['senaryo']}")
    ax.legend(loc="upper left", fontsize=8)
    return fig


# 3) HAREKETLİ SİMÜLASYON 
def panel_hazirla(ax, s):
    drone_xler, drone_yler = s["drone_xler"], s["drone_yler"]
    hedef_xler, hedef_yler = s["hedef_xler"], s["hedef_yler"]

    ax.add_patch(Rectangle((-saha, -saha), 2 * saha, 2 * saha,
                           fill=False, edgecolor="black"))
    ax.set_xlim(-saha - 10, saha + 60)
    ax.set_ylim(-saha - 10, saha + 10)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title(f"Senaryo {s['senaryo']}: "
                 + ("dairesel hedef" if s["senaryo"] == 1 else "kaçan hedef"))

    iz_drone, = ax.plot([], [], "b-")
    iz_hedef, = ax.plot([], [], "g--")
    nokta_drone, = ax.plot([], [], "bo", markersize=9)
    nokta_hedef, = ax.plot([], [], "gs", markersize=9)

    # Sol üstte zaman
    zaman_yazi = ax.text(0.02, 0.97, "", transform=ax.transAxes, va="top",
                         family="monospace",
                         bbox=dict(facecolor="white", alpha=0.8))
    # Sağ üstte uyarı (koşul sağlanınca görünür)
    uyari = ax.text(0.98, 0.97, "", transform=ax.transAxes, ha="right", va="top",
                    fontsize=12, fontweight="bold", color="red", visible=False,
                    bbox=dict(facecolor="white", edgecolor="red", alpha=0.9))

    # Olay adımı: vuruşta son kayıt, sınır ihlalinde ihlalin olduğu kayıt
    if s["ihlal"]:
        olay_adim = int(round(s["ihlal_zamani"] / dt))
        olay_metni = "SINIR İHLALİ"
    else:
        olay_adim = len(drone_xler) - 1
        olay_metni = "VURUŞ GERÇEKLEŞTİ" if s["vuruldu"] else None

    def guncelle(i):
        # Panel olay anından sonra son konumda durur
        a = min(i, olay_adim)
        zaman = a * dt
        iz_drone.set_data(drone_xler[:a + 1], drone_yler[:a + 1])
        iz_hedef.set_data(hedef_xler[:a + 1], hedef_yler[:a + 1])
        nokta_drone.set_data([drone_xler[a]], [drone_yler[a]])
        nokta_hedef.set_data([hedef_xler[a]], [hedef_yler[a]])
        zaman_yazi.set_text(f"t = {zaman:.1f} sn")

        # Uyarı
        if olay_metni is not None and i >= olay_adim:
            uyari.set_text(olay_metni)
            uyari.set_visible(True)
        else:
            uyari.set_visible(False)

    return guncelle, olay_adim


def ikili_animasyon(s1, s2):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    guncelle1, son1 = panel_hazirla(ax1, s1)
    guncelle2, son2 = panel_hazirla(ax2, s2)

    bekleme = int(3 / dt)                       # sonuç yazısı 3 saniye kalsın
    toplam = max(son1, son2) + bekleme + 1

    def kare(i):
        guncelle1(i)
        guncelle2(i)

    anim = FuncAnimation(fig, kare, frames=toplam, interval=dt * 1000, repeat=False)
    return fig, anim


# ANA PROGRAM
s1 = hesapla(1)
s2 = hesapla(2)

print("--- Senaryo 1 ---")
if s1["vuruldu"]:
    print(f"VURUŞ GERÇEKLEŞTİ, geçen süre = {s1['vurus_zamani']:.1f} sn")
print("--- Senaryo 2 ---")
if s2["ihlal"]:
    k = int(round(s2["ihlal_zamani"] / dt))
    print(f"SINIR İHLALİ, t = {s2['ihlal_zamani']:.1f} sn, "
          f"konum = ({s2['drone_xler'][k]:.1f}, {s2['drone_yler'][k]:.1f})")

# Canlı pencere ve video: iki senaryo yan yana
fig_ikili, anim = ikili_animasyon(s1, s2)
anim.save("outputs/simulasyon.mp4", writer=FFMpegWriter(fps=10))
print("Kaydedildi: outputs/simulasyon.mp4")

# Her senaryonun son durum resmi
for s_ in (s1, s2):
    f = statik_ciz(s_)
    f.savefig(f"outputs/senaryo{s_['senaryo']}.png", dpi=150)
    plt.close(f)                     
print("Kaydedildi: outputs/senaryo1.png, outputs/senaryo2.png")

plt.show()
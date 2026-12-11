from app.modules.module_1.implementations import (
    DepoServisi,
    KirilganUrun,
    SogukZincirUrun,
    StandartUrun,
)
from app.modules.module_1.repository import UrunDeposu

from app.modules.module_1.exceptions import DepoHatasi
from app.modules.module_2.base import GecersizSiparisHatasi, SiparisKalemi
from app.modules.module_2.implementations import (
    ExpresSiparis,
    KurumsalSiparis,
    SiparisServisi,
    StandartSiparis,
)
from app.modules.module_2.repository import SiparisDeposu



def depo_hazirla():
    depo_servisi = DepoServisi(UrunDeposu())
    depo_servisi.urun_ekle(StandartUrun(1, "TSH-01", "Tişört", 20, "A-1", "Kutu"))
    depo_servisi.urun_ekle(KirilganUrun(2, "CAM-01", "Cam Bardak", 8, "B-2", 3))
    depo_servisi.urun_ekle(SogukZincirUrun(3, "SUT-01", "Süt", 30, "C-1", 4))
    return depo_servisi


def stok_yazdir(depo_servisi, skular):
    for sku in skular:
        print(" ", depo_servisi.sku_ile_ara(sku))


def depo_raporu_yazdir(depo_servisi):
    for anahtar, deger in depo_servisi.doluluk_raporu().items():
        print(" ", anahtar, ":", deger)


def siparis_senaryosu(depo_servisi, skular):
    siparis_servisi = SiparisServisi(SiparisDeposu(), depo_servisi)

    print("\n--- 2) Siparişler oluşturulur ---")
    siparisler = [
        StandartSiparis(1, "Ali", [SiparisKalemi("TSH-01", 5, 100)], 3),
        ExpresSiparis(2, "Ayşe", [SiparisKalemi("CAM-01", 3, 50)], 40),
        KurumsalSiparis(3, "Ali", [SiparisKalemi("SUT-01", 100, 20)], 10),
    ]
    for siparis in siparisler:
        siparis_servisi.siparis_olustur(siparis)
        print(" ", siparis)

    print("\n--- 3) Onay: stok kontrol edilir ve düşülür ---")
    for numara in (1, 2, 3):
        try:
            siparis_servisi.siparis_onayla(numara)
            print(f"  Sipariş {numara} onaylandı")
        except (GecersizSiparisHatasi, DepoHatasi) as hata:
            print(f"  Sipariş {numara} onaylanamadı: {hata}")
    stok_yazdir(depo_servisi, skular)

    print("\n--- 4) Paketleme ve iptal kuralları ---")
    siparis_servisi.siparis_paketle(1)
    for numara in (1, 2):
        try:
            siparis_servisi.siparis_iptal_et(numara)
            print(f"  Sipariş {numara} iptal edildi, stok geri eklendi")
        except GecersizSiparisHatasi as hata:
            print(f"  Sipariş {numara} iptal edilemedi: {hata}")
    stok_yazdir(depo_servisi, skular)

    print("\n--- 5) Sipariş raporları ---")
    print(" ", siparis_servisi.turune_gore_toplam_hesapla())
    print(" ", siparis_servisi.gunluk_rapor())


def main():
    skular = ["TSH-01", "CAM-01", "SUT-01"]

    print("--- 1) Ürünler depoya eklenir ---")
    depo_servisi = depo_hazirla()
    stok_yazdir(depo_servisi, skular)

    siparis_senaryosu(depo_servisi, skular)

    print("\n--- 6) Depo doluluk raporu ---")
    depo_raporu_yazdir(depo_servisi)


if __name__ == "__main__":
    main()
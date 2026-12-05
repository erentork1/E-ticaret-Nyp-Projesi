from app.modules.module_1.exceptions import DepoHatasi
from app.modules.module_1.implementations import (
    DepoServisi,
    KirilganUrun,
    SogukZincirUrun,
    StandartUrun,
)
from app.modules.module_1.repository import UrunDeposu


def calistir():
    servis = DepoServisi(UrunDeposu())
    urunler = [
        StandartUrun(1, "TSH-01", "Tişört", 20, "A-1", "Kutu"),
        KirilganUrun(2, "CAM-01", "Cam Bardak", 8, "B-2", 3),
        SogukZincirUrun(3, "SUT-01", "Süt", 30, "C-1", 4),
    ]
    for urun in urunler:
        servis.urun_ekle(urun)

    print("--- Depodaki ürünler ---")
    for urun in urunler:
        print(urun)

    print("\n--- Çok biçimlilik: aynı metot, farklı sonuç ---")
    for urun in urunler:
        print(urun.saklama_gereksinimi_getir(), "|", urun.depolama_maliyeti_hesapla())

    print("\n--- Miktar azaltma ve durum değişimi ---")
    print("TSH-01 kalan:", servis.miktar_azalt("TSH-01", 15))
    print(servis.sku_ile_ara("TSH-01"))

    print("\n--- Rafa taşıma ---")
    servis.urun_tasi("SUT-01", "C-2")
    print(servis.sku_ile_ara("SUT-01"))

    print("\n--- Kritik ürünler ---")
    for urun in servis.kritik_urunleri_listele():
        print(urun)

    print("\n--- Hata yönetimi ---")
    islemler = [
        lambda: servis.miktar_azalt("TSH-01", 500),
        lambda: servis.miktar_arttir("TSH-01", -5),
        lambda: servis.sku_ile_ara("YOK-99"),
        lambda: servis.urun_ekle(StandartUrun(9, "TSH-01", "Kopya", 5, "A-3", "Kutu")),
    ]
    for islem in islemler:
        try:
            islem()
        except DepoHatasi as hata:
            print("Hata yakalandı:", hata)

    print("\n--- Doluluk raporu ---")
    for anahtar, deger in servis.doluluk_raporu().items():
        print(anahtar, ":", deger)


if __name__ == "__main__":
    calistir()
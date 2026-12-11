from app.modules.module_1.exceptions import DepoHatasi
from app.modules.module_1.implementations import (
    DepoServisi,
    KirilganUrun,
    SogukZincirUrun,
    StandartUrun,
)
from app.modules.module_1.repository import UrunDeposu
from app.modules.module_1.hareket import HareketDefteri

def calistir():
    servis = DepoServisi(UrunDeposu(), HareketDefteri())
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

    print("\n--- Stok hareket geçmişi ---")
    for hareket in servis.hareket_gecmisi("TSH-01"):
        print(hareket)
    print("Net değişim:", servis.net_degisim("TSH-01"))

    print("\n--- Raporlar ---")
    print("Konum doluluk (%):", servis.konum_doluluk_yuzdesi(100))
    print("Tür bazlı adet:", servis.tur_bazli_adet())
    print("Kritik ürün raporu:", servis.kritik_urun_raporu())
    print("Stoksuz oranı (%):", servis.stoksuz_oran())

    print("\n--- Sıralama ve filtre ---")
    for urun in servis.miktara_gore_sirala(ters=True):
        print(urun.ad, urun.miktar)
    print("10-40 arası:", [urun.sku for urun in servis.miktar_araligina_gore_filtrele(10, 40)])
    print("En pahalı depolanan:", servis.en_pahali_depolanan())
    print("Ortalama miktar:", servis.ortalama_miktar())

if __name__ == "__main__":
    calistir()
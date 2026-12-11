from app.modules.module_1.exceptions import DepoHatasi
from app.modules.module_2.base import GecersizSiparisHatasi, SiparisKalemi
from app.modules.module_2.implementations import (
    ExpresSiparis,
    KurumsalSiparis,
    SiparisServisi,
    StandartSiparis,
)
from app.modules.module_2.repository import SiparisDeposu
from app.modules.module_2.rapor import RaporServisi, TeslimatTahmini

class SahteDepoServisi:

    def __init__(self, stoklar):
        self._stoklar = dict(stoklar)

    def stok_var_mi(self, sku, miktar):
        return self._stoklar.get(sku, 0) >= miktar

    def stok_dus(self, sku, miktar):
        if not self.stok_var_mi(sku, miktar):
            raise DepoHatasi(f"Stok düşülemedi: {sku}")
        self._stoklar[sku] -= miktar
        return self._stoklar[sku]

    def stok_geri_ekle(self, sku, miktar):
        self._stoklar[sku] = self._stoklar.get(sku, 0) + miktar
        return self._stoklar[sku]

    def stok_getir(self, sku):
        return self._stoklar.get(sku, 0)


def calistir():
    depo = SahteDepoServisi({"TSH-01": 20, "CAM-01": 8})
    siparis_deposu = SiparisDeposu()
    servis = SiparisServisi(siparis_deposu, depo)
    servis.siparis_olustur(StandartSiparis(1, "Ali", [SiparisKalemi("TSH-01", 2, 100)], 3))
    servis.siparis_olustur(ExpresSiparis(2, "Ayşe", [SiparisKalemi("CAM-01", 3, 50)], 40))
    servis.siparis_olustur(KurumsalSiparis(3, "Ali", [SiparisKalemi("TSH-01", 100, 90)], 10))

    print("--- Çok biçimlilik: tür başına tutar ---")
    for siparis in servis.musteriye_gore_listele("Ali") + servis.musteriye_gore_listele("Ayşe"):
        print(siparis)

    print("\n--- Onay ve stok düşme ---")
    servis.siparis_onayla(1)
    print("TSH-01 stok:", depo.stok_getir("TSH-01"))

    print("\n--- Hata yönetimi: yetersiz stok ---")
    try:
        servis.siparis_onayla(3)
    except GecersizSiparisHatasi as hata:
        print("Hata yakalandı:", hata)
    print("TSH-01 stok (değişmedi):", depo.stok_getir("TSH-01"))

    print("\n--- Paketleme ve paketlenmiş siparişi iptal denemesi ---")
    servis.siparis_paketle(1)
    try:
        servis.siparis_iptal_et(1)
    except GecersizSiparisHatasi as hata:
        print("Hata yakalandı:", hata)

    print("\n--- Onaylı siparişi iptal, stok geri eklenir ---")
    servis.siparis_onayla(2)
    print("CAM-01 onay sonrası:", depo.stok_getir("CAM-01"))
    servis.siparis_iptal_et(2)
    print("CAM-01 iptal sonrası:", depo.stok_getir("CAM-01"))

    print("\n--- Türe göre toplam ve günlük rapor ---")
    print(servis.turune_gore_toplam_hesapla())
    print(servis.gunluk_rapor())

    print("\n--- Rapor ve teslimat tahmini ---")
    rapor = RaporServisi(siparis_deposu)
    print("Tür bazlı ciro:", rapor.tur_bazli_ciro())
    print("İptal oranı (%):", rapor.iptal_orani())
    print("En çok sipariş veren:", rapor.en_cok_siparis_veren())
    print("Tahmini teslimatlar:", rapor.tahmini_teslimatlar())
    print("Özet:", rapor.ozet())

if __name__ == "__main__":
    calistir()
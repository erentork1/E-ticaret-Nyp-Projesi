from app.modules.module_1.implementations import (
    DepoServisi,
    KirilganUrun,
    SogukZincirUrun,
    StandartUrun,
)
from app.modules.module_1.repository import UrunDeposu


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
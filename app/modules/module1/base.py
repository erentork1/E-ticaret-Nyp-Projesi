from abc import ABC, abstractmethod
from enum import Enum

from .exceptions import YetersizStokHatasi, GecersizMiktarHatasi


class StokDurumu(Enum):
    STOKTA = "in_stock"
    AZ_STOK = "low_stock"
    STOK_YOK = "out_of_stock"

class StokUrunTabani(ABC):
    KRITIK_ESIK = 10

    def __init__(self, urun_no, sku, ad, miktar, konum):
        self._urun_no = urun_no
        self.sku = sku
        self.ad = ad
        self.miktar = miktar
        self.konum = konum

    @property
    def urun_no(self):
        return self._urun_no

    @property
    def sku(self):
        return self._sku

    @sku.setter
    def sku(self, deger):
        if not StokUrunTabani.sku_gecerli_mi(deger):
            raise ValueError("SKU boş olamaz.")
        self._sku = deger.strip()

    @property
    def ad(self):
        return self._ad

    @ad.setter
    def ad(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise ValueError("Ürün adı boş olamaz.")
        self._ad = deger.strip()

    @property
    def miktar(self):
        return self._miktar

    @miktar.setter
    def miktar(self, deger):
        if not StokUrunTabani.miktar_gecerli_mi(deger):
            raise GecersizMiktarHatasi(deger)
        self._miktar = deger

    @property
    def konum(self):
        return self._konum

    @konum.setter
    def konum(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise ValueError("Konum boş olamaz.")
        self._konum = deger.strip()

    @property
    def durum(self):
        if self._miktar == 0:
            return StokDurumu.STOK_YOK
        if self._miktar <= self.KRITIK_ESIK:
            return StokDurumu.AZ_STOK
        return StokDurumu.STOKTA

    @abstractmethod
    def saklama_gereksinimi_getir(self):
        pass

    @abstractmethod
    def depolama_maliyeti_hesapla(self):
        pass

    def arttir(self, miktar):
        if not StokUrunTabani.miktar_gecerli_mi(miktar) or miktar == 0:
            raise GecersizMiktarHatasi(miktar)
        self._miktar += miktar

    def azalt(self, miktar):
        if not StokUrunTabani.miktar_gecerli_mi(miktar) or miktar == 0:
            raise GecersizMiktarHatasi(miktar)
        if miktar > self._miktar:
            raise YetersizStokHatasi(self._sku, miktar, self._miktar)
        self._miktar -= miktar

    def __str__(self):
        return f"[{self._sku}] {self._ad} - {self._miktar} adet - {self._konum} - {self.durum.value}"

    @staticmethod
    def sku_gecerli_mi(sku):
        return isinstance(sku, str) and bool(sku.strip())

    @staticmethod
    def miktar_gecerli_mi(miktar):
        return isinstance(miktar, int) and not isinstance(miktar, bool) and miktar >= 0

    @classmethod
    def sozlukten_uret(cls, veri):
        return cls(veri["urun_no"], veri["sku"], veri["ad"], veri["miktar"], veri["konum"])

    @classmethod
    def satirdan_uret(cls, satir):
        parcalar = [parca.strip() for parca in satir.split(",")]
        return cls(parcalar[0], parcalar[1], parcalar[2], int(parcalar[3]), parcalar[4])
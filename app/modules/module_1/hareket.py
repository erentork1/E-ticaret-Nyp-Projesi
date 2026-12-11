from datetime import datetime
from enum import Enum

from .exceptions import GecersizMiktarHatasi


class HareketTuru(Enum):
    GIRIS = "giris"
    CIKIS = "cikis"


class StokHareketi:

    def __init__(self, sku, tur, miktar, aciklama="", zaman=None):
        if not StokHareketi.tur_gecerli_mi(tur):
            raise ValueError("Hareket türü HareketTuru olmalı.")
        self._sku = sku
        self._tur = tur
        self.miktar = miktar
        self._aciklama = aciklama
        self._zaman = zaman or datetime.now()

    @property
    def sku(self):
        return self._sku

    @property
    def tur(self):
        return self._tur

    @property
    def aciklama(self):
        return self._aciklama

    @property
    def zaman(self):
        return self._zaman

    @property
    def miktar(self):
        return self._miktar

    @miktar.setter
    def miktar(self, deger):
        if not isinstance(deger, int) or isinstance(deger, bool) or deger <= 0:
            raise GecersizMiktarHatasi(deger)
        self._miktar = deger

    def isaretli_miktar(self):
        return self._miktar if self._tur == HareketTuru.GIRIS else -self._miktar

    def __str__(self):
        return f"{self._zaman:%d.%m.%Y %H:%M} | {self._sku} | {self._tur.value} | {self._miktar}"

    @staticmethod
    def tur_gecerli_mi(tur):
        return isinstance(tur, HareketTuru)

    @classmethod
    def giris_olustur(cls, sku, miktar, aciklama=""):
        return cls(sku, HareketTuru.GIRIS, miktar, aciklama)

    @classmethod
    def cikis_olustur(cls, sku, miktar, aciklama=""):
        return cls(sku, HareketTuru.CIKIS, miktar, aciklama)


class HareketDefteri:

    def __init__(self):
        self._kayitlar = []

    def ekle(self, hareket):
        if not isinstance(hareket, StokHareketi):
            raise ValueError("Deftere yalnızca StokHareketi eklenebilir.")
        self._kayitlar.append(hareket)

    def hepsini_getir(self):
        return list(self._kayitlar)

    def sku_ile_filtrele(self, sku):
        return [h for h in self._kayitlar if h.sku == sku]

    def ture_gore_filtrele(self, tur):
        return [h for h in self._kayitlar if h.tur == tur]

    def toplam(self, sku, tur):
        return sum(h.miktar for h in self._kayitlar if h.sku == sku and h.tur == tur)

    def net_degisim(self, sku):
        return sum(h.isaretli_miktar() for h in self._kayitlar if h.sku == sku)

    def sayi(self):
        return len(self._kayitlar)

    def temizle(self):
        self._kayitlar.clear()
from abc import ABC, abstractmethod
from datetime import date
from enum import Enum


class GecersizSiparisHatasi(Exception):
    pass


class SiparisDurumu(Enum):
    OLUSTURULDU = "created"
    ONAYLANDI = "approved"
    PAKETLENDI = "packed"
    IPTAL = "cancelled"


class SiparisKalemi:

    def __init__(self, sku, miktar, birim_fiyat):
        self.sku = sku
        self.miktar = miktar
        self.birim_fiyat = birim_fiyat

    @property
    def sku(self):
        return self._sku

    @sku.setter
    def sku(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise GecersizSiparisHatasi("SKU boş olamaz.")
        self._sku = deger.strip()

    @property
    def miktar(self):
        return self._miktar

    @miktar.setter
    def miktar(self, deger):
        if not isinstance(deger, int) or isinstance(deger, bool) or deger <= 0:
            raise GecersizSiparisHatasi("Miktar pozitif tam sayı olmalı.")
        self._miktar = deger

    @property
    def birim_fiyat(self):
        return self._birim_fiyat

    @birim_fiyat.setter
    def birim_fiyat(self, deger):
        if not isinstance(deger, (int, float)) or isinstance(deger, bool) or deger <= 0:
            raise GecersizSiparisHatasi("Birim fiyat pozitif sayı olmalı.")
        self._birim_fiyat = deger

    def satir_toplami(self):
        return self._miktar * self._birim_fiyat


class SiparisTabani(ABC):
    IZINLI_GECISLER = {
        SiparisDurumu.OLUSTURULDU: [SiparisDurumu.ONAYLANDI, SiparisDurumu.IPTAL],
        SiparisDurumu.ONAYLANDI: [SiparisDurumu.PAKETLENDI, SiparisDurumu.IPTAL],
        SiparisDurumu.PAKETLENDI: [],
        SiparisDurumu.IPTAL: [],
    }

    def __init__(self, siparis_no, musteri_adi, urunler, siparis_tarihi=None):
        self._siparis_no = siparis_no
        self.musteri_adi = musteri_adi
        self.urunler = urunler
        self._siparis_tarihi = siparis_tarihi or date.today()
        self._durum = SiparisDurumu.OLUSTURULDU

    @property
    def siparis_no(self):
        return self._siparis_no

    @property
    def musteri_adi(self):
        return self._musteri_adi

    @musteri_adi.setter
    def musteri_adi(self, deger):
        if not SiparisTabani.ad_gecerli_mi(deger):
            raise GecersizSiparisHatasi("Müşteri adı boş olamaz.")
        self._musteri_adi = deger.strip()

    @property
    def urunler(self):
        return list(self._urunler)

    @urunler.setter
    def urunler(self, deger):
        if not isinstance(deger, list) or not deger:
            raise GecersizSiparisHatasi("Sipariş en az bir ürün içermeli.")
        self._urunler = list(deger)

    @property
    def siparis_tarihi(self):
        return self._siparis_tarihi

    @property
    def durum(self):
        return self._durum

    @property
    def toplam_tutar(self):
        return self.toplam_hesapla()

    @abstractmethod
    def toplam_hesapla(self):
        pass

    @abstractmethod
    def siparis_turu_getir(self):
        pass

    def ara_toplam_hesapla(self):
        return sum(kalem.satir_toplami() for kalem in self._urunler)

    def kalem_ekle(self, kalem):
        if not isinstance(kalem, SiparisKalemi):
            raise GecersizSiparisHatasi("Yalnızca SiparisKalemi eklenebilir.")
        self._urunler.append(kalem)

    def durum_degistir(self, yeni_durum):
        if not SiparisTabani.gecis_gecerli_mi(self._durum, yeni_durum):
            raise GecersizSiparisHatasi(f"{self._durum.value} durumundan bu geçiş yapılamaz.")
        self._durum = yeni_durum

    def __str__(self):
        return f"[{self._siparis_no}] {self._musteri_adi} - {self.siparis_turu_getir()} - {self.toplam_hesapla()} TL - {self._durum.value}"

    @staticmethod
    def gecis_gecerli_mi(eski, yeni):
        return yeni in SiparisTabani.IZINLI_GECISLER.get(eski, [])

    @staticmethod
    def ad_gecerli_mi(ad):
        return isinstance(ad, str) and bool(ad.strip())

    @classmethod
    def sozlukten_uret(cls, veri):
        kalemler = [SiparisKalemi(**kalem) for kalem in veri["urunler"]]
        return cls(veri["siparis_no"], veri["musteri_adi"], kalemler, **veri.get("ekstra", {}))

    @classmethod
    def bugunden_uret(cls, siparis_no, musteri_adi, urunler, **ekstra):
        return cls(siparis_no, musteri_adi, urunler, **ekstra)
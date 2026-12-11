from datetime import date, timedelta

from .base import SiparisDurumu
from .implementations import ExpresSiparis, KurumsalSiparis, StandartSiparis


class TeslimatTahmini:
    EKSPRES_GUN = 1
    KURUMSAL_GUN = 2
    VARSAYILAN_GUN = 5

    @staticmethod
    def gun_sayisi(siparis):
        if isinstance(siparis, StandartSiparis):
            return siparis.teslimat_gun
        if isinstance(siparis, ExpresSiparis):
            return TeslimatTahmini.EKSPRES_GUN
        if isinstance(siparis, KurumsalSiparis):
            return TeslimatTahmini.KURUMSAL_GUN
        return TeslimatTahmini.VARSAYILAN_GUN

    @classmethod
    def tahmini_tarih(cls, siparis):
        return siparis.siparis_tarihi + timedelta(days=cls.gun_sayisi(siparis))

    @classmethod
    def gecikti_mi(cls, siparis, bugun):
        return cls.tahmini_tarih(siparis) < bugun


class RaporServisi:

    def __init__(self, siparis_deposu):
        self._deposu = siparis_deposu

    def _gecerli_siparisler(self):
        return [s for s in self._deposu.hepsini_getir() if s.durum != SiparisDurumu.IPTAL]

    def tur_bazli_ciro(self):
        sonuc = {}
        for siparis in self._gecerli_siparisler():
            tur = siparis.siparis_turu_getir()
            sonuc[tur] = sonuc.get(tur, 0) + siparis.toplam_hesapla()
        return sonuc

    def gunluk_ciro(self):
        sonuc = {}
        for siparis in self._gecerli_siparisler():
            sonuc[siparis.siparis_tarihi] = sonuc.get(siparis.siparis_tarihi, 0) + siparis.toplam_hesapla()
        return sonuc

    def iptal_orani(self):
        siparisler = self._deposu.hepsini_getir()
        if not siparisler:
            return 0.0
        iptal = len(self._deposu.duruma_gore_filtrele(SiparisDurumu.IPTAL))
        return
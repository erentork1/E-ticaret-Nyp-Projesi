from .base import GecersizSiparisHatasi, SiparisDurumu


class MusteriProfili:

    def __init__(self, musteri_adi, siparisler):
        self.musteri_adi = musteri_adi
        self._siparisler = list(siparisler)

    @property
    def musteri_adi(self):
        return self._musteri_adi

    @musteri_adi.setter
    def musteri_adi(self, deger):
        if not MusteriProfili.ad_gecerli_mi(deger):
            raise GecersizSiparisHatasi("Müşteri adı boş olamaz.")
        self._musteri_adi = deger.strip()

    @property
    def siparisler(self):
        return list(self._siparisler)

    def _gecerliler(self):
        return [s for s in self._siparisler if s.durum != SiparisDurumu.IPTAL]

    def siparis_sayisi(self):
        return len(self._siparisler)

    def iptal_sayisi(self):
        return len(self._siparisler) - len(self._gecerliler())

    def toplam_harcama(self):
        return sum(s.toplam_hesapla() for s in self._gecerliler())

    def ortalama_harcama(self):
        gecerliler = self._gecerliler()
        if not gecerliler:
            return 0.0
        return round(self.toplam_harcama() / len(gecerliler), 1)

    def en_pahali_siparis(self):
        gecerliler = self._gecerliler()
        if not gecerliler:
            return None
        return max(gecerliler, key=lambda s: s.toplam_hesapla())

    def tur_dagilimi(self):
        sonuc = {}
        for siparis in self._gecerliler():
            tur = siparis.siparis_turu_getir()
            sonuc[tur] = sonuc.get(tur, 0) + 1
        return sonuc

    def seviye(self):
        return MusteriProfili.seviye_hesapla(self.toplam_harcama())

    @staticmethod
    def ad_gecerli_mi(ad):
        return isinstance(ad, str) and bool(ad.strip())

    @staticmethod
    def seviye_hesapla(harcama):
        if harcama >= 2000:
            return "Altın"
        if harcama >= 500:
            return "Gümüş"
        return "Standart"

    @classmethod
    def depodan_olustur(cls, musteri_adi, siparis_deposu):
        return cls(musteri_adi, siparis_deposu.musteriye_gore_filtrele(musteri_adi))

    @classmethod
    def bos_olustur(cls, musteri_adi):
        return cls(musteri_adi, [])
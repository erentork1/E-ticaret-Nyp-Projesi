from .base import GecersizSiparisHatasi, SiparisDurumu


class KargoUcreti:
    UCRETSIZ_ESIK = 500
    TEMEL_UCRET = 30

    @staticmethod
    def tutar_gecerli_mi(tutar):
        return isinstance(tutar, (int, float)) and not isinstance(tutar, bool) and tutar >= 0

    @classmethod
    def hesapla(cls, tutar):
        if not cls.tutar_gecerli_mi(tutar):
            raise GecersizSiparisHatasi("Tutar negatif veya sayı dışı olamaz.")
        return 0 if tutar >= cls.UCRETSIZ_ESIK else cls.TEMEL_UCRET

    @classmethod
    def siparis_icin(cls, siparis):
        return cls.hesapla(siparis.toplam_hesapla())


class SiparisSorgu:

    def __init__(self, siparis_deposu):
        self._deposu = siparis_deposu

    def _gecerliler(self):
        return [s for s in self._deposu.hepsini_getir() if s.durum != SiparisDurumu.IPTAL]

    def tutara_gore_sirala(self, ters=False):
        return sorted(self._deposu.hepsini_getir(), key=lambda s: s.toplam_hesapla(), reverse=ters)

    def tarihe_gore_sirala(self, ters=False):
        return sorted(self._deposu.hepsini_getir(), key=lambda s: s.siparis_tarihi, reverse=ters)

    def musteriye_gore_sirala(self):
        return sorted(self._deposu.hepsini_getir(), key=lambda s: s.musteri_adi.lower())

    def tutar_araligina_gore_filtrele(self, alt, ust):
        if not KargoUcreti.tutar_gecerli_mi(alt) or not KargoUcreti.tutar_gecerli_mi(ust) or alt > ust:
            raise GecersizSiparisHatasi("Tutar aralığı geçersiz.")
        return [s for s in self._deposu.hepsini_getir() if alt <= s.toplam_hesapla() <= ust]

    def sku_iceren_siparisler(self, sku):
        return [s for s in self._deposu.hepsini_getir() if any(k.sku == sku for k in s.urunler)]

    def musteri_adi_ara(self, parca):
        aranan = parca.strip().lower()
        return [s for s in self._deposu.hepsini_getir() if aranan in s.musteri_adi.lower()]

    def turune_gore_listele(self, tur):
        return [s for s in self._deposu.hepsini_getir() if isinstance(s, tur)]

    def en_pahali_n(self, adet=3):
        return self.tutara_gore_sirala(ters=True)[:adet]

    def siparis_urun_adedi(self, siparis_no):
        return sum(k.miktar for k in self._deposu.id_ile_bul(siparis_no).urunler)

    def toplam_urun_adedi(self):
        return sum(k.miktar for s in self._gecerliler() for k in s.urunler)

    def sku_satis_raporu(self):
        sonuc = {}
        for siparis in self._gecerliler():
            for kalem in siparis.urunler:
                sonuc[kalem.sku] = sonuc.get(kalem.sku, 0) + kalem.miktar
        return sonuc

    def en_cok_satilan_sku(self):
        rapor = self.sku_satis_raporu()
        if not rapor:
            return None
        return max(rapor, key=rapor.get)

    def kargo_ucreti_toplami(self):
        return sum(KargoUcreti.siparis_icin(s) for s in self._gecerliler())

    def siparis_ozeti(self, siparis_no):
        siparis = self._deposu.id_ile_bul(siparis_no)
        return {
            "siparis_no": siparis.siparis_no,
            "musteri": siparis.musteri_adi,
            "tur": siparis.siparis_turu_getir(),
            "tutar": siparis.toplam_hesapla(),
            "kargo": KargoUcreti.siparis_icin(siparis),
            "urun_adedi": self.siparis_urun_adedi(siparis_no),
        }
from .base import StokUrunTabani


class StandartUrun(StokUrunTabani):

    def __init__(self, urun_no, sku, ad, miktar, konum, paketleme_turu):
        super().__init__(urun_no, sku, ad, miktar, konum)
        self.paketleme_turu = paketleme_turu

    @property
    def paketleme_turu(self):
        return self._paketleme_turu

    @paketleme_turu.setter
    def paketleme_turu(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise ValueError("Paketleme türü boş olamaz.")
        self._paketleme_turu = deger.strip()

    def saklama_gereksinimi_getir(self):
        return f"Normal raf, paketleme: {self._paketleme_turu}"

    def depolama_maliyeti_hesapla(self):
        return self._miktar * 1.0


class KirilganUrun(StokUrunTabani):

    def __init__(self, urun_no, sku, ad, miktar, konum, koruma_seviyesi):
        super().__init__(urun_no, sku, ad, miktar, konum)
        self.koruma_seviyesi = koruma_seviyesi

    @property
    def koruma_seviyesi(self):
        return self._koruma_seviyesi

    @koruma_seviyesi.setter
    def koruma_seviyesi(self, deger):
        if not isinstance(deger, int) or isinstance(deger, bool) or not 1 <= deger <= 5:
            raise ValueError("Koruma seviyesi 1 ile 5 arasında olmalı.")
        self._koruma_seviyesi = deger

    def saklama_gereksinimi_getir(self):
        return f"Darbeden korunmalı, koruma seviyesi: {self._koruma_seviyesi}"

    def depolama_maliyeti_hesapla(self):
        return self._miktar * (1.0 + self._koruma_seviyesi * 0.5)


class SogukZincirUrun(StokUrunTabani):

    def __init__(self, urun_no, sku, ad, miktar, konum, saklama_sicakligi):
        super().__init__(urun_no, sku, ad, miktar, konum)
        self.saklama_sicakligi = saklama_sicakligi

    @property
    def saklama_sicakligi(self):
        return self._saklama_sicakligi

    @saklama_sicakligi.setter
    def saklama_sicakligi(self, deger):
        if not isinstance(deger, (int, float)) or isinstance(deger, bool) or not -40 <= deger <= 15:
            raise ValueError("Saklama sıcaklığı -40 ile 15 derece arasında olmalı.")
        self._saklama_sicakligi = deger

    def saklama_gereksinimi_getir(self):
        return f"Soğutmalı depo, sıcaklık: {self._saklama_sicakligi} derece"

    def depolama_maliyeti_hesapla(self):
        return self._miktar * 5.0
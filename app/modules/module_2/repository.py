from .base import GecersizSiparisHatasi


class SiparisDeposu:
    def __init__(self):
        self._siparisler = {}

    def ekle(self, siparis):
        if siparis.siparis_no in self._siparisler:
            raise GecersizSiparisHatasi(f"Bu sipariş numarası zaten kayıtlı: {siparis.siparis_no}")
        self._siparisler[siparis.siparis_no] = siparis

    def sil(self, siparis_no):
        if siparis_no not in self._siparisler:
            raise GecersizSiparisHatasi(f"Sipariş bulunamadı: {siparis_no}")
        del self._siparisler[siparis_no]

    def id_ile_bul(self, siparis_no):
        if siparis_no not in self._siparisler:
            raise GecersizSiparisHatasi(f"Sipariş bulunamadı: {siparis_no}")
        return self._siparisler[siparis_no]

    def musteriye_gore_filtrele(self, musteri_adi):
        ad = musteri_adi.strip().lower()
        return [s for s in self._siparisler.values() if s.musteri_adi.lower() == ad]

    def duruma_gore_filtrele(self, durum):
        return [s for s in self._siparisler.values() if s.durum == durum]

    def hepsini_getir(self):
        return list(self._siparisler.values())
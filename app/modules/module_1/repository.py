from .exceptions import UrunBulunamadiHatasi, TekrarUrunHatasi


class UrunDeposu:

    def __init__(self):
        self._urunler = {}

    def ekle(self, urun):
        if urun.urun_no in self._urunler:
            raise TekrarUrunHatasi(urun.sku)
        if any(kayit.sku == urun.sku for kayit in self._urunler.values()):
            raise TekrarUrunHatasi(urun.sku)
        self._urunler[urun.urun_no] = urun

    def sil(self, urun_no):
        if urun_no not in self._urunler:
            raise UrunBulunamadiHatasi(urun_no)
        del self._urunler[urun_no]

    def id_ile_bul(self, urun_no):
        if urun_no not in self._urunler:
            raise UrunBulunamadiHatasi(urun_no)
        return self._urunler[urun_no]

    def sku_ile_bul(self, sku):
        for urun in self._urunler.values():
            if urun.sku == sku:
                return urun
        raise UrunBulunamadiHatasi(sku)

    def duruma_gore_filtrele(self, durum):
        return [urun for urun in self._urunler.values() if urun.durum == durum]

    def konuma_gore_filtrele(self, konum):
        return [urun for urun in self._urunler.values() if urun.konum == konum]

    def hepsini_getir(self):
        return list(self._urunler.values())
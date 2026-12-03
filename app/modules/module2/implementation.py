from .base import SiparisTabani, GecersizSiparisHatasi


class StandartSiparis(SiparisTabani):

    def __init__(self, siparis_no, musteri_adi, urunler, teslimat_gun, siparis_tarihi=None):
        super().__init__(siparis_no, musteri_adi, urunler, siparis_tarihi)
        self.teslimat_gun = teslimat_gun

    @property
    def teslimat_gun(self):
        return self._teslimat_gun

    @teslimat_gun.setter
    def teslimat_gun(self, deger):
        if not isinstance(deger, int) or isinstance(deger, bool) or deger <= 0:
            raise GecersizSiparisHatasi("Teslimat süresi pozitif tam sayı olmalı.")
        self._teslimat_gun = deger

    def toplam_hesapla(self):
        return self.ara_toplam_hesapla()

    def siparis_turu_getir(self):
        return "Standart"


class ExpresSiparis(SiparisTabani):

    def __init__(self, siparis_no, musteri_adi, urunler, ekspres_ucret, siparis_tarihi=None):
        super().__init__(siparis_no, musteri_adi, urunler, siparis_tarihi)
        self.ekspres_ucret = ekspres_ucret

    @property
    def ekspres_ucret(self):
        return self._ekspres_ucret

    @ekspres_ucret.setter
    def ekspres_ucret(self, deger):
        if not isinstance(deger, (int, float)) or isinstance(deger, bool) or deger < 0:
            raise GecersizSiparisHatasi("Ekspres ücret negatif olamaz.")
        self._ekspres_ucret = deger

    def toplam_hesapla(self):
        return self.ara_toplam_hesapla() + self._ekspres_ucret

    def siparis_turu_getir(self):
        return "Ekspres"


class KurumsalSiparis(SiparisTabani):

    def __init__(self, siparis_no, musteri_adi, urunler, kurumsal_indirim, siparis_tarihi=None):
        super().__init__(siparis_no, musteri_adi, urunler, siparis_tarihi)
        self.kurumsal_indirim = kurumsal_indirim

    @property
    def kurumsal_indirim(self):
        return self._kurumsal_indirim

    @kurumsal_indirim.setter
    def kurumsal_indirim(self, deger):
        if not isinstance(deger, (int, float)) or isinstance(deger, bool) or not 0 <= deger <= 100:
            raise GecersizSiparisHatasi("Kurumsal indirim 0 ile 100 arasında olmalı.")
        self._kurumsal_indirim = deger

    def toplam_hesapla(self):
        return self.ara_toplam_hesapla() * (1 - self._kurumsal_indirim / 100)

    def siparis_turu_getir(self):
        return "Kurumsal"
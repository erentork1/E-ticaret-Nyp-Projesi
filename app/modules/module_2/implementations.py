from datetime import date

from app.modules.module_1.exceptions import DepoHatasi

from .base import SiparisTabani, SiparisDurumu, GecersizSiparisHatasi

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
class SiparisServisi:

    def __init__(self, siparis_deposu, depo_servisi):
        self._siparis_deposu = siparis_deposu
        self._depo_servisi = depo_servisi

    def siparis_olustur(self, siparis):
        self._siparis_deposu.ekle(siparis)
        return siparis

    def siparis_onayla(self, siparis_no):
        siparis = self._siparis_deposu.id_ile_bul(siparis_no)
        if not SiparisTabani.gecis_gecerli_mi(siparis.durum, SiparisDurumu.ONAYLANDI):
            raise GecersizSiparisHatasi("Bu sipariş onaylanamaz.")
        for kalem in siparis.urunler:
            if not self._depo_servisi.stok_var_mi(kalem.sku, kalem.miktar):
                raise GecersizSiparisHatasi(f"Stok yetersiz: {kalem.sku}")
        dusulenler = []
        try:
            for kalem in siparis.urunler:
                self._depo_servisi.stok_dus(kalem.sku, kalem.miktar)
                dusulenler.append(kalem)
        except DepoHatasi as hata:
            for kalem in dusulenler:
                self._depo_servisi.stok_geri_ekle(kalem.sku, kalem.miktar)
            raise GecersizSiparisHatasi(f"Stok düşülemedi: {hata}")
        siparis.durum_degistir(SiparisDurumu.ONAYLANDI)
        return siparis

    def siparis_paketle(self, siparis_no):
        siparis = self._siparis_deposu.id_ile_bul(siparis_no)
        siparis.durum_degistir(SiparisDurumu.PAKETLENDI)
        return siparis

    def siparis_iptal_et(self, siparis_no):
        siparis = self._siparis_deposu.id_ile_bul(siparis_no)
        eski_durum = siparis.durum
        siparis.durum_degistir(SiparisDurumu.IPTAL)
        if eski_durum == SiparisDurumu.ONAYLANDI:
            for kalem in siparis.urunler:
                self._depo_servisi.stok_geri_ekle(kalem.sku, kalem.miktar)
        return siparis

    def turune_gore_toplam_hesapla(self):
        toplamlar = {}
        for siparis in self._siparis_deposu.hepsini_getir():
            tur = siparis.siparis_turu_getir()
            toplamlar[tur] = toplamlar.get(tur, 0) + siparis.toplam_hesapla()
        return toplamlar

    def musteriye_gore_listele(self, musteri_adi):
        return self._siparis_deposu.musteriye_gore_filtrele(musteri_adi)

    def gunluk_rapor(self, tarih=None):
        tarih = tarih or date.today()
        siparisler = [s for s in self._siparis_deposu.hepsini_getir() if s.siparis_tarihi == tarih]
        gecerliler = [s for s in siparisler if s.durum != SiparisDurumu.IPTAL]
        return {
            "tarih": tarih,
            "siparis_sayisi": len(siparisler),
            "iptal_sayisi": len(siparisler) - len(gecerliler),
            "toplam_tutar": sum(s.toplam_hesapla() for s in gecerliler),
        }
    def siparis_getir(self, siparis_no):
        return self._siparis_deposu.id_ile_bul(siparis_no)

    def duruma_gore_listele(self, durum):
        return self._siparis_deposu.duruma_gore_filtrele(durum)

    def tarihe_gore_listele(self, tarih):
        return [s for s in self._siparis_deposu.hepsini_getir() if s.siparis_tarihi == tarih]

    def musteri_toplam_harcama(self, musteri_adi):
        siparisler = self._siparis_deposu.musteriye_gore_filtrele(musteri_adi)
        return sum(s.toplam_hesapla() for s in siparisler if s.durum != SiparisDurumu.IPTAL)

    def en_cok_harcayan_musteri(self):
        harcamalar = {}
        for siparis in self._siparis_deposu.hepsini_getir():
            if siparis.durum != SiparisDurumu.IPTAL:
                harcamalar[siparis.musteri_adi] = harcamalar.get(siparis.musteri_adi, 0) + siparis.toplam_hesapla()
        if not harcamalar:
            return None
        return max(harcamalar.items(), key=lambda cift: cift[1])

    def durum_ozeti(self):
        ozet = {}
        for siparis in self._siparis_deposu.hepsini_getir():
            ozet[siparis.durum.value] = ozet.get(siparis.durum.value, 0) + 1
        return ozet

    def en_pahali_siparis(self):
        siparisler = self._siparis_deposu.hepsini_getir()
        if not siparisler:
            return None
        return max(siparisler, key=lambda s: s.toplam_hesapla())

    def ucretsiz_kargo_mu(self, siparis_no, esik=500):
        return self.siparis_getir(siparis_no).toplam_hesapla() >= esik

    def iptal_edilebilir_mi(self, siparis_no):
        siparis = self.siparis_getir(siparis_no)
        return SiparisTabani.gecis_gecerli_mi(siparis.durum, SiparisDurumu.IPTAL)

    def toplu_onayla(self, numaralar):
        onaylanan = []
        reddedilen = {}
        for numara in numaralar:
            try:
                self.siparis_onayla(numara)
                onaylanan.append(numara)
            except GecersizSiparisHatasi as hata:
                reddedilen[numara] = str(hata)
        return {"onaylanan": onaylanan, "reddedilen": reddedilen}
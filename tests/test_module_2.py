import pytest
from datetime import date, timedelta


from app.modules.module_1.exceptions import DepoHatasi
from app.modules.module_2.base import (
    GecersizSiparisHatasi,
    SiparisDurumu,
    SiparisKalemi,
    SiparisTabani,
)
from app.modules.module_2.implementations import (
    ExpresSiparis,
    KurumsalSiparis,
    SiparisServisi,
    StandartSiparis,
)
from app.modules.module_2.repository import SiparisDeposu
from app.modules.module_2.rapor import RaporServisi, TeslimatTahmini
from app.modules.module_2.analiz import KargoUcreti, SiparisSorgu

class SahteDepoServisi:

    def __init__(self, stoklar):
        self.stoklar = dict(stoklar)

    def stok_var_mi(self, sku, miktar):
        return self.stoklar.get(sku, 0) >= miktar

    def stok_dus(self, sku, miktar):
        if self.stoklar.get(sku, 0) < miktar:
            raise DepoHatasi(f"Stok düşülemedi: {sku}")
        self.stoklar[sku] -= miktar
        return self.stoklar[sku]

    def stok_geri_ekle(self, sku, miktar):
        self.stoklar[sku] = self.stoklar.get(sku, 0) + miktar
        return self.stoklar[sku]


class HepsiVarDiyenDepo(SahteDepoServisi):

    def stok_var_mi(self, sku, miktar):
        return True


@pytest.fixture
def kalemler():
    return [SiparisKalemi("TSH-01", 2, 100), SiparisKalemi("CAM-01", 1, 50)]


@pytest.fixture
def depo():
    return SahteDepoServisi({"TSH-01": 20, "CAM-01": 8})


@pytest.fixture
def servis(depo):
    return SiparisServisi(SiparisDeposu(), depo)


def test_siparis_olusturma(kalemler):
    siparis = StandartSiparis(1, "Ali", kalemler, 3)
    assert siparis.siparis_no == 1
    assert siparis.musteri_adi == "Ali"
    assert siparis.durum == SiparisDurumu.OLUSTURULDU
    assert len(siparis.urunler) == 2


def test_soyut_sinif_olusturulamaz(kalemler):
    with pytest.raises(TypeError):
        SiparisTabani(1, "Ali", kalemler)


def test_bos_musteri_adi_reddedilir(kalemler):
    with pytest.raises(GecersizSiparisHatasi):
        StandartSiparis(1, "  ", kalemler, 3)


def test_bos_urun_listesi_reddedilir():
    with pytest.raises(GecersizSiparisHatasi):
        StandartSiparis(1, "Ali", [], 3)


def test_kalem_gecersiz_miktar():
    with pytest.raises(GecersizSiparisHatasi):
        SiparisKalemi("TSH-01", 0, 100)


def test_kalem_gecersiz_fiyat():
    with pytest.raises(GecersizSiparisHatasi):
        SiparisKalemi("TSH-01", 1, -5)


def test_teslimat_gun_gecersiz(kalemler):
    with pytest.raises(GecersizSiparisHatasi):
        StandartSiparis(1, "Ali", kalemler, 0)


def test_ekspres_ucret_metin_reddedilir(kalemler):
    with pytest.raises(GecersizSiparisHatasi):
        ExpresSiparis(1, "Ali", kalemler, "abc")


def test_kurumsal_indirim_gecersiz(kalemler):
    with pytest.raises(GecersizSiparisHatasi):
        KurumsalSiparis(1, "Ali", kalemler, 150)


def test_durum_gecisi_gecerli(kalemler):
    siparis = StandartSiparis(1, "Ali", kalemler, 3)
    siparis.durum_degistir(SiparisDurumu.ONAYLANDI)
    siparis.durum_degistir(SiparisDurumu.PAKETLENDI)
    assert siparis.durum == SiparisDurumu.PAKETLENDI


def test_durum_gecisi_gecersiz(kalemler):
    siparis = StandartSiparis(1, "Ali", kalemler, 3)
    with pytest.raises(GecersizSiparisHatasi):
        siparis.durum_degistir(SiparisDurumu.PAKETLENDI)


def test_durum_elle_degistirilemez(kalemler):
    with pytest.raises(AttributeError):
        StandartSiparis(1, "Ali", kalemler, 3).durum = SiparisDurumu.IPTAL


def test_statik_gecis_gecerli_mi():
    assert SiparisTabani.gecis_gecerli_mi(SiparisDurumu.OLUSTURULDU, SiparisDurumu.ONAYLANDI) is True
    assert SiparisTabani.gecis_gecerli_mi(SiparisDurumu.PAKETLENDI, SiparisDurumu.IPTAL) is False


def test_bugunden_uret(kalemler):
    siparis = StandartSiparis.bugunden_uret(1, "Ali", kalemler, teslimat_gun=3)
    assert siparis.musteri_adi == "Ali"


def test_tutar_standart(kalemler):
    assert StandartSiparis(1, "Ali", kalemler, 3).toplam_hesapla() == 250


def test_tutar_ekspres(kalemler):
    assert ExpresSiparis(1, "Ali", kalemler, 40).toplam_hesapla() == 290


def test_tutar_kurumsal(kalemler):
    assert KurumsalSiparis(1, "Ali", kalemler, 10).toplam_hesapla() == 225.0


def test_cok_bicimlilik_tur_adi(kalemler):
    siparisler = [
        StandartSiparis(1, "Ali", kalemler, 3),
        ExpresSiparis(2, "Ali", kalemler, 40),
        KurumsalSiparis(3, "Ali", kalemler, 10),
    ]
    assert [s.siparis_turu_getir() for s in siparisler] == ["Standart", "Ekspres", "Kurumsal"]


def test_repository_ekle_ve_bul(kalemler):
    deposu = SiparisDeposu()
    siparis = StandartSiparis(1, "Ali", kalemler, 3)
    deposu.ekle(siparis)
    assert deposu.id_ile_bul(1) is siparis


def test_repository_tekrar_numara_reddedilir(kalemler):
    deposu = SiparisDeposu()
    deposu.ekle(StandartSiparis(1, "Ali", kalemler, 3))
    with pytest.raises(GecersizSiparisHatasi):
        deposu.ekle(StandartSiparis(1, "Veli", kalemler, 3))


def test_repository_sil(kalemler):
    deposu = SiparisDeposu()
    deposu.ekle(StandartSiparis(1, "Ali", kalemler, 3))
    deposu.sil(1)
    assert deposu.hepsini_getir() == []


def test_repository_olmayan_bulunamaz():
    with pytest.raises(GecersizSiparisHatasi):
        SiparisDeposu().id_ile_bul(99)


def test_repository_musteriye_gore_filtre(kalemler):
    deposu = SiparisDeposu()
    deposu.ekle(StandartSiparis(1, "Ali", kalemler, 3))
    deposu.ekle(StandartSiparis(2, "Veli", kalemler, 3))
    deposu.ekle(StandartSiparis(3, "ali", kalemler, 3))
    assert len(deposu.musteriye_gore_filtrele("Ali")) == 2


def test_repository_duruma_gore_filtre(kalemler):
    deposu = SiparisDeposu()
    onayli = StandartSiparis(1, "Ali", kalemler, 3)
    onayli.durum_degistir(SiparisDurumu.ONAYLANDI)
    deposu.ekle(onayli)
    deposu.ekle(StandartSiparis(2, "Veli", kalemler, 3))
    assert len(deposu.duruma_gore_filtrele(SiparisDurumu.ONAYLANDI)) == 1
    assert len(deposu.duruma_gore_filtrele(SiparisDurumu.OLUSTURULDU)) == 1


def test_onay_stogu_dusurur(servis, depo, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_onayla(1)
    assert depo.stoklar == {"TSH-01": 18, "CAM-01": 7}


def test_onay_durumu_gunceller(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    assert servis.siparis_onayla(1).durum == SiparisDurumu.ONAYLANDI


def test_yetersiz_stokta_onay_reddedilir(servis, depo):
    servis.siparis_olustur(StandartSiparis(1, "Ali", [SiparisKalemi("TSH-01", 100, 10)], 3))
    with pytest.raises(GecersizSiparisHatasi):
        servis.siparis_onayla(1)
    assert depo.stoklar["TSH-01"] == 20


def test_kismi_hatada_geri_alma(kalemler):
    depo = HepsiVarDiyenDepo({"TSH-01": 20, "CAM-01": 0})
    servis = SiparisServisi(SiparisDeposu(), depo)
    siparis = StandartSiparis(1, "Ali", kalemler, 3)
    servis.siparis_olustur(siparis)
    with pytest.raises(GecersizSiparisHatasi):
        servis.siparis_onayla(1)
    assert depo.stoklar["TSH-01"] == 20
    assert siparis.durum == SiparisDurumu.OLUSTURULDU


def test_olusturulmus_siparis_iptali_stogu_degistirmez(servis, depo, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_iptal_et(1)
    assert depo.stoklar == {"TSH-01": 20, "CAM-01": 8}


def test_onayli_siparis_iptali_stogu_geri_ekler(servis, depo, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_onayla(1)
    servis.siparis_iptal_et(1)
    assert depo.stoklar == {"TSH-01": 20, "CAM-01": 8}


def test_paketlenmis_siparis_iptal_edilemez(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_onayla(1)
    servis.siparis_paketle(1)
    with pytest.raises(GecersizSiparisHatasi):
        servis.siparis_iptal_et(1)


def test_onaylanmadan_paketlenemez(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    with pytest.raises(GecersizSiparisHatasi):
        servis.siparis_paketle(1)


def test_musteriye_gore_listele(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_olustur(StandartSiparis(2, "Veli", kalemler, 3))
    assert len(servis.musteriye_gore_listele("Ali")) == 1


def test_turune_gore_toplam(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_olustur(ExpresSiparis(2, "Ali", kalemler, 40))
    assert servis.turune_gore_toplam_hesapla() == {"Standart": 250, "Ekspres": 290}


def test_gunluk_rapor(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_olustur(StandartSiparis(2, "Veli", kalemler, 3))
    servis.siparis_iptal_et(2)
    rapor = servis.gunluk_rapor()
    assert rapor["siparis_sayisi"] == 2
    assert rapor["iptal_sayisi"] == 1
    assert rapor["toplam_tutar"] == 250

def test_musteri_toplam_harcama(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_olustur(ExpresSiparis(2, "Ali", kalemler, 40))
    assert servis.musteri_toplam_harcama("Ali") == 540


def test_iptal_edilen_harcamaya_girmez(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_olustur(ExpresSiparis(2, "Ali", kalemler, 40))
    servis.siparis_iptal_et(2)
    assert servis.musteri_toplam_harcama("Ali") == 250


def test_olmayan_musteri_harcamasi_sifir(servis):
    assert servis.musteri_toplam_harcama("Yok") == 0


def test_siparis_getir(servis, kalemler):
    siparis = servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    assert servis.siparis_getir(1) is siparis


def test_olmayan_siparis_getirilemez(servis):
    with pytest.raises(GecersizSiparisHatasi):
        servis.siparis_getir(99)


def test_duruma_gore_listele(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_olustur(StandartSiparis(2, "Veli", kalemler, 3))
    servis.siparis_onayla(1)
    assert len(servis.duruma_gore_listele(SiparisDurumu.ONAYLANDI)) == 1
    assert len(servis.duruma_gore_listele(SiparisDurumu.OLUSTURULDU)) == 1


def test_durum_ozeti(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_olustur(StandartSiparis(2, "Veli", kalemler, 3))
    servis.siparis_onayla(1)
    assert servis.durum_ozeti() == {"approved": 1, "created": 1}


def test_ucretsiz_kargo(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    assert servis.ucretsiz_kargo_mu(1) is False
    assert servis.ucretsiz_kargo_mu(1, esik=200) is True


def test_en_pahali_siparis(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    pahali = servis.siparis_olustur(ExpresSiparis(2, "Veli", kalemler, 40))
    assert servis.en_pahali_siparis() is pahali


def test_en_pahali_siparis_bos_depoda_none(servis):
    assert servis.en_pahali_siparis() is None


def test_en_cok_harcayan_musteri(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_olustur(ExpresSiparis(2, "Veli", kalemler, 40))
    assert servis.en_cok_harcayan_musteri() == ("Veli", 290)


def test_en_cok_harcayan_bos_depoda_none(servis):
    assert servis.en_cok_harcayan_musteri() is None


def test_tarihe_gore_listele(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    assert len(servis.tarihe_gore_listele(date.today())) == 1
    assert servis.tarihe_gore_listele(date.today() + timedelta(days=1)) == []


def test_toplu_onayla(servis, depo, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    servis.siparis_olustur(StandartSiparis(2, "Veli", [SiparisKalemi("TSH-01", 100, 10)], 3))
    sonuc = servis.toplu_onayla([1, 2, 99])
    assert sonuc["onaylanan"] == [1]
    assert set(sonuc["reddedilen"]) == {2, 99}
    assert depo.stoklar["TSH-01"] == 18


def test_iptal_edilebilir_mi(servis, kalemler):
    servis.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    assert servis.iptal_edilebilir_mi(1) is True
    servis.siparis_onayla(1)
    servis.siparis_paketle(1)
    assert servis.iptal_edilebilir_mi(1) is False

@pytest.fixture
def rapor_deposu(kalemler):
    deposu = SiparisDeposu()
    deposu.ekle(StandartSiparis(1, "Ali", kalemler, 3))
    deposu.ekle(ExpresSiparis(2, "Veli", kalemler, 40))
    deposu.ekle(KurumsalSiparis(3, "Ali", kalemler, 10))
    return deposu


def test_teslimat_gun_sayisi(kalemler):
    assert TeslimatTahmini.gun_sayisi(StandartSiparis(1, "Ali", kalemler, 3)) == 3
    assert TeslimatTahmini.gun_sayisi(ExpresSiparis(2, "Ali", kalemler, 40)) == 1
    assert TeslimatTahmini.gun_sayisi(KurumsalSiparis(3, "Ali", kalemler, 10)) == 2


def test_tahmini_tarih(kalemler):
    siparis = StandartSiparis(1, "Ali", kalemler, 3, siparis_tarihi=date(2026, 12, 1))
    assert TeslimatTahmini.tahmini_tarih(siparis) == date(2026, 12, 4)


def test_gecikti_mi(kalemler):
    siparis = StandartSiparis(1, "Ali", kalemler, 3, siparis_tarihi=date(2026, 12, 1))
    assert TeslimatTahmini.gecikti_mi(siparis, date(2026, 12, 5)) is True
    assert TeslimatTahmini.gecikti_mi(siparis, date(2026, 12, 4)) is False


def test_tur_bazli_ciro(rapor_deposu):
    assert RaporServisi(rapor_deposu).tur_bazli_ciro() == {"Standart": 250, "Ekspres": 290, "Kurumsal": 225.0}


def test_iptal_edilen_ciroya_girmez(rapor_deposu):
    rapor_deposu.id_ile_bul(2).durum_degistir(SiparisDurumu.IPTAL)
    assert "Ekspres" not in RaporServisi(rapor_deposu).tur_bazli_ciro()


def test_gunluk_ciro(rapor_deposu):
    assert RaporServisi(rapor_deposu).gunluk_ciro() == {date.today(): 765.0}


def test_iptal_orani(rapor_deposu):
    rapor_deposu.id_ile_bul(2).durum_degistir(SiparisDurumu.IPTAL)
    assert RaporServisi(rapor_deposu).iptal_orani() == 33.3


def test_iptal_orani_bos_depo():
    assert RaporServisi(SiparisDeposu()).iptal_orani() == 0.0


def test_musteri_siparis_dagilimi(rapor_deposu):
    assert RaporServisi(rapor_deposu).musteri_siparis_dagilimi() == {"Ali": 2, "Veli": 1}


def test_en_cok_siparis_veren(rapor_deposu):
    assert RaporServisi(rapor_deposu).en_cok_siparis_veren() == "Ali"


def test_en_cok_siparis_veren_bos_depo():
    assert RaporServisi(SiparisDeposu()).en_cok_siparis_veren() is None


def test_geciken_siparisler(kalemler):
    deposu = SiparisDeposu()
    deposu.ekle(StandartSiparis(1, "Ali", kalemler, 3, siparis_tarihi=date(2026, 12, 1)))
    deposu.ekle(StandartSiparis(2, "Veli", kalemler, 3, siparis_tarihi=date(2026, 12, 9)))
    sonuc = RaporServisi(deposu).geciken_siparisler(date(2026, 12, 10))
    assert [s.siparis_no for s in sonuc] == [1]


def test_paketlenen_siparis_geciken_sayilmaz(kalemler):
    deposu = SiparisDeposu()
    siparis = StandartSiparis(1, "Ali", kalemler, 3, siparis_tarihi=date(2026, 12, 1))
    siparis.durum_degistir(SiparisDurumu.ONAYLANDI)
    siparis.durum_degistir(SiparisDurumu.PAKETLENDI)
    deposu.ekle(siparis)
    assert RaporServisi(deposu).geciken_siparisler(date(2026, 12, 10)) == []


def test_tahmini_teslimatlar(kalemler):
    deposu = SiparisDeposu()
    deposu.ekle(StandartSiparis(1, "Ali", kalemler, 3, siparis_tarihi=date(2026, 12, 1)))
    assert RaporServisi(deposu).tahmini_teslimatlar() == [(1, date(2026, 12, 4))]


def test_rapor_ozeti(rapor_deposu):
    assert RaporServisi(rapor_deposu).ozet() == {"siparis_sayisi": 3, "toplam_ciro": 765.0, "iptal_orani": 0.0}

@pytest.fixture
def sorgu_deposu(kalemler):
    deposu = SiparisDeposu()
    deposu.ekle(StandartSiparis(1, "Ali", kalemler, 3, siparis_tarihi=date(2026, 12, 5)))
    deposu.ekle(ExpresSiparis(2, "Veli", kalemler, 40, siparis_tarihi=date(2026, 12, 1)))
    deposu.ekle(KurumsalSiparis(3, "Ali", kalemler, 10, siparis_tarihi=date(2026, 12, 3)))
    return deposu


def test_kargo_ucreti_hesapla():
    assert KargoUcreti.hesapla(250) == 30
    assert KargoUcreti.hesapla(500) == 0
    assert KargoUcreti.hesapla(1200) == 0


def test_kargo_ucreti_gecersiz_tutar():
    with pytest.raises(GecersizSiparisHatasi):
        KargoUcreti.hesapla(-5)
    with pytest.raises(GecersizSiparisHatasi):
        KargoUcreti.hesapla("yüz")


def test_kargo_tutar_gecerli_mi():
    assert KargoUcreti.tutar_gecerli_mi(0) is True
    assert KargoUcreti.tutar_gecerli_mi(-1) is False
    assert KargoUcreti.tutar_gecerli_mi(True) is False


def test_kargo_siparis_icin(kalemler):
    assert KargoUcreti.siparis_icin(ExpresSiparis(1, "Ali", kalemler, 40)) == 30
    buyuk = StandartSiparis(2, "Ali", [SiparisKalemi("TSH-01", 10, 100)], 3)
    assert KargoUcreti.siparis_icin(buyuk) == 0


def test_tutara_gore_sirala(sorgu_deposu):
    sorgu = SiparisSorgu(sorgu_deposu)
    assert [s.siparis_no for s in sorgu.tutara_gore_sirala()] == [3, 1, 2]
    assert [s.siparis_no for s in sorgu.tutara_gore_sirala(ters=True)] == [2, 1, 3]


def test_tarihe_gore_sirala(sorgu_deposu):
    sorgu = SiparisSorgu(sorgu_deposu)
    assert [s.siparis_no for s in sorgu.tarihe_gore_sirala()] == [2, 3, 1]
    assert [s.siparis_no for s in sorgu.tarihe_gore_sirala(ters=True)] == [1, 3, 2]


def test_musteriye_gore_sirala(sorgu_deposu):
    assert [s.siparis_no for s in SiparisSorgu(sorgu_deposu).musteriye_gore_sirala()] == [1, 3, 2]


def test_tutar_araligina_gore_filtrele(sorgu_deposu):
    sonuc = SiparisSorgu(sorgu_deposu).tutar_araligina_gore_filtrele(230, 260)
    assert [s.siparis_no for s in sonuc] == [1]


def test_tutar_araligi_gecersiz(sorgu_deposu):
    sorgu = SiparisSorgu(sorgu_deposu)
    with pytest.raises(GecersizSiparisHatasi):
        sorgu.tutar_araligina_gore_filtrele(300, 100)
    with pytest.raises(GecersizSiparisHatasi):
        sorgu.tutar_araligina_gore_filtrele(-1, 100)


def test_sku_iceren_siparisler(sorgu_deposu):
    sorgu = SiparisSorgu(sorgu_deposu)
    assert len(sorgu.sku_iceren_siparisler("TSH-01")) == 3
    assert sorgu.sku_iceren_siparisler("YOK-99") == []


def test_musteri_adi_ara(sorgu_deposu):
    sorgu = SiparisSorgu(sorgu_deposu)
    assert len(sorgu.musteri_adi_ara("ali")) == 2
    assert sorgu.musteri_adi_ara("xyz") == []


def test_turune_gore_listele(sorgu_deposu):
    sorgu = SiparisSorgu(sorgu_deposu)
    assert len(sorgu.turune_gore_listele(ExpresSiparis)) == 1
    assert len(sorgu.turune_gore_listele(SiparisTabani)) == 3


def test_en_pahali_n(sorgu_deposu):
    sonuc = SiparisSorgu(sorgu_deposu).en_pahali_n(2)
    assert [s.siparis_no for s in sonuc] == [2, 1]


def test_siparis_urun_adedi(sorgu_deposu):
    assert SiparisSorgu(sorgu_deposu).siparis_urun_adedi(1) == 3


def test_olmayan_siparisin_urun_adedi_hata_verir(sorgu_deposu):
    with pytest.raises(GecersizSiparisHatasi):
        SiparisSorgu(sorgu_deposu).siparis_urun_adedi(99)


def test_toplam_urun_adedi(sorgu_deposu):
    assert SiparisSorgu(sorgu_deposu).toplam_urun_adedi() == 9


def test_sku_satis_raporu(sorgu_deposu):
    assert SiparisSorgu(sorgu_deposu).sku_satis_raporu() == {"TSH-01": 6, "CAM-01": 3}


def test_iptal_edilen_satis_raporuna_girmez(sorgu_deposu):
    sorgu_deposu.id_ile_bul(1).durum_degistir(SiparisDurumu.IPTAL)
    sorgu = SiparisSorgu(sorgu_deposu)
    assert sorgu.sku_satis_raporu() == {"TSH-01": 4, "CAM-01": 2}
    assert sorgu.toplam_urun_adedi() == 6


def test_en_cok_satilan_sku(sorgu_deposu):
    assert SiparisSorgu(sorgu_deposu).en_cok_satilan_sku() == "TSH-01"


def test_en_cok_satilan_sku_bos_depo():
    assert SiparisSorgu(SiparisDeposu()).en_cok_satilan_sku() is None


def test_kargo_ucreti_toplami(sorgu_deposu):
    assert SiparisSorgu(sorgu_deposu).kargo_ucreti_toplami() == 90


def test_siparis_ozeti(sorgu_deposu):
    ozet = SiparisSorgu(sorgu_deposu).siparis_ozeti(2)
    assert ozet == {
        "siparis_no": 2,
        "musteri": "Veli",
        "tur": "Ekspres",
        "tutar": 290,
        "kargo": 30,
        "urun_adedi": 3,
    }
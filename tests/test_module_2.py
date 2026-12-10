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
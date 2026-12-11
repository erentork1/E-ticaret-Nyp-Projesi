import pytest

from app.modules.module_1.base import StokDurumu
from app.modules.module_1.implementations import DepoServisi, StandartUrun
from app.modules.module_1.repository import UrunDeposu
from app.modules.module_2.base import GecersizSiparisHatasi, SiparisDurumu, SiparisKalemi
from app.modules.module_2.implementations import SiparisServisi, StandartSiparis
from app.modules.module_2.repository import SiparisDeposu


@pytest.fixture
def depo_servisi():
    servis = DepoServisi(UrunDeposu())
    servis.urun_ekle(StandartUrun(1, "TSH-01", "Tişört", 20, "A-1", "Kutu"))
    servis.urun_ekle(StandartUrun(2, "CAM-01", "Bardak", 8, "B-2", "Kutu"))
    return servis


@pytest.fixture
def siparis_servisi(depo_servisi):
    return SiparisServisi(SiparisDeposu(), depo_servisi)


def test_onay_gercek_stogu_dusurur(siparis_servisi, depo_servisi):
    siparis_servisi.siparis_olustur(StandartSiparis(1, "Ali", [SiparisKalemi("TSH-01", 5, 100)], 3))
    siparis_servisi.siparis_onayla(1)
    assert depo_servisi.sku_ile_ara("TSH-01").miktar == 15


def test_yetersiz_stok_onayi_reddeder(siparis_servisi, depo_servisi):
    siparis_servisi.siparis_olustur(StandartSiparis(1, "Ali", [SiparisKalemi("CAM-01", 50, 10)], 3))
    with pytest.raises(GecersizSiparisHatasi):
        siparis_servisi.siparis_onayla(1)
    assert depo_servisi.sku_ile_ara("CAM-01").miktar == 8


def test_onayli_iptal_stogu_geri_ekler(siparis_servisi, depo_servisi):
    siparis_servisi.siparis_olustur(StandartSiparis(1, "Ali", [SiparisKalemi("TSH-01", 5, 100)], 3))
    siparis_servisi.siparis_onayla(1)
    siparis_servisi.siparis_iptal_et(1)
    assert depo_servisi.sku_ile_ara("TSH-01").miktar == 20


def test_paketlenmis_iptal_edilemez_stok_degismez(siparis_servisi, depo_servisi):
    siparis_servisi.siparis_olustur(StandartSiparis(1, "Ali", [SiparisKalemi("TSH-01", 5, 100)], 3))
    siparis_servisi.siparis_onayla(1)
    siparis_servisi.siparis_paketle(1)
    with pytest.raises(GecersizSiparisHatasi):
        siparis_servisi.siparis_iptal_et(1)
    assert depo_servisi.sku_ile_ara("TSH-01").miktar == 15


def test_stok_dusunce_depo_durumu_degisir(siparis_servisi, depo_servisi):
    siparis_servisi.siparis_olustur(StandartSiparis(1, "Ali", [SiparisKalemi("TSH-01", 15, 100)], 3))
    siparis_servisi.siparis_onayla(1)
    assert depo_servisi.sku_ile_ara("TSH-01").durum == StokDurumu.AZ_STOK

def test_olmayan_sku_onayi_reddeder(siparis_servisi):
    siparis_servisi.siparis_olustur(StandartSiparis(1, "Ali", [SiparisKalemi("YOK-99", 1, 10)], 3))
    with pytest.raises(GecersizSiparisHatasi):
        siparis_servisi.siparis_onayla(1)


def test_kismi_hatada_onceki_dusus_geri_alinir(siparis_servisi, depo_servisi):
    kalemler = [SiparisKalemi("TSH-01", 5, 100), SiparisKalemi("CAM-01", 50, 10)]
    siparis_servisi.siparis_olustur(StandartSiparis(1, "Ali", kalemler, 3))
    with pytest.raises(GecersizSiparisHatasi):
        siparis_servisi.siparis_onayla(1)
    assert depo_servisi.sku_ile_ara("TSH-01").miktar == 20
    assert siparis_servisi._siparis_deposu.id_ile_bul(1).durum == SiparisDurumu.OLUSTURULDU
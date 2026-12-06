import pytest

from app.modules.module_1.base import StokDurumu, StokUrunTabani
from app.modules.module_1.exceptions import (
    DepoHatasi,
    GecersizMiktarHatasi,
    TekrarUrunHatasi,
    UrunBulunamadiHatasi,
    YetersizStokHatasi,
)
from app.modules.module_1.implementations import (
    DepoServisi,
    KirilganUrun,
    SogukZincirUrun,
    StandartUrun,
)
from app.modules.module_1.repository import UrunDeposu


@pytest.fixture
def servis():
    return DepoServisi(UrunDeposu())


def standart(no=1, sku="TSH-01", miktar=20, konum="A-1"):
    return StandartUrun(no, sku, "Tişört", miktar, konum, "Kutu")


def test_urun_olusturma():
    urun = standart()
    assert urun.sku == "TSH-01"
    assert urun.miktar == 20
    assert urun.konum == "A-1"
    assert urun.paketleme_turu == "Kutu"


def test_soyut_sinif_olusturulamaz():
    with pytest.raises(TypeError):
        StokUrunTabani(1, "X-01", "X", 1, "A-1")


def test_bos_sku_reddedilir():
    with pytest.raises(ValueError):
        standart(sku="  ")


def test_negatif_miktar_reddedilir():
    with pytest.raises(GecersizMiktarHatasi):
        standart(miktar=-5)


def test_miktar_setter_negatif_reddeder():
    urun = standart()
    with pytest.raises(GecersizMiktarHatasi):
        urun.miktar = -1


def test_miktar_metin_reddedilir():
    with pytest.raises(GecersizMiktarHatasi):
        standart(miktar="on")


def test_durum_stokta():
    assert standart(miktar=50).durum == StokDurumu.STOKTA


def test_durum_az_stok_olur():
    urun = standart(miktar=50)
    urun.azalt(45)
    assert urun.durum == StokDurumu.AZ_STOK


def test_durum_stok_yok_olur():
    urun = standart(miktar=5)
    urun.azalt(5)
    assert urun.durum == StokDurumu.STOK_YOK


def test_durum_artinca_geri_doner():
    urun = standart(miktar=5)
    urun.arttir(30)
    assert urun.durum == StokDurumu.STOKTA


def test_durum_elle_degistirilemez():
    with pytest.raises(AttributeError):
        standart().durum = StokDurumu.STOKTA


def test_yetersiz_stok_hatasi():
    urun = standart(miktar=5)
    with pytest.raises(YetersizStokHatasi):
        urun.azalt(10)
    assert urun.miktar == 5


def test_sifir_miktar_azaltma_reddedilir():
    with pytest.raises(GecersizMiktarHatasi):
        standart(miktar=5).azalt(0)


def test_cok_bicimlilik_saklama_gereksinimi():
    urunler = [
        standart(),
        KirilganUrun(2, "CAM-01", "Bardak", 10, "B-2", 3),
        SogukZincirUrun(3, "SUT-01", "Süt", 10, "C-1", 4),
    ]
    assert len({urun.saklama_gereksinimi_getir() for urun in urunler}) == 3


def test_cok_bicimlilik_maliyet():
    assert standart(miktar=10).depolama_maliyeti_hesapla() == 10.0
    assert KirilganUrun(2, "B-1", "B", 10, "A-1", 2).depolama_maliyeti_hesapla() == 20.0
    assert SogukZincirUrun(3, "C-1", "C", 10, "A-1", 4).depolama_maliyeti_hesapla() == 50.0


def test_koruma_seviyesi_gecersiz():
    with pytest.raises(ValueError):
        KirilganUrun(1, "CAM-01", "Bardak", 10, "B-2", 9)


def test_sicaklik_gecersiz():
    with pytest.raises(ValueError):
        SogukZincirUrun(1, "SUT-01", "Süt", 10, "C-1", 40)


def test_statik_metotlar():
    assert StokUrunTabani.sku_gecerli_mi("A-1") is True
    assert StokUrunTabani.sku_gecerli_mi("") is False
    assert StokUrunTabani.miktar_gecerli_mi(0) is True
    assert StokUrunTabani.miktar_gecerli_mi(-1) is False


def test_repository_ekle_ve_id_ile_bul():
    depo = UrunDeposu()
    urun = standart()
    depo.ekle(urun)
    assert depo.id_ile_bul(1) is urun


def test_repository_tekrar_sku_reddedilir():
    depo = UrunDeposu()
    depo.ekle(standart(no=1))
    with pytest.raises(TekrarUrunHatasi):
        depo.ekle(standart(no=2))


def test_repository_sil():
    depo = UrunDeposu()
    depo.ekle(standart())
    depo.sil(1)
    assert depo.hepsini_getir() == []


def test_repository_olmayan_silinemez():
    with pytest.raises(UrunBulunamadiHatasi):
        UrunDeposu().sil(99)


def test_repository_olmayan_bulunamaz():
    with pytest.raises(UrunBulunamadiHatasi):
        UrunDeposu().id_ile_bul(99)


def test_repository_sku_ile_bul():
    depo = UrunDeposu()
    urun = standart()
    depo.ekle(urun)
    assert depo.sku_ile_bul("TSH-01") is urun


def test_repository_duruma_gore_filtre():
    depo = UrunDeposu()
    depo.ekle(standart(no=1, sku="A-1", miktar=50))
    depo.ekle(standart(no=2, sku="B-1", miktar=3))
    depo.ekle(standart(no=3, sku="C-1", miktar=0))
    assert len(depo.duruma_gore_filtrele(StokDurumu.STOKTA)) == 1
    assert len(depo.duruma_gore_filtrele(StokDurumu.AZ_STOK)) == 1
    assert len(depo.duruma_gore_filtrele(StokDurumu.STOK_YOK)) == 1


def test_repository_konuma_gore_filtre():
    depo = UrunDeposu()
    depo.ekle(standart(no=1, sku="A-1", konum="R-1"))
    depo.ekle(standart(no=2, sku="B-1", konum="R-1"))
    depo.ekle(standart(no=3, sku="C-1", konum="R-2"))
    assert len(depo.konuma_gore_filtrele("R-1")) == 2


def test_servis_miktar_arttir_ve_azalt(servis):
    servis.urun_ekle(standart())
    assert servis.miktar_arttir("TSH-01", 5) == 25
    assert servis.miktar_azalt("TSH-01", 10) == 15


def test_servis_urun_tasi(servis):
    servis.urun_ekle(standart())
    servis.urun_tasi("TSH-01", "B-5")
    assert servis.sku_ile_ara("TSH-01").konum == "B-5"


def test_servis_kritik_urunler(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=50))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=3))
    servis.urun_ekle(standart(no=3, sku="C-1", miktar=0))
    assert len(servis.kritik_urunleri_listele()) == 2


def test_servis_sku_bulunamadi(servis):
    with pytest.raises(UrunBulunamadiHatasi):
        servis.sku_ile_ara("YOK-99")


def test_servis_doluluk_raporu(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=20, konum="R-1"))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=5, konum="R-2"))
    rapor = servis.doluluk_raporu()
    assert rapor["urun_cesidi"] == 2
    assert rapor["toplam_adet"] == 25
    assert rapor["konumlara_gore_adet"] == {"R-1": 20, "R-2": 5}


def test_servis_stok_var_mi(servis):
    servis.urun_ekle(standart())
    assert servis.stok_var_mi("TSH-01", 20) is True
    assert servis.stok_var_mi("TSH-01", 21) is False
    assert servis.stok_var_mi("YOK-99", 1) is False
    assert servis.stok_var_mi("TSH-01", -1) is False


def test_servis_stok_dus_ve_geri_ekle(servis):
    servis.urun_ekle(standart())
    assert servis.stok_dus("TSH-01", 8) == 12
    assert servis.stok_geri_ekle("TSH-01", 8) == 20


def test_servis_yetersiz_stok_dusulemez(servis):
    servis.urun_ekle(standart(miktar=5))
    with pytest.raises(DepoHatasi):
        servis.stok_dus("TSH-01", 10)
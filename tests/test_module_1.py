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
    TehlikeliUrun,
)
from app.modules.module_1.repository import UrunDeposu
from app.modules.module_1.hareket import HareketDefteri, HareketTuru, StokHareketi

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

def test_tehlikeli_urun_olusturma():
    urun = TehlikeliUrun(1, "KIM-01", "Çözücü", 10, "D-1", 3)
    assert urun.tehlike_sinifi == 3
    assert urun.sku == "KIM-01"


def test_tehlike_sinifi_gecersiz():
    with pytest.raises(ValueError):
        TehlikeliUrun(1, "KIM-01", "Çözücü", 10, "D-1", 12)
    with pytest.raises(ValueError):
        TehlikeliUrun(1, "KIM-01", "Çözücü", 10, "D-1", "a")


def test_tehlikeli_urun_saklama_ve_maliyet():
    urun = TehlikeliUrun(1, "KIM-01", "Çözücü", 10, "D-1", 2)
    assert "güvenlik" in urun.saklama_gereksinimi_getir()
    assert urun.depolama_maliyeti_hesapla() == 40.0


def test_tehlikeli_urun_durumu_miktara_baglidir():
    assert TehlikeliUrun(1, "KIM-01", "Çözücü", 4, "D-1", 2).durum == StokDurumu.AZ_STOK


def test_dort_tur_dort_farkli_gereksinim():
    urunler = [
        standart(),
        KirilganUrun(2, "CAM-01", "Bardak", 10, "B-2", 3),
        SogukZincirUrun(3, "SUT-01", "Süt", 10, "C-1", 4),
        TehlikeliUrun(4, "KIM-01", "Çözücü", 10, "D-1", 2),
    ]
    assert len({urun.saklama_gereksinimi_getir() for urun in urunler}) == 4


def test_standart_sozlukten_uret():
    veri = {"urun_no": 1, "sku": "TSH-01", "ad": "Tişört", "miktar": 5, "konum": "A-1", "paketleme_turu": "Kutu"}
    urun = StandartUrun.sozlukten_uret(veri)
    assert urun.paketleme_turu == "Kutu"
    assert urun.miktar == 5


def test_kirilgan_sozlukten_uret():
    veri = {"urun_no": 2, "sku": "CAM-01", "ad": "Bardak", "miktar": 8, "konum": "B-2", "koruma_seviyesi": 4}
    assert KirilganUrun.sozlukten_uret(veri).koruma_seviyesi == 4


def test_soguk_zincir_sozlukten_uret():
    veri = {"urun_no": 3, "sku": "SUT-01", "ad": "Süt", "miktar": 30, "konum": "C-1", "saklama_sicakligi": 4}
    assert SogukZincirUrun.sozlukten_uret(veri).saklama_sicakligi == 4


def test_tehlikeli_sozlukten_uret():
    veri = {"urun_no": 4, "sku": "KIM-01", "ad": "Çözücü", "miktar": 6, "konum": "D-1", "tehlike_sinifi": 5}
    assert TehlikeliUrun.sozlukten_uret(veri).tehlike_sinifi == 5


def test_sozlukten_uret_eksik_alan_hata_verir():
    with pytest.raises(KeyError):
        StandartUrun.sozlukten_uret({"urun_no": 1, "sku": "TSH-01"})


def test_standart_satirdan_uret():
    urun = StandartUrun.satirdan_uret("1, TSH-01, Tişört, 20, A-1, Kutu")
    assert urun.urun_no == 1
    assert urun.miktar == 20
    assert urun.paketleme_turu == "Kutu"


def test_kirilgan_satirdan_uret():
    assert KirilganUrun.satirdan_uret("2,CAM-01,Bardak,8,B-2,3").koruma_seviyesi == 3


def test_soguk_zincir_satirdan_uret():
    assert SogukZincirUrun.satirdan_uret("3,SUT-01,Süt,30,C-1,4.5").saklama_sicakligi == 4.5


def test_tehlikeli_satirdan_uret():
    assert TehlikeliUrun.satirdan_uret("4,KIM-01,Çözücü,6,D-1,5").tehlike_sinifi == 5


def test_satirdan_uret_gecersiz_miktar():
    with pytest.raises(ValueError):
        StandartUrun.satirdan_uret("1,TSH-01,Tişört,on,A-1,Kutu")


def test_satirdan_uret_negatif_miktar():
    with pytest.raises(GecersizMiktarHatasi):
        StandartUrun.satirdan_uret("1,TSH-01,Tişört,-5,A-1,Kutu")


def test_uretilen_urun_depoya_eklenebilir(servis):
    servis.urun_ekle(TehlikeliUrun.satirdan_uret("4,KIM-01,Çözücü,6,D-1,5"))
    assert servis.sku_ile_ara("KIM-01").tehlike_sinifi == 5

def test_toplu_urun_ekle(servis):
    adet = servis.toplu_urun_ekle([standart(no=1, sku="A-1"), standart(no=2, sku="B-1")])
    assert adet == 2
    assert len(servis.durum_listele(StokDurumu.STOKTA)) == 2


def test_toplu_urun_ekle_hatada_geri_alir(servis):
    with pytest.raises(TekrarUrunHatasi):
        servis.toplu_urun_ekle([standart(no=1, sku="A-1"), standart(no=2, sku="A-1")])
    with pytest.raises(UrunBulunamadiHatasi):
        servis.sku_ile_ara("A-1")


def test_urun_sil(servis):
    servis.urun_ekle(standart())
    silinen = servis.urun_sil("TSH-01")
    assert silinen.sku == "TSH-01"
    with pytest.raises(UrunBulunamadiHatasi):
        servis.sku_ile_ara("TSH-01")


def test_olmayan_urun_silinemez(servis):
    with pytest.raises(UrunBulunamadiHatasi):
        servis.urun_sil("YOK-99")


def test_ada_gore_ara(servis):
    servis.urun_ekle(StandartUrun(1, "A-1", "Mavi Tişört", 20, "A-1", "Kutu"))
    servis.urun_ekle(StandartUrun(2, "B-1", "Kırmızı Tişört", 20, "A-2", "Kutu"))
    servis.urun_ekle(StandartUrun(3, "C-1", "Pantolon", 20, "A-3", "Kutu"))
    assert len(servis.ada_gore_ara("tişört")) == 2
    assert servis.ada_gore_ara("yok") == []


def test_konuma_gore_listele(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", konum="R-1"))
    servis.urun_ekle(standart(no=2, sku="B-1", konum="R-2"))
    assert len(servis.konuma_gore_listele("R-1")) == 1


def test_durum_listele(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=0))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=50))
    assert len(servis.durum_listele(StokDurumu.STOK_YOK)) == 1


def test_en_cok_stoklu(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=5))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=90))
    servis.urun_ekle(standart(no=3, sku="C-1", miktar=40))
    sonuc = servis.en_cok_stoklu(2)
    assert [urun.sku for urun in sonuc] == ["B-1", "C-1"]


def test_toplam_maliyet(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=10))
    servis.urun_ekle(KirilganUrun(2, "B-1", "Bardak", 10, "B-2", 2))
    assert servis.toplam_maliyet() == 30.0


def test_tur_bazli_maliyet(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=10))
    servis.urun_ekle(SogukZincirUrun(2, "S-1", "Süt", 10, "C-1", 4))
    sonuc = servis.tur_bazli_maliyet()
    assert sonuc == {"StandartUrun": 10.0, "SogukZincirUrun": 50.0}


def test_esik_degistir(servis):
    servis.urun_ekle(standart(miktar=15))
    assert servis.sku_ile_ara("TSH-01").durum == StokDurumu.STOKTA
    servis.esik_degistir(20)
    try:
        assert servis.sku_ile_ara("TSH-01").durum == StokDurumu.AZ_STOK
    finally:
        servis.esik_degistir(10)


def test_esik_gecersiz(servis):
    with pytest.raises(GecersizMiktarHatasi):
        servis.esik_degistir(-3)
    with pytest.raises(GecersizMiktarHatasi):
        servis.esik_degistir(0)

@pytest.fixture
def izlemeli_servis():
    return DepoServisi(UrunDeposu(), HareketDefteri())


def test_hareket_olusturma():
    hareket = StokHareketi.giris_olustur("TSH-01", 5, "sayım")
    assert hareket.sku == "TSH-01"
    assert hareket.tur == HareketTuru.GIRIS
    assert hareket.miktar == 5
    assert hareket.aciklama == "sayım"


def test_hareket_cikis_olustur():
    assert StokHareketi.cikis_olustur("TSH-01", 3).tur == HareketTuru.CIKIS


def test_hareket_gecersiz_miktar():
    with pytest.raises(GecersizMiktarHatasi):
        StokHareketi.giris_olustur("TSH-01", 0)
    with pytest.raises(GecersizMiktarHatasi):
        StokHareketi.cikis_olustur("TSH-01", -2)


def test_hareket_gecersiz_tur():
    with pytest.raises(ValueError):
        StokHareketi("TSH-01", "giris", 5)


def test_hareket_tur_gecerli_mi():
    assert StokHareketi.tur_gecerli_mi(HareketTuru.GIRIS) is True
    assert StokHareketi.tur_gecerli_mi("giris") is False


def test_hareket_isaretli_miktar():
    assert StokHareketi.giris_olustur("A", 5).isaretli_miktar() == 5
    assert StokHareketi.cikis_olustur("A", 5).isaretli_miktar() == -5


def test_hareket_metin_gosterimi():
    assert "TSH-01" in str(StokHareketi.giris_olustur("TSH-01", 5))


def test_defter_sadece_hareket_kabul_eder():
    with pytest.raises(ValueError):
        HareketDefteri().ekle("kayıt")


def test_defter_filtreler():
    defter = HareketDefteri()
    defter.ekle(StokHareketi.giris_olustur("A", 10))
    defter.ekle(StokHareketi.cikis_olustur("A", 4))
    defter.ekle(StokHareketi.giris_olustur("B", 7))
    assert len(defter.sku_ile_filtrele("A")) == 2
    assert len(defter.ture_gore_filtrele(HareketTuru.GIRIS)) == 2
    assert defter.toplam("A", HareketTuru.CIKIS) == 4
    assert defter.net_degisim("A") == 6
    assert defter.sayi() == 3


def test_defter_temizle():
    defter = HareketDefteri()
    defter.ekle(StokHareketi.giris_olustur("A", 10))
    defter.temizle()
    assert defter.hepsini_getir() == []


def test_servis_hareket_kaydeder(izlemeli_servis):
    izlemeli_servis.urun_ekle(standart())
    izlemeli_servis.miktar_arttir("TSH-01", 5)
    izlemeli_servis.miktar_azalt("TSH-01", 8)
    assert izlemeli_servis.hareket_sayisi() == 2
    assert izlemeli_servis.toplam_giris("TSH-01") == 5
    assert izlemeli_servis.toplam_cikis("TSH-01") == 8
    assert izlemeli_servis.net_degisim("TSH-01") == -3


def test_stok_dus_ve_geri_ekle_hareket_birakir(izlemeli_servis):
    izlemeli_servis.urun_ekle(standart())
    izlemeli_servis.stok_dus("TSH-01", 4)
    izlemeli_servis.stok_geri_ekle("TSH-01", 4)
    gecmis = izlemeli_servis.hareket_gecmisi("TSH-01")
    assert [h.tur for h in gecmis] == [HareketTuru.CIKIS, HareketTuru.GIRIS]


def test_hatali_islem_hareket_birakmaz(izlemeli_servis):
    izlemeli_servis.urun_ekle(standart(miktar=5))
    with pytest.raises(YetersizStokHatasi):
        izlemeli_servis.miktar_azalt("TSH-01", 50)
    assert izlemeli_servis.hareket_sayisi() == 0


def test_olmayan_urunun_gecmisi_hata_verir(izlemeli_servis):
    with pytest.raises(UrunBulunamadiHatasi):
        izlemeli_servis.hareket_gecmisi("YOK-99")


def test_defter_olmadan_servis_calisir(servis):
    servis.urun_ekle(standart())
    servis.miktar_arttir("TSH-01", 5)
    assert servis.hareket_sayisi() == 0
    assert servis.hareket_gecmisi("TSH-01") == []
    assert servis.net_degisim("TSH-01") == 0

def test_konum_doluluk_yuzdesi(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=20, konum="R-1"))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=30, konum="R-1"))
    servis.urun_ekle(standart(no=3, sku="C-1", miktar=10, konum="R-2"))
    assert servis.konum_doluluk_yuzdesi(100) == {"R-1": 50.0, "R-2": 10.0}


def test_konum_doluluk_gecersiz_kapasite(servis):
    with pytest.raises(GecersizMiktarHatasi):
        servis.konum_doluluk_yuzdesi(0)
    with pytest.raises(GecersizMiktarHatasi):
        servis.konum_doluluk_yuzdesi(-5)


def test_tur_bazli_adet(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=10))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=5))
    servis.urun_ekle(KirilganUrun(3, "C-1", "Bardak", 7, "B-2", 2))
    assert servis.tur_bazli_adet() == {"StandartUrun": 15, "KirilganUrun": 7}


def test_tur_bazli_cesit(servis):
    servis.urun_ekle(standart(no=1, sku="A-1"))
    servis.urun_ekle(standart(no=2, sku="B-1"))
    servis.urun_ekle(TehlikeliUrun(3, "K-1", "Çözücü", 10, "D-1", 2))
    assert servis.tur_bazli_cesit() == {"StandartUrun": 2, "TehlikeliUrun": 1}


def test_kritik_urun_raporu(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=50))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=3))
    servis.urun_ekle(standart(no=3, sku="C-1", miktar=0))
    rapor = servis.kritik_urun_raporu()
    assert len(rapor) == 2
    assert {satir["durum"] for satir in rapor} == {"low_stock", "out_of_stock"}


def test_kritik_urun_raporu_bos(servis):
    servis.urun_ekle(standart(miktar=50))
    assert servis.kritik_urun_raporu() == []


def test_stoksuz_oran(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=0))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=50))
    assert servis.stoksuz_oran() == 50.0


def test_stoksuz_oran_bos_depo(servis):
    assert servis.stoksuz_oran() == 0.0


def test_saklama_gereksinimleri(servis):
    servis.urun_ekle(standart(no=1, sku="A-1"))
    servis.urun_ekle(SogukZincirUrun(2, "S-1", "Süt", 10, "C-1", 4))
    sonuc = servis.saklama_gereksinimleri()
    assert set(sonuc) == {"A-1", "S-1"}
    assert "Soğutmalı" in sonuc["S-1"]

def test_ada_gore_sirala(servis):
    servis.urun_ekle(StandartUrun(1, "A-1", "Zeytin", 10, "R-1", "Kutu"))
    servis.urun_ekle(StandartUrun(2, "B-1", "Armut", 10, "R-1", "Kutu"))
    assert [u.ad for u in servis.ada_gore_sirala()] == ["Armut", "Zeytin"]
    assert [u.ad for u in servis.ada_gore_sirala(ters=True)] == ["Zeytin", "Armut"]


def test_miktara_gore_sirala(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=30))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=5))
    servis.urun_ekle(standart(no=3, sku="C-1", miktar=15))
    assert [u.miktar for u in servis.miktara_gore_sirala()] == [5, 15, 30]
    assert [u.miktar for u in servis.miktara_gore_sirala(ters=True)] == [30, 15, 5]


def test_maliyete_gore_sirala(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=10))
    servis.urun_ekle(SogukZincirUrun(2, "S-1", "Süt", 10, "C-1", 4))
    assert [u.sku for u in servis.maliyete_gore_sirala()] == ["A-1", "S-1"]


def test_miktar_araligina_gore_filtrele(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=5))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=20))
    servis.urun_ekle(standart(no=3, sku="C-1", miktar=50))
    sonuc = servis.miktar_araligina_gore_filtrele(10, 30)
    assert [u.sku for u in sonuc] == ["B-1"]


def test_miktar_araligi_gecersiz(servis):
    with pytest.raises(GecersizMiktarHatasi):
        servis.miktar_araligina_gore_filtrele(30, 10)
    with pytest.raises(GecersizMiktarHatasi):
        servis.miktar_araligina_gore_filtrele(-1, 10)


def test_en_pahali_depolanan(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=10))
    pahali = SogukZincirUrun(2, "S-1", "Süt", 10, "C-1", 4)
    servis.urun_ekle(pahali)
    assert servis.en_pahali_depolanan() is pahali


def test_en_pahali_depolanan_bos_depo(servis):
    assert servis.en_pahali_depolanan() is None


def test_ortalama_miktar(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=10))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=21))
    assert servis.ortalama_miktar() == 15.5


def test_ortalama_miktar_bos_depo(servis):
    assert servis.ortalama_miktar() == 0.0


def test_konumlari_listele(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", konum="R-2"))
    servis.urun_ekle(standart(no=2, sku="B-1", konum="R-1"))
    servis.urun_ekle(standart(no=3, sku="C-1", konum="R-1"))
    assert servis.konumlari_listele() == ["R-1", "R-2"]


def test_turune_gore_listele(servis):
    servis.urun_ekle(standart(no=1, sku="A-1"))
    servis.urun_ekle(KirilganUrun(2, "B-1", "Bardak", 10, "B-2", 2))
    assert len(servis.turune_gore_listele(KirilganUrun)) == 1
    assert len(servis.turune_gore_listele(StokUrunTabani)) == 2

def test_toplam_adet(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=10))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=25))
    assert servis.toplam_adet() == 35


def test_toplam_adet_bos_depo(servis):
    assert servis.toplam_adet() == 0


def test_urun_sayisi(servis):
    servis.urun_ekle(standart(no=1, sku="A-1"))
    servis.urun_ekle(standart(no=2, sku="B-1"))
    assert servis.urun_sayisi() == 2


def test_en_az_stoklu(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=30))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=2))
    servis.urun_ekle(standart(no=3, sku="C-1", miktar=9))
    assert [u.sku for u in servis.en_az_stoklu(2)] == ["B-1", "C-1"]


def test_konumdaki_adet(servis):
    servis.urun_ekle(standart(no=1, sku="A-1", miktar=10, konum="R-1"))
    servis.urun_ekle(standart(no=2, sku="B-1", miktar=15, konum="R-1"))
    servis.urun_ekle(standart(no=3, sku="C-1", miktar=40, konum="R-2"))
    assert servis.konumdaki_adet("R-1") == 25
    assert servis.konumdaki_adet("YOK") == 0


def test_sku_var_mi(servis):
    servis.urun_ekle(standart())
    assert servis.sku_var_mi("TSH-01") is True
    assert servis.sku_var_mi("YOK-99") is False
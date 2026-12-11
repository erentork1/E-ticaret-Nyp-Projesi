from .base import StokUrunTabani, StokDurumu
from .exceptions import DepoHatasi
from .exceptions import DepoHatasi, GecersizMiktarHatasi
from .hareket import HareketDefteri, StokHareketi, HareketTuru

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

    @classmethod
    def sozlukten_uret(cls, veri):
        return cls(veri["urun_no"], veri["sku"], veri["ad"], veri["miktar"], veri["konum"], veri["paketleme_turu"])

    @classmethod
    def satirdan_uret(cls, satir):
        p = [parca.strip() for parca in satir.split(",")]
        return cls(int(p[0]), p[1], p[2], int(p[3]), p[4], p[5])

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

    @classmethod
    def sozlukten_uret(cls, veri):
        return cls(veri["urun_no"], veri["sku"], veri["ad"], veri["miktar"], veri["konum"], veri["koruma_seviyesi"])

    @classmethod
    def satirdan_uret(cls, satir):
        p = [parca.strip() for parca in satir.split(",")]
        return cls(int(p[0]), p[1], p[2], int(p[3]), p[4], int(p[5]))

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

    @classmethod
    def sozlukten_uret(cls, veri):
        return cls(veri["urun_no"], veri["sku"], veri["ad"], veri["miktar"], veri["konum"], veri["saklama_sicakligi"])

    @classmethod
    def satirdan_uret(cls, satir):
        p = [parca.strip() for parca in satir.split(",")]
        return cls(int(p[0]), p[1], p[2], int(p[3]), p[4], float(p[5]))

class DepoServisi:
    
    def __init__(self, urun_deposu, hareket_defteri=None):
        self._deposu = urun_deposu
        self._hareketler = hareket_defteri

    def _hareket_kaydet(self, hareket):
        if self._hareketler is not None:
            self._hareketler.ekle(hareket)

    def miktar_arttir(self, sku, miktar):
        urun = self._deposu.sku_ile_bul(sku)
        urun.arttir(miktar)
        self._hareket_kaydet(StokHareketi.giris_olustur(sku, miktar))
        return urun.miktar

    def miktar_azalt(self, sku, miktar):
        urun = self._deposu.sku_ile_bul(sku)
        urun.azalt(miktar)
        self._hareket_kaydet(StokHareketi.cikis_olustur(sku, miktar))
        return urun.miktar
    
    def urun_ekle(self, urun):
        self._deposu.ekle(urun)
        
    def urun_tasi(self, sku, yeni_konum):
        urun = self._deposu.sku_ile_bul(sku)
        urun.konum = yeni_konum

    def kritik_urunleri_listele(self):
        az = self._deposu.duruma_gore_filtrele(StokDurumu.AZ_STOK)
        yok = self._deposu.duruma_gore_filtrele(StokDurumu.STOK_YOK)
        return az + yok

    def sku_ile_ara(self, sku):
        return self._deposu.sku_ile_bul(sku)

    def doluluk_raporu(self):
        urunler = self._deposu.hepsini_getir()
        konumlar = {}
        for urun in urunler:
            konumlar[urun.konum] = konumlar.get(urun.konum, 0) + urun.miktar
        return {
            "urun_cesidi": len(urunler),
            "toplam_adet": sum(urun.miktar for urun in urunler),
            "toplam_maliyet": sum(urun.depolama_maliyeti_hesapla() for urun in urunler),
            "durumlar": {
                durum.value: len(self._deposu.duruma_gore_filtrele(durum))
                for durum in StokDurumu
            },
            "konumlara_gore_adet": konumlar,
        }

    def stok_var_mi(self, sku, miktar):
        if not StokUrunTabani.miktar_gecerli_mi(miktar) or miktar == 0:
            return False
        try:
            urun = self._deposu.sku_ile_bul(sku)
        except DepoHatasi:
            return False
        return urun.miktar >= miktar

    def stok_dus(self, sku, miktar):
        return self.miktar_azalt(sku, miktar)

    def stok_geri_ekle(self, sku, miktar):
        return self.miktar_arttir(sku, miktar)
    def toplu_urun_ekle(self, urunler):
        eklenenler = []
        for urun in urunler:
            try:
                self._deposu.ekle(urun)
                eklenenler.append(urun)
            except DepoHatasi:
                for eklenen in eklenenler:
                    self._deposu.sil(eklenen.urun_no)
                raise
        return len(eklenenler)    

    def urun_sil(self, sku):
        urun = self._deposu.sku_ile_bul(sku)
        self._deposu.sil(urun.urun_no)
        return urun

    def ada_gore_ara(self, parca):
        aranan = parca.strip().lower()
        return [urun for urun in self._deposu.hepsini_getir() if aranan in urun.ad.lower()]

    def konuma_gore_listele(self, konum):
        return self._deposu.konuma_gore_filtrele(konum)

    def durum_listele(self, durum):
        return self._deposu.duruma_gore_filtrele(durum)

    def esik_degistir(self, yeni_esik):
        if not StokUrunTabani.miktar_gecerli_mi(yeni_esik) or yeni_esik == 0:
            raise GecersizMiktarHatasi(yeni_esik)
        StokUrunTabani.KRITIK_ESIK = yeni_esik

    def en_cok_stoklu(self, adet=3):
        siralanmis = sorted(self._deposu.hepsini_getir(), key=lambda urun: urun.miktar, reverse=True)
        return siralanmis[:adet]

    def toplam_maliyet(self):
        return sum(urun.depolama_maliyeti_hesapla() for urun in self._deposu.hepsini_getir())

    def tur_bazli_maliyet(self):
        sonuc = {}
        for urun in self._deposu.hepsini_getir():
            tur = type(urun).__name__
            sonuc[tur] = sonuc.get(tur, 0) + urun.depolama_maliyeti_hesapla()
        return sonuc

    def hareket_gecmisi(self, sku):
        self._deposu.sku_ile_bul(sku)
        if self._hareketler is None:
            return []
        return self._hareketler.sku_ile_filtrele(sku)

    def toplam_giris(self, sku):
        if self._hareketler is None:
            return 0
        return self._hareketler.toplam(sku, HareketTuru.GIRIS)

    def toplam_cikis(self, sku):
        if self._hareketler is None:
            return 0
        return self._hareketler.toplam(sku, HareketTuru.CIKIS)

    def net_degisim(self, sku):
        if self._hareketler is None:
            return 0
        return self._hareketler.net_degisim(sku)

    def hareket_sayisi(self):
        return 0 if self._hareketler is None else self._hareketler.sayi()

    def konum_doluluk_yuzdesi(self, kapasite):
        if not StokUrunTabani.miktar_gecerli_mi(kapasite) or kapasite == 0:
            raise GecersizMiktarHatasi(kapasite)
        konumlar = {}
        for urun in self._deposu.hepsini_getir():
            konumlar[urun.konum] = konumlar.get(urun.konum, 0) + urun.miktar
        return {konum: round(adet * 100 / kapasite, 1) for konum, adet in konumlar.items()}

    def tur_bazli_adet(self):
        sonuc = {}
        for urun in self._deposu.hepsini_getir():
            tur = type(urun).__name__
            sonuc[tur] = sonuc.get(tur, 0) + urun.miktar
        return sonuc

    def tur_bazli_cesit(self):
        sonuc = {}
        for urun in self._deposu.hepsini_getir():
            tur = type(urun).__name__
            sonuc[tur] = sonuc.get(tur, 0) + 1
        return sonuc

    def kritik_urun_raporu(self):
        return [
            {"sku": urun.sku, "ad": urun.ad, "miktar": urun.miktar, "durum": urun.durum.value}
            for urun in self.kritik_urunleri_listele()
        ]

    def stoksuz_oran(self):
        urunler = self._deposu.hepsini_getir()
        if not urunler:
            return 0.0
        yok = len(self._deposu.duruma_gore_filtrele(StokDurumu.STOK_YOK))
        return round(yok * 100 / len(urunler), 1)

    def saklama_gereksinimleri(self):
        return {urun.sku: urun.saklama_gereksinimi_getir() for urun in self._deposu.hepsini_getir()}

    def ada_gore_sirala(self, ters=False):
        return sorted(self._deposu.hepsini_getir(), key=lambda urun: urun.ad.lower(), reverse=ters)

    def miktara_gore_sirala(self, ters=False):
        return sorted(self._deposu.hepsini_getir(), key=lambda urun: urun.miktar, reverse=ters)

    def maliyete_gore_sirala(self, ters=False):
        return sorted(self._deposu.hepsini_getir(), key=lambda urun: urun.depolama_maliyeti_hesapla(), reverse=ters)

    def miktar_araligina_gore_filtrele(self, alt, ust):
        if not StokUrunTabani.miktar_gecerli_mi(alt) or not StokUrunTabani.miktar_gecerli_mi(ust) or alt > ust:
            raise GecersizMiktarHatasi((alt, ust))
        return [urun for urun in self._deposu.hepsini_getir() if alt <= urun.miktar <= ust]

    def en_pahali_depolanan(self):
        urunler = self._deposu.hepsini_getir()
        if not urunler:
            return None
        return max(urunler, key=lambda urun: urun.depolama_maliyeti_hesapla())

    def ortalama_miktar(self):
        urunler = self._deposu.hepsini_getir()
        if not urunler:
            return 0.0
        return round(sum(urun.miktar for urun in urunler) / len(urunler), 1)

    def konumlari_listele(self):
        return sorted({urun.konum for urun in self._deposu.hepsini_getir()})

    def turune_gore_listele(self, tur):
        return [urun for urun in self._deposu.hepsini_getir() if isinstance(urun, tur)]    

    def toplam_adet(self):
        return sum(urun.miktar for urun in self._deposu.hepsini_getir())

    def urun_sayisi(self):
        return len(self._deposu.hepsini_getir())

    def en_az_stoklu(self, adet=3):
        siralanmis = sorted(self._deposu.hepsini_getir(), key=lambda urun: urun.miktar)
        return siralanmis[:adet]

    def konumdaki_adet(self, konum):
        return sum(urun.miktar for urun in self._deposu.konuma_gore_filtrele(konum))

    def sku_var_mi(self, sku):
        try:
            self._deposu.sku_ile_bul(sku)
        except DepoHatasi:
            return False
        return True

class TehlikeliUrun(StokUrunTabani):

    def __init__(self, urun_no, sku, ad, miktar, konum, tehlike_sinifi):
        super().__init__(urun_no, sku, ad, miktar, konum)
        self.tehlike_sinifi = tehlike_sinifi

    @property
    def tehlike_sinifi(self):
        return self._tehlike_sinifi

    @tehlike_sinifi.setter
    def tehlike_sinifi(self, deger):
        if not isinstance(deger, int) or isinstance(deger, bool) or not 1 <= deger <= 9:
            raise ValueError("Tehlike sınıfı 1 ile 9 arasında olmalı.")
        self._tehlike_sinifi = deger

    def saklama_gereksinimi_getir(self):
        return f"Ayrı güvenlik bölmesi, tehlike sınıfı: {self._tehlike_sinifi}"

    def depolama_maliyeti_hesapla(self):
        return self._miktar * (3.0 + self._tehlike_sinifi * 0.5)

    @classmethod
    def sozlukten_uret(cls, veri):
        return cls(veri["urun_no"], veri["sku"], veri["ad"], veri["miktar"], veri["konum"], veri["tehlike_sinifi"])

    @classmethod
    def satirdan_uret(cls, satir):
        p = [parca.strip() for parca in satir.split(",")]
        return cls(int(p[0]), p[1], p[2], int(p[3]), p[4], int(p[5]))
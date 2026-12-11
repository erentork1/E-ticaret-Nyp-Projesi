class DepoHatasi(Exception):
    pass


class UrunBulunamadiHatasi(DepoHatasi):
    def __init__(self, sku):
        self.sku = sku
        super().__init__(f"Ürün bulunamadı: {sku}")

class YetersizStokHatasi(DepoHatasi):
    def __init__(self, sku, istenen, mevcut):
        self.sku = sku
        self.istenen = istenen
        self.mevcut = mevcut
        super().__init__(f"Stok yetersiz: {sku} (istenen: {istenen}, mevcut: {mevcut})")

class GecersizMiktarHatasi(DepoHatasi):
    def __init__(self, miktar):
        self.miktar = miktar
        super().__init__(f"Geçersiz miktar: {miktar}")

class TekrarUrunHatasi(DepoHatasi):
    def __init__(self, sku):
        self.sku = sku
        super().__init__(f"Bu SKU zaten kayıtlı: {sku}")
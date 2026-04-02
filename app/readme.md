# Uygulama Taslak Klasör Yapısı

- `assets/`: Uygulamada kullanılacak görsel, ikon, font ve benzeri statik dosyalar.
- `docs/`: Proje notları, teknik dokümantasyon ve kullanım açıklamaları.
- `src/`: Uygulamanın ana kaynak kodu.
  - `src/core/`: İş kuralları ve temel uygulama mantığı.
  - `src/data/`: Veri erişimi, modelleme ve veri yönetimi katmanı.
  - `src/hardware/`: Donanım/cihaz ile iletişim ve entegrasyon kodları.
  - `src/ui/`: Arayüz katmanı (ekranlar ve kullanıcı etkileşimi).
    - `src/ui/resources/`: Arayüze özel kaynak dosyaları (stil, tema, metin vb.).
    - `src/ui/widgets/`: Tekrar kullanılabilir arayüz bileşenleri.
    - `src/ui/windows/`: Uygulama pencereleri ve ana ekran yapıları.
- `tests/`: Birim, entegrasyon ve davranış testleri.

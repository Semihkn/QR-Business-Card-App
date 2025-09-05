# QR Kod Kartvizit Oluşturucu - Kullanım Kılavuzu

## Kurulum

1. Gerekli paketlerin kurulması:
   ```
   pip install qrcode[pil] segno
   ```

## Kullanım

### İnteraktif Program (Ana Program)
```
python ex.py
```

Bu komutu çalıştırdığınızda program size aşağıdaki bilgileri soracak:
- Ad
- Soyad  
- Şirket/Organizasyon
- Ünvan/Pozisyon
- Telefon numarası
- E-mail adresi
- Website

Tüm alanlar isteğe bağlıdır. Boş bırakmak istediğiniz alanlar için sadece Enter'a basın.

### Demo Program
```
python qr_demo.py
```

Bu komut otomatik olarak örnek bir kartvizit QR kodu oluşturur.

## Çıktı Dosyaları ve Klasör Yapısı

Program otomatik olarak organize bir klasör yapısı oluşturur:

```
Kartvizitlerim/
├── Ahmet-Yilmaz_20250902_093122/
│   ├── Ahmet-Yilmaz.vcf          (vCard dosyası)
│   ├── Ahmet-Yilmaz_qr.png       (QR kod - PNG)
│   └── Ahmet-Yilmaz_qr.svg       (QR kod - SVG)
├── Fatma-Demir_20250902_094500/
│   ├── Fatma-Demir.vcf
│   ├── Fatma-Demir_qr.png
│   └── Fatma-Demir_qr.svg
└── ...
```

### Dosya Türleri:

1. **`.vcf` dosyası**: vCard formatında kişi bilgileri (telefonlara aktarılabilir)
2. **`.png` dosyası**: QR kod resmi (ekranda görüntüleme için)  
3. **`.svg` dosyası**: QR kod vektör formatı (basım için yüksek kalite)

### Klasör Adlandırması:

Her kişi için ayrı klasör oluşturulur:
- Format: `[Ad]-[Soyad]_[Tarih]_[Saat]`
- Türkçe karakterler otomatik çevrilir (ç→c, ğ→g, ş→s, vb.)
- Özel karakterler temizlenir
- Her çalıştırmada benzersiz klasör adı

## Özellikler

- ✅ Türkçe karakter desteği
- ✅ İsteğe bağlı tüm alanlar
- ✅ Otomatik dosya adlandırması
- ✅ Hem PNG hem SVG çıktısı
- ✅ vCard (.vcf) dosyası desteği
- ✅ Yüksek kaliteli QR kodlar
- ✅ Windows, Mac, Linux uyumlu

## QR Kod Nasıl Kullanılır?

1. **Telefon kamerası**: QR kodu telefon kamerasıyla taratın
2. **QR kod okuyucu uygulaması**: Herhangi bir QR kod okuyucu ile
3. **Otomatik kayıt**: Çoğu telefon kişi bilgilerini otomatik kaydeder

## Sorun Giderme

Eğer program çalışmazsa:

1. Python'un doğru kurulduğundan emin olun
2. Gerekli paketlerin kurulu olduğunu kontrol edin:
   ```
   pip list | findstr qrcode
   pip list | findstr segno
   ```
3. Python sürümünüzün 3.6 veya üzeri olduğundan emin olun

## Not

- Program hem `segno` hem de `qrcode` kütüphanelerini destekler
- Önce `segno` denenir (daha iyi vektör desteği)
- Eğer `segno` yoksa `qrcode` kullanılır
- Her iki durumda da yüksek kaliteli QR kod üretilir

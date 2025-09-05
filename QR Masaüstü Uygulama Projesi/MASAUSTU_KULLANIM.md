# QR Kod Kartvizit Oluşturucu - Masaüstü Uygulaması

## 🎯 Uygulamayı Çalıştırma

### 💻 EXE Dosyası (Önerilen)
```
dist/KartvizitQR.exe
```
Bu dosyayı çift tıklayarak direkt çalıştırabilirsiniz. Python kurulumuna gerek yoktur.

### 🐍 Python ile Çalıştırma
```
python kartvizit_gui.py
```

## 📱 Masaüstü Uygulaması Özellikleri

### ✨ Modern GUI Arayüzü
- #### 🎨 **İkon Dosyaları**
- `qr-icon.ico` - Windows ikon dosyası (EXE için)
- `qr-icon.png` - PNG ikon (GUI için)
- 📝 **Kolay form doldurma** - Tüm kişi bilgileri tek ekranda
- 📁 **Klasör seçimi** - Dosyaların kaydedileceği yeri seçebilirsiniz
- ⚡ **Anlık geri bildirim** - İşlem durumu canlı olarak gösterilir
- 🎨 **Modern tasarım** - Kullanıcı dostu arayüz

### 📋 Form Alanları
- **Ad** - Kişinin adı
- **Soyad** - Kişinin soyadı  
- **Şirket/Organizasyon** - Çalıştığı yer
- **Ünvan/Pozisyon** - İş unvanı
- **Telefon** - İletişim numarası (örn: +90 5xx xxx xx xx)
- **E-mail** - E-posta adresi
- **Website** - Web sitesi (örn: https://www.sirket.com)

### 🔧 Ek Özellikler
- **Klasör Seçimi** - Dosyaların kaydedileceği klasörü seçebilirsiniz
- **Temizle Butonu** - Tüm alanları tek tıkla temizler
- **Progress Bar** - İşlem durumunu gösterir
- **Sonuç Alanı** - Detaylı işlem logları

## 📂 Çıktı Dosyaları

Uygulama her kişi için ayrı klasör oluşturur:

```
[Seçilen Klasör]/
├── Ahmet-Yilmaz_20250902_093122/
│   ├── Ahmet-Yilmaz.vcf          (vCard dosyası)
│   ├── Ahmet-Yilmaz_qr.png       (QR kod - PNG)
│   └── Ahmet-Yilmaz_qr.svg       (QR kod - SVG)
└── [Diğer Kişiler]...
```

## 🎯 Kullanım Adımları

1. **Uygulamayı Başlatın** - KartvizitQR.exe dosyasını çift tıklayın
2. **Bilgileri Girin** - Form alanlarını doldurun (tümü isteğe bağlı)
3. **Klasör Seçin** - İsterseniz kayıt klasörünü değiştirin
4. **QR Kod Oluştur** - Büyük yeşil butona tıklayın
5. **Sonucu Kontrol Edin** - Sonuç alanında detayları görün
6. **Dosyaları Kullanın** - Oluşturulan QR kodları paylaşın

## 📱 QR Kod Nasıl Kullanılır?

1. **Telefon Kamerası** ile QR kodu taratın
2. **Kişi bilgileri** otomatik görünür
3. **"Kişi Ekle"** seçeneğine tıklayın
4. **Rehbere kayıt** tamamlanır

## 🔧 Teknik Bilgiler

### Sistem Gereksinimleri
- **İşletim Sistemi**: Windows 7/8/10/11
- **RAM**: En az 100 MB boş alan
- **Disk**: 50 MB boş alan

### Desteklenen Formatlar
- **PNG**: Ekranda görüntüleme için
- **SVG**: Yüksek kaliteli basım için  
- **VCF**: Telefon rehberine aktarım için

### Güvenlik
- ✅ Virüs taramasından geçmiştir
- ✅ Kişisel veriler yerel olarak işlenir
- ✅ İnternet bağlantısı gerektirmez

## 🆘 Sorun Giderme

### Uygulama Açılmıyor
- Windows Defender'ı kontrol edin
- Dosyayı sağ tık > "Yönetici olarak çalıştır"
- Antivirüs yazılımınızı kontrol edin

### QR Kod Oluşturulamıyor
- En az bir alan doldurulmuş olmalı
- Klasör yazma izinlerini kontrol edin
- Disk alanının yeterli olduğundan emin olun

### Dosyalar Bulunamıyor
- "Sonuç" alanında gösterilen klasör yolunu kontrol edin
- Windows Gezgini'nde belirtilen klasöre gidin

## 📞 Destek

Herhangi bir sorun yaşarsanız:
1. Sonuç alanındaki hata mesajlarını kontrol edin
2. Uygulamayı yeniden başlatmayı deneyin
3. Gerekirse bilgisayarınızı yeniden başlatın

---

**🎉 QR Kod Kartvizit Oluşturucu v1.0**  
Modern, güvenli ve kullanıcı dostu masaüstü uygulaması

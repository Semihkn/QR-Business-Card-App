# QR Code Generator for vCard (Business Card)
# Kullanıcıdan bilgi alarak kişisel QR kod oluşturur
# Geliştirici: İndexgrup Yazgel

import os
from datetime import datetime

def get_user_input():
    """Kullanıcıdan kişisel bilgilerini alır"""
    print("=" * 50)
    print("QR Kod Kartvizit Oluşturucu")
    print("Geliştirici: İndexgrup Yazgel")
    print("=" * 50)
    print("Lütfen bilgilerinizi giriniz (boş bırakmak için Enter'a basın):")
    print()
    
    # Kullanıcıdan bilgileri al
    ad = input("Ad: ").strip()
    soyad = input("Soyad: ").strip()
    sirket = input("Şirket/Organizasyon: ").strip()
    unvan = input("Ünvan/Pozisyon: ").strip()
    telefon = input("Telefon (örn: +90 5xx xxx xx xx): ").strip()
    email = input("E-mail: ").strip()
    website = input("Website (örn: https://www.sirket.com): ").strip()
    
    return {
        'ad': ad,
        'soyad': soyad,
        'sirket': sirket,
        'unvan': unvan,
        'telefon': telefon,
        'email': email,
        'website': website
    }

def create_vcard(user_info):
    """Kullanıcı bilgilerinden vCard formatı oluşturur"""
    vcard_lines = ["BEGIN:VCARD", "VERSION:3.0"]
    
    # İsim bilgileri
    if user_info['soyad'] or user_info['ad']:
        n_line = f"N:{user_info['soyad']};{user_info['ad']};;;"
        vcard_lines.append(n_line)
        
        fn_line = f"FN:{user_info['ad']} {user_info['soyad']}".strip()
        vcard_lines.append(fn_line)
    
    # Şirket ve ünvan bilgisi
    if user_info['sirket']:
        vcard_lines.append(f"ORG:{user_info['sirket']}")
    
    if user_info['unvan']:
        vcard_lines.append(f"TITLE:{user_info['unvan']}")
        # Sadece iPhone için ek güvenlik (gizli not)
        vcard_lines.append(f"NOTE:Ünvan: {user_info['unvan']}")
    
    # Telefon
    if user_info['telefon']:
        vcard_lines.append(f"TEL;TYPE=CELL:{user_info['telefon']}")
    
    # E-mail
    if user_info['email']:
        vcard_lines.append(f"EMAIL;TYPE=INTERNET:{user_info['email']}")
    
    # Website
    if user_info['website']:
        vcard_lines.append(f"URL:{user_info['website']}")
    
    vcard_lines.append("END:VCARD")
    
    return "\r\n".join(vcard_lines)

def clean_filename(text):
    """Dosya/klasör adı için güvenli karakter dönüşümü yapar"""
    if not text:
        return ""
    
    # Türkçe karakterleri değiştir
    text = text.replace('ç', 'c').replace('ğ', 'g').replace('ı', 'i')
    text = text.replace('ö', 'o').replace('ş', 's').replace('ü', 'u')
    text = text.replace('Ç', 'C').replace('Ğ', 'G').replace('I', 'I')
    text = text.replace('İ', 'I').replace('Ö', 'O').replace('Ş', 'S').replace('Ü', 'U')
    
    # Özel karakterleri temizle
    text = text.replace(' ', '-').replace('.', '').replace(',', '')
    text = text.replace('(', '').replace(')', '').replace('[', '').replace(']', '')
    text = text.replace('/', '-').replace('\\', '-').replace(':', '-')
    text = text.replace('*', '').replace('?', '').replace('<', '').replace('>', '')
    text = text.replace('|', '-').replace('"', '').replace("'", '')
    
    return text

def create_person_folder(user_info):
    """Kişi için klasör oluşturur ve dosya yollarını döner"""
    # Ana klasörü oluştur
    main_folder = "Kartvizitlerim"
    if not os.path.exists(main_folder):
        os.makedirs(main_folder)
        print(f"✓ Ana klasör oluşturuldu: {main_folder}")
    
    # Kişi klasör adını oluştur
    person_folder_name = ""
    if user_info['ad'] and user_info['soyad']:
        person_folder_name = f"{clean_filename(user_info['ad'])}-{clean_filename(user_info['soyad'])}"
    elif user_info['ad']:
        person_folder_name = clean_filename(user_info['ad'])
    elif user_info['soyad']:
        person_folder_name = clean_filename(user_info['soyad'])
    else:
        person_folder_name = "kartvizit"
    
    # Tarih damgası ekle (aynı isimde birden fazla kişi olabilir)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    person_folder_name = f"{person_folder_name}_{timestamp}"
    
    # Tam klasör yolunu oluştur
    person_folder_path = os.path.join(main_folder, person_folder_name)
    
    # Kişi klasörünü oluştur
    if not os.path.exists(person_folder_path):
        os.makedirs(person_folder_path)
        print(f"✓ Kişi klasörü oluşturuldu: {person_folder_path}")
    
    # Dosya adlarını oluştur (klasör içinde basit adlar kullan)
    base_name = f"{clean_filename(user_info['ad']) if user_info['ad'] else 'kisi'}-{clean_filename(user_info['soyad']) if user_info['soyad'] else 'kartvizit'}"
    
    vcf_path = os.path.join(person_folder_path, f"{base_name}.vcf")
    png_path = os.path.join(person_folder_path, f"{base_name}_qr.png")
    svg_path = os.path.join(person_folder_path, f"{base_name}_qr.svg")
    
    return vcf_path, png_path, svg_path, person_folder_path

def main():
    # Kullanıcıdan bilgileri al
    user_info = get_user_input()
    
    # vCard metnini oluştur
    vcard_text = create_vcard(user_info)
    
    # Klasör ve dosya yollarını oluştur
    vcf_path, png_path, svg_path, person_folder_path = create_person_folder(user_info)
    
    print("\n" + "=" * 50)
    print("QR Kod oluşturuluyor...")
    print("=" * 50)
    
    # vCard dosyasını kaydet (metin zaten \r\n içeriyor, tekrar dönüştürme)
    with open(vcf_path, "w", encoding="utf-8", newline="") as f:
        f.write(vcard_text)
    
    print(f"✓ vCard dosyası kaydedildi: {vcf_path}")
    
    # QR kod oluştur - önce segno ile dene, yoksa qrcode kullan
    saved_with = None
    try:
        import segno
        qr = segno.make(vcard_text, error='m', micro=False, encoding='utf-8')
        qr.save(png_path, scale=1, border=1)   # Çok küçük boyut: 1cm x 1cm için optimize
        qr.save(svg_path, border=1)             # SVG için minimal border
        saved_with = "segno"
        print(f"✓ QR kod (PNG) kaydedildi: {png_path}")
        print(f"✓ QR kod (SVG) kaydedildi: {svg_path}")
    except Exception as e1:
        try:
            import qrcode
            from qrcode.constants import ERROR_CORRECT_M
            # PNG
            qr = qrcode.QRCode(
                version=1,  # En küçük version
                error_correction=ERROR_CORRECT_M,  # Orta seviye hata düzeltme
                box_size=1,  # Çok küçük kutu boyutu - 1cm x 1cm
                border=1,    # Minimal border
            )
            qr.add_data(vcard_text)
            qr.make(fit=True)
            img = qr.make_image()
            img.save(png_path)
            print(f"✓ QR kod (PNG) kaydedildi: {png_path}")
            
            # SVG
            try:
                from qrcode.image.svg import SvgImage
                img_svg = qrcode.make(
                    vcard_text, image_factory=SvgImage, box_size=1, border=1)
                img_svg.save(svg_path)
                print(f"✓ QR kod (SVG) kaydedildi: {svg_path}")
            except Exception as e_svg:
                svg_path = None  # couldn't create SVG with qrcode
                print("! SVG dosyası oluşturulamadı")
            saved_with = "qrcode"
        except Exception as e2:
            saved_with = f"error: {e1!r} / {e2!r}"
            print(f"✗ Hata: QR kod oluşturulamadı - {saved_with}")
    
    print("\n" + "=" * 50)
    print("İşlem tamamlandı!")
    print(f"QR kod oluşturucu: {saved_with}")
    print(f"Dosyalar şu klasöre kaydedildi: {person_folder_path}")
    print("Oluşturulan dosyalar:")
    print(f"  - {os.path.basename(vcf_path)} (vCard dosyası)")
    if not saved_with.startswith("error"):
        print(f"  - {os.path.basename(png_path)} (QR kod - PNG)")
        if svg_path:
            print(f"  - {os.path.basename(svg_path)} (QR kod - SVG)")
    print("=" * 50)
    
    # Kullanıcının devam etmesi için bekle
    input("\nÇıkmak için Enter'a basın...")

if __name__ == "__main__":
    main()

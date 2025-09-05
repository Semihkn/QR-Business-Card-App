#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyInstaller build script for QR Business Card Generator v3.0
Updated with new features: phone validation, field customization, website types
"""

import os
import shutil
import subprocess
import sys

def build_exe():
    """Build executable with PyInstaller"""
    
    print("🚀 QR Kartvizit Oluşturucu v3.0 - EXE Oluşturuluyor...")
    print("=" * 60)
    
    # Ana Python dosyası
    main_script = "kartvizit_gui_yeni.py"
    
    if not os.path.exists(main_script):
        print(f"❌ HATA: {main_script} dosyası bulunamadı!")
        return False
    
    # Önceki build dosyalarını temizle
    build_dirs = ['build', 'dist', '__pycache__']
    for build_dir in build_dirs:
        if os.path.exists(build_dir):
            print(f"🧹 Temizleniyor: {build_dir}")
            shutil.rmtree(build_dir)
    
    # İkon dosyası kontrolü
    icon_file = "qr-icon.ico"
    icon_option = f"--icon={icon_file}" if os.path.exists(icon_file) else ""
    
    if icon_option:
        print(f"🎨 İkon bulundu: {icon_file}")
    else:
        print("⚠️  İkon dosyası bulunamadı, varsayılan ikon kullanılacak")
    
    # PyInstaller komutu
    cmd = [
        "pyinstaller",
        "--onefile",
        "--windowed",
        "--name=QR_Kartvizit_v3.0",
        "--distpath=dist",
        "--workpath=build",
        "--clean",
        "--noconfirm"
    ]
    
    # İkon ekle (varsa)
    if icon_option:
        cmd.append(icon_option)
    
    # Gizli importları ekle
    hidden_imports = [
        "--hidden-import=PIL",
        "--hidden-import=PIL.Image",
        "--hidden-import=PIL.ImageTk",
        "--hidden-import=qrcode",
        "--hidden-import=qrcode.image.svg",
        "--hidden-import=tkinter",
        "--hidden-import=tkinter.ttk",
        "--hidden-import=tkinter.filedialog",
        "--hidden-import=tkinter.messagebox",
        "--hidden-import=re"
    ]
    
    cmd.extend(hidden_imports)
    cmd.append(main_script)
    
    print("\n📦 PyInstaller komutu:")
    print(" ".join(cmd))
    print("\n⏳ Build işlemi başlatılıyor...")
    
    try:
        # PyInstaller çalıştır
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        print("✅ Build başarıyla tamamlandı!")
        
        # Çıktı dosyasını kontrol et
        exe_path = os.path.join("dist", "QR_Kartvizit_v3.0.exe")
        if os.path.exists(exe_path):
            file_size = os.path.getsize(exe_path)
            file_size_mb = file_size / (1024 * 1024)
            
            print(f"\n🎉 EXE dosyası oluşturuldu!")
            print(f"📁 Konum: {exe_path}")
            print(f"📏 Boyut: {file_size_mb:.1f} MB")
            
            # İkon dosyasını dist klasörüne kopyala (varsa)
            if os.path.exists("qr-icon.png"):
                shutil.copy2("qr-icon.png", "dist/")
                print("🎨 İkon dosyası kopyalandı")
            
            print("\n💡 Özellikler:")
            print("✅ Türk telefon numarası doğrulaması (+90)")
            print("✅ Genişletilmiş e-posta seçenekleri (Okul, iCloud, Diğer)")
            print("✅ Telefon seçenekleri (Ev Fax, İş Fax, Diğer)")
            print("✅ Website tip etiketlemesi")
            print("✅ Dinamik alan ekleme/silme")
            print("✅ Scroll destekli arayüz")
            print("✅ Multi-format QR (PNG, SVG, VCF)")
            print("✅ Kişi bazında klasör organizasyonu")
            
            return True
        else:
            print("❌ EXE dosyası oluşturulamadı!")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Build hatası: {e}")
        print(f"Stdout: {e.stdout}")
        print(f"Stderr: {e.stderr}")
        return False
    except FileNotFoundError:
        print("❌ PyInstaller bulunamadı! Lütfen yükleyin: pip install pyinstaller")
        return False

if __name__ == "__main__":
    success = build_exe()
    
    if success:
        print("\n🎯 Build tamamlandı! dist/ klasöründe EXE dosyasını bulabilirsiniz.")
        
        # Kullanıcıya seçenek sun
        choice = input("\n📂 Dist klasörünü açmak istiyor musunuz? (E/H): ").lower()
        if choice in ['e', 'evet', 'yes', 'y']:
            try:
                if os.name == 'nt':  # Windows
                    os.startfile("dist")
                else:
                    os.system("open dist")
            except Exception as e:
                print(f"Klasör açma hatası: {e}")
    else:
        print("\n💥 Build başarısız oldu!")
        sys.exit(1)

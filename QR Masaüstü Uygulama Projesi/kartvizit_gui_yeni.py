#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QR Kod Kartvizit Oluşturucu
Geliştirilmiş sürüm - 2 sütunlu layout
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import qrcode
import qrcode.image.svg
import os
from datetime import datetime
import threading
import webbrowser
import shutil
import re

# PIL kontrolü
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

class KartvizitQRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("QR Kod Kartvizit Oluşturucu - v3.0")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Dinamik alanlar için değişkenler
        self.telefon_count = 2
        self.email_count = 2 
        self.website_count = 3
        
        # Dinamik alan widget'larını takip etmek için
        self.dynamic_telefon_widgets = []
        self.dynamic_email_widgets = []
        self.dynamic_website_widgets = []
        
        self.extra_telefon_vars = []
        self.extra_email_vars = []
        self.extra_website_vars = []
        
        self.setup_ui()
        
    def validate_turkish_phone(self, phone_number):
        """Türk telefon numarası formatını doğrular ve +90 ekler"""
        if not phone_number.strip():
            return phone_number  # Boş alanlar için doğrulama yapmaz
            
        # Mevcut +90 ön ekini kaldır
        phone = phone_number.strip()
        if phone.startswith('+90'):
            phone = phone[3:]
        elif phone.startswith('90'):
            phone = phone[2:]
        elif phone.startswith('0'):
            phone = phone[1:]
        
        # Sadece rakam bırak
        phone = re.sub(r'[^\d]', '', phone)
        
        # Türk telefon numarası kontrolü (10 haneli olmalı)
        if len(phone) != 10:
            raise ValueError(f"Türk telefon numarası 10 haneli olmalıdır. Girilen: {len(phone)} hane")
        
        # İlk haneden sonra 9 hane daha olmalı
        if not re.match(r'^[5][0-9]{9}$', phone):  # Cep telefonu
            if not re.match(r'^[2-4][0-9]{8}$', phone):  # Sabit hat (İstanbul: 212, Ankara: 312, vs.)
                if not re.match(r'^[0-9]{10}$', phone):  # Genel 10 haneli kontrol
                    raise ValueError("Geçersiz Türk telefon numarası formatı")
        
        return f"+90{phone}"
        
    def format_phone_entry(self, event, phone_var):
        """Telefon girişini otomatik olarak formatlar"""
        try:
            current_value = phone_var.get()
            if current_value:
                formatted = self.validate_turkish_phone(current_value)
                phone_var.set(formatted)
        except ValueError as e:
            # Hata durumunda eski değeri koru, kullanıcıyı uyar
            messagebox.showwarning("Telefon Format Hatası", str(e))
            # Önceki değeri geri yükle
            if hasattr(event.widget, 'previous_value'):
                phone_var.set(event.widget.previous_value)
            else:
                phone_var.set("")
        
    def setup_ui(self):
        """2 sütunlu kullanıcı arayüzünü oluşturur"""
        # Ana çerçeve (scrollable)
        main_canvas = tk.Canvas(self.root)
        main_scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        main_frame = ttk.Frame(main_canvas, padding="20")
        
        main_canvas.configure(yscrollcommand=main_scrollbar.set)
        main_canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        canvas_frame = main_canvas.create_window((0, 0), window=main_frame, anchor="nw")
        
        # Scroll bölgesini güncelle
        def configure_scroll_region(event=None):
            main_canvas.configure(scrollregion=main_canvas.bbox("all"))
            # Canvas genişliğini ayarla
            canvas_width = main_canvas.winfo_width()
            main_canvas.itemconfig(canvas_frame, width=canvas_width)
        
        main_frame.bind("<Configure>", configure_scroll_region)
        main_canvas.bind("<Configure>", configure_scroll_region)
        
        # Mouse wheel scroll
        def on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        main_canvas.bind_all("<MouseWheel>", on_mousewheel)
        
        # Başlık ve ikon (tam genişlik)
        header_frame = ttk.Frame(main_frame)
        header_frame.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky=(tk.W, tk.E))
        
        # İkon ekle (varsa)
        if PIL_AVAILABLE and os.path.exists("qr-icon.png"):
            try:
                icon_image = Image.open("qr-icon.png")
                icon_image = icon_image.resize((48, 48), Image.Resampling.LANCZOS)
                self.icon_photo = ImageTk.PhotoImage(icon_image)
                
                icon_label = ttk.Label(header_frame, image=self.icon_photo)
                icon_label.grid(row=0, column=0, padx=(0, 15), rowspan=2)
            except Exception:
                pass
        
        # Başlık metni
        title_frame = ttk.Frame(header_frame)
        title_frame.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        title_label = ttk.Label(title_frame, text="QR Kod Kartvizit Oluşturucu", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, sticky=tk.W)
        
        # Geliştirici imzası
        developer_label = ttk.Label(title_frame, text="Geliştirici: Index Grup Yazgel", 
                                   font=("Arial", 10, "italic"), foreground="gray")
        developer_label.grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        
        header_frame.columnconfigure(1, weight=1)
        
        # ==================== SOL SÜTUN ====================
        left_frame = ttk.LabelFrame(main_frame, text="Kişisel ve İletişim Bilgileri", padding="15")
        left_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        left_row = 0
        
        # Ad Soyad - Ayrı alanlar
        name_frame = ttk.Frame(left_frame)
        name_frame.grid(row=left_row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=3)
        
        ttk.Label(name_frame, text="Ad:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.first_name_var = tk.StringVar()
        ttk.Entry(name_frame, textvariable=self.first_name_var, width=15).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 10))
        
        ttk.Label(name_frame, text="Soyad:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.last_name_var = tk.StringVar()
        ttk.Entry(name_frame, textvariable=self.last_name_var, width=15).grid(row=0, column=3, sticky=(tk.W, tk.E), padx=(5, 0))
        
        name_frame.columnconfigure(1, weight=1)
        name_frame.columnconfigure(3, weight=1)
        left_row += 1
        
        # Unvan
        ttk.Label(left_frame, text="Unvan:").grid(row=left_row, column=0, sticky=tk.W, padx=(0, 5), pady=3)
        self.title_var = tk.StringVar()
        ttk.Entry(left_frame, textvariable=self.title_var, width=30).grid(row=left_row, column=1, sticky=(tk.W, tk.E), padx=(5, 0), pady=3)
        left_row += 1
        
        # Organizasyon
        ttk.Label(left_frame, text="Şirket/Organizasyon:").grid(row=left_row, column=0, sticky=tk.W, padx=(0, 5), pady=3)
        self.org_var = tk.StringVar()
        ttk.Entry(left_frame, textvariable=self.org_var, width=30).grid(row=left_row, column=1, sticky=(tk.W, tk.E), padx=(5, 0), pady=3)
        left_row += 1
        
        # Telefon alanları
        self.telefon_group = ttk.LabelFrame(left_frame, text="Telefon Numaraları", padding="10")
        self.telefon_group.grid(row=left_row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(15, 0))
        left_row += 1
        
        # Telefon alanları setup
        self.telefon_vars = []
        
        # Telefon 1
        ttk.Label(self.telefon_group, text="Telefon 1:", font=("Arial", 9, "bold")).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        tel1_frame = ttk.Frame(self.telefon_group)
        tel1_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        
        telefon1_type_var = tk.StringVar(value="Cep")
        ttk.Combobox(tel1_frame, textvariable=telefon1_type_var, 
                    values=["Cep", "İş", "Ev", "Ana", "Ev Fax", "İş Fax", "Diğer"], state="readonly", width=8).grid(row=0, column=0, padx=(0, 5))
        
        telefon1_var = tk.StringVar()
        tel1_entry = ttk.Entry(tel1_frame, textvariable=telefon1_var, width=22)
        tel1_entry.grid(row=0, column=1, sticky=(tk.W, tk.E))
        tel1_entry.bind('<FocusOut>', lambda e: self.format_phone_entry(e, telefon1_var))
        tel1_entry.bind('<Return>', lambda e: self.format_phone_entry(e, telefon1_var))
        
        self.telefon_vars.append((telefon1_var, telefon1_type_var))
        tel1_frame.columnconfigure(1, weight=1)
        
        # Telefon 2
        ttk.Label(self.telefon_group, text="Telefon 2:", font=("Arial", 9, "bold")).grid(row=2, column=0, sticky=tk.W, pady=(10, 2))
        
        tel2_frame = ttk.Frame(self.telefon_group)
        tel2_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        
        telefon2_type_var = tk.StringVar(value="İş")
        ttk.Combobox(tel2_frame, textvariable=telefon2_type_var, 
                    values=["Cep", "İş", "Ev", "Ana", "Ev Fax", "İş Fax", "Diğer"], state="readonly", width=8).grid(row=0, column=0, padx=(0, 5))
        
        telefon2_var = tk.StringVar()
        tel2_entry = ttk.Entry(tel2_frame, textvariable=telefon2_var, width=22)
        tel2_entry.grid(row=0, column=1, sticky=(tk.W, tk.E))
        tel2_entry.bind('<FocusOut>', lambda e: self.format_phone_entry(e, telefon2_var))
        tel2_entry.bind('<Return>', lambda e: self.format_phone_entry(e, telefon2_var))
        
        self.telefon_vars.append((telefon2_var, telefon2_type_var))
        tel2_frame.columnconfigure(1, weight=1)
        
        # + Telefon butonu
        ttk.Button(self.telefon_group, text="+ Telefon Ekle", 
                  command=self.add_telefon_field, width=15).grid(row=4, column=0, pady=(10, 0))
        
        self.telefon_group.columnconfigure(0, weight=1)
        
        # Email alanları
        self.email_group = ttk.LabelFrame(left_frame, text="E-posta Adresleri", padding="10")
        self.email_group.grid(row=left_row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(15, 0))
        left_row += 1
        
        # Email alanları setup
        self.email_vars = []
        
        # Email 1
        ttk.Label(self.email_group, text="E-posta 1:", font=("Arial", 9, "bold")).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        email1_frame = ttk.Frame(self.email_group)
        email1_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        
        email1_type_var = tk.StringVar(value="İş")
        ttk.Combobox(email1_frame, textvariable=email1_type_var,
                    values=["İş", "Kişisel", "Okul", "iCloud", "Diğer"], state="readonly", width=8).grid(row=0, column=0, padx=(0, 5))
        
        email1_var = tk.StringVar()
        ttk.Entry(email1_frame, textvariable=email1_var, width=22).grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        self.email_vars.append((email1_var, email1_type_var))
        email1_frame.columnconfigure(1, weight=1)
        
        # Email 2
        ttk.Label(self.email_group, text="E-posta 2:", font=("Arial", 9, "bold")).grid(row=2, column=0, sticky=tk.W, pady=(10, 2))
        
        email2_frame = ttk.Frame(self.email_group)
        email2_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        
        email2_type_var = tk.StringVar(value="Kişisel")
        ttk.Combobox(email2_frame, textvariable=email2_type_var,
                    values=["İş", "Kişisel", "Okul", "iCloud", "Diğer"], state="readonly", width=8).grid(row=0, column=0, padx=(0, 5))
        
        email2_var = tk.StringVar()
        ttk.Entry(email2_frame, textvariable=email2_var, width=22).grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        self.email_vars.append((email2_var, email2_type_var))
        email2_frame.columnconfigure(1, weight=1)
        
        # + Email butonu
        ttk.Button(self.email_group, text="+ E-posta Ekle", 
                  command=self.add_email_field, width=15).grid(row=4, column=0, pady=(10, 0))
        
        self.email_group.columnconfigure(0, weight=1)
        
        # Adres
        ttk.Label(left_frame, text="Adres:").grid(row=left_row, column=0, sticky=(tk.W, tk.N), padx=(0, 5), pady=(15, 3))
        self.address_text = tk.Text(left_frame, height=3, width=30, wrap=tk.WORD)
        self.address_text.grid(row=left_row, column=1, sticky=(tk.W, tk.E), padx=(5, 0), pady=(15, 3))
        
        # ==================== SAĞ SÜTUN ====================
        right_frame = ttk.LabelFrame(main_frame, text="Website ve Sosyal Medya", padding="15")
        right_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(10, 0))
        
        right_row = 0
        
        # Website alanları
        self.website_group = ttk.LabelFrame(right_frame, text="Website Adresleri", padding="10")
        self.website_group.grid(row=right_row, column=0, columnspan=2, sticky=(tk.W, tk.E))
        right_row += 1
        
        # Website alanları setup
        self.website_vars = []
        
        # Website 1
        ttk.Label(self.website_group, text="Website 1:", font=("Arial", 9, "bold")).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        web1_frame = ttk.Frame(self.website_group)
        web1_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        
        website1_type_var = tk.StringVar(value="Ana")
        ttk.Combobox(web1_frame, textvariable=website1_type_var, 
                    values=["Ana", "İş", "Kişisel", "Blog"], state="readonly", width=8).grid(row=0, column=0, padx=(0, 5))
        
        website1_var = tk.StringVar()
        ttk.Entry(web1_frame, textvariable=website1_var, width=22).grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        self.website_vars.append((website1_var, website1_type_var))
        web1_frame.columnconfigure(1, weight=1)
        
        # Website 2
        ttk.Label(self.website_group, text="Website 2:", font=("Arial", 9, "bold")).grid(row=2, column=0, sticky=tk.W, pady=(10, 2))
        
        web2_frame = ttk.Frame(self.website_group)
        web2_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        
        website2_type_var = tk.StringVar(value="İş")
        ttk.Combobox(web2_frame, textvariable=website2_type_var, 
                    values=["Ana", "İş", "Kişisel", "Blog"], state="readonly", width=8).grid(row=0, column=0, padx=(0, 5))
        
        website2_var = tk.StringVar()
        ttk.Entry(web2_frame, textvariable=website2_var, width=22).grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        self.website_vars.append((website2_var, website2_type_var))
        web2_frame.columnconfigure(1, weight=1)
        
        # Website 3
        ttk.Label(self.website_group, text="Website 3:", font=("Arial", 9, "bold")).grid(row=4, column=0, sticky=tk.W, pady=(10, 2))
        
        web3_frame = ttk.Frame(self.website_group)
        web3_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        
        website3_type_var = tk.StringVar(value="Kişisel")
        ttk.Combobox(web3_frame, textvariable=website3_type_var, 
                    values=["Ana", "İş", "Kişisel", "Blog"], state="readonly", width=8).grid(row=0, column=0, padx=(0, 5))
        
        website3_var = tk.StringVar()
        ttk.Entry(web3_frame, textvariable=website3_var, width=22).grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        self.website_vars.append((website3_var, website3_type_var))
        web3_frame.columnconfigure(1, weight=1)
        
        # + Website butonu
        ttk.Button(self.website_group, text="+ Website Ekle", 
                  command=self.add_website_field, width=15).grid(row=6, column=0, pady=(10, 0))
        
        self.website_group.columnconfigure(0, weight=1)
        
        # Sosyal Medya
        social_group = ttk.LabelFrame(right_frame, text="Sosyal Medya Profilleri", padding="10")
        social_group.grid(row=right_row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(15, 0))
        right_row += 1
        
        # LinkedIn
        ttk.Label(social_group, text="LinkedIn:", font=("Arial", 9)).grid(row=0, column=0, sticky=tk.W, pady=3)
        self.linkedin_var = tk.StringVar()
        ttk.Entry(social_group, textvariable=self.linkedin_var, width=30).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 0), pady=3)
        
        # GitHub
        ttk.Label(social_group, text="GitHub:", font=("Arial", 9)).grid(row=1, column=0, sticky=tk.W, pady=3)
        self.github_var = tk.StringVar()
        ttk.Entry(social_group, textvariable=self.github_var, width=30).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(5, 0), pady=3)
        
        # Twitter/X
        ttk.Label(social_group, text="Twitter/X:", font=("Arial", 9)).grid(row=2, column=0, sticky=tk.W, pady=3)
        self.twitter_var = tk.StringVar()
        ttk.Entry(social_group, textvariable=self.twitter_var, width=30).grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(5, 0), pady=3)
        
        # Instagram
        ttk.Label(social_group, text="Instagram:", font=("Arial", 9)).grid(row=3, column=0, sticky=tk.W, pady=3)
        self.instagram_var = tk.StringVar()
        ttk.Entry(social_group, textvariable=self.instagram_var, width=30).grid(row=3, column=1, sticky=(tk.W, tk.E), padx=(5, 0), pady=3)
        
        social_group.columnconfigure(1, weight=1)
        
        # Kayıt klasörü
        folder_group = ttk.LabelFrame(right_frame, text="Kayıt Klasörü", padding="10")
        folder_group.grid(row=right_row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(15, 0))
        
        self.folder_var = tk.StringVar(value=os.path.join(os.getcwd(), "Kartvizitlerim"))
        folder_entry_frame = ttk.Frame(folder_group)
        folder_entry_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        ttk.Entry(folder_entry_frame, textvariable=self.folder_var, width=25).grid(row=0, column=0, sticky=(tk.W, tk.E))
        ttk.Button(folder_entry_frame, text="Değiştir", command=self.select_folder, width=10).grid(row=0, column=1, padx=(5, 0))
        
        folder_entry_frame.columnconfigure(0, weight=1)
        folder_group.columnconfigure(0, weight=1)
        
        # ==================== BUTONLAR (TAM GENİŞLİK) ====================
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="🎯 QR Kod Oluştur", command=self.create_qr_code, width=18).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="💾 Kaydet", command=self.save_qr_code, width=12).grid(row=0, column=1, padx=5)
        ttk.Button(button_frame, text="👁️ Önizleme", command=self.preview_qr_code, width=12).grid(row=0, column=2, padx=5)
        ttk.Button(button_frame, text="📁 Klasör Aç", command=self.open_folder, width=12).grid(row=0, column=3, padx=5)
        ttk.Button(button_frame, text="🧹 Temizle", command=self.clear_form, width=12).grid(row=0, column=4, padx=5)
        
        # Durum çubuğu
        self.status_label = ttk.Label(main_frame, text="Hazır", foreground="green")
        self.status_label.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Grid weight ayarları
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        left_frame.columnconfigure(1, weight=1)
        right_frame.columnconfigure(1, weight=1)
    
    def add_telefon_field(self):
        """Yeni telefon alanı ekler"""
        if self.telefon_count >= 5:
            messagebox.showwarning("Uyarı", "En fazla 5 telefon numarası ekleyebilirsiniz!")
            return
        
        self.telefon_count += 1
        
        # Yeni telefon alanı oluştur
        row_num = (self.telefon_count - 1) * 2 + 2
        
        # Label
        tel_label = ttk.Label(self.telefon_group, text=f"Telefon {self.telefon_count}:", font=("Arial", 9, "bold"))
        tel_label.grid(row=row_num, column=0, sticky=tk.W, pady=(10, 2))
        
        # Ana frame
        tel_frame = ttk.Frame(self.telefon_group)
        tel_frame.grid(row=row_num + 1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        
        # Tip seçimi
        telefon_type_var = tk.StringVar(value="Cep")
        tel_combo = ttk.Combobox(tel_frame, textvariable=telefon_type_var, 
                    values=["Cep", "İş", "Ev", "Ana", "Ev Fax", "İş Fax", "Diğer"], state="readonly", width=8)
        tel_combo.grid(row=0, column=0, padx=(0, 5))
        
        # Telefon girişi
        telefon_var = tk.StringVar()
        tel_entry = ttk.Entry(tel_frame, textvariable=telefon_var, width=18)
        tel_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        tel_entry.bind('<FocusOut>', lambda e: self.format_phone_entry(e, telefon_var))
        tel_entry.bind('<Return>', lambda e: self.format_phone_entry(e, telefon_var))
        
        # Silme butonu
        def remove_telefon():
            self.remove_telefon_field(self.telefon_count, tel_label, tel_frame, telefon_var, telefon_type_var)
        
        tel_remove_btn = ttk.Button(tel_frame, text="🗑️", width=3, command=remove_telefon)
        tel_remove_btn.grid(row=0, column=2)
        
        # Değişkenleri kaydet
        self.telefon_vars.append((telefon_var, telefon_type_var))
        self.dynamic_telefon_widgets.append({
            'count': self.telefon_count,
            'label': tel_label,
            'frame': tel_frame,
            'var': telefon_var,
            'type_var': telefon_type_var
        })
        
        tel_frame.columnconfigure(1, weight=1)
        
        # + butonu pozisyonunu güncelle
        for widget in self.telefon_group.winfo_children():
            if isinstance(widget, ttk.Button) and "+ Telefon" in widget.cget("text"):
                widget.grid(row=row_num + 2, column=0, pady=(10, 0))
                break
    
    def remove_telefon_field(self, field_count, label_widget, frame_widget, var, type_var):
        """Telefon alanını siler"""
        # Widget'ları sil
        label_widget.destroy()
        frame_widget.destroy()
        
        # Değişkenleri listelerden çıkar
        if (var, type_var) in self.telefon_vars:
            self.telefon_vars.remove((var, type_var))
        
        # Dynamic widgets listesinden çıkar
        self.dynamic_telefon_widgets = [w for w in self.dynamic_telefon_widgets if w['count'] != field_count]
        
        self.telefon_count -= 1
        
    def add_email_field(self):
        """Yeni email alanı ekler"""
        if self.email_count >= 5:
            messagebox.showwarning("Uyarı", "En fazla 5 e-posta adresi ekleyebilirsiniz!")
            return
            
        self.email_count += 1
        
        # Yeni email alanı oluştur
        row_num = (self.email_count - 1) * 2 + 2
        
        # Label
        email_label = ttk.Label(self.email_group, text=f"E-posta {self.email_count}:", font=("Arial", 9, "bold"))
        email_label.grid(row=row_num, column=0, sticky=tk.W, pady=(10, 2))
        
        # Ana frame
        email_frame = ttk.Frame(self.email_group)
        email_frame.grid(row=row_num + 1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        
        # Tip seçimi
        email_type_var = tk.StringVar(value="Kişisel")
        email_combo = ttk.Combobox(email_frame, textvariable=email_type_var,
                    values=["İş", "Kişisel", "Okul", "iCloud", "Diğer"], state="readonly", width=8)
        email_combo.grid(row=0, column=0, padx=(0, 5))
        
        # Email girişi
        email_var = tk.StringVar()
        email_entry = ttk.Entry(email_frame, textvariable=email_var, width=18)
        email_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        # Silme butonu
        def remove_email():
            self.remove_email_field(self.email_count, email_label, email_frame, email_var, email_type_var)
        
        email_remove_btn = ttk.Button(email_frame, text="🗑️", width=3, command=remove_email)
        email_remove_btn.grid(row=0, column=2)
        
        # Değişkenleri kaydet
        self.email_vars.append((email_var, email_type_var))
        self.dynamic_email_widgets.append({
            'count': self.email_count,
            'label': email_label,
            'frame': email_frame,
            'var': email_var,
            'type_var': email_type_var
        })
        
        email_frame.columnconfigure(1, weight=1)
        
        # + butonu pozisyonunu güncelle
        for widget in self.email_group.winfo_children():
            if isinstance(widget, ttk.Button) and "+ E-posta" in widget.cget("text"):
                widget.grid(row=row_num + 2, column=0, pady=(10, 0))
                break
    
    def remove_email_field(self, field_count, label_widget, frame_widget, var, type_var):
        """Email alanını siler"""
        # Widget'ları sil
        label_widget.destroy()
        frame_widget.destroy()
        
        # Değişkenleri listelerden çıkar
        if (var, type_var) in self.email_vars:
            self.email_vars.remove((var, type_var))
        
        # Dynamic widgets listesinden çıkar
        self.dynamic_email_widgets = [w for w in self.dynamic_email_widgets if w['count'] != field_count]
        
        self.email_count -= 1
        
    def add_website_field(self):
        """Yeni website alanı ekler"""
        if self.website_count >= 6:
            messagebox.showwarning("Uyarı", "En fazla 6 website adresi ekleyebilirsiniz!")
            return
            
        self.website_count += 1
        
        # Yeni website alanı oluştur
        row_num = (self.website_count - 1) * 2 + 2
        
        # Label
        web_label = ttk.Label(self.website_group, text=f"Website {self.website_count}:", font=("Arial", 9, "bold"))
        web_label.grid(row=row_num, column=0, sticky=tk.W, pady=(10, 2))
        
        # Ana frame
        web_frame = ttk.Frame(self.website_group)
        web_frame.grid(row=row_num + 1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        
        # Tip seçimi
        website_type_var = tk.StringVar(value="Diğer")
        web_combo = ttk.Combobox(web_frame, textvariable=website_type_var, 
                    values=["Ana", "İş", "Kişisel", "Blog", "Diğer"], state="readonly", width=8)
        web_combo.grid(row=0, column=0, padx=(0, 5))
        
        # Website girişi
        website_var = tk.StringVar()
        web_entry = ttk.Entry(web_frame, textvariable=website_var, width=18)
        web_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        # Silme butonu
        def remove_website():
            self.remove_website_field(self.website_count, web_label, web_frame, website_var, website_type_var)
        
        web_remove_btn = ttk.Button(web_frame, text="🗑️", width=3, command=remove_website)
        web_remove_btn.grid(row=0, column=2)
        
        # Değişkenleri kaydet
        self.website_vars.append((website_var, website_type_var))
        self.dynamic_website_widgets.append({
            'count': self.website_count,
            'label': web_label,
            'frame': web_frame,
            'var': website_var,
            'type_var': website_type_var
        })
        
        web_frame.columnconfigure(1, weight=1)
        
        # + butonu pozisyonunu güncelle
        for widget in self.website_group.winfo_children():
            if isinstance(widget, ttk.Button) and "+ Website" in widget.cget("text"):
                widget.grid(row=row_num + 2, column=0, pady=(10, 0))
                break
    
    def remove_website_field(self, field_count, label_widget, frame_widget, var, type_var):
        """Website alanını siler"""
        # Widget'ları sil
        label_widget.destroy()
        frame_widget.destroy()
        
        # Değişkenleri listelerden çıkar
        if (var, type_var) in self.website_vars:
            self.website_vars.remove((var, type_var))
        
        # Dynamic widgets listesinden çıkar
        self.dynamic_website_widgets = [w for w in self.dynamic_website_widgets if w['count'] != field_count]
        
        self.website_count -= 1
    
    def get_user_info(self):
        """Kullanıcı bilgilerini toplar"""
        # Temel bilgiler
        first_name = self.first_name_var.get().strip()
        last_name = self.last_name_var.get().strip()
        name = f"{first_name} {last_name}".strip()  # Ad ve soyadı birleştir
        title = self.title_var.get().strip()
        org = self.org_var.get().strip()
        address = self.address_text.get("1.0", tk.END).strip()
        
        # Telefon bilgileri
        telefonlar = []
        for tel_var, tel_type_var in self.telefon_vars:
            tel_no = tel_var.get().strip()
            if tel_no:
                try:
                    # Telefon numarasını doğrula ve formatla
                    formatted_phone = self.validate_turkish_phone(tel_no)
                    telefonlar.append((formatted_phone, tel_type_var.get()))
                except ValueError as e:
                    messagebox.showerror("Telefon Format Hatası", 
                        f"Geçersiz telefon numarası: {tel_no}\n{str(e)}\n\n"
                        f"Doğru format: +905551234567 veya 5551234567")
                    return
        
        # Email bilgileri
        emailler = []
        for email_var, email_type_var in self.email_vars:
            email = email_var.get().strip()
            if email:
                emailler.append((email, email_type_var.get()))
        
        # Website bilgileri
        websiteler = []
        for web_var, web_type_var in self.website_vars:
            website = web_var.get().strip()
            if website:
                websiteler.append((website, web_type_var.get()))
        
        # Sosyal medya
        linkedin = self.linkedin_var.get().strip()
        github = self.github_var.get().strip()
        twitter = self.twitter_var.get().strip()
        instagram = self.instagram_var.get().strip()
        
        user_info = {
            'name': name,
            'first_name': first_name,
            'last_name': last_name,
            'title': title,
            'org': org,
            'address': address,
            'phones': telefonlar,
            'emails': emailler,
            'websites': websiteler,
            'linkedin': linkedin,
            'github': github,
            'twitter': twitter,
            'instagram': instagram
        }
        
        return user_info
    
    def create_vcard(self, user_info, simple_mode=False):
        """vCard formatında string oluşturur"""
        if simple_mode:
            return self.create_simple_vcard(user_info)
        
        vcard_lines = ['BEGIN:VCARD', 'VERSION:3.0']
        
        # Ad bilgisi
        if user_info['name']:
            # iPhone için TITLE field ekle
            if user_info['title']:
                vcard_lines.append(f"TITLE:{user_info['title']}")
            vcard_lines.append(f"FN:{user_info['name']}")
            # Düzgün N field formatı: Soyad;Ad;Orta Ad;Ön ek;Son ek
            if user_info.get('first_name') and user_info.get('last_name'):
                vcard_lines.append(f"N:{user_info['last_name']};{user_info['first_name']};;;")
            else:
                vcard_lines.append(f"N:{user_info['name']};;;;")
        
        # Organizasyon
        if user_info['org']:
            vcard_lines.append(f"ORG:{user_info['org']}")
        
        # Telefon numaraları
        for phone, phone_type in user_info['phones']:
            if phone:
                type_map = {
                    "Cep": "CELL",
                    "İş": "WORK",
                    "Ev": "HOME",
                    "Ana": "MAIN",
                    "Ev Fax": "HOME,FAX",
                    "İş Fax": "WORK,FAX",
                    "Diğer": "VOICE"
                }
                vcard_type = type_map.get(phone_type, "VOICE")
                vcard_lines.append(f"TEL;TYPE={vcard_type}:{phone}")
        
        # Email adresleri
        for email, email_type in user_info['emails']:
            if email:
                type_map = {
                    "İş": "WORK",
                    "Kişisel": "HOME",
                    "Okul": "WORK",
                    "iCloud": "HOME",
                    "Diğer": "INTERNET"
                }
                vcard_type = type_map.get(email_type, "INTERNET")
                vcard_lines.append(f"EMAIL;TYPE={vcard_type}:{email}")
        
        # Website adresleri
        for website, web_type in user_info['websites']:
            if website:
                if not website.startswith(('http://', 'https://')):
                    website = 'https://' + website
                
                # Website tipine göre etiketle
                type_map = {
                    "Ana": "HOME",
                    "İş": "WORK", 
                    "Kişisel": "HOME",
                    "Blog": "BLOG",
                    "Diğer": "OTHER"
                }
                vcard_type = type_map.get(web_type, "OTHER")
                vcard_lines.append(f"URL;TYPE={vcard_type}:{website}")
        
        # Adres
        if user_info['address']:
            vcard_lines.append(f"ADR:;;{user_info['address']};;;;")
        
        # Sosyal medya profilleri (iPhone uyumlu)
        if user_info['linkedin']:
            if not user_info['linkedin'].startswith(('http://', 'https://')):
                linkedin_url = f"https://linkedin.com/in/{user_info['linkedin']}"
            else:
                linkedin_url = user_info['linkedin']
            vcard_lines.append(f"X-SOCIALPROFILE;TYPE=linkedin:{linkedin_url}")
        
        if user_info['github']:
            if not user_info['github'].startswith(('http://', 'https://')):
                github_url = f"https://github.com/{user_info['github']}"
            else:
                github_url = user_info['github']
            vcard_lines.append(f"X-SOCIALPROFILE;TYPE=github:{github_url}")
        
        if user_info['twitter']:
            if not user_info['twitter'].startswith(('http://', 'https://')):
                twitter_url = f"https://twitter.com/{user_info['twitter']}"
            else:
                twitter_url = user_info['twitter']
            vcard_lines.append(f"X-SOCIALPROFILE;TYPE=twitter:{twitter_url}")
        
        if user_info['instagram']:
            if not user_info['instagram'].startswith(('http://', 'https://')):
                instagram_url = f"https://instagram.com/{user_info['instagram']}"
            else:
                instagram_url = user_info['instagram']
            vcard_lines.append(f"X-SOCIALPROFILE;TYPE=instagram:{instagram_url}")
        
        vcard_lines.append('END:VCARD')
        return '\n'.join(vcard_lines)
    
    def create_simple_vcard(self, user_info):
        """Basit vCard formatında string oluşturur (küçük QR kodlar için)"""
        vcard_lines = ['BEGIN:VCARD', 'VERSION:3.0']
        
        # Ad bilgisi (zorunlu)
        if user_info['name']:
            # Title alanını ekle
            if user_info['title']:
                vcard_lines.append(f"TITLE:{user_info['title']}")
            vcard_lines.append(f"FN:{user_info['name']}")
            # Basit modda da düzgün N field
            if user_info.get('first_name') and user_info.get('last_name'):
                vcard_lines.append(f"N:{user_info['last_name']};{user_info['first_name']};;;")
            else:
                vcard_lines.append(f"N:{user_info['name']};;;;")
        
        # Sadece organizasyon (varsa)
        if user_info['org']:
            vcard_lines.append(f"ORG:{user_info['org']}")
        
        # İlk iki telefon (tip olmadan)
        for i, (phone, phone_type) in enumerate(user_info['phones'][:2]):
            if phone:
                vcard_lines.append(f"TEL:{phone}")
        
        # İlk iki email (tip olmadan)
        for i, (email, email_type) in enumerate(user_info['emails'][:2]):
            if email:
                vcard_lines.append(f"EMAIL:{email}")
        
        # Sadece ilk website (tip olmadan, kısa format)
        if user_info['websites']:
            first_website = user_info['websites'][0][0]
            if not first_website.startswith(('http://', 'https://')):
                first_website = 'https://' + first_website
            vcard_lines.append(f"URL:{first_website}")
        
        # Sosyal medya profilleri ekle (basit format)
        if user_info['linkedin']:
            if not user_info['linkedin'].startswith(('http://', 'https://')):
                linkedin_url = f"https://linkedin.com/in/{user_info['linkedin']}"
            else:
                linkedin_url = user_info['linkedin']
            vcard_lines.append(f"URL:{linkedin_url}")
        
        if user_info['github']:
            if not user_info['github'].startswith(('http://', 'https://')):
                github_url = f"https://github.com/{user_info['github']}"
            else:
                github_url = user_info['github']
            vcard_lines.append(f"URL:{github_url}")
        
        if user_info['twitter']:
            if not user_info['twitter'].startswith(('http://', 'https://')):
                twitter_url = f"https://twitter.com/{user_info['twitter']}"
            else:
                twitter_url = user_info['twitter']
            vcard_lines.append(f"URL:{twitter_url}")
        
        if user_info['instagram']:
            if not user_info['instagram'].startswith(('http://', 'https://')):
                instagram_url = f"https://instagram.com/{user_info['instagram']}"
            else:
                instagram_url = user_info['instagram']
            vcard_lines.append(f"URL:{instagram_url}")
        
        vcard_lines.append('END:VCARD')
        return '\n'.join(vcard_lines)
    
    def create_mecard(self, user_info):
        """MECARD formatında string oluşturur (en basit format)"""
        mecard_parts = []
        
        # Ad bilgisi
        if user_info['name']:
            mecard_parts.append(f"N:{user_info['name']}")
        
        # Organizasyon
        if user_info['org']:
            mecard_parts.append(f"ORG:{user_info['org']}")
        
        # İlk telefon
        if user_info['phones']:
            first_phone = user_info['phones'][0][0]
            mecard_parts.append(f"TEL:{first_phone}")
        
        # İlk email
        if user_info['emails']:
            first_email = user_info['emails'][0][0]
            mecard_parts.append(f"EMAIL:{first_email}")
        
        # İlk website
        if user_info['websites']:
            first_website = user_info['websites'][0][0]
            if not first_website.startswith(('http://', 'https://')):
                first_website = 'https://' + first_website
            mecard_parts.append(f"URL:{first_website}")
        
        return f"MECARD:{';'.join(mecard_parts)};;"
    
    def create_qr_code(self):
        """QR kod oluşturur ve tüm formatları üretir"""
        try:
            user_info = self.get_user_info()
            
            # Kontrol: En az ad bilgisi olmalı
            if not user_info['name'] or (not user_info['first_name'] and not user_info['last_name']):
                messagebox.showwarning("Uyarı", "Lütfen en az 'Ad' veya 'Soyad' alanını doldurun!")
                return
            
            # vCard içerik optimizasyonu - basit veriler için küçük boyutlar
            # Veri karmaşıklığını değerlendir
            total_fields = 0
            if user_info['name']: total_fields += 1
            if user_info['title']: total_fields += 1
            if user_info['org']: total_fields += 1
            if user_info['address']: total_fields += 1
            total_fields += len([p for p, _ in user_info['phones'] if p])
            total_fields += len([e for e, _ in user_info['emails'] if e])
            total_fields += len([w for w, _ in user_info['websites'] if w])
            if user_info['linkedin']: total_fields += 1
            if user_info['github']: total_fields += 1
            if user_info['twitter']: total_fields += 1
            if user_info['instagram']: total_fields += 1
            
            # İçerik türlerine göre format seçimi
            use_mecard = False
            use_simple_vcard = False
            
            # MECARD kullan: çok basit veriler (sadece ad+telefon+email)
            if (total_fields <= 4 and not user_info['address'] and 
                not user_info['linkedin'] and not user_info['github'] and 
                not user_info['twitter'] and not user_info['instagram']):
                use_mecard = True
            # Basit vCard kullan: orta karmaşıklık
            elif total_fields <= 7:
                use_simple_vcard = True
            
            # Küçük boyutlar için içerik oluştur
            if use_mecard:
                compact_content = self.create_mecard(user_info)
            elif use_simple_vcard:
                compact_content = self.create_vcard(user_info, simple_mode=True)
            else:
                compact_content = self.create_vcard(user_info, simple_mode=True)
            
            # vCard oluştur (tam özellikli)
            vcard_content = self.create_vcard(user_info)
            
            # Dosya adı ve klasör yapısı oluştur
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            # Ad soyad varsa ikisini de kullan
            if user_info['first_name'] and user_info['last_name']:
                safe_name = f"{user_info['first_name']}_{user_info['last_name']}"
            else:
                safe_name = user_info['name']
            
            safe_name = "".join(c for c in safe_name if c.isalnum() or c in (' ', '_')).strip()
            safe_name = safe_name.replace(' ', '_')
            
            base_filename = f"QR_Kartvizit_{safe_name}_{timestamp}"
            
            # Ana klasör
            main_folder = self.folder_var.get()
            kartvizit_folder = os.path.join(main_folder, "Kartvizitlerim")
            
            # Kişi bazında alt klasör oluştur (Ad Soyad)
            person_folder_name = safe_name
            person_folder = os.path.join(kartvizit_folder, person_folder_name)
            
            # Alt klasörler oluştur (kişi klasörü içinde)
            folders = {
                'png': os.path.join(person_folder, "PNG_Dosyalar"),
                'svg': os.path.join(person_folder, "SVG_Dosyalar"),
                'vcf': os.path.join(person_folder, "VCF_Dosyalar"),
                'print': os.path.join(person_folder, "Baski_Icin")
            }
            
            # Klasörleri oluştur
            for folder_path in folders.values():
                if not os.path.exists(folder_path):
                    os.makedirs(folder_path)
            
            # 1. PNG QR Kod (1cm boyut - mobil için)
            qr_mobile = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=1,  # 1cm için küçük boyut
                border=1,
            )
            qr_mobile.add_data(vcard_content)
            qr_mobile.make(fit=True)
            qr_image_mobile = qr_mobile.make_image(fill_color="black", back_color="white")
            
            png_path = os.path.join(folders['png'], f"{base_filename}_1cm.png")
            qr_image_mobile.save(png_path)
            
            # 2. PNG QR Kod (2cm boyut - baskı için)
            qr_print = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_H,  # Yüksek hata düzeltme
                box_size=2,  # 2cm baskı boyutu
                border=2,
            )
            qr_print.add_data(vcard_content)
            qr_print.make(fit=True)
            qr_image_print = qr_print.make_image(fill_color="black", back_color="white")
            
            print_png_path = os.path.join(folders['print'], f"{base_filename}_Baski_2cm.png")
            qr_image_print.save(print_png_path)
            
            # Yüksek kaliteli 1.5cm baskı - basitleştirilmiş içerik
            print_1_5cm_path = None
            if PIL_AVAILABLE:
                try:
                    dpi_base = 1200  # Çok yüksek çözünürlük (600'den 1200'e)
                    size_cm = 1.5
                    inches = size_cm / 2.54
                    target_px = int(round(inches * dpi_base))
                    
                    # Küçük boyutlar için optimized içerik kullan
                    content_to_use = compact_content
                    
                    # Debug: İçerik uzunluğunu kontrol et
                    print(f"1.5cm QR için içerik uzunluğu: {len(content_to_use)} karakter")
                    print(f"İçerik: {content_to_use[:100]}...")  # İlk 100 karakteri göster
                    
                    qr_hq = qrcode.QRCode(
                        version=1,
                        error_correction=qrcode.constants.ERROR_CORRECT_L,  # L seviyesi daha az modül
                        box_size=1,
                        border=2,  # Daha küçük border
                    )
                    qr_hq.add_data(content_to_use)
                    qr_hq.make(fit=True)
                    matrix_size = len(qr_hq.get_matrix())
                    modules_total = matrix_size + 2 * qr_hq.border
                    
                    if modules_total > target_px:
                        # 1 px/modül ile üret, fiziksel boyutu DPI ile tuttur
                        qr_hq.box_size = 1
                        img = qr_hq.make_image(fill_color="black", back_color="white")
                        qr_px = modules_total * qr_hq.box_size
                        dpi_needed = int(round(qr_px / inches))
                        out_img = img.convert("RGB")
                        dpi_to_use = max(dpi_needed, dpi_base)
                    else:
                        # Modül boyutunu hedefe göre ayarla ve kanvasa ortala
                        box_size = max(2, target_px // modules_total)  # En az 2 piksel per modül
                        qr_hq.box_size = box_size
                        img = qr_hq.make_image(fill_color="black", back_color="white")
                        qr_px = modules_total * box_size
                        from PIL import Image as _PILImage
                        out_img = _PILImage.new("RGB", (target_px, target_px), "white")
                        pad_left = (target_px - qr_px) // 2
                        pad_top = (target_px - qr_px) // 2
                        out_img.paste(img.convert("RGB"), (pad_left, pad_top))
                        dpi_to_use = dpi_base
                    
                    print_1_5cm_path = os.path.join(folders['print'], f"{base_filename}_Baski_1.5cm.png")
                    out_img.save(print_1_5cm_path, dpi=(dpi_to_use, dpi_to_use))
                except Exception:
                    print_1_5cm_path = None
            
            # 3. Yüksek Çözünürlük PNG (300 DPI baskı kalitesi)
            qr_hd = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_H,
                box_size=10,  # Yüksek çözünürlük
                border=4,
            )
            qr_hd.add_data(vcard_content)
            qr_hd.make(fit=True)
            qr_image_hd = qr_hd.make_image(fill_color="black", back_color="white")
            
            hd_png_path = os.path.join(folders['print'], f"{base_filename}_HD_300DPI.png")
            qr_image_hd.save(hd_png_path)
            
            # 4. SVG QR Kod (vektörel - sonsuz ölçekleme)
            try:
                qr_svg = qrcode.QRCode(
                    version=1,
                    error_correction=qrcode.constants.ERROR_CORRECT_M,
                    box_size=10,
                    border=4,
                    image_factory=qrcode.image.svg.SvgPathImage
                )
                qr_svg.add_data(vcard_content)
                qr_svg.make(fit=True)
                
                svg_path = os.path.join(folders['svg'], f"{base_filename}.svg")
                svg_img = qr_svg.make_image()
                svg_img.save(svg_path)
                
                # SVG'yi baskı klasörüne de kopyala
                svg_print_path = os.path.join(folders['print'], f"{base_filename}_Vektorel.svg")
                shutil.copy2(svg_path, svg_print_path)
                
            except Exception as svg_error:
                print(f"SVG oluşturma hatası: {svg_error}")
                # SVG başarısız olursa devam et
            
            # 5. VCF Dosyası oluştur
            vcf_path = os.path.join(folders['vcf'], f"{base_filename}.vcf")
            with open(vcf_path, 'w', encoding='utf-8') as vcf_file:
                vcf_file.write(vcard_content)
            
            # VCF'yi baskı klasörüne de kopyala
            vcf_print_path = os.path.join(folders['print'], f"{base_filename}_Kisi_Bilgileri.vcf")
            shutil.copy2(vcf_path, vcf_print_path)
            
            # 6. Bilgi dosyası oluştur (baskı klasöründe)
            info_path = os.path.join(folders['print'], f"{base_filename}_BILGI.txt")
            with open(info_path, 'w', encoding='utf-8') as info_file:
                info_file.write("QR KOD KARTVİZİT BİLGİLERİ\n")
                info_file.write("=" * 50 + "\n\n")
                info_file.write(f"Oluşturulma Tarihi: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n")
                info_file.write(f"Kişi Adı: {user_info['name']}\n")
                if user_info['title']:
                    info_file.write(f"Unvan: {user_info['title']}\n")
                if user_info['org']:
                    info_file.write(f"Organizasyon: {user_info['org']}\n")
                
                info_file.write(f"\nKLASÖR YAPISI:\n")
                info_file.write("-" * 20 + "\n")
                info_file.write(f"📁 Kartvizitlerim/\n")
                info_file.write(f"  └── 📁 {person_folder_name}/\n")
                info_file.write(f"      ├── 📁 PNG_Dosyalar/\n")
                info_file.write(f"      ├── 📁 SVG_Dosyalar/\n")
                info_file.write(f"      ├── 📁 VCF_Dosyalar/\n")
                info_file.write(f"      └── 📁 Baski_Icin/\n")
                
                info_file.write("\nDOSYA AÇIKLAMALARI:\n")
                info_file.write("-" * 30 + "\n")
                info_file.write("• 1cm PNG: Mobil telefonlarda tarama için optimize\n")
                info_file.write("• 2cm PNG: Kartvizit baskısı için standart boyut\n")
                info_file.write("• 1.5cm PNG (Baskı): Basitleştirilmiş içerik, ultra yüksek DPI (1200) ile net baskı\n")
                info_file.write("• HD PNG: 300 DPI yüksek kalite baskı\n")
                info_file.write("• SVG: Vektörel format, sonsuz büyütme\n")
                info_file.write("• VCF: Kişi bilgileri dosyası, telefonlara aktarım\n")
                
                # İçerik optimizasyon bilgisi ekle
                info_file.write(f"\nİÇERİK OPTİMİZASYONU:\n")
                info_file.write("-" * 25 + "\n")
                if use_mecard:
                    info_file.write("• Küçük QR kodlar için MECARD formatı kullanıldı (en basit)\n")
                elif use_simple_vcard:
                    info_file.write("• Küçük QR kodlar için basitleştirilmiş vCard kullanıldı\n")
                else:
                    info_file.write("• Küçük QR kodlar için sadeleştirilmiş vCard kullanıldı\n")
                info_file.write(f"• Toplam alan sayısı: {total_fields}\n")
                info_file.write("• Büyük QR kodlar tam özellikli vCard içerir\n")
                
                info_file.write("\nBAKSI ÖNERİLERİ:\n")
                info_file.write("-" * 20 + "\n")
                info_file.write("• Kartvizit: 2cm PNG kullanın\n")
                info_file.write("• Küçük alan: 1.5cm PNG kullanın (ultra yüksek kalite)\n")
                info_file.write("• Poster/Banner: HD PNG veya SVG kullanın\n")
                info_file.write("• Dijital paylaşım: 1cm PNG kullanın\n")
                info_file.write("• Profesyonel baskı: SVG formatını tercih edin\n")
            
            # Ana referans dosyasını güncelle
            self.current_qr_path = png_path
            
            # Son oluşturulan kişi klasörünü sakla
            self.last_person_folder = person_folder
            
            # Başarı mesajı
            created_files = [
                f"📱 Mobil PNG: {os.path.basename(png_path)}",
                f"🖨️ Baskı PNG: {os.path.basename(print_png_path)}",
                f"🖨️ Baskı PNG (1.5cm): {os.path.basename(print_1_5cm_path)}" if print_1_5cm_path else "🖨️ Baskı PNG (1.5cm): Oluşturulamadı",
                f"🎯 HD PNG: {os.path.basename(hd_png_path)}",
                f"📐 SVG: {os.path.basename(svg_path) if 'svg_path' in locals() else 'Oluşturulamadı'}",
                f"📇 VCF: {os.path.basename(vcf_path)}",
                f"📋 Bilgi: {os.path.basename(info_path)}"
            ]
            
            files_text = "\n".join(created_files)
            
            self.status_label.config(text=f"Tüm formatlar oluşturuldu: {base_filename}", foreground="green")
            
            messagebox.showinfo("Başarılı! 🎉", 
                f"QR kod kartviziti tüm formatlarıyla oluşturuldu!\n\n"
                f"� Kişi: {user_info['name']}\n"
                f"📁 Kişi Klasörü: {person_folder}\n\n"
                f"Oluşturulan Dosyalar:\n{files_text}\n\n"
                f"💡 Baskı için '{person_folder_name}/Baski_Icin' klasörünü kontrol edin!")
            
        except Exception as e:
            messagebox.showerror("Hata", f"QR kod oluşturulurken hata oluştu:\n{str(e)}")
            self.status_label.config(text="Hata oluştu!", foreground="red")
    
    def save_qr_code(self):
        """QR kodunu farklı konuma kaydet"""
        if not hasattr(self, 'current_qr_path') or not os.path.exists(self.current_qr_path):
            messagebox.showwarning("Uyarı", "Önce QR kod oluşturun!")
            return
        
        # Hangi format istendiğini sor
        format_choice = messagebox.askyesnocancel(
            "Format Seçimi", 
            "Hangi formatı kaydetmek istiyorsunuz?\n\n"
            "EVET: Tüm formatları (PNG, SVG, VCF)\n"
            "HAYIR: Sadece PNG\n"
            "İPTAL: Vazgeç"
        )
        
        if format_choice is None:  # İptal
            return
        
        if format_choice:  # Tüm formatlar
            folder = filedialog.askdirectory(title="Tüm dosyaları kaydetmek için klasör seçin")
            if folder:
                try:
                    # Son oluşturulan kişi klasöründen tüm dosyaları kopyala
                    if hasattr(self, 'last_person_folder') and os.path.exists(self.last_person_folder):
                        person_name = os.path.basename(self.last_person_folder)
                        target_folder = os.path.join(folder, f"{person_name}_Kartvizit_Kopyasi")
                        shutil.copytree(self.last_person_folder, target_folder, dirs_exist_ok=True)
                        messagebox.showinfo("Başarılı", f"Tüm dosyalar kopyalandı:\n{target_folder}")
                    else:
                        # Kartvizitlerim klasöründen tüm dosyaları kopyala (eski yöntem)
                        main_folder = self.folder_var.get()
                        kartvizit_folder = os.path.join(main_folder, "Kartvizitlerim")
                        
                        if os.path.exists(kartvizit_folder):
                            target_folder = os.path.join(folder, "Kartvizitlerim_Kopyasi")
                            shutil.copytree(kartvizit_folder, target_folder, dirs_exist_ok=True)
                            messagebox.showinfo("Başarılı", f"Tüm dosyalar kopyalandı:\n{target_folder}")
                        else:
                            messagebox.showwarning("Uyarı", "Kaynak klasör bulunamadı!")
                        
                except Exception as e:
                    messagebox.showerror("Hata", f"Kopyalama hatası:\n{str(e)}")
        
        else:  # Sadece PNG
            filename = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
                title="PNG QR Kodu Kaydet"
            )
            
            if filename:
                try:
                    shutil.copy2(self.current_qr_path, filename)
                    messagebox.showinfo("Başarılı", f"PNG dosyası kaydedildi:\n{filename}")
                except Exception as e:
                    messagebox.showerror("Hata", f"Kaydetme hatası:\n{str(e)}")
    
    def preview_qr_code(self):
        """QR kodu önizle"""
        if not hasattr(self, 'current_qr_path') or not os.path.exists(self.current_qr_path):
            messagebox.showwarning("Uyarı", "Önce QR kod oluşturun!")
            return
        
        # Varsayılan resim görüntüleyici ile aç
        try:
            if os.name == 'nt':  # Windows
                os.startfile(self.current_qr_path)
            elif os.name == 'posix':  # macOS ve Linux
                os.system(f'open "{self.current_qr_path}"')
        except Exception as e:
            messagebox.showerror("Hata", f"Önizleme hatası:\n{str(e)}")
    
    def open_folder(self):
        """Kartvizitlerim klasörünü veya son kişi klasörünü aç"""
        try:
            main_folder = self.folder_var.get()
            kartvizit_folder = os.path.join(main_folder, "Kartvizitlerim")
            
            if os.path.exists(kartvizit_folder):
                # Eğer son oluşturulan kişi klasörü varsa onu aç, yoksa ana klasörü aç
                if hasattr(self, 'last_person_folder') and os.path.exists(self.last_person_folder):
                    folder_to_open = self.last_person_folder
                    status_text = "Son kişi klasörü açıldı"
                else:
                    folder_to_open = kartvizit_folder
                    status_text = "Ana klasör açıldı"
                
                if os.name == 'nt':  # Windows
                    os.startfile(folder_to_open)
                elif os.name == 'posix':  # macOS ve Linux
                    os.system(f'open "{folder_to_open}"')
                self.status_label.config(text=status_text, foreground="blue")
            else:
                messagebox.showinfo("Bilgi", "Henüz QR kod oluşturulmamış. Klasör mevcut değil.")
        except Exception as e:
            messagebox.showerror("Hata", f"Klasör açma hatası:\n{str(e)}")
    
    def clear_form(self):
        """Formu temizle"""
        # Temel alanlar
        self.first_name_var.set("")
        self.last_name_var.set("")
        self.title_var.set("")
        self.org_var.set("")
        self.address_text.delete("1.0", tk.END)
        
        # Telefon alanları (tüm dinamik alanlar dahil)
        for tel_var, tel_type_var in self.telefon_vars:
            tel_var.set("")
        
        # Email alanları (tüm dinamik alanlar dahil)
        for email_var, email_type_var in self.email_vars:
            email_var.set("")
        
        # Website alanları (tüm dinamik alanlar dahil)
        for web_var, web_type_var in self.website_vars:
            web_var.set("")
        
        # Sosyal medya
        self.linkedin_var.set("")
        self.github_var.set("")
        self.twitter_var.set("")
        self.instagram_var.set("")
        
        self.status_label.config(text="Form temizlendi", foreground="blue")
    
    def select_folder(self):
        """Kayıt klasörü seç"""
        folder = filedialog.askdirectory(title="Kayıt Klasörü Seçin")
        if folder:
            self.folder_var.set(folder)

def main():
    """Ana program"""
    root = tk.Tk()
    app = KartvizitQRApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

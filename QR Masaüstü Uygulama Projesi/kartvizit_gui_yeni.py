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
import shutil
import re

# PIL kontrolü
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

# Alan tipleri: arayüzdeki seçenekler ve vCard karşılıkları
PHONE_TYPES = {
    "Cep": "CELL",
    "İş": "WORK",
    "Ev": "HOME",
    "Ana": "MAIN",
    "Ev Fax": "HOME,FAX",
    "İş Fax": "WORK,FAX",
    "Diğer": "VOICE"
}
EMAIL_TYPES = {
    "İş": "WORK",
    "Kişisel": "HOME",
    "Okul": "WORK",
    "iCloud": "HOME",
    "Diğer": "INTERNET"
}
WEBSITE_TYPES = {
    "Ana": "HOME",
    "İş": "WORK",
    "Kişisel": "HOME",
    "Blog": "BLOG",
    "Diğer": "OTHER"
}

# Sosyal medya: (arayüz etiketi, kullanıcı adının ekleneceği adres)
SOCIAL_NETWORKS = {
    "linkedin": ("LinkedIn", "https://linkedin.com/in/"),
    "github": ("GitHub", "https://github.com/"),
    "twitter": ("Twitter/X", "https://twitter.com/"),
    "instagram": ("Instagram", "https://instagram.com/")
}

# Çoğaltılabilir alanlar: 'defaults' baştaki sabit satırların, 'extra' eklenen satırların tipi
ROW_KINDS = {
    "telefon": {
        "title": "Telefon Numaraları", "label": "Telefon", "limit_text": "telefon numarası",
        "types": PHONE_TYPES, "defaults": ["Cep", "İş"], "extra": "Cep", "limit": 5
    },
    "email": {
        "title": "E-posta Adresleri", "label": "E-posta", "limit_text": "e-posta adresi",
        "types": EMAIL_TYPES, "defaults": ["İş", "Kişisel"], "extra": "Kişisel", "limit": 5
    },
    "website": {
        "title": "Website Adresleri", "label": "Website", "limit_text": "website adresi",
        "types": WEBSITE_TYPES, "defaults": ["Ana", "İş", "Kişisel"], "extra": "Diğer", "limit": 6
    }
}

def full_url(value, base="https://"):
    """Tam adres değilse başına base ekler"""
    return value if value.startswith(('http://', 'https://')) else base + value

def encode_qr(content, error_correction):
    """QR matrisini hesaplar (yavaş kısım); aynı matris render_qr ile farklı boyutlarda çizilebilir"""
    qr = qrcode.QRCode(version=1, error_correction=error_correction)
    qr.add_data(content)
    qr.make(fit=True)
    return qr

def render_qr(qr, box_size, border, **kwargs):
    """Hesaplanmış QR matrisini verilen boyutta çizer"""
    qr.box_size = box_size
    qr.border = border
    return qr.make_image(**kwargs)

def open_path(path):
    """Dosya veya klasörü işletim sisteminin varsayılan uygulamasıyla açar"""
    if os.name == 'nt':  # Windows
        os.startfile(path)
    elif os.name == 'posix':  # macOS ve Linux
        os.system(f'open "{path}"')

class KartvizitQRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("QR Kod Kartvizit Oluşturucu - v3.0")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Çoğaltılabilir alanlar: tür -> {'group', 'add_button', 'rows'}
        self.row_groups = {}
        
        # Son oluşturulan kartvizit
        self.current_qr_path = None
        self.last_person_folder = None
        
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
        
        if not re.match(r'^[0-9]{10}$', phone):
            raise ValueError("Geçersiz Türk telefon numarası formatı")
        
        return f"+90{phone}"
        
    def format_phone_entry(self, phone_var):
        """Telefon girişini otomatik olarak formatlar, geçersizse temizler"""
        try:
            current_value = phone_var.get()
            if current_value:
                phone_var.set(self.validate_turkish_phone(current_value))
        except ValueError as e:
            messagebox.showwarning("Telefon Format Hatası", str(e))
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
        
        # Telefon ve email alanları
        for kind in ("telefon", "email"):
            self.create_row_group(left_frame, kind).grid(
                row=left_row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(15, 0))
            left_row += 1
        
        # Adres
        ttk.Label(left_frame, text="Adres:").grid(row=left_row, column=0, sticky=(tk.W, tk.N), padx=(0, 5), pady=(15, 3))
        self.address_text = tk.Text(left_frame, height=3, width=30, wrap=tk.WORD)
        self.address_text.grid(row=left_row, column=1, sticky=(tk.W, tk.E), padx=(5, 0), pady=(15, 3))
        
        # ==================== SAĞ SÜTUN ====================
        right_frame = ttk.LabelFrame(main_frame, text="Website ve Sosyal Medya", padding="15")
        right_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(10, 0))
        
        right_row = 0
        
        # Website alanları
        self.create_row_group(right_frame, "website").grid(
            row=right_row, column=0, columnspan=2, sticky=(tk.W, tk.E))
        right_row += 1
        
        # Sosyal Medya
        social_group = ttk.LabelFrame(right_frame, text="Sosyal Medya Profilleri", padding="10")
        social_group.grid(row=right_row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(15, 0))
        right_row += 1
        
        self.social_vars = {}
        for row, (network, (label, _)) in enumerate(SOCIAL_NETWORKS.items()):
            ttk.Label(social_group, text=f"{label}:", font=("Arial", 9)).grid(row=row, column=0, sticky=tk.W, pady=3)
            self.social_vars[network] = tk.StringVar()
            ttk.Entry(social_group, textvariable=self.social_vars[network], width=30).grid(row=row, column=1, sticky=(tk.W, tk.E), padx=(5, 0), pady=3)
        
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
    
    def create_row_group(self, parent, kind):
        """Çoğaltılabilir alan grubunu sabit satırları ve ekleme butonuyla oluşturur"""
        config = ROW_KINDS[kind]
        group = ttk.LabelFrame(parent, text=config["title"], padding="10")
        group.columnconfigure(0, weight=1)
        self.row_groups[kind] = {'group': group, 'rows': []}
        
        for type_name in config["defaults"]:
            self.create_row(kind, type_name)
        
        self.row_groups[kind]['add_button'] = ttk.Button(
            group, text=f"+ {config['label']} Ekle", command=lambda: self.add_row(kind), width=15)
        self.place_rows(kind)
        return group
    
    def create_row(self, kind, type_name, removable=False):
        """Tip seçimi ve giriş alanından oluşan bir satır oluşturur"""
        group = self.row_groups[kind]['group']
        label = ttk.Label(group, font=("Arial", 9, "bold"))
        frame = ttk.Frame(group)
        frame.columnconfigure(1, weight=1)
        
        type_var = tk.StringVar(value=type_name)
        ttk.Combobox(frame, textvariable=type_var, values=list(ROW_KINDS[kind]["types"]),
                    state="readonly", width=8).grid(row=0, column=0, padx=(0, 5))
        
        var = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=var, width=18 if removable else 22)
        entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5) if removable else 0)
        if kind == "telefon":
            entry.bind('<FocusOut>', lambda e: self.format_phone_entry(var))
            entry.bind('<Return>', lambda e: self.format_phone_entry(var))
        
        row = {'label': label, 'frame': frame, 'var': var, 'type_var': type_var}
        if removable:
            ttk.Button(frame, text="🗑️", width=3, command=lambda: self.remove_row(kind, row)).grid(row=0, column=2)
        self.row_groups[kind]['rows'].append(row)
    
    def place_rows(self, kind):
        """Satırları sırayla numaralandırıp yerleştirir, ekleme butonunu sona koyar"""
        rows = self.row_groups[kind]['rows']
        for i, row in enumerate(rows):
            row['label'].config(text=f"{ROW_KINDS[kind]['label']} {i + 1}:")
            row['label'].grid(row=i * 2, column=0, sticky=tk.W, pady=(10, 2) if i else 2)
            row['frame'].grid(row=i * 2 + 1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        self.row_groups[kind]['add_button'].grid(row=len(rows) * 2, column=0, pady=(10, 0))
    
    def add_row(self, kind):
        """Yeni satır ekler"""
        config = ROW_KINDS[kind]
        if len(self.row_groups[kind]['rows']) >= config["limit"]:
            messagebox.showwarning("Uyarı", f"En fazla {config['limit']} {config['limit_text']} ekleyebilirsiniz!")
            return
        self.create_row(kind, config["extra"], removable=True)
        self.place_rows(kind)
    
    def remove_row(self, kind, row):
        """Satırı siler"""
        row['label'].destroy()
        row['frame'].destroy()
        self.row_groups[kind]['rows'].remove(row)
        self.place_rows(kind)
    
    def row_values(self, kind):
        """Dolu satırları (değer, tip) olarak döner"""
        values = [(row['var'].get().strip(), row['type_var'].get()) for row in self.row_groups[kind]['rows']]
        return [(value, type_name) for value, type_name in values if value]
    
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
        for tel_no, tel_type in self.row_values("telefon"):
            try:
                # Telefon numarasını doğrula ve formatla
                telefonlar.append((self.validate_turkish_phone(tel_no), tel_type))
            except ValueError as e:
                messagebox.showerror("Telefon Format Hatası", 
                    f"Geçersiz telefon numarası: {tel_no}\n{str(e)}\n\n"
                    f"Doğru format: +905551234567 veya 5551234567")
                return None
        
        user_info = {
            'name': name,
            'first_name': first_name,
            'last_name': last_name,
            'title': title,
            'org': org,
            'address': address,
            'phones': telefonlar,
            'emails': self.row_values("email"),
            'websites': self.row_values("website")
        }
        for network, var in self.social_vars.items():
            user_info[network] = var.get().strip()
        
        return user_info
    
    def vcard_header(self, user_info):
        """Tam ve basit vCard'ın ortak satırları: ad, unvan, organizasyon"""
        lines = ['BEGIN:VCARD', 'VERSION:3.0']
        if user_info['name']:
            # iPhone için TITLE field ekle
            if user_info['title']:
                lines.append(f"TITLE:{user_info['title']}")
            lines.append(f"FN:{user_info['name']}")
            # Düzgün N field formatı: Soyad;Ad;Orta Ad;Ön ek;Son ek
            if user_info['first_name'] and user_info['last_name']:
                lines.append(f"N:{user_info['last_name']};{user_info['first_name']};;;")
            else:
                lines.append(f"N:{user_info['name']};;;;")
        if user_info['org']:
            lines.append(f"ORG:{user_info['org']}")
        return lines
    
    def social_urls(self, user_info):
        """Dolu sosyal medya profillerini (ağ, adres) olarak döner"""
        return [(network, full_url(user_info[network], base))
                for network, (_, base) in SOCIAL_NETWORKS.items() if user_info[network]]
    
    def create_vcard(self, user_info):
        """Tüm alanları içeren vCard metnini oluşturur"""
        lines = self.vcard_header(user_info)
        for phone, phone_type in user_info['phones']:
            lines.append(f"TEL;TYPE={PHONE_TYPES[phone_type]}:{phone}")
        for email, email_type in user_info['emails']:
            lines.append(f"EMAIL;TYPE={EMAIL_TYPES[email_type]}:{email}")
        for website, web_type in user_info['websites']:
            lines.append(f"URL;TYPE={WEBSITE_TYPES[web_type]}:{full_url(website)}")
        if user_info['address']:
            lines.append(f"ADR:;;{user_info['address']};;;;")
        # Sosyal medya profilleri (iPhone uyumlu)
        for network, url in self.social_urls(user_info):
            lines.append(f"X-SOCIALPROFILE;TYPE={network}:{url}")
        lines.append('END:VCARD')
        return '\n'.join(lines)
    
    def create_simple_vcard(self, user_info):
        """Basit vCard metnini oluşturur (küçük QR kodlar için, tip bilgisi ve adres olmadan)"""
        lines = self.vcard_header(user_info)
        lines += [f"TEL:{phone}" for phone, _ in user_info['phones'][:2]]
        lines += [f"EMAIL:{email}" for email, _ in user_info['emails'][:2]]
        lines += [f"URL:{full_url(website)}" for website, _ in user_info['websites'][:1]]
        lines += [f"URL:{url}" for _, url in self.social_urls(user_info)]
        lines.append('END:VCARD')
        return '\n'.join(lines)
    
    def create_mecard(self, user_info):
        """MECARD formatında string oluşturur (en basit format)"""
        parts = []
        if user_info['name']:
            parts.append(f"N:{user_info['name']}")
        if user_info['org']:
            parts.append(f"ORG:{user_info['org']}")
        # Her türden sadece ilk değer
        parts += [f"TEL:{phone}" for phone, _ in user_info['phones'][:1]]
        parts += [f"EMAIL:{email}" for email, _ in user_info['emails'][:1]]
        parts += [f"URL:{full_url(website)}" for website, _ in user_info['websites'][:1]]
        return f"MECARD:{';'.join(parts)};;"
    
    def get_kartvizit_folder(self):
        """Kartvizitlerim klasörünün yolunu döner (zaten seçiliyse iç içe eklemez)"""
        folder = os.path.normpath(self.folder_var.get())
        if os.path.basename(folder) == "Kartvizitlerim":
            return folder
        return os.path.join(folder, "Kartvizitlerim")
    
    def create_qr_code(self):
        """QR kod oluşturur ve tüm formatları üretir"""
        try:
            user_info = self.get_user_info()
            if user_info is None:  # Geçersiz telefon, kullanıcı zaten uyarıldı
                return
            
            # Kontrol: En az ad bilgisi olmalı
            if not user_info['name'] or (not user_info['first_name'] and not user_info['last_name']):
                messagebox.showwarning("Uyarı", "Lütfen en az 'Ad' veya 'Soyad' alanını doldurun!")
                return
            
            # Küçük baskı için içerik: veri azsa MECARD, değilse basit vCard
            has_social = any(user_info[network] for network in SOCIAL_NETWORKS)
            total_fields = (
                sum(bool(user_info[key]) for key in ('name', 'title', 'org', 'address', *SOCIAL_NETWORKS))
                + len(user_info['phones']) + len(user_info['emails']) + len(user_info['websites'])
            )
            if total_fields <= 4 and not user_info['address'] and not has_social:
                compact_content = self.create_mecard(user_info)
                compact_note = "MECARD formatı kullanıldı (en basit)"
            else:
                compact_content = self.create_simple_vcard(user_info)
                compact_note = f"{'basitleştirilmiş' if total_fields <= 7 else 'sadeleştirilmiş'} vCard kullanıldı"
            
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
            kartvizit_folder = self.get_kartvizit_folder()
            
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
                os.makedirs(folder_path, exist_ok=True)
            
            # Tam içerikli matrisler: M seviyesi 1cm PNG ve SVG, H seviyesi 2cm ve HD PNG için ortak
            qr_medium = encode_qr(vcard_content, qrcode.constants.ERROR_CORRECT_M)
            qr_high = encode_qr(vcard_content, qrcode.constants.ERROR_CORRECT_H)
            
            # 1. PNG QR Kod (1cm boyut - mobil için)
            png_path = os.path.join(folders['png'], f"{base_filename}_1cm.png")
            render_qr(qr_medium, box_size=1, border=1).save(png_path)
            
            # 2. PNG QR Kod (2cm boyut - baskı için)
            print_png_path = os.path.join(folders['print'], f"{base_filename}_Baski_2cm.png")
            render_qr(qr_high, box_size=2, border=2).save(print_png_path)
            
            # Yüksek kaliteli 1.5cm baskı - basitleştirilmiş içerik
            print_1_5cm_path = None
            if PIL_AVAILABLE:
                try:
                    dpi = 1200
                    target_px = round(1.5 / 2.54 * dpi)
                    border = 2
                    
                    # L seviyesi daha az modül üretir
                    qr_compact = encode_qr(compact_content, qrcode.constants.ERROR_CORRECT_L)
                    qr_compact.border = border
                    modules_total = len(qr_compact.get_matrix())  # kenarlık dahil
                    
                    # Modül boyutunu hedefe göre ayarla ve kanvasa ortala
                    box_size = target_px // modules_total
                    pad = (target_px - modules_total * box_size) // 2
                    out_img = Image.new("RGB", (target_px, target_px), "white")
                    out_img.paste(render_qr(qr_compact, box_size, border).convert("RGB"), (pad, pad))
                    
                    path = os.path.join(folders['print'], f"{base_filename}_Baski_1.5cm.png")
                    out_img.save(path, dpi=(dpi, dpi))
                    print_1_5cm_path = path
                except Exception:
                    pass  # 1.5cm başarısız olursa devam et
            
            # 3. Yüksek Çözünürlük PNG (300 DPI baskı kalitesi)
            hd_png_path = os.path.join(folders['print'], f"{base_filename}_HD_300DPI.png")
            render_qr(qr_high, box_size=10, border=4).save(hd_png_path)
            
            # 4. SVG QR Kod (vektörel - sonsuz ölçekleme)
            svg_path = None
            try:
                path = os.path.join(folders['svg'], f"{base_filename}.svg")
                render_qr(qr_medium, box_size=10, border=4,
                          image_factory=qrcode.image.svg.SvgPathImage).save(path)
                
                # SVG'yi baskı klasörüne de kopyala
                shutil.copy2(path, os.path.join(folders['print'], f"{base_filename}_Vektorel.svg"))
                svg_path = path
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
            self.write_info_file(info_path, user_info, person_folder_name, compact_note, total_fields)
            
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
                f"📐 SVG: {os.path.basename(svg_path) if svg_path else 'Oluşturulamadı'}",
                f"📇 VCF: {os.path.basename(vcf_path)}",
                f"📋 Bilgi: {os.path.basename(info_path)}"
            ]
            
            files_text = "\n".join(created_files)
            
            self.status_label.config(text=f"Tüm formatlar oluşturuldu: {base_filename}", foreground="green")
            
            messagebox.showinfo("Başarılı! 🎉", 
                f"QR kod kartviziti tüm formatlarıyla oluşturuldu!\n\n"
                f"👤 Kişi: {user_info['name']}\n"
                f"📁 Kişi Klasörü: {person_folder}\n\n"
                f"Oluşturulan Dosyalar:\n{files_text}\n\n"
                f"💡 Baskı için '{person_folder_name}/Baski_Icin' klasörünü kontrol edin!")
            
        except Exception as e:
            messagebox.showerror("Hata", f"QR kod oluşturulurken hata oluştu:\n{str(e)}")
            self.status_label.config(text="Hata oluştu!", foreground="red")
    
    def write_info_file(self, info_path, user_info, person_folder_name, compact_note, total_fields):
        """Baskı klasörüne açıklama dosyasını yazar"""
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
            
            info_file.write("\nİÇERİK OPTİMİZASYONU:\n")
            info_file.write("-" * 25 + "\n")
            info_file.write(f"• Küçük QR kodlar için {compact_note}\n")
            info_file.write(f"• Toplam alan sayısı: {total_fields}\n")
            info_file.write("• Büyük QR kodlar tam özellikli vCard içerir\n")
            
            info_file.write("\nBAKSI ÖNERİLERİ:\n")
            info_file.write("-" * 20 + "\n")
            info_file.write("• Kartvizit: 2cm PNG kullanın\n")
            info_file.write("• Küçük alan: 1.5cm PNG kullanın (ultra yüksek kalite)\n")
            info_file.write("• Poster/Banner: HD PNG veya SVG kullanın\n")
            info_file.write("• Dijital paylaşım: 1cm PNG kullanın\n")
            info_file.write("• Profesyonel baskı: SVG formatını tercih edin\n")
    
    def save_qr_code(self):
        """QR kodunu farklı konuma kaydet"""
        if not self.current_qr_path or not os.path.exists(self.current_qr_path):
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
                    person_name = os.path.basename(self.last_person_folder)
                    target_folder = os.path.join(folder, f"{person_name}_Kartvizit_Kopyasi")
                    shutil.copytree(self.last_person_folder, target_folder, dirs_exist_ok=True)
                    messagebox.showinfo("Başarılı", f"Tüm dosyalar kopyalandı:\n{target_folder}")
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
        if not self.current_qr_path or not os.path.exists(self.current_qr_path):
            messagebox.showwarning("Uyarı", "Önce QR kod oluşturun!")
            return
        
        # Varsayılan resim görüntüleyici ile aç
        try:
            open_path(self.current_qr_path)
        except Exception as e:
            messagebox.showerror("Hata", f"Önizleme hatası:\n{str(e)}")
    
    def open_folder(self):
        """Kartvizitlerim klasörünü veya son kişi klasörünü aç"""
        try:
            kartvizit_folder = self.get_kartvizit_folder()
            
            if os.path.exists(kartvizit_folder):
                # Eğer son oluşturulan kişi klasörü varsa onu aç, yoksa ana klasörü aç
                if self.last_person_folder and os.path.exists(self.last_person_folder):
                    folder_to_open = self.last_person_folder
                    status_text = "Son kişi klasörü açıldı"
                else:
                    folder_to_open = kartvizit_folder
                    status_text = "Ana klasör açıldı"
                
                open_path(folder_to_open)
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
        
        # Telefon, email ve website alanları (eklenen satırlar dahil)
        for group in self.row_groups.values():
            for row in group['rows']:
                row['var'].set("")
        
        # Sosyal medya
        for var in self.social_vars.values():
            var.set("")
        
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

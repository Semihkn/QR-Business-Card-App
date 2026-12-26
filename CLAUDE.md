# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Generates QR-code business cards (vCard/MECARD) from contact details. Two independent Python apps share no code:

- `QR Masaüstü Uygulama Projesi/kartvizit_gui_yeni.py`: the main app, a Tkinter GUI (v3.0) shipped as a Windows exe.
- `Qr Konsol Projesi/kartvizitQr.py`: an older, simpler console version with its own vCard, filename and folder logic. A fix in one app does not reach the other.

UI text, comments and docstrings are in Turkish; keep new ones Turkish. Directory names contain spaces and non-ASCII characters, so quote paths.

## Commands

There is no requirements file, linter config or test suite.

```bash
pip install "qrcode[pil]" segno pyinstaller
```

The GUI needs `qrcode` and a Python with `tkinter` (Homebrew's Python lacks it by default). Only the console app uses `segno`, falling back to `qrcode`. `pyinstaller` is only for builds.

Run the GUI from its own folder, because `qr-icon.png` and the default output folder are resolved against the current directory:

```bash
cd "QR Masaüstü Uygulama Projesi" && python kartvizit_gui_yeni.py
```

```bash
python "Qr Konsol Projesi/kartvizitQr.py"
```

The vCard, MECARD and phone methods never touch widgets, so they can be exercised without opening a window (from the GUI folder):

```bash
python -c "from kartvizit_gui_yeni import KartvizitQRApp as A; a = A.__new__(A); print(a.validate_turkish_phone('0555 123 45 67'))"
```

### Building the exe

```bash
cd "QR Masaüstü Uygulama Projesi" && python build_exe_v3.py
```

Run this on Windows only. The script first deletes `build/` and `dist/`, which are **committed to git** along with the released `dist/QR_Kartvizit_v3.0.exe`. PyInstaller does not cross-compile, so on macOS/Linux the exe is lost and the script reports failure. It ends with an interactive `input()` prompt.

The script passes its options on the command line and regenerates `QR_Kartvizit_v3.0.spec`, so change `build_exe_v3.py`, not the spec. The icon is not bundled into the exe; the script copies `qr-icon.png` next to it in `dist/`.

## GUI architecture

Tables at the top of the file describe the fields; the `KartvizitQRApp` class does the rest. `create_qr_code()` drives the flow: `get_user_info()` reads the widgets into a dict (or returns `None` after reporting an invalid phone), the dict is encoded as text, and the images are drawn from it.

Encoding is the slow part, so each distinct (text, error correction) pair is encoded once with `encode_qr()` and drawn at several sizes with `render_qr()`. Do not add a new `QRCode` for an extra size of the same content.

**Two payloads per card.** The full `create_vcard()` output goes into the `.vcf` and every QR image except one. The 1.5 cm print PNG gets a reduced payload so its modules stay large enough to scan:

- 4 or fewer filled fields, with no address or social profiles: `create_mecard()`, which keeps only the first phone, email and website and drops the title.
- Otherwise: `create_simple_vcard()`, which keeps two phones, two emails and one website, turns social profiles into plain `URL` lines and drops the address.

Only the 1.5 cm PNG is sized physically (1200 DPI metadata). The "1cm" and "2cm" files are just 1 and 2 pixels per module.

**Adding a contact field:**

- Social network: add it to `SOCIAL_NETWORKS`; the form, both vCards, field count and clearing follow from it.
- Type option for phone, email or website: add it to `PHONE_TYPES`, `EMAIL_TYPES` or `WEBSITE_TYPES`, which supply both the dropdown and the vCard type.
- Any other single field: update `setup_ui`, `get_user_info`, the vCard/MECARD builders (`vcard_header` is shared by both vCards), `total_fields` in `create_qr_code`, and `clear_form`.

**Repeatable fields** (phone, email, website) are configured in `ROW_KINDS` and share `create_row`, `add_row`, `remove_row` and `place_rows`. Their state is in `self.row_groups[kind]['rows']`; read it through `row_values(kind)`.

**Phones** are Turkish only: `validate_turkish_phone` normalizes to `+90` plus 10 digits and raises `ValueError` otherwise.

**Output** goes to `<selected folder>/Kartvizitlerim/<Ad_Soyad>/` in `PNG_Dosyalar`, `SVG_Dosyalar`, `VCF_Dosyalar` and `Baski_Icin` (print files, copies of the SVG and VCF, and an info text file). Always get the `Kartvizitlerim` path from `get_kartvizit_folder()`: the selected folder may already be `Kartvizitlerim` (the default is), and joining the name again nests it twice. There is no `.gitignore`, so cards generated inside the repo show up as untracked files containing personal data.

## Outdated docs

The Markdown files in the GUI folder describe earlier versions. They mention files that are not in the repo (`ex.py`, `qr_demo.py`, `kartvizit_gui.py`, `build_exe.py`, `KartvizitQR.exe`) and the old output layout, and `KartvizitQR_Final_v3.spec` targets the missing `kartvizit_gui.py`. Trust the code over these.

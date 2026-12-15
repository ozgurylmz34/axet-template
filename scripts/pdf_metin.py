#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pdf_metin.py — metin katmanlı PDF'in metnini UTF-8 basar (aXet `read_pdf` boş/hata dönünce).

Kullanım: python pdf_metin.py <dosya.pdf> [--cikti <metin.txt>]   (`-` ile başlayan ad: `-- -ad.pdf`)

`pdftotext` önce PATH'te, sonra Git for Windows kökünde (`ucrt64/bin`, `mingw64/bin`) aranır: Git onu getirir ama
PATH'e koymaz (ölçüldü, Git 2.56.1: yalnız `Git\\cmd` PATH'te). Çağrı daima `-enc UTF-8 -layout` ile yapılır;
bayraksız Windows'ta Türkçe harfler bozulur (ölçüldü: `Ş` düşer, `ı` → `i`). Bir aday hata verir ya da boş dönerse
sonraki aday denenir. `--cikti` kaynak PDF'in kendisi ya da `.pdf` uzantılı olamaz (kaynağın üzerine yazılmaz).
Çıkış: 0 metin var · 2 dosya yok / --cikti reddedildi ya da yazılamadı / pdftotext hata verdi · 3 metin boş ·
4 pdftotext bulunamadı.
Boş metin belgenin taranmış olduğunu GÖSTERMEZ; yalnız bu aracın metin çıkaramadığını söyler.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

GIT_ALT_DIZINLER = ("ucrt64", "mingw64")
ARAC_ADI = "pdftotext.exe"


def _git_exec_path() -> str | None:
    """`git --exec-path` (ör. `C:/Program Files/Git/mingw64/libexec/git-core`); git yoksa None."""
    git = shutil.which("git")
    if not git:
        return None
    try:
        r = subprocess.run([git, "--exec-path"], capture_output=True, text=True, timeout=30,
                           stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    return r.stdout.strip() or None


def git_kok_adaylari() -> list[Path]:
    """Git kurulum kökü adayları: `git` ikilisinin ve `--exec-path`'in üst klasörleri (en çok 4 düzey)."""
    adaylar: list[Path] = []
    for kaynak in (shutil.which("git"), _git_exec_path()):
        if not kaynak:
            continue
        for ust in list(Path(kaynak).parents)[:4]:
            if ust not in adaylar:
                adaylar.append(ust)
    return adaylar


def _anahtar(yol: str) -> str:
    try:
        return os.path.normcase(str(Path(yol).resolve()))
    except OSError:
        return os.path.normcase(yol)


def pdftotext_adaylari() -> list[tuple[str, str]]:
    """Denenecek araçlar sırayla: PATH'teki, sonra Git kökü altı `ucrt64/bin` | `mingw64/bin` (aynı dosya bir kez)."""
    adaylar: list[tuple[str, str]] = []
    gorulen: set[str] = set()

    def ekle(yol: str, nereden: str) -> None:
        if _anahtar(yol) not in gorulen:
            gorulen.add(_anahtar(yol))
            adaylar.append((yol, nereden))
    yol = shutil.which("pdftotext")
    if yol:
        ekle(yol, "PATH")
    for kok in git_kok_adaylari():
        for alt in GIT_ALT_DIZINLER:
            aday = kok / alt / "bin" / ARAC_ADI
            if aday.is_file():
                ekle(str(aday), f"Git kökü ({alt}/bin)")
    return adaylar


def pdftotext_bul() -> tuple[str | None, str]:
    """(yol, nereden): ilk aday; bulunamazsa (None, 'yok')."""
    adaylar = pdftotext_adaylari()
    return adaylar[0] if adaylar else (None, "yok")


def komut(arac: str, pdf: Path) -> list[str]:
    # Mutlak yol: `-` ile başlayan göreli ad pdftotext'e seçenek gibi görünmesin.
    return [arac, "-enc", "UTF-8", "-layout", str(pdf.resolve()), "-"]


def cikti_reddi(pdf: Path, cikti: Path) -> str | None:
    """`--cikti` kaynağın üzerine yazacaksa ya da PDF uzantılıysa ret nedeni; değilse None."""
    if cikti.suffix.lower() == ".pdf":
        return f"--cikti PDF uzantılı olamaz ({cikti}): metin dosyası ver (ör. .txt)"
    try:
        ayni = os.path.normcase(str(cikti.resolve())) == os.path.normcase(str(pdf.resolve())) or (
            cikti.exists() and os.path.samefile(cikti, pdf))
    except OSError:
        ayni = False
    if ayni:
        return f"--cikti kaynak PDF'in kendisi ({cikti}): kaynağın üzerine yazılmaz"
    return None


def cevir(arac: str, pdf: Path) -> tuple[int, str, str]:
    """(çıkış, metin, hata): 0 metin var · 2 araç hatası · 3 boş."""
    try:
        r = subprocess.run(komut(arac, pdf), capture_output=True, timeout=300, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError) as exc:
        return 2, "", f"pdftotext çalıştırılamadı ({arac}): {exc}"
    if r.returncode != 0:
        hata = r.stderr.decode("utf-8", errors="replace").strip()
        return 2, "", f"pdftotext çıkış {r.returncode} ({arac}): {hata}"
    metin = r.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n")  # Windows pdftotext CRLF basar
    if not metin.replace("\f", "").strip():
        return 3, "", f"pdftotext bu PDF'ten metin çıkarmadı ({arac})"
    return 0, metin, ""


def main(argv: list[str] | None = None) -> int:
    for akis in (sys.stdout, sys.stderr):
        try:
            akis.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Metin katmanlı PDF → UTF-8 metin (pdftotext)")
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--cikti", type=Path, help="metni bu dosyaya yaz (UTF-8); verilmezse ekrana bas")
    a = ap.parse_args(argv)
    if not a.pdf.is_file():
        print(f"HATA: dosya yok: {a.pdf}", file=sys.stderr)
        return 2
    if a.cikti:
        ret = cikti_reddi(a.pdf, a.cikti)
        if ret:
            print(f"HATA: {ret}", file=sys.stderr)
            return 2
    adaylar = pdftotext_adaylari()
    if not adaylar:
        print("HATA: pdftotext bulunamadı (PATH'te yok; Git for Windows kökünde ucrt64/bin ve mingw64/bin altında da "
              "yok). PDF'i okuyamadım: kullanıcıdan metni ya da kaynak belgeyi iste.", file=sys.stderr)
        return 4
    basarisiz: list[str] = []
    rc, metin, nereden = 2, "", ""
    for arac, nereden in adaylar:
        rc, metin, hata = cevir(arac, a.pdf)
        if rc == 0:
            break
        basarisiz.append(hata)
    for hata in basarisiz:
        print(("UYARI: " if rc == 0 else "HATA: ") + hata, file=sys.stderr)
    if rc == 0 and basarisiz:
        print(f"pdf_metin: önceki araç başarısız oldu, sonraki aday denendi ({nereden})", file=sys.stderr)
    if rc == 3:
        print("BOŞ: metin çıkmadı. Bu, belgenin taranmış olduğunu göstermez; kullanıcıya sor ya da metni/kaynak "
              "belgeyi iste.", file=sys.stderr)
    if rc != 0:
        return rc
    if a.cikti:
        try:
            a.cikti.parent.mkdir(parents=True, exist_ok=True)
            a.cikti.write_text(metin, encoding="utf-8", newline="")  # LF; işletim sistemine göre çevrilmez
        except OSError as exc:
            print(f"HATA: --cikti yazılamadı ({a.cikti}): {exc.strerror or exc}", file=sys.stderr)
            return 2
        print(f"pdf_metin: {len(metin)} karakter → {a.cikti} (pdftotext: {nereden})", file=sys.stderr)
    else:
        sys.stdout.write(metin)
        print(f"pdf_metin: {len(metin)} karakter (pdftotext: {nereden})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

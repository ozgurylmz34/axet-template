# -*- coding: utf-8 -*-
"""scripts/pdf_metin.py — PATH'ten bağımsız pdftotext ile PDF metni (Z249 M1).

Ölçülenler:
  ① Araç bulma: PATH → Git kökü `ucrt64/bin` | `mingw64/bin` (`git` konumu ya da `--exec-path` üzerinden). PATH ve
     Git kökü test tarafında yamalanır; sahte Git ağacı geçici köke kurulur.
  ② Çağrı daima `-enc UTF-8` taşır; bulunamayan araç / boş metin / araç hatası sıfırdan farklı çıkış verir ve
     "taranmış" hükmü yazmaz.
  ③ GERÇEK pdftotext varsa (Windows'ta Git for Windows getirir): Türkçe metin katmanlı PDF, betiğin giriş
     noktasından (`subprocess`) doğru okunur. KONTROL GRUBU: aynı PDF `-enc` olmadan okununca Türkçe harfler bozulur
     (xpdf'in Windows varsayılanı Latin1; poppler UTF-8 varsayarsa fark ölçülemez → açık SKIP).
Fikstür PDF testte standart kütüphaneyle üretilir (Type0 yazı tipi + ToUnicode; yazı tipi gömülmez — metin
çıkarmaya yeter, görüntü kalitesi ölçülmez).

KAPSAM — bakılmayanlar: aXet bash'inin PATH'i ve modelin aracı fiilen çağırdığı (motor ölçümü ister) · taranmış
(yalnız görüntü) PDF · şifreli PDF · Git for Windows'un ölçülenlerden başka alt dizin düzenleri.
"""
from __future__ import annotations

import hashlib
import io
import os
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from _helpers import SCRIPTS, GeciciTest

import pdf_metin  # noqa: E402  (_helpers scripts/'i sys.path'e ekler)

BETIK = SCRIPTS / "pdf_metin.py"
SATIRLAR = ("MK-PDF Şirket kodu", "ığüşöç İĞÜŞÖÇ")


def turkce_pdf(satirlar=SATIRLAR) -> bytes:
    """Tek sayfalı, metin katmanlı PDF; her karakter bir CID, ToUnicode eşlemesi Türkçe harfleri taşır."""
    karakterler = sorted({c for s in satirlar for c in s})
    cid = {c: i + 1 for i, c in enumerate(karakterler)}
    cmap = ["/CIDInit /ProcSet findresource begin", "12 dict begin", "begincmap",
            "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def",
            "/CMapName /Adobe-Identity-UCS def", "/CMapType 2 def",
            "1 begincodespacerange <0000> <FFFF> endcodespacerange", f"{len(karakterler)} beginbfchar",
            *[f"<{cid[c]:04X}> <{ord(c):04X}>" for c in karakterler],
            "endbfchar", "endcmap", "CMapName currentdict /CMap defineresource pop", "end", "end"]
    cmap_b = "\n".join(cmap).encode("ascii")
    icerik = ["BT /F1 14 Tf 72 760 Td 16 TL",
              *["<" + "".join(f"{cid[c]:04X}" for c in s) + "> Tj T*" for s in satirlar], "ET"]
    ic_b = "\n".join(icerik).encode("ascii")
    genislik = " ".join(f"{cid[c]} [600]" for c in karakterler).encode("ascii")
    nesneler = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(ic_b) + ic_b + b"\nendstream",
        b"<< /Type /Font /Subtype /Type0 /BaseFont /Arial /Encoding /Identity-H /DescendantFonts [6 0 R] "
        b"/ToUnicode 7 0 R >>",
        b"<< /Type /Font /Subtype /CIDFontType2 /BaseFont /Arial /CIDSystemInfo << /Registry (Adobe) "
        b"/Ordering (Identity) /Supplement 0 >> /FontDescriptor 8 0 R /W [" + genislik + b"] /CIDToGIDMap /Identity >>",
        b"<< /Length %d >>\nstream\n" % len(cmap_b) + cmap_b + b"\nendstream",
        b"<< /Type /FontDescriptor /FontName /Arial /Flags 32 /FontBBox [0 -200 1000 900] /ItalicAngle 0 "
        b"/Ascent 900 /Descent -200 /CapHeight 700 /StemV 80 >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    konumlar = []
    for i, n in enumerate(nesneler, 1):
        konumlar.append(len(out))
        out += b"%d 0 obj\n" % i + n + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(nesneler) + 1)
    for k in konumlar:
        out += b"%010d 00000 n \n" % k
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(nesneler) + 1, xref)
    return bytes(out)


def which_taklidi(pdftotext=None, git=None):
    def bul(ad, *a, **k):
        return {"pdftotext": pdftotext, "git": git}.get(ad)
    return bul


class AracBulma(GeciciTest):
    """PATH'te yokken Git kökünden bulma; PATH ve Git kökü yamalı, gerçek kurulum okunmaz."""

    def sahte_git(self, alt: str | None) -> Path:
        kok = self.tmp / "Git"
        (kok / "cmd").mkdir(parents=True)
        (kok / "cmd" / "git.exe").write_bytes(b"")
        if alt:
            (kok / alt / "bin").mkdir(parents=True)
            (kok / alt / "bin" / "pdftotext.exe").write_bytes(b"")
        return kok

    def test_path_te_varsa_path_kullanilir(self):
        with mock.patch("pdf_metin.shutil.which", which_taklidi(pdftotext="C:/x/pdftotext.exe")):
            self.assertEqual(pdf_metin.pdftotext_bul(), ("C:/x/pdftotext.exe", "PATH"))

    def test_path_yokken_git_kokunde_ucrt64_bulunur(self):
        kok = self.sahte_git("ucrt64")
        with mock.patch("pdf_metin.shutil.which", which_taklidi(git=str(kok / "cmd" / "git.exe"))), \
                mock.patch("pdf_metin._git_exec_path", return_value=None):
            yol, nereden = pdf_metin.pdftotext_bul()
        self.assertEqual(Path(yol), kok / "ucrt64" / "bin" / "pdftotext.exe")
        self.assertIn("ucrt64", nereden)

    def test_path_yokken_git_kokunde_mingw64_bulunur(self):
        kok = self.sahte_git("mingw64")
        with mock.patch("pdf_metin.shutil.which", which_taklidi(git=str(kok / "cmd" / "git.exe"))), \
                mock.patch("pdf_metin._git_exec_path", return_value=None):
            yol, _ = pdf_metin.pdftotext_bul()
        self.assertEqual(Path(yol), kok / "mingw64" / "bin" / "pdftotext.exe")

    def test_git_kokunu_exec_path_ten_de_bulur(self):
        """`git` PATH'te başka yerde (ör. kabuk sarmalayıcısı) olsa da `--exec-path` Git köküne götürür."""
        kok = self.sahte_git("ucrt64")
        exec_path = kok / "mingw64" / "libexec" / "git-core"
        with mock.patch("pdf_metin.shutil.which", which_taklidi(git=str(self.tmp / "baska" / "git.exe"))), \
                mock.patch("pdf_metin._git_exec_path", return_value=str(exec_path)):
            yol, _ = pdf_metin.pdftotext_bul()
        self.assertEqual(Path(yol), kok / "ucrt64" / "bin" / "pdftotext.exe")

    def test_adaylar_path_once_git_koku_sonra(self):
        kok = self.sahte_git("ucrt64")
        baska = self.tmp / "baska" / "pdftotext.exe"
        with mock.patch("pdf_metin.shutil.which", which_taklidi(pdftotext=str(baska), git=str(kok / "cmd" / "git.exe"))), \
                mock.patch("pdf_metin._git_exec_path", return_value=None):
            adaylar = pdf_metin.pdftotext_adaylari()
        self.assertEqual([(Path(y), n) for y, n in adaylar],
                         [(baska, "PATH"), (kok / "ucrt64" / "bin" / "pdftotext.exe", "Git kökü (ucrt64/bin)")])

    def test_adaylar_path_teki_ile_git_kokundeki_ayni_dosyaysa_bir_kez(self):
        kok = self.sahte_git("ucrt64")
        arac = kok / "ucrt64" / "bin" / "pdftotext.exe"
        with mock.patch("pdf_metin.shutil.which", which_taklidi(pdftotext=str(arac), git=str(kok / "cmd" / "git.exe"))), \
                mock.patch("pdf_metin._git_exec_path", return_value=None):
            adaylar = pdf_metin.pdftotext_adaylari()
        self.assertEqual(adaylar, [(str(arac), "PATH")])

    def test_ne_path_ne_git_kokunde_yoksa_bulunamaz(self):
        kok = self.sahte_git(None)
        with mock.patch("pdf_metin.shutil.which", which_taklidi(git=str(kok / "cmd" / "git.exe"))), \
                mock.patch("pdf_metin._git_exec_path", return_value=None):
            self.assertEqual(pdf_metin.pdftotext_bul(), (None, "yok"))


class CagriVeCikis(GeciciTest):
    """main(): komut biçimi ve hata yolları; pdftotext alt süreci taklit edilir."""

    def setUp(self):
        super().setUp()
        self.pdf = self.tmp / "belge.pdf"
        self.pdf.write_bytes(turkce_pdf())

    IYI = subprocess.CompletedProcess([], 0, "MK-PDF Şirket kodu\r\n".encode("utf-8"), b"")

    def kos(self, *argv, adaylar=(("C:/x/pdftotext.exe", "PATH"),), sonuclar=None, sonuc=None):
        """`adaylar` sırayla denenecek araçlar; `sonuclar` her çağrının sonucu (yoksa `sonuc` ya da IYI)."""
        cagrilar = []
        kuyruk = list(sonuclar or [])

        def run(komut, **kw):
            cagrilar.append(list(komut))
            return kuyruk.pop(0) if kuyruk else (sonuc or self.IYI)
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("pdf_metin.pdftotext_adaylari", return_value=list(adaylar)), \
                mock.patch("pdf_metin.subprocess.run", side_effect=run), redirect_stdout(out), redirect_stderr(err):
            rc = pdf_metin.main([str(self.pdf), *argv])
        return rc, out.getvalue(), err.getvalue(), cagrilar

    def test_komut_daima_enc_utf8_verir(self):
        rc, out, _, cagrilar = self.kos()
        self.assertEqual(rc, 0)
        self.assertEqual(len(cagrilar), 1)
        k = cagrilar[0]
        self.assertIn("-enc", k, "pdftotext -enc UTF-8 olmadan Türkçe harfleri bozar (Windows, xpdf)")
        self.assertEqual(k[k.index("-enc") + 1], "UTF-8")
        self.assertEqual(k[-1], "-")
        self.assertIn("Şirket", out)
        self.assertNotIn("\r", out)

    def test_cikti_dosyasina_utf8_yazar(self):
        hedef = self.tmp / "alt" / "metin.txt"
        rc, out, _, _ = self.kos("--cikti", str(hedef))
        self.assertEqual(rc, 0)
        self.assertEqual(out, "")
        self.assertEqual(hedef.read_bytes(), "MK-PDF Şirket kodu\n".encode("utf-8"))

    def test_arac_yoksa_cikis_4_ve_taranmis_hukmu_yok(self):
        rc, out, err, cagrilar = self.kos(adaylar=())
        self.assertEqual(rc, 4)
        self.assertEqual(cagrilar, [])
        self.assertIn("pdftotext bulunamadı", err)
        self.assertNotIn("taranmış", err.replace("taranmış olduğunu göstermez", ""))

    def test_bos_metin_cikis_3_ve_taranmis_hukmu_yok(self):
        bos = subprocess.CompletedProcess([], 0, b"\f\r\n  \f", b"")
        rc, out, err, _ = self.kos(sonuc=bos)
        self.assertEqual(rc, 3)
        self.assertEqual(out, "")
        self.assertIn("BOŞ", err)
        self.assertIn("taranmış olduğunu göstermez", err)

    def test_pdftotext_hatasi_cikis_2(self):
        hata = subprocess.CompletedProcess([], 1, b"", b"Syntax Error: Couldn't read xref table")
        rc, _, err, _ = self.kos(sonuc=hata)
        self.assertEqual(rc, 2)
        self.assertIn("xref", err)

    def test_komut_pdf_yolunu_mutlak_verir(self):
        """`-` ile başlayan göreli ad pdftotext'e seçenek gibi görünmesin diye komuta mutlak yol gider."""
        _, _, _, cagrilar = self.kos()
        self.assertEqual(cagrilar[0][-2], str(self.pdf.resolve()))
        self.assertTrue(Path(cagrilar[0][-2]).is_absolute())

    def test_cikti_dizinse_cikis_2_tek_satir_hata(self):
        rc, out, err, _ = self.kos("--cikti", str(self.tmp))
        self.assertEqual(rc, 2)
        self.assertIn("HATA: --cikti yazılamadı", err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(out, "")

    def test_path_araci_basarisizsa_git_kokundeki_denenir(self):
        adaylar = (("C:/bozuk/pdftotext.exe", "PATH"), ("C:/Git/ucrt64/bin/pdftotext.exe", "Git kökü (ucrt64/bin)"))
        hata = subprocess.CompletedProcess([], 1, b"", b"bozuk arac")
        rc, out, err, cagrilar = self.kos(adaylar=adaylar, sonuclar=[hata])
        self.assertEqual(rc, 0, err)
        self.assertEqual([k[0] for k in cagrilar], [a for a, _ in adaylar])
        self.assertIn("Şirket", out)
        self.assertIn("UYARI: pdftotext çıkış 1 (C:/bozuk/pdftotext.exe)", err)
        self.assertIn("önceki araç başarısız oldu, sonraki aday denendi (Git kökü (ucrt64/bin))", err)

    def test_path_araci_bos_donerse_git_kokundeki_denenir(self):
        adaylar = (("C:/a/pdftotext.exe", "PATH"), ("C:/b/pdftotext.exe", "Git kökü (mingw64/bin)"))
        bos = subprocess.CompletedProcess([], 0, b"\f", b"")
        rc, out, err, cagrilar = self.kos(adaylar=adaylar, sonuclar=[bos])
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(cagrilar), 2)
        self.assertNotIn("BOŞ", err)

    def test_tum_adaylar_basarisizsa_cikis_2(self):
        adaylar = (("C:/a/pdftotext.exe", "PATH"), ("C:/b/pdftotext.exe", "Git kökü (ucrt64/bin)"))
        hata = subprocess.CompletedProcess([], 1, b"", b"x")
        rc, out, err, cagrilar = self.kos(adaylar=adaylar, sonuclar=[hata, hata])
        self.assertEqual(rc, 2)
        self.assertEqual(len(cagrilar), 2)
        self.assertEqual(err.count("HATA: pdftotext çıkış 1"), 2)
        self.assertEqual(out, "")

    def test_dosya_yoksa_cikis_2(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = pdf_metin.main([str(self.tmp / "yok.pdf")])
        self.assertEqual(rc, 2)
        self.assertIn("dosya yok", err.getvalue())


def md5(yol: Path) -> str:
    return hashlib.md5(yol.read_bytes()).hexdigest()


class KaynagiKoruma(GeciciTest):
    """`--cikti` kaynağın kendisini gösterirse (aynı yol farklı yazımla da) ya da `.pdf` ise yazılmaz; pdftotext hiç
    çağrılmaz, kaynağın md5'i değişmez. Uzantı kuralı aynı-dosya kuralını gölgelemesin diye kaynak `.dat` adlıdır."""

    def setUp(self):
        super().setUp()
        self.kaynak = self.tmp / "kaynak.dat"
        self.kaynak.write_bytes(turkce_pdf())
        self.ozet = md5(self.kaynak)

    def kos(self, cikti: str):
        run = mock.Mock(return_value=CagriVeCikis.IYI)
        err = io.StringIO()
        with mock.patch("pdf_metin.pdftotext_adaylari", return_value=[("C:/x/pdftotext.exe", "PATH")]), \
                mock.patch("pdf_metin.subprocess.run", run), redirect_stdout(io.StringIO()), redirect_stderr(err):
            rc = pdf_metin.main([str(self.kaynak), "--cikti", cikti])
        return rc, err.getvalue(), run.call_count

    def assertKorundu(self, cikti: str, neden: str):
        rc, err, cagri = self.kos(cikti)
        self.assertEqual(rc, 2, err)
        self.assertIn(neden, err)
        self.assertEqual(cagri, 0, "reddedilen --cikti için pdftotext çağrıldı")
        self.assertEqual(md5(self.kaynak), self.ozet, "kaynak dosya değişti")

    def test_cikti_kaynagin_kendisi_reddedilir(self):
        self.assertKorundu(str(self.kaynak), "kaynak PDF'in kendisi")

    def test_cikti_ayni_dosya_nokta_onekli_yazim_reddedilir(self):
        self.assertKorundu(str(self.tmp / "." / "kaynak.dat"), "kaynak PDF'in kendisi")

    def test_cikti_ayni_dosya_ust_dizin_yazimi_reddedilir(self):
        (self.tmp / "alt").mkdir()
        self.assertKorundu(str(self.tmp / "alt" / ".." / "kaynak.dat"), "kaynak PDF'in kendisi")

    def test_cikti_ayni_dosya_goreli_yazim_reddedilir(self):
        eski = os.getcwd()
        os.chdir(self.tmp)
        try:
            self.assertKorundu(os.path.join(".", "kaynak.dat"), "kaynak PDF'in kendisi")
        finally:
            os.chdir(eski)

    @unittest.skipUnless(os.name == "nt", "büyük/küçük harf eşliği yalnız Windows dosya sisteminde aynı dosyadır")
    def test_cikti_ayni_dosya_buyuk_harf_yazim_reddedilir(self):
        self.assertKorundu(str(self.tmp / "KAYNAK.DAT"), "kaynak PDF'in kendisi")

    def test_cikti_sabit_bag_ile_ayni_dosya_reddedilir(self):
        bag = self.tmp / "bag.txt"
        try:
            os.link(self.kaynak, bag)
        except OSError as exc:
            self.skipTest(f"sabit bağ kurulamadı: {exc}")
        self.assertKorundu(str(bag), "kaynak PDF'in kendisi")

    def test_cikti_pdf_uzantisi_reddedilir(self):
        hedef = self.tmp / "baska.PDF"
        self.assertKorundu(str(hedef), "PDF uzantılı olamaz")
        self.assertFalse(hedef.exists())

    def test_kontrol_farkli_txt_hedefe_yazar(self):
        hedef = self.tmp / "metin.txt"
        rc, err, cagri = self.kos(str(hedef))
        self.assertEqual(rc, 0, err)
        self.assertEqual(cagri, 1)
        self.assertIn("Şirket", hedef.read_text(encoding="utf-8"))
        self.assertEqual(md5(self.kaynak), self.ozet)


ARAC, _NEREDEN = pdf_metin.pdftotext_bul()


@unittest.skipUnless(ARAC, "pdftotext yok (PATH'te ve Git for Windows kökünde) — gerçek okuma ölçülemedi")
class GercekPdftotext(GeciciTest):
    """Giriş noktası: betik alt süreçte koşar; gerçek pdftotext ve testte üretilen Türkçe PDF."""

    def setUp(self):
        super().setUp()
        self.pdf = self.tmp / "turkce.pdf"
        self.pdf.write_bytes(turkce_pdf())

    def test_gercek_pdftotext_turkce_metni_dogru_okur(self):
        r = self.calistir(BETIK, str(self.pdf))
        self.assertEqual(r.returncode, 0, self.cikti(r))
        for satir in SATIRLAR:
            self.assertIn(satir, r.stdout)

    def test_gercek_pdftotext_cikti_dosyasi(self):
        hedef = self.tmp / "metin.txt"
        r = self.calistir(BETIK, str(self.pdf), "--cikti", str(hedef))
        self.assertEqual(r.returncode, 0, self.cikti(r))
        metin = hedef.read_text(encoding="utf-8")
        for satir in SATIRLAR:
            self.assertIn(satir, metin)

    def test_gercek_tire_ile_baslayan_goreli_ad_okunur(self):
        """`-x.pdf` göreli adı pdftotext'e seçenek gibi gitmez (komuta mutlak yol verilir); argparse için `--` gerekir."""
        (self.tmp / "-x.pdf").write_bytes(turkce_pdf())
        r = self.calistir(BETIK, "--", "-x.pdf", cwd=self.tmp)
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn(SATIRLAR[0], r.stdout)

    def test_gercek_cikti_kaynak_pdf_ise_kaynak_korunur(self):
        once = md5(self.pdf)
        r = self.calistir(BETIK, str(self.pdf), "--cikti", str(self.pdf))
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertEqual(md5(self.pdf), once)

    def test_kontrol_enc_yokken_turkce_bozulur(self):
        """Kontrol grubu: aracın `-enc UTF-8` bayrağı olmadan aynı PDF'in UTF-8 okuması Türkçe harfleri kaybeder."""
        r = subprocess.run([ARAC, "-layout", str(self.pdf), "-"], capture_output=True, timeout=120,
                           stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 0, r.stderr)
        metin = r.stdout.decode("utf-8", errors="replace")
        if all(s in metin for s in SATIRLAR):
            self.skipTest("bu pdftotext varsayılan olarak UTF-8 basıyor (ör. poppler) — bozulma burada üretilemez")
        self.assertIn("MK-PDF", metin, "fikstür hiç okunmadı — kontrol grubu geçersiz")
        self.assertNotIn("Şirket", metin)
        self.assertNotIn("ığüşöç", metin)


if __name__ == "__main__":
    unittest.main()

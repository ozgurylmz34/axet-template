# -*- coding: utf-8 -*-
"""`scripts/guncelle.py` — tüketici güncelleme motoru (TASARIM §4/§6/§7/§8/§12a).

İÇERİK: (a) FIXTURE ÜRETECİ — geçici dizinde sahte "public" template deposu (etiket v1/v2/v3)
+ senaryo başına tüketici klonu; (b) §12a'nın istediği senaryo/altın-çıktı/mutasyon testleri.

Fixture üreteci `SahteYayin` sınıfıdır ve elle de çalıştırılabilir (incelemek için):
    python tests/test_guncelle.py --uret <bos-dizin>

Repo DIŞI TMP zorunlu (ölçülmüş tuzak: repo içi TMP'de git testleri yanlış FAIL) — `GeciciTest`
`tempfile.mkdtemp()` kullanır, o da sistem TMP'sindedir.

KAPSAM — bakılmayanlar: gerçek bir tüketici klonunda uçtan uca koşum (`_lab`, P9) · aXet'in
modeli talimatı gerçekten izlemesi · Linux/macOS (Windows'ta ölçüldü) · `butunluk` turundaki
gerçek `doctor.py`/`install.py` davranışı (fixture'da sahte betikler koşar; gerçekleri yalnız
"komut koştu ve çıkışı kaydedildi" düzeyinde ölçülür) · uzun test takımlarının zaman aşımı.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

BURASI = Path(__file__).resolve().parent
if str(BURASI) not in sys.path:
    sys.path.insert(0, str(BURASI))

from _helpers import GeciciTest  # noqa: E402

AXET_HOME = BURASI.parent
GUNCELLE_PY = AXET_HOME / "scripts" / "guncelle.py"
HARITA = AXET_HOME / "guncelle" / "harita.json"


# =====================================================================================================
# FIXTURE ÜRETECİ
# =====================================================================================================
# v1 ağacı: gerçek harita.json'un sınıflandırabildiği yollardan seçildi (sınıfsız dosya motoru
# `sinif: null` koluna düşürür; burada kablolamayı ölçmek istiyoruz, o kolu değil).
V1_AGAC: dict[str, str] = {
    "core/00-temel.md": "CORE-ID: AXET-CORE-TEST\n# Çekirdek\nsatir1\nsatir2\nsatir3\n"
                        "satir4\nsatir5\nsatir6\nson\n",
    "scripts/install.py": "#!/usr/bin/env python3\nimport sys\nprint('install v1')\nsys.exit(0)\n",
    "scripts/doctor.py": "#!/usr/bin/env python3\nimport sys\nprint('doctor v1')\nsys.exit(0)\n",
    "config/permissions.json": '{"deny": ["a"]}\n',
    "LICENSE": "MIT v1\n",
    "skills/ornek-skill/SKILL.md": "---\nname: ornek-skill\n---\n# Örnek\ngovde v1\n",
    # klon kimliği (`kur.ps1` Template-Eksikleri: core/00-temel.md + scripts/install.py + skills-sap/)
    "skills-sap/sap-ornek/SKILL.md": "---\nname: sap-ornek\n---\nsap govde v1\n",
    "tests/test_ornek.py": "# test v1\n",
    "kur.cmd": "@echo off\r\nrem A\r\nrem B\r\nrem C\r\necho v1\r\nrem D\r\nrem E\r\nrem son\r\n",
    "docs/tasinacak.md": "tasinan icerik\nA\nB\n",
    "docs/tasinan2.md": "ikinci tasinan\nX\nY\nZ\n",
    "docs/silinecek.md": "silinecek v1\n",
    # V6 (otomatik SİLME) için AYRI dosya gerekir: `senaryolari_uygula` docs/silinecek.md'yi
    # yerelde de değiştirdiği için o daima V6d olur ve V6 dalı hiçbir testte KOŞMAZ.
    "docs/silinecek2.md": "kullanicinin dokunmadigi, emekliye ayrilan dosya\n",
    # V4B için tabanda VAR olmalı: tabansız bir ikili dosya V7'dir (ad çakışması), V4B değil
    "docs/logo.png": "\x00\x01PNG-v1\x00",
    "skills/silinen-skill/SKILL.md": "---\nname: silinen-skill\n---\nsilinen v1\n",
    # ölçüm komutlarının gerçekten koşabilmesi için (harita: `python tests/run_tests.py …`)
    "tests/run_tests.py": "import sys\nprint('SONUÇ: 3 test · 0 failure')\nsys.exit(0)\n",
}

# v2'de değişenler (yayın kalemi 2-01/2-02)
V2_DEGISIM: dict[str, str | None] = {
    "scripts/doctor.py": "#!/usr/bin/env python3\nimport sys\nprint('doctor v2')\nsys.exit(0)\n",
    "core/00-temel.md": "CORE-ID: AXET-CORE-TEST\n# Çekirdek v2\nsatir1\nsatir2\nsatir3\n"
                        "satir4\nsatir5\nsatir6\nson\n",
}

# v3'te değişenler/eklenenler/silinenler — §4'ün tüm vaka kodlarını tetikleyebilmek için
V3_DEGISIM: dict[str, str | None] = {
    # V1/V4 adayı: taban v1'den beri iki kez değişen dosya (dosya-başı taban senaryosu)
    "scripts/doctor.py": "#!/usr/bin/env python3\nimport sys\nprint('doctor v3')\nsys.exit(0)\n",
    # V4 adayı: üst satır bizden, alt satır kullanıcıdan → temiz birleşme (V4t)
    "core/00-temel.md": "CORE-ID: AXET-CORE-TEST\n# Çekirdek v3\nsatir1\nsatir2\nsatir3\n"
                        "satir4\nsatir5\nsatir6\nson\n",
    # V1 adayı (kullanıcı dokunmaz)
    "config/permissions.json": '{"deny": ["a", "b"]}\n',
    # V2 adayı: yepyeni dosya
    "scripts/sap_stamp.py": "print('yeni')\n",
    # V5 adayı: kullanıcının sildiği skill bu yayında güncellendi
    "skills/silinen-skill/SKILL.md": "---\nname: silinen-skill\n---\nsilinen v3\n",
    # V6d adayı: template sildi, kullanıcı da değiştirdi (senaryolari_uygula)
    "docs/silinecek.md": None,
    # V6 adayı: template sildi, kullanıcı DOKUNMADI → otomatik silme dalı
    "docs/silinecek2.md": None,
    # V1R adayı: yeniden adlandırma, kullanıcı dokunmamış (içerik aynı → git -M yakalar)
    "docs/tasinacak.md": None,
    "docs/tasindi.md": "tasinan icerik\nA\nB\n",
    # V4R adayı: yeniden adlandırma + iki taraf da değişmiş
    "docs/tasinan2.md": None,
    "docs/tasindi2.md": "ikinci tasinan\nX bizden\nY\nZ\n",
    # V4B adayı: ikili dosya (binary attribute .png)
    "docs/logo.png": "\x00\x01PNG-v3\x00",
    # CRLF ölçümü: .cmd dosyası (eol=crlf) hem bizde hem kullanıcıda değişir
    "kur.cmd": "@echo off\r\nrem bizden\r\nrem A\r\nrem B\r\nrem C\r\necho v3\r\n"
               "rem D\r\nrem E\r\nrem son\r\n",
    # V7 adayı: kullanıcı aynı yola kendi dosyasını koymuş olacak
    "skills/cakisan/SKILL.md": "---\nname: cakisan\n---\ntemplate surumu\n",
    # BEYANSIZ EYLEM vakası: v3'te DEĞİŞİYOR ama hiçbir yayın kaleminin `dosyalar` listesinde
    # geçmiyor → kapsamda, sayaçta görünür, ama hiçbir zaman uygulanmaz. Plan bunu SÖYLEMELİ.
    "docs/beyansiz.md": "yayin kaleminde beyan edilmemis yeni dosya\n",
}

YAYINLAR = {
    "yayinlar": [
        {
            "etiket": "v2", "tarih": "2026-01-01", "min_axet": "1.0.0",
            "kalemler": [
                {"id": "2-01", "baslik": "doctor: v2 düzeltmesi", "tur": "duzeltme", "kritik": False,
                 "neden": "hata", "dosyalar": ["scripts/doctor.py"], "gerektirir": [],
                 "test": ["kok:test_ornek"]},
                {"id": "2-02", "baslik": "çekirdek: satır2 netleşti", "tur": "kural", "kritik": False,
                 "neden": "belirsizdi", "dosyalar": ["core/00-temel.md"], "gerektirir": [],
                 "test": []},
            ],
        },
        {
            "etiket": "v3", "tarih": "2026-02-01", "min_axet": "1.0.0",
            "kalemler": [
                {"id": "3-01", "baslik": "doctor + yeni araç", "tur": "yetenek", "kritik": False,
                 "neden": "eksikti", "dosyalar": ["scripts/doctor.py", "scripts/sap_stamp.py"],
                 "gerektirir": [], "test": ["kok:test_ornek"]},
                {"id": "3-02", "baslik": "çekirdek başlığı", "tur": "kural", "kritik": False,
                 "neden": "—", "dosyalar": ["core/00-temel.md"], "gerektirir": [], "test": []},
                {"id": "3-03", "baslik": "izin listesi genişledi", "tur": "guvenlik", "kritik": True,
                 "neden": "açık", "dosyalar": ["config/permissions.json"], "gerektirir": [], "test": []},
                {"id": "3-04", "baslik": "skill onarımı + emeklilik + taşıma", "tur": "duzeltme",
                 "kritik": False, "neden": "—",
                 "dosyalar": ["skills/silinen-skill/SKILL.md", "docs/silinecek.md",
                              "docs/silinecek2.md",
                              "docs/tasinacak.md", "docs/tasindi.md",
                              "docs/tasinan2.md", "docs/tasindi2.md"],
                 "gerektirir": [], "test": []},
                {"id": "3-05", "baslik": "logo + kur.cmd + çakışan skill", "tur": "yetenek",
                 "kritik": False, "neden": "—",
                 "dosyalar": ["docs/logo.png", "kur.cmd", "skills/cakisan/SKILL.md"],
                 "gerektirir": ["3-01"], "test": []},
            ],
        },
    ]
}


class SahteYayin:
    """Sahte public template deposu + ondan türemiş tüketici klonu.

    public: c1(v1) → c2(v2) → c3(v3).  tüketici: v1'de klonlanmış, sonra `fetch --tags` yapmış
    ⇒ HEAD = c1, origin/main = c3, merge-base = c1 (gerçek tüketici deseninin aynısı).
    """

    def __init__(self, test: GeciciTest, kok: Path) -> None:
        self.t = test
        self.kok = kok
        self.public = kok / "public"
        self.tuketici = kok / "tuketici"

    # --- kurulum -------------------------------------------------------------------------------
    def _yaz(self, dizin: Path, agac: dict) -> None:
        for yol, icerik in agac.items():
            h = dizin / yol
            if icerik is None:
                if h.exists():
                    h.unlink()
                continue
            h.parent.mkdir(parents=True, exist_ok=True)
            ikili = h.suffix.lower() in (".png", ".jpg", ".zip", ".pdf", ".exe")
            if ikili:
                h.write_bytes(icerik.encode("latin-1"))
            else:
                with open(h, "w", encoding="utf-8", newline="") as fh:
                    fh.write(icerik)

    def uret(self) -> "SahteYayin":
        self.public.mkdir(parents=True)
        g = self.t.git
        g(self.public, "init", "-q", "-b", "main")
        # .gitattributes: gerçek template'in ilgili satırları (CRLF/binary davranışı ölçülecek)
        self._yaz(self.public, {
            ".gitattributes": "* text=auto\n*.py text eol=lf\n*.md text eol=lf\n*.json text eol=lf\n"
                              "*.cmd text eol=crlf\n*.png binary\n",
            ".gitignore": "/.axet-guncelleme/\n",
        })
        self._yaz(self.public, V1_AGAC)
        g(self.public, "add", "-A")
        g(self.public, "commit", "-q", "-m", "v1")
        g(self.public, "tag", "v1")
        # tüketici klonu: v1 hâli
        g(self.kok, "clone", "-q", str(self.public), str(self.tuketici))
        # public ilerler
        self._yaz(self.public, V2_DEGISIM)
        g(self.public, "add", "-A")
        g(self.public, "commit", "-q", "-m", "v2")
        g(self.public, "tag", "v2")
        self._yaz(self.public, V3_DEGISIM)
        self._yaz(self.public, {"guncelle/yayinlar.json":
                                json.dumps(YAYINLAR, ensure_ascii=False, indent=1) + "\n"})
        g(self.public, "add", "-A")
        g(self.public, "commit", "-q", "-m", "v3")
        g(self.public, "tag", "v3")
        # tüketici uzağı görsün
        g(self.tuketici, "fetch", "-q", "--tags", "origin")
        # `onkontrol` origin'in RESMÎ template adresi olmasını ister (K4). Testte resmî adres
        # sahte public deponun kendisidir; üretim varsayılanı (RESMI_ORIGIN) dokunulmadan kalır.
        self.t.env["AXET_GUNCELLE_BEKLENEN_ORIGIN"] = str(self.public)
        return self

    # --- senaryo mutasyonları ------------------------------------------------------------------
    def yerel_degistir(self, yol: str, icerik: str) -> None:
        h = self.tuketici / yol
        h.parent.mkdir(parents=True, exist_ok=True)
        with open(h, "w", encoding="utf-8", newline="") as fh:
            fh.write(icerik)

    def yerel_sil(self, yol: str) -> None:
        (self.tuketici / yol).unlink()

    def yerel_ikili(self, yol: str, veri: bytes) -> None:
        h = self.tuketici / yol
        h.parent.mkdir(parents=True, exist_ok=True)
        h.write_bytes(veri)

    # --- motoru çağır --------------------------------------------------------------------------
    def calistir(self, *args: str, timeout: int = 300) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(GUNCELLE_PY), "--klon", str(self.tuketici), *args],
            cwd=str(self.kok), env=self.t.env, capture_output=True, text=True,
            encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=timeout)

    def durum_dizini(self) -> Path:
        return self.tuketici / ".axet-guncelleme"

    def plan(self) -> dict:
        return json.loads((self.durum_dizini() / "plan.json").read_text(encoding="utf-8"))

    def durum(self) -> dict:
        return json.loads((self.durum_dizini() / "durum.json").read_text(encoding="utf-8"))

    def vakalar(self) -> dict[str, str]:
        """yol → vaka kodu (altın çıktı karşılaştırması için düzleştirilmiş plan)."""
        out: dict[str, str] = {}
        for k in self.plan()["kalemler"]:
            for d in k["dosyalar"]:
                out[d["yol"]] = d["vaka"]
        return out


class GuncelleTemel(GeciciTest):
    """Ortak kurulum: sahte yayın + tüketici klonu, senaryo mutasyonları uygulanmış."""

    def setUp(self) -> None:
        super().setUp()
        self.f = SahteYayin(self, self.tmp).uret()

    def senaryolari_uygula(self) -> None:
        """§12a'nın istediği tüm vaka kodlarını aynı klonda tetikleyen mutasyon kümesi."""
        f = self.f
        # V3: yerel değişmiş, yeni gelmiyor
        f.yerel_degistir("LICENSE", "MIT yerel\n")
        # V4t: taban ≠ yerel ≠ yeni, satırlar çakışmıyor (kullanıcı son satırı değiştirdi)
        # ⚠ kullanıcının değişikliği bizimkinden UZAK bir satırda olmalı: git birleşmesi
        # BİTİŞİK satır değişikliklerini de çakışma sayar (ölçüldü 2026-09-17).
        f.yerel_degistir("core/00-temel.md",
                         "CORE-ID: AXET-CORE-TEST\n# Çekirdek\nsatir1\nsatir2\nsatir3\n"
                         "satir4\nsatir5\nsatir6\nson yerel\n")
        # V4c: aynı satırda iki taraf da değişti
        f.yerel_degistir("scripts/doctor.py",
                         "#!/usr/bin/env python3\nimport sys\nprint('doctor YEREL')\nsys.exit(0)\n")
        # V5: kullanıcı silmiş, yeni yayın güncelledi
        f.yerel_sil("skills/silinen-skill/SKILL.md")
        # V6d: template sildi, kullanıcı değiştirmiş
        f.yerel_degistir("docs/silinecek.md", "silinecek YEREL\n")
        # V7: kullanıcı, template'in yeni dosyasının yoluna kendi dosyasını koydu
        f.yerel_degistir("skills/cakisan/SKILL.md", "---\nname: cakisan\n---\nKULLANICININ dosyasi\n")
        # V4B: ikili dosya iki tarafta da farklı
        f.yerel_ikili("docs/logo.png", b"\x00\x01PNG-YEREL\x00")
        # V4R: taşınan dosyanın yerelde de değişmiş olması
        f.yerel_degistir("docs/tasinan2.md", "ikinci tasinan\nX\nY\nZ yerelden\n")
        # V4t (.cmd, CRLF): kullanıcı kendi satırını ekledi
        f.yerel_degistir("kur.cmd", "@echo off\r\nrem A\r\nrem B\r\nrem C\r\necho v1\r\n"
                                    "rem D\r\nrem E\r\nrem son\r\nrem yerelden\r\n")
        # VKD: kullanıcının kendi dosyası (template hiç bilmiyor)
        f.yerel_degistir("kendi-notum.md", "benim notum\n")
        # V4e: yerel zaten yeniyle aynı
        f.yerel_degistir("config/permissions.json", '{"deny": ["a", "b"]}\n')

    def hazirla_ve_planla(self) -> subprocess.CompletedProcess:
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        return self.f.calistir("plan")

    def ozel_adimlari_kostur(self) -> None:
        """§7 adım 9: plandaki her `ozel_adim` ayrıca koşulur."""
        adlar = sorted({a for k in self.f.plan()["kalemler"] for a in k["ozel_adimlar"]})
        self.assertTrue(adlar, "fixture en az bir özel adım üretmeliydi (yoksa test anlamsız)")
        for ad in adlar:
            r = self.f.calistir("ozel-adim", ad)
            self.assertEqual(r.returncode, 0, f"{ad}: {self.cikti(r)}")


# =====================================================================================================
# 1. ÖN KONTROL / HAZIRLA
# =====================================================================================================
class OnkontrolTest(GuncelleTemel):
    def test_temiz_klonda_onkontrol_gecer(self):
        r = self.f.calistir("onkontrol")
        self.assertEqual(r.returncode, 0, self.cikti(r))

    def test_yabanci_origin_durdurur(self):
        """K4/§6: origin resmî template adresi değilse geçici kopya çıkarılmaz → DUR."""
        self.git(self.f.tuketici, "remote", "set-url", "origin",
                 "https://github.com/baskasi/fork.git")
        r = self.f.calistir("onkontrol")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("origin", self.cikti(r).lower())

    def test_klon_kimligi_bozuksa_durdurur(self):
        (self.f.tuketici / "core" / "00-temel.md").unlink()
        r = self.f.calistir("onkontrol")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("00-temel.md", self.cikti(r))

    def test_hazirla_etiket_ve_anlik_commit_uretir(self):
        self.f.yerel_degistir("LICENSE", "MIT yerel\n")
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        etiketler = self.git(self.f.tuketici, "tag", "--list", "guncelle-oncesi-*").stdout.split()
        self.assertEqual(len(etiketler), 1, etiketler)
        # anlık commit gerçekten yerel değişikliği taşıyor
        g = self.git(self.f.tuketici, "show", f"{etiketler[0]}:LICENSE").stdout
        self.assertEqual(g, "MIT yerel\n")

    def test_hazirla_git_kimligi_tanimsiz_ortamda_calisir(self):
        """Tüketicide git kimliği tanımsız olabilir (§2a)."""
        for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
            self.env.pop(k, None)
        self.f.yerel_degistir("LICENSE", "MIT yerel\n")
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))


class Z69BosTurTest(GuncelleTemel):
    """Z69: yapılacak iş yokken `%guncelle` geri dönüş etiketi BIRAKMAZ.

    Eskiden `hazirla` (etiket) `plan`dan (bekleyen kalem ölçümü) önce koştuğu için her boş tur bir
    `guncelle-oncesi-*` etiketi ekliyordu (ölçüldü: tüketici klonda 6 etiket). Bekleyen kalem ölçümü
    artık `onkontrol` ve `hazirla` girişinde de — `plan`la AYNI fonksiyonla — yapılır.
    """

    def etiketler(self) -> list[str]:
        return self.git(self.f.tuketici, "tag", "--list", "guncelle-oncesi-*").stdout.split()

    def guncelle_getir(self) -> None:
        """Tüketiciyi v3'e getir: iki yayın da HEAD'in atası ⇒ bekleyen kalem yok."""
        self.git(self.f.tuketici, "merge", "-q", "--ff-only", "origin/main")

    def muhurle(self, **ozel) -> None:
        d = self.f.durum_dizini()
        d.mkdir(exist_ok=True)
        kalemler = {k["id"]: {"durum": "uygulandi"} for y in YAYINLAR["yayinlar"] for k in y["kalemler"]}
        kalemler.update(ozel)
        (d / "uygulanan.json").write_text(json.dumps(
            {"surum": 1, "dosyalar": {}, "kalemler": kalemler}, ensure_ascii=False), encoding="utf-8")

    def guncel_satiri_var(self, r: subprocess.CompletedProcess) -> None:
        """"Güncel" rc 1'i, rc 1 veren bir çöküşten (traceback) SABİT satırla ayrılır (GUNCELLE.md)."""
        self.assertTrue(any(s.startswith("Klon güncel:") for s in r.stdout.splitlines()),
                        f"stdout'ta `Klon güncel:` satırı yok: {self.cikti(r)}")

    def test_guncel_klonda_onkontrol_cikis_1_klon_guncel(self):
        self.guncelle_getir()
        r = self.f.calistir("onkontrol")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.guncel_satiri_var(r)

    def test_akis_belgesi_guncel_ayrimini_satirla_yapar(self):
        """GUNCELLE.md 2/3/4. adımlar "1 = güncel"i `Klon güncel:` satırına bağlar (satırsız 1 = hata)."""
        metin = (AXET_HOME / "GUNCELLE.md").read_text(encoding="utf-8")
        for no in ("2", "3", "4"):
            satir = next((s for s in metin.splitlines() if s.startswith(f"| {no} |")), "")
            self.assertIn("`Klon güncel:`", satir, f"akış adımı {no}: {satir}")
            self.assertIn("satırsız 1", satir, f"akış adımı {no}: {satir}")

    def test_guncel_klonda_hazirla_etiket_ve_commit_birakmaz(self):
        self.guncelle_getir()
        self.f.yerel_degistir("LICENSE", "MIT yerel\n")   # kirli ağaç: anlık commit de ATILMAMALI
        head = self.git(self.f.tuketici, "rev-parse", "HEAD").stdout.strip()
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.guncel_satiri_var(r)
        self.assertEqual(self.etiketler(), [], "boş turda geri dönüş etiketi atıldı (Z69)")
        self.assertEqual(self.git(self.f.tuketici, "rev-parse", "HEAD").stdout.strip(), head,
                         "boş turda yerel anlık commit atıldı")

    def test_tum_kalemler_uygulanan_json_da_muhurluyse_guncel(self):
        """`plan`la aynı ölçüt: yayın HEAD'de değil ama tüm kalemleri `uygulanan.json`'da mühürlü."""
        self.muhurle()
        self.assertEqual(self.f.calistir("onkontrol").returncode, 1)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertEqual(self.etiketler(), [])
        # aynı ölçüt: plan da "güncel" der (iki ölçüm iki ayrı sonuç veremez)
        self.assertEqual(self.f.calistir("plan").returncode, 1)

    def test_kontrol_grubu_bekleyen_kalem_varsa_etiket_atilir(self):
        """Kontrol grubu: v1'deki tüketici (v2+v3 bekliyor) — davranış DEĞİŞMEMELİ."""
        self.assertEqual(self.f.calistir("onkontrol").returncode, 0)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(len(self.etiketler()), 1)

    def test_ertelenmis_kalem_bekleyen_sayilir(self):
        """Z62: `neden: ertelendi` mühürlü kalem karşılanmış DEĞİLDİR ⇒ tur güncel sayılmaz."""
        self.muhurle(**{"3-03": {"durum": "atlandi", "neden": "ertelendi"}})
        self.assertEqual(self.f.calistir("onkontrol").returncode, 0)
        self.assertEqual(self.f.calistir("hazirla").returncode, 0)
        self.assertEqual(len(self.etiketler()), 1)

    def test_cozulemeyen_etiket_guncel_sayilmaz(self):
        """Etiketi çözülemeyen yayının içerilip içerilmediği ÖLÇÜLEMEZ ⇒ "güncel" DENMEZ (fail-closed:
        akış `plan`a gider, orada kendi DUR'unu verir)."""
        self.guncelle_getir()
        self.git(self.f.tuketici, "tag", "-d", "v3")
        r = self.f.calistir("onkontrol")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("Klon güncel", self.cikti(r))


class Z69bSiniflandirmaliGuncelTest(GuncelleTemel):
    """Z69b (2026-09-26): `plan`ın SINIFLANDIRMA gerektiren iki "Klon güncel" çıkışı da etiket bırakmaz.

    Z69 yalnız ucuz ölçümü (`bekleyen_kalemler`) `onkontrol`/`hazirla` girişine taşımıştı; `plan`ın
    iki rc 1 çıkışı — ② ertelenmiş kalemin beyan ettiği yolların HİÇBİRİ eylem gerektirmiyor ③ bekleyen
    kalemlerin hiçbiri dosya değişikliği gerektirmiyor — yalnız `plan`da ölçülüyordu ⇒ o turlarda
    `hazirla` yine anlık commit + `guncelle-oncesi-*` etiketi bırakıyordu. Artık ucuz ölçüm "bekleyen
    VAR" dediğinde `plan`ın hesabı (`plan_uret`, yazmaz) aynen koşulur. Çıkış ① (bekleyen kalem yok)
    `Z69BosTurTest`tedir.

    Kurgu: 3-03 (`config/permissions.json`) dışındaki tüm kalemler `uygulanan.json`'da mühürlü; yerel
    dosya v3 içeriğine zaten eşit ⇒ yol işlemsiz (V4e/V2e). Kontrol grubu: aynı kurgu, yerel dosya v1
    hâlinde (V1 = eylem) ⇒ etiket atılır.
    """

    ISLEMSIZ_YOL = "config/permissions.json"
    V3_ICERIK = '{"deny": ["a", "b"]}\n'
    etiketler = Z69BosTurTest.etiketler
    guncel_satiri_var = Z69BosTurTest.guncel_satiri_var

    def kurgu(self, *, ertelendi: bool, islemsiz: bool) -> None:
        tumu = {k["id"]: {"durum": "uygulandi"} for y in YAYINLAR["yayinlar"] for k in y["kalemler"]}
        del tumu["3-03"]
        if ertelendi:
            tumu["3-03"] = {"durum": "atlandi", "neden": "ertelendi"}
        d = self.f.durum_dizini()
        d.mkdir(exist_ok=True)
        (d / "uygulanan.json").write_text(json.dumps(
            {"surum": 1, "dosyalar": {}, "kalemler": tumu}, ensure_ascii=False), encoding="utf-8")
        if islemsiz:
            self.f.yerel_degistir(self.ISLEMSIZ_YOL, self.V3_ICERIK)

    def bos_tur_olcumu(self, plan_mesaji: str) -> None:
        """Ortak hüküm: onkontrol 1 · hazirla 1 (etiket YOK, anlık commit YOK) · plan 1 + beklenen çıkış."""
        head = self.git(self.f.tuketici, "rev-parse", "HEAD").stdout.strip()
        r = self.f.calistir("onkontrol")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.guncel_satiri_var(r)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.guncel_satiri_var(r)
        self.assertEqual(self.etiketler(), [], "sınıflandırmalı boş turda geri dönüş etiketi atıldı (Z69b)")
        self.assertEqual(self.git(self.f.tuketici, "rev-parse", "HEAD").stdout.strip(), head,
                         "sınıflandırmalı boş turda yerel anlık commit atıldı (Z69b)")
        # Kurgunun GERÇEKTEN hedeflenen `plan` çıkışını tetiklediğinin kanıtı (başka bir çıkış değil).
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertIn(plan_mesaji, r.stdout, self.cikti(r))
        self.assertFalse((self.f.durum_dizini() / "plan.json").exists(), "rc 1'de plan.json yazıldı")

    def test_Z69b_ertelenmis_kalemin_yollari_islemsizse_etiket_atilmaz(self):
        """`plan` çıkış ② — Z62 düşürmesinden sonra beyan boş kalıyor."""
        self.kurgu(ertelendi=True, islemsiz=True)
        self.bos_tur_olcumu("Klon güncel: bekleyen yayın kalemi yok.")

    def test_Z69b_hicbir_kalem_dosya_degisikligi_gerektirmiyorsa_etiket_atilmaz(self):
        """`plan` çıkış ③ — kalem plana giriyor ama `dosyalar`ı boş."""
        self.kurgu(ertelendi=False, islemsiz=True)
        self.bos_tur_olcumu("Klon güncel: bekleyen kalemlerin hiçbiri dosya değişikliği gerektirmiyor.")

    def _kontrol_grubu(self, ertelendi: bool) -> None:
        self.kurgu(ertelendi=ertelendi, islemsiz=False)
        self.assertEqual(self.f.calistir("onkontrol").returncode, 0)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(len(self.etiketler()), 1)
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual([d["yol"] for k in self.f.plan()["kalemler"] for d in k["dosyalar"]],
                         [self.ISLEMSIZ_YOL])

    def test_Z69b_kontrol_grubu_eylem_varsa_etiket_atilir(self):
        """Kontrol grubu (çıkış ③'ün eşi): yol V1 (eylem) ⇒ onkontrol 0 · hazirla 0 + tek etiket · plan 0."""
        self._kontrol_grubu(ertelendi=False)

    def test_Z69b_kontrol_grubu_ertelenmis_kalem_eylem_varsa_etiket_atilir(self):
        """Kontrol grubu (çıkış ②'nin eşi): ertelenmiş kalemin yolu V1 ⇒ yeniden önerilir, etiket atılır."""
        self._kontrol_grubu(ertelendi=True)

    def test_Z69b_hesap_DUR_verirse_eski_fail_closed_yol(self):
        """Tam hesap `Dur` verirse "güncel" DENMEZ: onkontrol 0 (ÖLÇÜLEMEDİ notu) · hazirla etiketi ATAR
        (bekleyen işi atlamak yerine) · `plan` kendi DUR'unu verir. Arıza enjeksiyonu
        `DiskShaOlculemediTest` ile aynı: kullanıcı dosyasına bağlı, clean komutu başarısız, `required` filtre."""
        t, yol = self.f.tuketici, "skills/cakisan/SKILL.md"
        self.f.yerel_degistir(yol, "---\nname: cakisan\n---\nKULLANICININ dosyasi\n")
        (t / ".git" / "info").mkdir(exist_ok=True)
        (t / ".git" / "info" / "attributes").write_text(f"{yol} filter=kirik\n", encoding="utf-8")
        self.git(t, "config", "filter.kirik.clean", "false")
        self.git(t, "config", "filter.kirik.smudge", "cat")
        self.git(t, "config", "filter.kirik.required", "true")
        r = self.f.calistir("onkontrol")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("bekleyen kalem: ÖLÇÜLEMEDİ", r.stdout, self.cikti(r))
        self.assertNotIn("Klon güncel", self.cikti(r))
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(len(self.etiketler()), 1, "ölçülemeyen turda etiket atılmadı (fail-closed bozuldu)")
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 2, self.cikti(r))


class Z69bPlanUretTest(GuncelleTemel):
    """Z69b şart (1): `komut_plan`'ın hesabı `plan_uret`e ayrıldı — ayrım davranışı DEĞİŞTİRMEZ.

    ① `plan_uret` klona HİÇBİR ŞEY yazmaz (plan.json/durum.json yok) ② `plan` komutunun yazdığı
    plan.json, `plan_uret`in döndürdüğü planın aynısıdır (yalnız `uretim` zaman damgası hariç).
    KAPSAM — bakılmayan: ayrım ÖNCESİ kodla karşılaştırma (tek seferlik ölçüm, lane raporunda);
    sürekli bekçi ALTIN çıktılı plan testleridir (`PlanVakaTest`, Z62 sınıfları).
    """

    def test_plan_uret_yazmaz_ve_plan_komutuyla_ayni_plani_verir(self):
        import guncelle  # noqa: PLC0415
        self.senaryolari_uygula()
        klon = guncelle.Klon(self.f.tuketici)
        mesaj, plan = guncelle.plan_uret(guncelle.Baglam(klon, guncelle.harita_yukle(None)))
        self.assertIsNone(mesaj)
        self.assertTrue(plan["kalemler"], "kurgu: plan dolu olmalı (yoksa karşılaştırma boş)")
        d = self.f.durum_dizini()
        self.assertFalse((d / "plan.json").exists(), "plan_uret plan.json yazdı")
        self.assertFalse((d / "durum.json").exists(), "plan_uret durum.json yazdı")
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        yazilan = self.f.plan()
        yazilan.pop("uretim")
        plan.pop("uretim")
        self.assertEqual(json.loads(json.dumps(plan, ensure_ascii=False)), yazilan)


# =====================================================================================================
# 2. PLAN — §4 vaka kodlarının ALTIN ÇIKTISI
# =====================================================================================================
class PlanVakaTest(GuncelleTemel):
    ALTIN = {
        "scripts/doctor.py": "V4c",
        "core/00-temel.md": "V4t",
        "docs/tasinan2.md": "V4R",
        "scripts/sap_stamp.py": "V2",
        "skills/silinen-skill/SKILL.md": "V5",
        "docs/silinecek.md": "V6d",
        "skills/cakisan/SKILL.md": "V7",
        "docs/logo.png": "V4B",
        "kur.cmd": "V4t",
        "docs/tasinacak.md": "V1R",
    }

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        r = self.hazirla_ve_planla()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.p = self.f.plan()
        self.v = self.f.vakalar()

    def test_altin_cikti_vaka_kodlari(self):
        for yol, beklenen in self.ALTIN.items():
            self.assertEqual(self.v.get(yol), beklenen, f"{yol}: {self.v.get(yol)} ≠ {beklenen}")

    def test_islem_gerektirmeyen_kodlar_dosya_listesinde_degil_sayacta(self):
        """V3/V4e/VKD/V0 listelenmez, yalnız sayılır (§4 + §5 'işlem yok')."""
        self.assertNotIn("LICENSE", self.v, "V3 listelenmemeli")
        self.assertNotIn("config/permissions.json", self.v, "V4e listelenmemeli")
        self.assertNotIn("kendi-notum.md", self.v)
        self.assertGreaterEqual(self.p["sayaclar"].get("V3", 0), 1)
        self.assertGreaterEqual(self.p["sayaclar"].get("V4e", 0), 1)
        self.assertGreaterEqual(self.p["sayaclar"].get("VKD", 0), 1)

    def test_kullanicinin_kendi_dosyasi_hic_kapsama_girmez(self):
        """§2a: iki ağaçta da olmayan yol kullanıcınındır — VKD sayacında bile yolu geçmez."""
        metin = json.dumps(self.p, ensure_ascii=False)
        self.assertNotIn("kendi-notum.md", metin)

    def test_yeniden_adlandirma_hedef_yolu_tasir(self):
        kalem = [d for k in self.p["kalemler"] for d in k["dosyalar"] if d["yol"] == "docs/tasinacak.md"]
        self.assertEqual(len(kalem), 1)
        self.assertEqual(kalem[0].get("yeni_yol"), "docs/tasindi.md")

    def test_dosya_basi_taban_v2de_alinan_dosya_v3te_V1_olur(self):
        """§2a: uygulanan.json tabanı doğru yayına taşır; merge-base olsaydı yanlış çakışma çıkardı."""
        # doctor.py'yi v2 sürümüne getir ve "v2'de uygulandı" diye kaydet
        self.f.yerel_degistir("scripts/doctor.py", V2_DEGISIM["scripts/doctor.py"])
        d = self.f.durum_dizini()
        d.mkdir(exist_ok=True)
        (d / "uygulanan.json").write_text(json.dumps(
            {"surum": 1, "dosyalar": {"scripts/doctor.py": "v2"}, "kalemler": {}},
            ensure_ascii=False), encoding="utf-8")
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(self.f.vakalar().get("scripts/doctor.py"), "V1")

    def test_paket_ayni_dosyaya_dokunan_kalemleri_birlestirir(self):
        """§6: aynı dosyaya dokunan kalemler union-find ile tek pakete bağlanır."""
        paket = {k["id"]: k["paket"] for k in self.p["kalemler"]}
        self.assertEqual(paket["2-01"], paket["3-01"], "doctor.py'ye ikisi de dokunuyor")
        self.assertEqual(paket["2-02"], paket["3-02"], "core/00-temel.md'ye ikisi de dokunuyor")

    def test_guvenlik_kalemi_kritik_gelir(self):
        k = {x["id"]: x for x in self.p["kalemler"]}["3-03"]
        self.assertTrue(k["kritik"])

    def test_yeniden_baslat_alani_en_yuksek_gereksinimi_tasir(self):
        self.assertIn(self.p["yeniden_baslat"],
                      ("gerekmez", "yeni-oturum", "install-sonra-yeni-oturum"))
        # config/permissions.json (install-sonra-yeni-oturum) planda V4e = LİSTELENMEZ;
        # listelenenlerin en yükseği çekirdek kuralın "yeni-oturum"u.
        self.assertEqual(self.p["yeniden_baslat"], "yeni-oturum")

    def test_plan_sahte_degil_gercek_haritadan_siniflandirir(self):
        s = {d["yol"]: d["sinif"] for k in self.p["kalemler"] for d in k["dosyalar"]}
        self.assertEqual(s["core/00-temel.md"], "cekirdek-kural")
        self.assertEqual(s["kur.cmd"], "kurulum-araci-kok")
        self.assertEqual(s["skills/cakisan/SKILL.md"], "skill-govde")

    def test_beyansiz_eylem_vakasi_WARN_uretir(self):
        """Kapsamda olup hiçbir kalemin `dosyalar` listesinde geçmeyen EYLEM vakası sessizce
        uygulanmıyordu; yalnız sayaçta görünüyordu — kullanıcı "güncellendi" sanırdı."""
        listelenen = {d["yol"] for k in self.p["kalemler"] for d in k["dosyalar"]}
        self.assertNotIn("docs/beyansiz.md", listelenen, "fixture kurgusu bozulmuş")
        self.assertGreaterEqual(self.p["sayaclar"].get("V2", 0), 1)
        uyarilar = " | ".join(self.p["uyarilar"])
        self.assertIn("docs/beyansiz.md", uyarilar)
        self.assertIn("hiçbir kalem", uyarilar)

    def test_null_etkinli_sinif_plana_girer_ve_kaybolmaz(self):
        """D17 tuzağı: `etkin: null` bir sınıf (kurulum-araci-kok) plandan DÜŞMEZ."""
        d = [x for k in self.p["kalemler"] for x in k["dosyalar"] if x["yol"] == "kur.cmd"]
        self.assertEqual(len(d), 1)
        self.assertIsNone(d[0]["etkin"])


class V4iTest(GuncelleTemel):
    """Z162 ⓔ① (2026-09-27): yerel değişikliğin TAMAMI yeni sürümde zaten varsa (L ≠ T, L ≠ Y,
    3-yollu birleşme sonucu = Y) dosya yargı vakası SAYILMAZ — V4i, otomatik alınır.

    Canlı vaka: `sap-dev/SKILL.md` 0.5.13-02'de güncellendi, 0.5.13-03'te yine değişti; klonda
    ara sürüm duruyordu ⇒ V4t (yargı) ⇒ CI ikamesi kapandı ⇒ tam takımlar yerelde koştu.
    Kontrol grubu: `senaryolari_uygula`daki `kur.cmd` (yerel ek satır yeni sürümde YOK) V4t kalır
    (`PlanVakaTest.ALTIN`).
    """

    # T ile Y'nin ortak değişikliği: `echo v1` → `echo v3`; Y ayrıca `rem bizden` ekler.
    ARA = "@echo off\r\nrem A\r\nrem B\r\nrem C\r\necho v3\r\nrem D\r\nrem E\r\nrem son\r\n"

    def setUp(self) -> None:
        super().setUp()
        self.f.yerel_degistir("kur.cmd", self.ARA)
        r = self.hazirla_ve_planla()
        self.assertEqual(r.returncode, 0, self.cikti(r))

    def _disk(self) -> bytes:
        return (self.f.tuketici / "kur.cmd").read_bytes().replace(b"\r\n", b"\n")

    def test_plan_V4i_ve_uygula_yeni_surumu_alir(self):
        self.assertEqual(self.f.vakalar().get("kur.cmd"), "V4i")
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        r = self.f.calistir("uygula", "--otomatik")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("ALINDI: kur.cmd (V4i", self.cikti(r))
        self.assertEqual(self._disk(), V3_DEGISIM["kur.cmd"].replace("\r\n", "\n").encode())

    def test_plan_sonrasi_degisen_V4i_dosyasina_DOKUNULMAZ(self):
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        self.f.yerel_degistir("kur.cmd", "elle degisti\r\n")
        r = self.f.calistir("uygula", "--otomatik")
        self.assertNotEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("plan üretildikten sonra değişmiş", self.cikti(r))
        self.assertEqual(self._disk(), b"elle degisti\n")


_SAYACLI_KOSUCU = r"""
import collections, importlib.util, json, subprocess, sys
motor, *argv = sys.argv[1:]
sayac = collections.Counter()
_orj = subprocess.run
def run(args, *a, **kw):
    if args and str(args[0]) == "git":
        i = 1
        while i < len(args) and args[i] in ("-C", "-c"):
            i += 2
        alt = args[i] if i < len(args) else "?"
        sayac[alt] += 1
        if alt == "cat-file" and "blob" in args:
            sayac["cat-file-blob"] += 1
    return _orj(args, *a, **kw)
subprocess.run = run
spec = importlib.util.spec_from_file_location("guncelle_sayacli", motor)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
rc = m.main(argv)
sys.stderr.write("SAYAC " + json.dumps(dict(sayac)) + "\n")
sys.exit(rc)
"""


class Z224GitSurecButcesiTest(GuncelleTemel):
    """Z224 (2026-12-15): `plan` hesabındaki git süreç sayısı `uygulanan.json`'un büyüklüğüyle ve
    V4 dosyası sayısıyla BÜYÜMEZ.

    Ölçülen kusur: tüketici klonunda `plan` ~1 dk sürüyordu. Sayaçlı koşum (546 dosyalık klon,
    546 kayıtlı `uygulanan.json`): 1076 git süreci, 601'i `rev-parse` (`taban_ref` dosya başına
    `var_mi`), 218'i `cat-file blob`, 99'u `check-attr`. Bütçe burada sayıyla konur ki süre
    sessizce yeniden büyümesin (ölçülen ama bütçesiz sayı dersi).
    """

    def _sayacli_plan(self) -> dict:
        kosucu = self.tmp / "sayacli.py"
        kosucu.write_text(_SAYACLI_KOSUCU, encoding="utf-8")
        r = subprocess.run([sys.executable, str(kosucu), str(GUNCELLE_PY), "--klon",
                            str(self.f.tuketici), "plan"], cwd=str(self.tmp), env=self.env,
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           stdin=subprocess.DEVNULL, timeout=300)
        self.assertEqual(r.returncode, 0, self.cikti(r))
        satir = [s for s in r.stderr.splitlines() if s.startswith("SAYAC ")]
        self.assertEqual(len(satir), 1, self.cikti(r))
        return json.loads(satir[0][6:])

    def _uygulanan(self, dosyalar: dict) -> None:
        d = self.f.durum_dizini()
        d.mkdir(exist_ok=True)
        (d / "uygulanan.json").write_text(json.dumps(
            {"surum": 1, "dosyalar": dosyalar, "kalemler": {}}, ensure_ascii=False),
            encoding="utf-8")

    def test_rev_parse_sayisi_uygulanan_kaydi_sayisiyla_buyumez(self):
        self.senaryolari_uygula()
        self._uygulanan({})
        bos = self._sayacli_plan()
        agac = self.git(self.f.tuketici, "ls-tree", "-r", "--name-only", "HEAD").stdout.split()
        self.assertGreaterEqual(len(agac), 10, "fixture kurgusu bozulmuş")
        self._uygulanan({y: "v1" for y in agac})   # hepsi tek etikete bağlı
        dolu = self._sayacli_plan()
        # Tek ek etiket ⇒ en fazla birkaç ek süreç (ref çözümü + o etiketin ağacı); dosya başına DEĞİL.
        self.assertLessEqual(dolu.get("rev-parse", 0) - bos.get("rev-parse", 0), 2,
                             f"boş={bos} dolu={dolu} ({len(agac)} kayıt)")

    def test_V4_dosyalari_icin_blob_ve_nitelik_toplu_okunur(self):
        self.senaryolari_uygula()
        s = self._sayacli_plan()
        self.assertGreaterEqual(len([v for v in self.f.vakalar().values()
                                     if v.startswith("V4")]), 3, "fixture kurgusu bozulmuş")
        self.assertEqual(s.get("cat-file-blob", 0), 0, s)
        self.assertLessEqual(s.get("check-attr", 0), 1, s)

    def test_toplu_nitelik_okumasi_gitattributes_binaryyi_gorur(self):
        """Toplu `check-attr` çıktısı yanlış ayrıştırılırsa uzantısız ikili dosya metin sanılır ve
        3-yollu birleştirilir. Kontrol grubu: `PlanVakaTest.ALTIN` aynı dosyayı V4t bekler."""
        self.senaryolari_uygula()
        bilgi = self.f.tuketici / ".git" / "info"
        bilgi.mkdir(parents=True, exist_ok=True)
        (bilgi / "attributes").write_text("core/00-temel.md binary\n", encoding="utf-8")
        s = self._sayacli_plan()
        self.assertEqual(self.f.vakalar().get("core/00-temel.md"), "V4B")
        self.assertLessEqual(s.get("check-attr", 0), 1, s)


class Z224YayinDurumuTekKaynakTest(GeciciTest):
    """Z224 toplu etiket okuması (`git tag --merged HEAD`) ata testini motorda İKİNCİ bir yoldan hesaplamamalı:
    küme `yayin_durumu`'na girdi olarak verilir ve sonuç kümesiz çağrıyla AYNI olmalı (TEK KAYNAK, K-F)."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(AXET_HOME / "scripts"))
        import guncelle  # noqa: PLC0415
        cls.g = guncelle

    def test_kumeli_ve_kumesiz_ayni_sonuc(self):
        d = self.tmp / "depo"
        d.mkdir()
        self.git(d, "init", "-q", "-b", "main")
        for ad in ("a", "b"):
            (d / ad).write_text(ad, encoding="utf-8")
            self.git(d, "add", ad)
            self.git(d, "commit", "-q", "-m", ad)
            self.git(d, "tag", f"v-{ad}")
        self.git(d, "checkout", "-q", "-b", "yan", "v-a")
        (d / "c").write_text("c", encoding="utf-8")
        self.git(d, "add", "c")
        self.git(d, "commit", "-q", "-m", "c")
        self.git(d, "tag", "v-yan")
        self.git(d, "checkout", "-q", "main")

        def rc(*a):
            return subprocess.run(["git", "-C", str(d), *a], capture_output=True, env=self.env).returncode

        icerilen = set(self.git(d, "tag", "--merged", "HEAD").stdout.split())
        beklenen = {"v-a": "icerildi", "v-b": "icerildi", "v-yan": "bekliyor", "v-yok": "cozulemedi"}
        for etiket, sonuc in beklenen.items():
            self.assertEqual(self.g.yayin_durumu(rc, etiket), sonuc, etiket)
            self.assertEqual(self.g.yayin_durumu(rc, etiket, icerilen), sonuc, f"{etiket} (kümeli)")
            self.assertEqual(self.g.yayin_durumu(rc, etiket, set()), sonuc, f"{etiket} (boş küme)")


class ArgvButcesiTest(GeciciTest):
    """Komut satırı bütçesi (2026-12-15, yayın provası v0.1.0 → aday `kapanis` rc=1): kapanış plandaki yolları
    git'e argv ile veriyordu; Windows'ta komut satırı 32 767 birimi aşınca süreç başlamıyordu
    (`FileNotFoundError: [WinError 206]`, `izlenen_yollar` → `git ls-files`). Yol listesi alan çağrılar
    (`ls-files`, `add`, `reset`) artık `ARGV_BUTCESI`'ne sığan parçalara bölünür.

    Gerçek git ile ölçülür; ortam `self.env`'dir (kullanıcının global git config'i sonucu değiştirmesin)."""

    UZUN = "dizin-" + "x" * 40 + "/alt-dizin/dosya-{:05d}.md"   # ~67 karakter

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(AXET_HOME / "scripts"))
        import guncelle  # noqa: PLC0415
        cls.g = guncelle

    def setUp(self):
        super().setUp()
        self._ortam = mock.patch.dict(os.environ, self.env, clear=True)
        self._ortam.start()
        self.addCleanup(self._ortam.stop)
        self.d = self.tmp / "depo"
        self.d.mkdir()
        self.git(self.d, "init", "-q", "-b", "main")
        (self.d / "izli.md").write_text("v1\n", encoding="utf-8")
        self.git(self.d, "add", "izli.md")
        self.git(self.d, "commit", "-q", "-m", "ilk")
        self.k = self.g.Klon(self.d)

    def _yollar(self, n: int) -> list[str]:
        return [self.UZUN.format(i) for i in range(n)]

    def _komut_boyu(self, argv: list[str]) -> int:
        return len(subprocess.list2cmdline(argv).encode("utf-16-le")) // 2

    def _dosyalar(self, n: int) -> list[str]:
        yollar = self._yollar(n)
        for y in yollar:
            f = self.d / y
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(y + "\n", encoding="utf-8")
        return yollar

    # --- bölme mantığı (birim) -------------------------------------------------------------------
    def test_parcalar_butceye_sigar_sirayi_ve_kumeyi_korur(self):
        onek = ["git", "-C", "C:/bir yol/klon", "ls-files", "-z", "--"]
        yollar = self._yollar(3000) + ['bosluklu yol/a b.md', 'tirnak"li.md', "ç-ğ-ü/ş.md"]
        parcalar = self.g._yol_parcalari(onek, yollar)
        self.assertGreater(len(parcalar), 1)
        self.assertEqual([y for p in parcalar for y in p], yollar)          # sıra + küme aynı
        for p in parcalar:
            self.assertLessEqual(self._komut_boyu(onek + p), self.g.ARGV_BUTCESI)
        self.assertLess(self.g.ARGV_BUTCESI, 32767)
        # kontrol grubu: bölünmemiş liste Windows sınırını AŞAR (test vakum değil)
        self.assertGreater(self._komut_boyu(onek + yollar), 32767)

    def test_bos_liste_ve_butceyi_tek_basina_asan_yol(self):
        self.assertEqual(self.g._yol_parcalari(["git"], []), [])
        dev = "a" * 500
        self.assertEqual(self.g._yol_parcalari(["git"], ["x", dev, "y"], butce=100), [["x"], [dev], ["y"]])

    # --- gerçek git ------------------------------------------------------------------------------
    def test_izlenen_yollar_uzun_listede_calisir(self):
        yollar = self._yollar(3000)
        self.assertEqual(self.k.izlenen_yollar(yollar[:1500] + ["izli.md"] + yollar[1500:]), {"izli.md"})

    def test_reset_uzun_listede_calisir(self):
        sonuc = self.k.git_yollarla(("reset", "-q"), self._yollar(3000), ilk_hatada_dur=False)
        self.assertGreater(len(sonuc), 1)
        self.assertEqual([r.returncode for r in sonuc], [0] * len(sonuc), [r.stderr for r in sonuc])

    def test_kapanis_stage_uzun_listede_hepsini_stage_eder(self):
        yollar = self._dosyalar(600)    # 600 × ~68 ≈ 41 000 > 32 767
        self.assertIsNone(self.g._kapanis_stage(self.k, yollar, yollar))
        stage = set(self.git(self.d, "diff", "--cached", "--name-only", "-z").stdout.split("\0")) - {""}
        self.assertEqual(stage, set(yollar))

    @unittest.skipUnless(os.name == "nt", "komut satırı sınırı (WinError 206) Windows'a özgü")
    def test_kontrol_grubu_bolme_kapaliyken_WinError_206(self):
        """Testlerin vakum olmadığını gösterir: bütçe sınırsız yapılınca (tek parça) aynı çağrı Windows'ta düşer."""
        with mock.patch.object(self.g, "ARGV_BUTCESI", 10 ** 9):
            with self.assertRaises(OSError) as cm:
                self.k.izlenen_yollar(self._yollar(3000))
        self.assertEqual(getattr(cm.exception, "winerror", None), 206)

    # --- hata dalı -------------------------------------------------------------------------------
    def _parcali_hata_kurgusu(self) -> tuple[list[str], list[str]]:
        """Küçük bütçeyle çok parçalı `add`; SON parçadaki yol `.gitignore`lu ⇒ o parçada `git add` rc=1, önceki
        parçalar ise stage'lenmiş olur. Plan kümesinde ayrıca kapanıştan önce stage'lenmiş bir silme var."""
        yollar = self._dosyalar(60)
        (self.d / "zz-yok-sayilan").mkdir()
        (self.d / "zz-yok-sayilan" / "y.md").write_text("y\n", encoding="utf-8")
        (self.d / ".gitignore").write_text("/zz-yok-sayilan/\n", encoding="utf-8")
        self.git(self.d, "rm", "-q", "--cached", "--", "izli.md")      # `Klon.sil()` benzeri önceden stage
        add = yollar + ["zz-yok-sayilan/y.md"]
        plan = ["izli.md"] + add
        return add, plan

    def test_parcali_add_hatasinda_TUM_plan_geri_alinir(self):
        add, plan = self._parcali_hata_kurgusu()
        with mock.patch.object(self.g, "ARGV_BUTCESI", 1500):
            self.assertGreaterEqual(len(self.g._yol_parcalari(["git", "-C", str(self.d), "add", "--"], add)), 3)
            mesaj = self.g._kapanis_stage(self.k, add, plan)
        self.assertIsNotNone(mesaj)
        self.assertIn("`git add` başarısız", mesaj)
        self.assertIn("ignored by one of your .gitignore files", mesaj)
        self.assertIn("index'i HEAD'e geri alındı", mesaj)
        stage = self.git(self.d, "diff", "--cached", "--name-only").stdout.strip()
        self.assertEqual(stage, "", f"parçalı add hatasından sonra index'te yarım stage kaldı: {stage[:300]}")

    def test_parcali_reset_herhangi_parcada_hata_ALINAMADI_der(self):
        add, plan = self._parcali_hata_kurgusu()
        gercek = self.k.git
        ilk_parca = set()

        def sahte(*args, **kw):
            if args[:2] == ("reset", "-q") and not ilk_parca:
                ilk_parca.update(args)
                return subprocess.CompletedProcess(["git", *args], 128, "", "fatal: sahte reset hatası\n")
            return gercek(*args, **kw)

        with mock.patch.object(self.g, "ARGV_BUTCESI", 1500), mock.patch.object(self.k, "git", side_effect=sahte):
            mesaj = self.g._kapanis_stage(self.k, add, plan)
        self.assertIn("index geri ALINAMADI", mesaj)
        self.assertIn("sahte reset hatası", mesaj)
        # yalnız İLK parça başarısızdı (son parça değil) ve kalan parçalar yine geri alındı
        self.assertIn("izli.md", ilk_parca)
        self.assertNotIn("zz-yok-sayilan/y.md", ilk_parca)
        stage = set(self.git(self.d, "diff", "--cached", "--name-only", "-z").stdout.split("\0")) - {""}
        self.assertNotIn("zz-yok-sayilan/y.md", stage)
        self.assertTrue(stage <= ilk_parca, stage - ilk_parca)


class Z225KesintidenSurmeTest(GuncelleTemel):
    """Z225 (2026-12-15): 429/kesintiden sonra "devam et" akışı baştan almasın.

    Ölçülen vaka (2026-10-28): her "devam et"te `hazirla` yeniden koştu ⇒ 3 geri dönüş etiketi ve
    3 kez plan hesabı. Çare iki parça: `guncelle.py devam` kaldığın adımı söyler (dosya zamanları);
    `hazirla` aynı turda ikinci kez çağrılırsa bu turun etiketini yeniden kullanır.
    """

    def _etiketler(self) -> list[str]:
        return [e for e in self.git(self.f.tuketici, "tag", "--list",
                                    "guncelle-oncesi-*").stdout.split() if e]

    def _head(self) -> str:
        return self.git(self.f.tuketici, "rev-parse", "HEAD").stdout.strip()

    def _siradaki(self) -> str:
        r = self.f.calistir("devam")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        son = [s for s in r.stdout.splitlines() if s.startswith("SIRADAKİ: ")]
        self.assertEqual(len(son), 1, self.cikti(r))
        return son[0][len("SIRADAKİ: "):].split(" — ")[0]

    def _ilk_yarisi(self) -> None:
        self.senaryolari_uygula()
        self.assertEqual(self.f.calistir("hazirla").returncode, 0)
        self.assertEqual(self.f.calistir("plan").returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def test_ikinci_hazirla_yeni_etiket_atmaz(self):
        self._ilk_yarisi()
        etiketler, head = self._etiketler(), self._head()
        self.assertEqual(len(etiketler), 1)
        time.sleep(1.1)   # etiket adı saniye çözünürlüklü: yeni etiket atılsaydı adı farklı olurdu
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("zaten atılmış", r.stdout)
        self.assertEqual(self._etiketler(), etiketler)
        self.assertEqual(self._head(), head)

    def test_yarim_uygula_sonrasi_hazirla_motorun_yazdigini_commitlemez(self):
        """Motorun bu turda yazdığı dosyalar kirliyken ikinci `hazirla` onları "yerel anlık"
        commit'e alıp yarım hâli geri dönüş noktası yapmamalı."""
        self._ilk_yarisi()
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        r = self.f.calistir("uygula", "--otomatik")
        self.assertIn(r.returncode, (0, 1), self.cikti(r))
        kirli = self.git(self.f.tuketici, "status", "--porcelain", "--untracked-files=no").stdout
        self.assertTrue(kirli.strip(), "fixture kurgusu bozulmuş: uygula hiçbir dosya yazmadı")
        etiketler, head = self._etiketler(), self._head()
        time.sleep(1.1)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(self._etiketler(), etiketler)
        self.assertEqual(self._head(), head, "yarım uygulanmış hâl commit'lenmemeli")

    def test_kontrol_grubu_kullanici_degisikligi_varsa_yeni_etiket_atilir(self):
        """Motorun yazmadığı izlenen dosya kirliyse eski etiket o değişikliği içermez ⇒ eski
        davranış (anlık commit + yeni etiket) korunur."""
        self._ilk_yarisi()
        etiketler = self._etiketler()
        self.f.yerel_degistir("tests/test_ornek.py", "# kullanicinin yeni satiri\n")
        time.sleep(1.1)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("zaten atılmış", r.stdout)
        self.assertEqual(len(self._etiketler()), len(etiketler) + 1)

    def test_devam_kaldigin_adimi_dosya_zamanlarindan_soyler(self):
        self.senaryolari_uygula()
        self.assertEqual(self._siradaki(), "2")
        self.assertEqual(self.f.calistir("hazirla").returncode, 0)
        self.assertEqual(self._siradaki(), "4")
        self.assertEqual(self.f.calistir("plan").returncode, 0)
        self.assertEqual(self._siradaki(), "5")
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        self.assertEqual(self._siradaki(), "6")
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self._siradaki(), "7")
        self.f.calistir("uygula", "--otomatik")
        self.assertEqual(self._siradaki(), "7-9", "yargı vakaları açıkken dosya adımı sürüyor")

    def test_devam_onceki_turun_dosyalarini_bu_tur_saymaz(self):
        """Durum dosyaları turlar arasında SİLİNMEZ: önceki turun plan.json'u "plan yapıldı"
        sanılmamalı (ölçüt varlık değil, `hazirla`dan SONRA yazılmış olmak)."""
        self.senaryolari_uygula()
        self.assertEqual(self.f.calistir("plan").returncode, 0)   # eski turun artığı
        time.sleep(1.1)
        self.assertEqual(self.f.calistir("hazirla").returncode, 0)
        self.assertEqual(self._siradaki(), "4")

    def _muhur_yaz(self) -> None:
        """Gerçek kapanışın (kod 0/3) bıraktığı iz: `uygulanan.json`'a bu turun zamanlı kalem mührü."""
        yol = self.f.durum_dizini() / "uygulanan.json"
        u = json.loads(yol.read_text(encoding="utf-8")) if yol.is_file() else {"surum": 1, "kalemler": {}}
        u.setdefault("kalemler", {})["0.0.0-99"] = {
            "etiket": "v-test", "durum": "uygulandi",
            "zaman": datetime.datetime.now().astimezone().isoformat(timespec="seconds")}
        yol.write_text(json.dumps(u, ensure_ascii=False), encoding="utf-8")

    def test_devam_kapanmis_turda_bastan_baslatir(self):
        self._ilk_yarisi()
        time.sleep(1.1)   # mühür zamanı hazırla zamanından SONRA olsun (saniye çözünürlüğü)
        self._muhur_yaz()
        self.assertEqual(self._siradaki(), "2")

    def test_tur2_F2_RAPOR_md_tek_basina_kapanis_SAYILMAZ(self):
        """Bağımsız inceleme tur 2 F2: RAPOR.md kod 1'de (KAPANMADI) da yazılır ⇒ kapanış ölçütü değildir."""
        self._ilk_yarisi()
        (self.f.durum_dizini() / "RAPOR.md").write_text("# rapor\n## KAPANMADI — eksikler\n", encoding="utf-8")
        self.assertNotEqual(self._siradaki(), "2")

    def test_tur2_F2_FAIL_veren_kapanistan_sonra_tur_SURER(self):
        """`kapanis` rc 1 (mühür yok) ⇒ `hazirla` bu turun etiketini yeniden kullanır, motorun yarım yazımlarını
        commit'lemez; `devam` turu kapanmış SAYMAZ (eskiden "SIRADAKİ: 2" + yeni etiket ⇒ `geri-al` yarım
        güncellemeyi geri almıyordu)."""
        self._ilk_yarisi()
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.f.calistir("uygula", "--otomatik")
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertTrue((self.f.durum_dizini() / "RAPOR.md").is_file(), "fixture kurgusu: kod 1'de de RAPOR var")
        self.assertNotEqual(self._siradaki(), "2")
        etiketler, head = self._etiketler(), self._head()
        time.sleep(1.1)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("zaten atılmış", r.stdout)
        self.assertEqual(self._etiketler(), etiketler)
        self.assertEqual(self._head(), head, "yarım güncelleme anlık commit'e alınmamalı")

    def test_tur2_F3_dosya_zamani_karari_degistirmez(self):
        """Bağımsız inceleme tur 2 F3: karar `hazirla.json` İÇERİĞİNDEKİ zamandan; içerik aynı, dosya zamanı
        25 saat geri ⇒ tur hâlâ açık, etiket yeniden kullanılır."""
        self._ilk_yarisi()
        hj = self.f.durum_dizini() / "hazirla.json"
        eski = time.time() - 25 * 3600
        os.utime(hj, (eski, eski))
        self.assertEqual(self._siradaki(), "6")
        etiketler = self._etiketler()
        time.sleep(1.1)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("zaten atılmış", r.stdout)
        self.assertEqual(self._etiketler(), etiketler)

    def test_O1_yazim_disi_durumdaki_kayit_hash_tutsa_da_kullanicinin_sayilir(self):
        """Bağımsız inceleme tur 2 Ö1: durum süzgeci tek başına sabitlenir — disk = `beklenen_sha` ama kayıt
        `bekliyor` (motor YAZMAMIŞ) ⇒ dosya kullanıcınındır, anlık commit + yeni etiket."""
        self._ilk_yarisi()
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.f.calistir("uygula", "--otomatik")
        yol = self.f.durum_dizini() / "durum.json"
        dur = json.loads(yol.read_text(encoding="utf-8"))
        aday = sorted(y for y, x in dur["dosyalar"].items()
                      if x.get("durum") == "dogrulandi" and x.get("beklenen_sha")
                      and (x.get("hedef_yol") or y) == y and (self.f.tuketici / y).is_file())
        self.assertTrue(aday, "fixture kurgusu: doğrulanmış yazım yok")
        dur["dosyalar"][aday[0]]["durum"] = "bekliyor"
        yol.write_text(json.dumps(dur, ensure_ascii=False), encoding="utf-8")
        etiketler = self._etiketler()
        time.sleep(1.1)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("zaten atılmış", r.stdout)
        self.assertEqual(len(self._etiketler()), len(etiketler) + 1)

    def _hazirla_json(self) -> dict:
        return json.loads((self.f.durum_dizini() / "hazirla.json").read_text(encoding="utf-8"))

    def test_F2_commitsiz_kapanmis_turdan_sonra_hazirla_yeni_tur_acar(self):
        """Bağımsız inceleme F2: commit'siz kapanan turda HEAD etikette kalır; sonraki turun `hazirla`sı
        o etiketi "bu turda atılmış" sayıp `hazirla.json` yazmıyordu, `devam` da "KAPANMIŞ" diyordu."""
        self._ilk_yarisi()
        eski = self._hazirla_json()
        time.sleep(1.1)
        self._muhur_yaz()   # tur commit'siz kapandı (mühür yazıldı, HEAD etikette kaldı)
        self.assertEqual(self._head(), self.git(self.f.tuketici, "rev-parse",
                                                f"refs/tags/{eski['etiket']}^{{commit}}").stdout.strip(),
                         "fixture kurgusu: HEAD eski etikette olmalı")
        time.sleep(1.1)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("zaten atılmış", r.stdout)
        yeni = self._hazirla_json()
        self.assertNotEqual(yeni["etiket"], eski["etiket"], "yeni tur yeni geri dönüş noktası almalı")
        self.assertIn(yeni["etiket"], self._etiketler())
        self.assertEqual(self._siradaki(), "4")

    def test_F2_bayat_yarim_turdan_sonra_hazirla_yeni_etiket_atar(self):
        """`devam`ın 24 saat sınırı `hazirla`nın yeniden kullanımında da geçerli (İÇERİK zamanıyla)."""
        self._ilk_yarisi()
        h = self._hazirla_json()
        eski = h["etiket"]
        h["zaman"] = (datetime.datetime.now().astimezone()
                      - datetime.timedelta(hours=25)).isoformat(timespec="seconds")
        (self.f.durum_dizini() / "hazirla.json").write_text(json.dumps(h), encoding="utf-8")
        time.sleep(1.1)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("zaten atılmış", r.stdout)
        self.assertNotEqual(self._hazirla_json()["etiket"], eski)

    def test_F3_geri_al_sonrasi_kullanici_duzenlemesi_anlik_commite_girer(self):
        """Bağımsız inceleme F3: `geri_alindi` (ve yazım olmayan her durum) kaydı "motorun yazdığı" SAYILMAZ ⇒
        geri-al sonrası kullanıcının elle düzenlediği dosya yerel anlık commit'e girer, yeni etiket atılır."""
        self._ilk_yarisi()
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.f.calistir("uygula", "--otomatik")
        r = self.f.calistir("geri-al", "--hepsi")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        yol = "core/00-temel.md"
        icerik = (self.f.tuketici / yol).read_text(encoding="utf-8") + "kullanicinin geri-al sonrasi satiri\n"
        self.f.yerel_degistir(yol, icerik)
        etiketler = self._etiketler()
        time.sleep(1.1)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("zaten atılmış", r.stdout)
        self.assertEqual(len(self._etiketler()), len(etiketler) + 1)
        commitli = self.git(self.f.tuketici, "show", f"HEAD:{yol}").stdout
        self.assertIn("kullanicinin geri-al sonrasi satiri", commitli,
                      "kullanıcı içeriği geri dönüş noktasının commit'inde OLMALI")

    def test_F3_motorun_yazdigi_dosya_sonradan_elle_duzenlenirse_kullanicinin_sayilir(self):
        """İçerik kanıtı: kayıt `dogrulandi` olsa da diskteki hash `beklenen_sha` değilse dosya kullanıcınındır."""
        self._ilk_yarisi()
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.f.calistir("uygula", "--otomatik")
        dur = json.loads((self.f.durum_dizini() / "durum.json").read_text(encoding="utf-8"))
        yazilan = sorted(y for y, x in dur["dosyalar"].items()
                         if x.get("durum") == "dogrulandi" and x.get("beklenen_sha")
                         and (x.get("hedef_yol") or y) == y and (self.f.tuketici / y).is_file()
                         and not y.endswith(".png"))
        self.assertTrue(yazilan, "fixture kurgusu: uygula doğrulanmış metin dosyası yazmalıydı")
        yol = yazilan[0]
        self.f.yerel_degistir(yol, (self.f.tuketici / yol).read_text(encoding="utf-8") + "elle eklenen satir\n")
        etiketler = self._etiketler()
        time.sleep(1.1)
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(len(self._etiketler()), len(etiketler) + 1, self.cikti(r))


class PlanKenarTest(GuncelleTemel):
    def test_hic_is_yoksa_cikis_1(self):
        """§6: `plan` 1 = güncel, iş yok."""
        # tüketiciyi v3'e getir (hiçbir fark kalmasın)
        self.git(self.f.tuketici, "merge", "-q", "--ff-only", "origin/main")
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        # EK-3: "1 döndü" ile "BEKLEDİĞİM SEBEPTEN 1 döndü" ayrışsın
        self.assertIn("Klon güncel: bekleyen yayın kalemi yok", self.cikti(r))

    def test_yayinlar_json_yoksa_cikis_2(self):
        """Eşlemesiz plan üretmek kalem sözleşmesini uydurmak olur → hata (0/1 değil)."""
        self.git(self.f.public, "rm", "-q", "guncelle/yayinlar.json")
        self.git(self.f.public, "commit", "-q", "-m", "yayinlar gitti")
        self.git(self.f.tuketici, "fetch", "-q", "--tags", "origin")
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("yayinlar.json", self.cikti(r))

    def test_sinifsiz_dosya_plani_patlatmaz_WARN_yazar(self):
        """Harita bir yolu tanımıyorsa motor DURMAZ: `sinif: null` + görünür WARN.

        Sessizce düşürmek en tehlikeli davranış olurdu (dosya hiç güncellenmez ve kimse bilmez).
        `--harita` ile `belge-docs` sınıfı çıkarılıp `docs/**` bilerek sınıfsız bırakılıyor.
        """
        harita = json.loads(HARITA.read_text(encoding="utf-8"))
        harita["siniflar"] = [k for k in harita["siniflar"] if k["sinif"] != "belge-docs"]
        kirpik = self.tmp / "harita-kirpik.json"
        kirpik.write_text(json.dumps(harita, ensure_ascii=False), encoding="utf-8")
        self.f.yerel_degistir("docs/silinecek.md", "silinecek YEREL\n")
        self.assertEqual(self.f.calistir("hazirla").returncode, 0)
        r = self.f.calistir("--harita", str(kirpik), "plan")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("sınıfsız", self.cikti(r))
        d = [x for k in self.f.plan()["kalemler"] for x in k["dosyalar"]
             if x["yol"] == "docs/silinecek.md"]
        self.assertEqual(len(d), 1, "sınıfsız dosya plandan DÜŞMEMELİ")
        self.assertIsNone(d[0]["sinif"])

    def test_taban_bulunamazsa_VTB(self):
        """§4: klonda taban commit'i yoksa (sığ klon/force push izi) otomatik işlem YASAK."""
        d = self.f.durum_dizini()
        d.mkdir(exist_ok=True)
        (d / "uygulanan.json").write_text(json.dumps(
            {"surum": 1, "dosyalar": {"scripts/doctor.py": "yok-boyle-etiket"}, "kalemler": {}},
            ensure_ascii=False), encoding="utf-8")
        self.f.yerel_degistir("scripts/doctor.py", "print('yerel baska')\n")
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(self.f.vakalar().get("scripts/doctor.py"), "VTB")


# =====================================================================================================
# 3. `etkin`in BEŞ değeri (D17 kayıtlı tuzak)
# =====================================================================================================
class EtkinBesDegerTest(unittest.TestCase):
    """harita.json'daki `etkin` enum'unun 5 değeri var ve 5.si `null`; 38 sınıfın 13'ü null.
    Dört değer varsayan bir zincir o sınıfları sessizce "bilinmeyen" kovasına düşürür (D17)."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(AXET_HOME / "scripts"))
        import guncelle  # noqa: PLC0415
        cls.g = guncelle
        cls.harita = json.loads(HARITA.read_text(encoding="utf-8"))

    def test_haritadaki_her_etkin_degeri_acikca_ele_alinir(self):
        for deger in self.harita["etkin_degerleri"]:
            with self.subTest(etkin=deger):
                self.assertIn(deger, self.g.ETKIN_DAVRANIS,
                              f"`etkin={deger!r}` motorda ele alınmıyor — sessizce bilinmeyen kovasına düşer")

    def test_null_ayri_bir_dal_gerekmez_demek(self):
        self.assertIsNone(self.g.ETKIN_DAVRANIS[None]["yeniden_baslat"])

    def test_bilinmeyen_etkin_sessizce_duşmez_patlar(self):
        """Yeni bir 6. değer eklenirse motor SESSİZ kalmaz (fail-loud)."""
        with self.assertRaises(self.g.BilinmeyenEtkin):
            self.g.etkin_davranis("altinci-deger")

    def test_null_sinif_sayisi_haritayla_tutarli(self):
        n = sum(1 for k in self.harita["siniflar"] if k.get("etkin") is None)
        self.assertGreaterEqual(n, 1, "harita'da hiç null yoksa bu tuzak testi anlamını yitirmiştir")


# =====================================================================================================
# 4. SEÇİM
# =====================================================================================================
class SecTest(GuncelleTemel):
    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)

    def test_hepsi_tum_kalemleri_secer(self):
        r = self.f.calistir("sec", "--hepsi")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        s = json.loads((self.f.durum_dizini() / "secim.json").read_text(encoding="utf-8"))
        self.assertEqual(len(s["kalemler"]), len(self.f.plan()["kalemler"]))

    def test_kritikler_varsayilan_secili(self):
        r = self.f.calistir("sec")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        s = json.loads((self.f.durum_dizini() / "secim.json").read_text(encoding="utf-8"))
        self.assertIn("3-03", s["kalemler"])

    def test_gerektirir_karsilanmazsa_cikis_2(self):
        """§6: seçilen kalemin bağımlılığı seçilmemişse `sec` çıkış 2."""
        r = self.f.calistir("sec", "--kalem", "3-05", "--cikar", "3-01")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("3-01", self.cikti(r))

    def test_secim_paket_biriminde(self):
        """Q2: aynı dosyaya dokunan kalemler birlikte seçilir."""
        r = self.f.calistir("sec", "--kalem", "2-01")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        s = json.loads((self.f.durum_dizini() / "secim.json").read_text(encoding="utf-8"))
        self.assertIn("3-01", s["kalemler"], "2-01 ile 3-01 aynı pakette (doctor.py)")


class SecCaprazYayinGerektirirTest(GuncelleTemel):
    """Z57 — `gerektirir` bağı ÖNCEKİ yayında zaten karşılanmış kaleme işaret ediyorsa `sec` DUR
    ETMEMELİ.

    Ölçülen kusur (v0.5.2 CI yayın provası): v0.5.1 tüketicisi v0.5.2'ye `sec --hepsi` →
    `DUR: 0.5.2-01 kalemi 0.5.1-01 kalemini gerektiriyor ama 0.5.1-01 seçili değil`. 0.5.1-01
    zaten uygulanmıştı; `komut_plan` uygulanmış (`uygulanan.json`) ve içerilmiş (etiket HEAD'in
    atası) yayınların kalemlerini plana HİÇ almıyor, `komut_sec` ise bağı yalnız seçim kümesinde
    arıyordu ⇒ karşılanmış bağ "seçili değil" sayılıyordu.

    Kurgu: v3'ün 3-05 kalemi v2'nin 2-01 kalemini gerektirir (çapraz-yayın bağı).
    Z63 (v0.5.5): 2-01 planda normal bekleyen kalemse artık kendiliğinden seçilir (eskiden DUR).
    KONTROL GRUBU — düzeltme bağ kontrolünü körleştirmemeli: `--cikar` ile (kalem ya da paket adıyla)
    dışlanan önkoşul ve planda da `karsilanan`'da da olmayan önkoşul YİNE DUR; plan `karsilanan`
    alanını taşımıyorsa (eski motorun planı) fail-closed: DUR.
    """

    def setUp(self) -> None:
        super().setUp()
        yayinlar = json.loads(json.dumps(YAYINLAR))
        for kalem in yayinlar["yayinlar"][1]["kalemler"]:
            if kalem["id"] == "3-05":
                kalem["gerektirir"] = ["2-01"]
        self.f._yaz(self.f.public, {"guncelle/yayinlar.json":
                                    json.dumps(yayinlar, ensure_ascii=False, indent=1) + "\n"})
        self.git(self.f.public, "add", "-A")
        self.git(self.f.public, "commit", "-q", "-m", "3-05 -> 2-01 capraz bag")
        self.git(self.f.tuketici, "fetch", "-q", "--tags", "origin")

    def _uygulanmis_2_01(self) -> None:
        """2-01 önceki güncelleme turunda (v2) uygulanmış: dosya v2 içeriğinde + mühür."""
        self.f.yerel_degistir("scripts/doctor.py", V2_DEGISIM["scripts/doctor.py"])
        d = self.f.durum_dizini()
        d.mkdir(exist_ok=True)
        (d / "uygulanan.json").write_text(json.dumps(
            {"surum": 1, "dosyalar": {"scripts/doctor.py": "v2"},
             "kalemler": {"2-01": {"etiket": "v2", "durum": "uygulandi",
                                   "zaman": "2026-01-02T00:00:00"}}},
            ensure_ascii=False), encoding="utf-8")

    def _plan_kalem_idleri(self) -> set[str]:
        return {k["id"] for k in self.f.plan()["kalemler"]}

    def test_uygulanmis_onceki_kalem_bagi_karsilar(self):
        self._uygulanmis_2_01()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertNotIn("2-01", self._plan_kalem_idleri(),
                         "kurgu: uygulanmış kalem plana girmemeli (yoksa test kusuru kurmuyor)")
        r = self.f.calistir("sec", "--hepsi")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        s = json.loads((self.f.durum_dizini() / "secim.json").read_text(encoding="utf-8"))
        self.assertIn("3-05", s["kalemler"])
        self.assertNotIn("2-01", s["kalemler"], "karşılanmış kalem yeniden SEÇİLMEZ")

    def test_icerilmis_yayinin_kalemi_bagi_karsilar(self):
        """Taze klon v2'de: v2 etiketi HEAD'in atası ⇒ v2'nin kalemleri plana hiç girmez."""
        self.git(self.f.tuketici, "reset", "-q", "--hard", "v2")
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertNotIn("2-01", self._plan_kalem_idleri(),
                         "kurgu: içerilmiş yayının kalemi plana girmemeli")
        r = self.f.calistir("sec", "--hepsi")
        self.assertEqual(r.returncode, 0, self.cikti(r))

    def test_Z63_normal_bekleyen_capraz_bag_kendiliginden_secilir(self):
        """Z63 (v0.5.5) BİLİNÇLİ DEĞİŞİKLİK — eski adı `test_KONTROL_karsilanmamis_ve_secilmemis_bag_yine_DUR`.
        2-01 planda NORMAL bekleyen kalem ⇒ kullanıcı kararı: `sec` DUR vermez, onu kendiliğinden
        seçer ve söyler. Bağ kontrolünün körleşmediğini aşağıdaki iki KONTROL kilitler
        (`--cikar` ile dışlanan · planda da `karsilanan`'da da olmayan bağ ⇒ DUR)."""
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertIn("2-01", self._plan_kalem_idleri(), "kurgu: 2-01 bekleyen kalem olmalı")
        r = self.f.calistir("sec", "--kalem", "3-05")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        s = json.loads((self.f.durum_dizini() / "secim.json").read_text(encoding="utf-8"))
        self.assertIn("2-01", s["kalemler"])
        satir = [x for x in r.stdout.splitlines() if "3-05" in x and "2-01" in x
                 and not x.startswith("Seçildi:")]
        self.assertEqual(len(satir), 1, r.stdout)
        self.assertIn("kendiliğinden", satir[0])

    def test_Z63_KONTROL_cikar_ile_dislanan_capraz_bag_yine_DUR(self):
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        r = self.f.calistir("sec", "--kalem", "3-05", "--cikar", "2-01")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("2-01", self.cikti(r))

    def test_Z63_KONTROL_paket_adiyla_cikarilan_capraz_bag_yine_DUR(self):
        """`--cikar <paket>` da açık iradedir: paketin üyesi olan önkoşul kendiliğinden seçilmez."""
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        paket = next(k["paket"] for k in self.f.plan()["kalemler"] if k["id"] == "2-01")
        r = self.f.calistir("sec", "--kalem", "3-05", "--cikar", paket)
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("2-01", self.cikti(r))

    def test_Z63_KONTROL_planda_ve_karsilananda_olmayan_bag_yine_DUR(self):
        """Z63 fail-closed: bağ ne planda ne `karsilanan`'da ⇒ seçilecek kalem YOK ⇒ DUR (Z63
        kendiliğinden seçimi yalnız PLAN kalemini seçebilir). Kurgu: plan.json'da 2-01 kalemi
        düşürülür (ör. elle/eski araçla değişmiş plan) — `karsilanan` alanı VAR ama 2-01'i içermez."""
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        yol = self.f.durum_dizini() / "plan.json"
        plan = self.f.plan()
        self.assertIsInstance(plan.get("karsilanan"), list, "kurgu: alan var olmalı")
        self.assertNotIn("2-01", plan["karsilanan"])
        plan["kalemler"] = [k for k in plan["kalemler"] if k["id"] != "2-01"]
        for uyeler in plan["paketler"].values():
            if "2-01" in uyeler:
                uyeler.remove("2-01")
        yol.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        r = self.f.calistir("sec", "--kalem", "3-05")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("DUR:", self.cikti(r))
        self.assertIn("2-01", self.cikti(r))

    def test_KONTROL_plan_karsilanan_tasimiyorsa_fail_closed_DUR(self):
        """Eski motorun ürettiği plan (alan yok) ⇒ karşılanmışlık ÖLÇÜLEMEZ ⇒ DUR."""
        self._uygulanmis_2_01()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        yol = self.f.durum_dizini() / "plan.json"
        plan = self.f.plan()
        plan.pop("karsilanan", None)
        yol.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        r = self.f.calistir("sec", "--hepsi")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("2-01", self.cikti(r))

    # --- Z57 devamı (bug gate MEDIUM): `atlandi` mühürlü önkoşul ------------------------------------
    # `uygulanan.json`'da `durum: atlandi` = kalem seçildi ama HİÇBİR dosyası doğrulanmadı
    # (`_kapanis_git`) — ya `isaretle --karar ertelendi` ile ertelendi ya da yapılacak iş yoktu.
    # Z58 öncesi kayıt ({etiket, durum, zaman}, `neden` YOK) bu ikisini AYIRMAZ — aşağıdaki
    # `_atlandi_2_01` o eski kaydı kurar. Bağ karşılanmış sayılır (DUR etmek bağımlıyı
    # kalıcı kilitlerdi: atlandi kalem bir daha plana girmez) ama SESSİZ geçmemeli: UYARI + rc 0.
    def _atlandi_2_01(self) -> None:
        """2-01 önceki turda seçildi ama dosyası uygulanmadı (ertelendi): disk ESKİ içerikte."""
        d = self.f.durum_dizini()
        d.mkdir(exist_ok=True)
        (d / "uygulanan.json").write_text(json.dumps(
            {"surum": 1, "dosyalar": {},
             "kalemler": {"2-01": {"etiket": "v2", "durum": "atlandi",
                                   "zaman": "2026-01-02T00:00:00"}}},
            ensure_ascii=False), encoding="utf-8")

    def test_atlandi_onkosul_secimi_bozmaz_ama_UYARI_basar(self):
        self._atlandi_2_01()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertNotIn("2-01", self._plan_kalem_idleri(),
                         "kurgu: mühürlü (atlandi) kalem plana girmemeli")
        self.assertEqual(self.f.plan().get("karsilanan_atlandi"), ["2-01"])
        r = self.f.calistir("sec", "--kalem", "3-05")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        uyari = [s for s in self.cikti(r).splitlines() if s.startswith("UYARI:")]
        self.assertEqual(len(uyari), 1, self.cikti(r))
        for parca in ("3-05", "2-01", "atlandi", "diskte"):
            self.assertIn(parca, uyari[0])

    def test_KONTROL_uygulanmis_onkosul_UYARI_basmaz(self):
        self._uygulanmis_2_01()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.plan().get("karsilanan_atlandi"), [])
        r = self.f.calistir("sec", "--kalem", "3-05")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("UYARI:", self.cikti(r))

    # --- Z58 (v0.5.4): `atlandi` mührü artık NEDENİNİ taşır ------------------------------------------
    # `_kapanis_git` atlandi kaleme `neden` yazar: `ertelendi` (en az bir dosyada `isaretle --karar
    # ertelendi`) · `kabul` (`kapanis --kabul` ile dosyaları bekliyor kaldı) · `is-yok` (planda kalemin
    # dosyası yoktu). Plan `is-yok` DIŞINDAKİ her atlandi kalemi `karsilanan_atlandi`'ya koyar
    # (fail-closed: neden yok/tanınmıyor ⇒ uyar); `is-yok` karşılanmış sayılır, UYARI YOK.
    def _atlandi_2_01_neden(self, neden: str) -> None:
        d = self.f.durum_dizini()
        d.mkdir(exist_ok=True)
        (d / "uygulanan.json").write_text(json.dumps(
            {"surum": 1, "dosyalar": {},
             "kalemler": {"2-01": {"etiket": "v2", "durum": "atlandi", "neden": neden,
                                   "zaman": "2026-01-02T00:00:00"}}},
            ensure_ascii=False), encoding="utf-8")

    def _tek_uyari(self) -> str:
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        r = self.f.calistir("sec", "--kalem", "3-05")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        uyari = [s for s in self.cikti(r).splitlines() if s.startswith("UYARI:")]
        self.assertEqual(len(uyari), 1, self.cikti(r))
        for parca in ("3-05", "2-01", "atlandi", "diskte"):
            self.assertIn(parca, uyari[0])
        return uyari[0]

    def test_Z62_ertelendi_onkosul_dosyasi_devredilmis_karsilanmis_SAYILMAZ_kendiliginden_secilir(self):
        """v0.5.5 entegrasyonu BİLİNÇLİ DEĞİŞİKLİK — eski adları
        `test_Z58_ertelendi_onkosul_UYARI_ertelenmis_der` (v0.5.4) ve
        `test_Z62_ertelendi_onkosul_dosyasi_gecmis_is_yok_gibi_UYARI_basmaz` (Z62 dalı).
        2-01'in tek dosyası (doctor.py) v3'te 3-01'e DEVREDİLDİ ⇒ planda 2-01'in dosyası yok. Z62 dalı
        bunu `is-yok` sayıp 2-01'i sessizce `karsilanan`'a koyuyordu; oysa doctor.py'nin sahibi 3-01
        bu planda BEKLEYEN kalemdir (plan anında hiçbir sahip `uygulandi` mühürlü olamaz: mühürlü kalem
        `kalem_kaydi`'ye girmez) ⇒ 2-01'in içeriği diske İNMEMİŞTİR. v0.5.4 ilkesi (`_atlandi_nedeni`):
        devredilen yol ancak sahibi uygulandı VE yol doğrulandıysa karşılanmıştır ⇒ 2-01 plana dosyasız
        kalem olarak girer, bağımlısı 3-05 seçilince Z63 onu (paketiyle, 3-01) kendiliğinden seçer."""
        self._atlandi_2_01_neden("ertelendi")
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        plan = self.f.plan()
        kalem = next((k for k in plan["kalemler"] if k["id"] == "2-01"), None)
        self.assertIsNotNone(kalem, "devredilmiş ertelenmiş kalem plandan DÜŞMEMELİ")
        self.assertEqual(kalem["dosyalar"], [], "kurgu: 2-01'in dosyası 3-01'e devredilmeli")
        self.assertEqual(kalem.get("devredilen"), {"scripts/doctor.py": "3-01"})
        self.assertTrue(kalem.get("yeniden_onerilen"))
        self.assertNotIn("2-01", plan["karsilanan"], "içeriği inmemiş kalem karşılanmış SAYILMAZ")
        self.assertNotIn("2-01", plan["karsilanan_atlandi"])
        r = self.f.calistir("sec", "--kalem", "3-05")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("UYARI:", self.cikti(r))
        s = json.loads((self.f.durum_dizini() / "secim.json").read_text(encoding="utf-8"))
        self.assertIn("2-01", s["kalemler"])
        self.assertIn("3-01", s["kalemler"], "2-01 paketiyle (doctor.py sahibi 3-01) seçilmeli")
        satir = [x for x in r.stdout.splitlines() if x.startswith("3-05 kalemi 2-01")]
        self.assertEqual(len(satir), 1, r.stdout)
        self.assertIn("yeniden önerildi", satir[0])
        self.assertIn("kendiliğinden", satir[0])

    def test_Z58_v054_plani_ertelendi_neden_UYARI_ertelenmis_der(self):
        """Z58 motorunun (v0.5.4) ürettiği plan `karsilanan_atlandi_neden: ertelendi` taşıyabilir;
        Z62 motoru bunu artık ÜRETMEZ ama `sec` o planı okurken metni doğru basmaya devam eder."""
        self._atlandi_2_01()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        yol = self.f.durum_dizini() / "plan.json"
        plan = self.f.plan()
        plan["karsilanan_atlandi_neden"] = {"2-01": "ertelendi"}
        yol.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        r = self.f.calistir("sec", "--kalem", "3-05")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        uyari = [s for s in self.cikti(r).splitlines() if s.startswith("UYARI:")]
        self.assertEqual(len(uyari), 1, self.cikti(r))
        self.assertIn("ertelenmiş", uyari[0])
        self.assertNotIn("ayırt edilemiyor", uyari[0])
        self.assertNotIn("ikisini ayırmaz", uyari[0], "eski yanlış cümle kalmamalı")

    def test_Z58_kabul_onkosul_UYARI_kabul_der(self):
        self._atlandi_2_01_neden("kabul")
        uyari = self._tek_uyari()
        self.assertIn("--kabul", uyari)
        self.assertIn("bekliyor", uyari)

    def test_Z58_eski_kayit_neden_yok_UYARI_eski_kayit_metni(self):
        self._atlandi_2_01()
        uyari = self._tek_uyari()
        self.assertIn("eski kayıt", uyari)
        self.assertIn("ayırt edilemiyor", uyari)

    def test_Z58_taninmayan_neden_fail_closed_UYARI(self):
        self._atlandi_2_01_neden("gelecekte-yeni-deger")
        uyari = self._tek_uyari()
        self.assertIn("gelecekte-yeni-deger", uyari)

    def test_Z58_is_yok_onkosul_karsilanmis_UYARI_basmaz(self):
        self._atlandi_2_01_neden("is-yok")
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        plan = self.f.plan()
        self.assertNotIn("2-01", self._plan_kalem_idleri())
        self.assertIn("2-01", plan["karsilanan"], "is-yok kalem KARŞILANMIŞ sayılmalı")
        self.assertEqual(plan.get("karsilanan_atlandi"), [])
        r = self.f.calistir("sec", "--kalem", "3-05")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("UYARI:", self.cikti(r))

    def test_KONTROL_plan_karsilanan_atlandi_tasimiyorsa_bos_kabul(self):
        """Alan yoksa (Z57 ilk sürümünün planı) boş küme: seçim bozulmaz, uyarı basılamaz."""
        self._atlandi_2_01()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        yol = self.f.durum_dizini() / "plan.json"
        plan = self.f.plan()
        plan.pop("karsilanan_atlandi", None)
        yol.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        r = self.f.calistir("sec", "--kalem", "3-05")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("UYARI:", self.cikti(r))


class Z62Temel(GuncelleTemel):
    """Z62 (v0.5.5) ortak kurgu — `neden: ertelendi` mühürlü kalem sonraki `plan`'da YENİDEN önerilir.

    Ölçülen kusur (Z58 sonrası): `komut_plan` `uygulanan.json`'da mühürlü HER kalemi — `atlandi`
    dahil — `continue` ile atlıyordu ⇒ kullanıcının "sonra bakarım" dediği kalem bir daha HİÇ
    önerilmiyordu; `durum.json`'daki eski `atlandi/ertelendi` dosya kaydı ise (hiçbir yer silmez,
    `_plan_muhru`) aynı dosyayı taşıyan sonraki kalemi `uygula`da sessizce atlatıyordu.
    Kullanıcı kararı: `ertelendi` → yeniden öner · `kabul` → KAPALI · `is-yok` → önerme · neden
    YOK (eski kayıt) → önerme (mevcut davranış) · dosyaları sonraki kaleme geçmiş (planda dosyası
    boş) ertelenmiş kalem → `is-yok` davranışı.

    Kurgu: v3'ün 3-05 kalemi (logo.png V4B · kur.cmd V4t · cakisan V7 — hepsi YARGI vakası) önceki
    turda ertelendi. `durum.json` o turun kayıtlarını, `uygulanan.json` o turun mührünü taşır.
    """

    T_KAYIT = "2026-02-02T10:00:00"   # önceki turun `isaretle --karar ertelendi` anı
    T_MUHUR = "2026-02-02T10:05:00"   # önceki turun `kapanis` anı (mühür kayıttan SONRA)
    ERTELENEN = ("docs/logo.png", "skills/cakisan/SKILL.md")

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()

    def _muhur(self, kalemler: dict) -> None:
        d = self.f.durum_dizini()
        d.mkdir(exist_ok=True)
        (d / "uygulanan.json").write_text(json.dumps(
            {"surum": 1, "dosyalar": {}, "kalemler": kalemler}, ensure_ascii=False),
            encoding="utf-8")

    def _durum_kayitlari(self, kalem: str, yollar, zaman: str) -> None:
        d = self.f.durum_dizini()
        d.mkdir(exist_ok=True)
        (d / "durum.json").write_text(json.dumps(
            {"surum": 1, "ozel_adimlar": {}, "dosyalar": {
                y: {"kalem": kalem, "vaka": "V4B", "durum": "atlandi", "karar": "ertelendi",
                    "gerekce": "sonra bakarim", "zaman": zaman} for y in yollar}},
            ensure_ascii=False), encoding="utf-8")

    def _ertelendi_3_05(self, neden: str | None = "ertelendi") -> None:
        muhur = {"etiket": "v3", "durum": "atlandi", "zaman": self.T_MUHUR}
        if neden is not None:
            muhur["neden"] = neden
        self._muhur({"3-05": muhur})
        self._durum_kayitlari("3-05", self.ERTELENEN, self.T_KAYIT)

    def _kalem(self, kid: str) -> dict | None:
        return next((k for k in self.f.plan()["kalemler"] if k["id"] == kid), None)


class Z62ErtelenenKalemYenidenOneriTest(Z62Temel):
    # --- karar 1: ertelendi → yeniden öner + bayat kaydı temizle ---------------------------------
    def test_Z62_ertelendi_kalem_plana_yeniden_girer(self):
        self._ertelendi_3_05()
        r = self.hazirla_ve_planla()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        kalem = self._kalem("3-05")
        self.assertIsNotNone(kalem, "ertelenmiş kalem plana YENİDEN girmeli")
        self.assertTrue(kalem["dosyalar"], "kurgu: 3-05'in planda dosyası olmalı")
        self.assertTrue(kalem.get("yeniden_onerilen"), "plan kalemin yeniden önerildiğini söylemeli")
        plan = self.f.plan()
        self.assertNotIn("3-05", plan["karsilanan"], "planda olan kalem karşılanmış SAYILMAZ")
        self.assertNotIn("3-05", plan["karsilanan_atlandi"])
        self.assertIn("3-05", r.stdout, "plan tablosu kalemi göstermeli")

    def test_Z62_ertelenen_dosyanin_bayat_kaydi_planda_temizlenir_uygula_atlamaz(self):
        self._ertelendi_3_05()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        dosyalar = self.f.durum()["dosyalar"]
        for yol in self.ERTELENEN:
            self.assertNotEqual(dosyalar.get(yol, {}).get("karar"), "ertelendi",
                                f"{yol}: önceki turun ertelendi kaydı plan anında temizlenmeli")
        r = self.f.calistir("sec", "--hepsi")   # 3-05 → 3-01 bağı (fixture) da seçilsin
        self.assertEqual(r.returncode, 0, self.cikti(r))
        r = self.f.calistir("uygula", "--otomatik")
        dosyalar = self.f.durum()["dosyalar"]
        for yol in self.ERTELENEN:
            self.assertEqual(dosyalar.get(yol, {}).get("durum"), "bekliyor",
                             f"{yol}: uygula yargı vakasını bu turda `bekliyor` açmalı "
                             f"(eski kayıt yüzünden atlamamalı) — {self.cikti(r)}")

    def test_Z62_KONTROL_bu_turun_ertelendi_karari_yeniden_plan_ile_silinmez(self):
        """Kayıt mühürden SONRA (= bu turda, yeniden önerildikten sonra verilmiş) ⇒ tüketilmemiş
        karar; `plan`ı aynı turda yeniden koşmak onu silmemeli."""
        self._muhur({"3-05": {"etiket": "v3", "durum": "atlandi", "neden": "ertelendi",
                              "zaman": self.T_MUHUR}})
        self._durum_kayitlari("3-05", self.ERTELENEN, "2026-02-03T09:00:00")
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertIsNotNone(self._kalem("3-05"), "kurgu: kalem yine önerilmeli")
        dosyalar = self.f.durum()["dosyalar"]
        for yol in self.ERTELENEN:
            self.assertEqual(dosyalar.get(yol, {}).get("karar"), "ertelendi", yol)

    # --- karar 2: kabul / is-yok / eski kayıt → önerilmez ------------------------------------------
    def _onerilmez(self, neden: str | None) -> dict:
        self._ertelendi_3_05(neden)
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertIsNone(self._kalem("3-05"), f"neden={neden!r}: kalem yeniden ÖNERİLMEMELİ")
        plan = self.f.plan()
        self.assertIn("3-05", plan["karsilanan"])
        return plan

    def test_Z62_kabul_kalem_kapali_kalir(self):
        plan = self._onerilmez("kabul")
        self.assertIn("3-05", plan["karsilanan_atlandi"])

    def test_Z62_is_yok_kalem_onerilmez(self):
        plan = self._onerilmez("is-yok")
        self.assertNotIn("3-05", plan["karsilanan_atlandi"])

    def test_Z62_eski_kayit_neden_yok_onerilmez(self):
        plan = self._onerilmez(None)
        self.assertIn("3-05", plan["karsilanan_atlandi"])
        self.assertIsNone(plan["karsilanan_atlandi_neden"].get("3-05"))

    # --- karar 4 (v0.5.5 entegrasyonunda daraltıldı): dosyasız ertelenmiş kalem ----------------------
    # Z62 dalı "planda dosyası yok ⇒ is-yok gibi" diyordu. v0.5.4'ün `_atlandi_nedeni` ilkesiyle
    # uyumlandı: yalnız beyan ettiği yolların HİÇBİRİ EYLEM gerektirmiyorsa (işlemsiz) is-yok gibi
    # karşılanır; yolu sonraki bir kaleme DEVREDİLMİŞSE plana dosyasız kalem olarak girer ve nedeni
    # kapanışta (sahibin mührü + yolun durumu) belirlenir.
    def test_Z62_dosyasi_sonraki_kaleme_devredilmis_ertelendi_kalem_planda_kalir(self):
        """v0.5.5 entegrasyonu BİLİNÇLİ DEĞİŞİKLİK — eski adı
        `test_Z62_dosyasi_sonraki_kaleme_gecmis_ertelendi_kalem_is_yok_davranisinda`.
        2-02'nin tek dosyası (core/00-temel.md, V4t) v3'te 3-02'ye devredildi; 3-02 bu planda
        bekliyor ⇒ içerik inmedi ⇒ 2-02 karşılanmış SAYILMAZ, plana dosyasız girer (3-02 ile aynı
        paket). Tüketilmiş ertelendi kaydı 3-02'yi `uygula`da atlatmasın diye yine temizlenir."""
        self._muhur({"2-02": {"etiket": "v2", "durum": "atlandi", "neden": "ertelendi",
                              "zaman": self.T_MUHUR}})
        self._durum_kayitlari("2-02", ("core/00-temel.md",), self.T_KAYIT)
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        plan = self.f.plan()
        kalem = self._kalem("2-02")
        self.assertIsNotNone(kalem, "devredilmiş ertelenmiş kalem plandan DÜŞMEMELİ")
        self.assertEqual(kalem["dosyalar"], [])
        self.assertEqual(kalem.get("devredilen"), {"core/00-temel.md": "3-02"})
        self.assertTrue(kalem.get("yeniden_onerilen"))
        self.assertEqual(kalem["paket"], self._kalem("3-02")["paket"],
                         "3-02 seçilince 2-02 de seçilmeli ki kapanış nedenini ölçebilsin")
        self.assertNotIn("2-02", plan["karsilanan"])
        self.assertNotIn("2-02", plan["karsilanan_atlandi"])
        self.assertIn("core/00-temel.md", [d["yol"] for d in self._kalem("3-02")["dosyalar"]])
        self.assertNotEqual(
            self.f.durum()["dosyalar"].get("core/00-temel.md", {}).get("karar"), "ertelendi",
            "2-02'nin tüketilmiş ertelendi kaydı 3-02'nin dosyasını uygula'da atlatmamalı")

    def test_Z62_KONTROL_beyan_yolu_islemsiz_ertelendi_kalem_is_yok_gibi_karsilanir(self):
        """Kontrol grubu: 2-02'nin tek yolu bu turda İŞLEMSİZ (yerel zaten v3 içeriğinde ⇒ V4e) ⇒
        devredilen EYLEM yolu yok, yapılacak iş yok ⇒ Z62 kararı 4 aynen: önerilmez, sessizce
        karşılanır, UYARI kümesine girmez."""
        self.f.yerel_degistir("core/00-temel.md", V3_DEGISIM["core/00-temel.md"])
        self._muhur({"2-02": {"etiket": "v2", "durum": "atlandi", "neden": "ertelendi",
                              "zaman": self.T_MUHUR}})
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        plan = self.f.plan()
        self.assertEqual(self._kalem("3-02")["dosyalar"], [], "kurgu: core/00-temel.md işlemsiz olmalı")
        self.assertIsNone(self._kalem("2-02"), "işlemsiz ertelenmiş kalem önerilmemeli")
        self.assertIn("2-02", plan["karsilanan"])
        self.assertNotIn("2-02", plan["karsilanan_atlandi"], "is-yok gibi: UYARI kümesine girmez")


class Z62DevredilenKapanisTest(Z62Temel):
    """v0.5.5 entegrasyonu (Z62 × v0.5.4 `_atlandi_nedeni`) uçtan uca: yeniden önerilen dosyasız
    2-02'nin (tek yolu 3-02'ye devredildi) mührü kapanışta sahibin sonucundan türer.
    · 3-02 core/00-temel.md'yi yine ERTELERSE ⇒ 2-02 `atlandi/ertelendi` (sonraki planda yine
      yeniden önerilir — Z62 kuralı); `is-yok` mühürlenseydi bir daha hiç önerilmez ve bağımlısının
      önkoşulu sessizce "karşılanmış" olurdu;
    · KONTROL: 3-02 dosyayı İNDİRİRSE ⇒ 2-02 `atlandi/is-yok` (artık gerçekten iş yok)."""

    KARARLAR = (("core/00-temel.md", "yeni"), ("scripts/doctor.py", "yeni"), ("kur.cmd", "yeni"),
                ("docs/logo.png", "yeni"), ("docs/tasinan2.md", "yeni"),
                ("skills/cakisan/SKILL.md", "yeniden-adlandir"), ("docs/silinecek.md", "yerel"))

    def _tur(self, core_karar: str) -> dict:
        self._muhur({"2-02": {"etiket": "v2", "durum": "atlandi", "neden": "ertelendi",
                              "zaman": self.T_MUHUR}})
        self._durum_kayitlari("2-02", ("core/00-temel.md",), self.T_KAYIT)
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertIsNotNone(self._kalem("2-02"), "kurgu: 2-02 plana dosyasız girmeli")
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        for yol, karar in self.KARARLAR:
            ek: list[str] = []
            if yol == "core/00-temel.md":
                karar = core_karar
                if karar == "ertelendi":
                    ek = ["--gerekce", "sonra"]
            r = self.f.calistir("isaretle", yol, "--karar", karar, *ek)
            self.assertEqual(r.returncode, 0, f"{yol}: {self.cikti(r)}")
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        return json.loads((self.f.durum_dizini() / "uygulanan.json")
                          .read_text(encoding="utf-8"))["kalemler"]

    def test_Z62_sahipte_yine_ertelenirse_devreden_kalem_ertelendi_muhurlenir(self):
        kal = self._tur("ertelendi")
        self.assertEqual((kal["3-02"]["durum"], kal["3-02"].get("neden")), ("atlandi", "ertelendi"))
        self.assertEqual((kal["2-02"]["durum"], kal["2-02"].get("neden")), ("atlandi", "ertelendi"),
                         "2-02'nin içeriği yine inmedi — is-yok sayılırsa bir daha önerilmez")

    def test_Z62_KONTROL_sahip_indirirse_devreden_kalem_is_yok(self):
        kal = self._tur("yeni")
        self.assertEqual(kal["3-02"]["durum"], "uygulandi")
        self.assertEqual((kal["2-02"]["durum"], kal["2-02"].get("neden")), ("atlandi", "is-yok"))


class Z62SecOnkosulKendiligindenTest(Z62Temel):
    """Z62 karar 3: yeniden önerilen (ertelenmiş) kaleme bağlı kalem seçilince `sec` DUR vermez;
    önkoşulu kendiliğinden seçer ve bunu stdout'a bir satırla söyler (kullanıcı ayrı komut
    çalıştırmaz). Kurgu: 3-02 → 3-05 bağı; 3-05 ertelendi.
    KONTROL: `--cikar 3-05` açık tercihtir ⇒ DUR. Z63 (v0.5.5): normal bekleyen önkoşul da artık
    kendiliğinden seçilir (eski KONTROL `..._normal_bekleyen_onkosul_kendiliginden_secilmez` bu
    yüzden tersine döndü); zincirde `--cikar` ile dışlanan önkoşul ise DUR."""

    def _bag_kur(self, bag_3_05: list[str]) -> None:
        yayinlar = json.loads(json.dumps(YAYINLAR))
        for kalem in yayinlar["yayinlar"][1]["kalemler"]:
            if kalem["id"] == "3-02":
                kalem["gerektirir"] = ["3-05"]
            if kalem["id"] == "3-05":
                kalem["gerektirir"] = bag_3_05
        self.f._yaz(self.f.public, {"guncelle/yayinlar.json":
                                    json.dumps(yayinlar, ensure_ascii=False, indent=1) + "\n"})
        self.git(self.f.public, "add", "-A")
        self.git(self.f.public, "commit", "-q", "-m", "3-02 -> 3-05 bag")
        self.git(self.f.tuketici, "fetch", "-q", "--tags", "origin")
        self._ertelendi_3_05()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)

    def _secim(self) -> list[str]:
        return json.loads((self.f.durum_dizini() / "secim.json").read_text(
            encoding="utf-8"))["kalemler"]

    def test_Z62_sec_yeniden_onerilen_onkosulu_kendiliginden_secer(self):
        self._bag_kur([])
        r = self.f.calistir("sec", "--kalem", "3-02")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("3-05", self._secim())
        satir = [s for s in r.stdout.splitlines() if "3-05" in s and "3-02" in s
                 and not s.startswith("Seçildi:")]
        self.assertEqual(len(satir), 1, r.stdout)
        self.assertIn("kendiliğinden", satir[0])

    def test_Z62_KONTROL_cikar_ile_dislanan_onkosul_yine_DUR(self):
        self._bag_kur([])
        r = self.f.calistir("sec", "--kalem", "3-02", "--cikar", "3-05")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("3-05", self.cikti(r))

    def test_Z63_zincirde_normal_bekleyen_onkosul_de_kendiliginden_secilir(self):
        """Z63 (v0.5.5) BİLİNÇLİ DEĞİŞİKLİK — eski adı
        `test_Z62_KONTROL_normal_bekleyen_onkosul_kendiliginden_secilmez` (eskiden DUR bekliyordu).
        3-02 → 3-05 (yeniden önerilen) → 3-01 (normal bekleyen): zincir sabit noktaya kadar
        izlenir; her halka için bir satır, yeniden önerilen halka kendi metniyle."""
        self._bag_kur(["3-01"])
        r = self.f.calistir("sec", "--kalem", "3-02")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        secim = self._secim()
        self.assertIn("3-05", secim)
        self.assertIn("3-01", secim)
        s305 = [s for s in r.stdout.splitlines() if s.startswith("3-02 kalemi 3-05")]
        s301 = [s for s in r.stdout.splitlines() if s.startswith("3-05 kalemi 3-01")]
        self.assertEqual((len(s305), len(s301)), (1, 1), r.stdout)
        self.assertIn("yeniden önerildi", s305[0])
        self.assertNotIn("ertelenmişti", s301[0], "normal bekleyen önkoşul ertelenmiş denmez")
        self.assertIn("kendiliğinden", s301[0])

    def test_Z63_KONTROL_zincirde_cikar_ile_dislanan_normal_onkosul_DUR(self):
        """3-05 kendiliğinden seçilir, ama onun bağı 3-01 `--cikar` ile açıkça dışlandı ⇒ DUR."""
        self._bag_kur(["3-01"])
        r = self.f.calistir("sec", "--kalem", "3-02", "--cikar", "3-01")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("3-01", self.cikti(r))


class Z62YenidenAdlandirmaHedefiTest(Z62Temel):
    """v0.5.5 bug gate (P1/P2, aynı kök): yeniden adlandırmanın HEDEF yolu `vaka_kayitlari`'na girmez
    (iş kaynağın kaydında, `yeni_yol`) ⇒ yalnız hedefi beyan eden kalem "işlemsiz" sanılıyordu.
    · P2 (v0.5.5'te yeni): ertelenmiş kalem Z62 düşürmesiyle sessizce `karsilanan` oluyordu —
      v0.5.4'te bağımlısı UYARI alıyordu, v0.5.5'te hiçbir şey; içerik diskte yok.
    · P1 (v0.5.4'te de var): taşıma ertelenince hedefi beyan eden kalem `is-yok` mühürleniyordu.
    Düzeltme: hedef, KAYNAĞIN kaydı üzerinden görülür — `devredilen` anahtarı kaynak yoldur (durum.json
    anahtarı), sahibi kaynağın sahibidir; paket de kaynağın sahibiyle birleşir.
    Kurgu: 3-04 `docs/tasinan2.md → docs/tasindi2.md` (V4R) taşımasının sahibi; 3-06 yalnız hedefi beyan
    eder (+ P2'de işlemsiz `LICENSE`, V3)."""

    KARARLAR = (("core/00-temel.md", "yeni"), ("scripts/doctor.py", "yeni"), ("kur.cmd", "yeni"),
                ("docs/logo.png", "yeni"), ("skills/cakisan/SKILL.md", "yeniden-adlandir"),
                ("docs/silinecek.md", "yerel"))

    def _yayin_3_06(self, dosyalar: list[str], bag_3_05: list[str] | None = None,
                    dosyalar_3_04: list[str] | None = None) -> None:
        yayinlar = json.loads(json.dumps(YAYINLAR))
        yayinlar["yayinlar"][1]["kalemler"].append(
            {"id": "3-06", "baslik": "tasindi2 duzeltmesi", "tur": "duzeltme", "kritik": False,
             "neden": "-", "dosyalar": dosyalar, "gerektirir": [], "test": []})
        for kalem in yayinlar["yayinlar"][1]["kalemler"]:
            if kalem["id"] == "3-05" and bag_3_05 is not None:
                kalem["gerektirir"] = bag_3_05
            if kalem["id"] == "3-04" and dosyalar_3_04 is not None:
                kalem["dosyalar"] = dosyalar_3_04
        self.f._yaz(self.f.public, {"guncelle/yayinlar.json":
                                    json.dumps(yayinlar, ensure_ascii=False, indent=1) + "\n"})
        self.git(self.f.public, "add", "-A")
        self.git(self.f.public, "commit", "-q", "-m", "3-06 tasima hedefi")
        self.git(self.f.tuketici, "fetch", "-q", "--tags", "origin")

    def _ertelendi_3_06(self) -> None:
        self._muhur({"3-06": {"etiket": "v3", "durum": "atlandi", "neden": "ertelendi",
                              "zaman": self.T_MUHUR}})

    # --- P2: Z62 düşürmesi taşıma hedefini "işlemsiz" saymaz ----------------------------------------
    def test_Z62_P2_tasima_hedefi_beyanli_ertelenmis_kalem_dusurulmez(self):
        self._yayin_3_06(["docs/tasindi2.md", "LICENSE"], bag_3_05=["3-06"])
        self._ertelendi_3_06()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        plan = self.f.plan()
        kalem = self._kalem("3-06")
        self.assertIsNotNone(kalem, "taşıma hedefi EYLEM'dir — ertelenmiş kalem plandan düşmemeli")
        self.assertTrue(kalem.get("yeniden_onerilen"))
        self.assertEqual(kalem["dosyalar"], [])
        self.assertEqual(kalem.get("devredilen"), {"docs/tasinan2.md": "3-04"},
                         "hedef, kaynağın kaydı/sahibi üzerinden görülmeli")
        self.assertEqual(kalem["paket"], self._kalem("3-04")["paket"],
                         "sahip seçilince devreden kalem de seçilmeli (kapanış nedeni ölçebilsin)")
        self.assertNotIn("3-06", plan["karsilanan"])
        r = self.f.calistir("sec", "--kalem", "3-05")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("3-06", json.loads((self.f.durum_dizini() / "secim.json")
                                         .read_text(encoding="utf-8"))["kalemler"],
                      "önkoşul 3-06 kendiliğinden seçilmeli (Z62) — sessizce karşılanmış DEĞİL")

    def test_Z62_P2_KONTROL_yalniz_islemsiz_beyanli_ertelenmis_kalem_yine_dusurulur(self):
        """Kontrol grubu: 3-06 yalnız işlemsiz `LICENSE` (V3) beyan ederse iş yoktur ⇒ Z62 kararı 4
        aynen: önerilmez, sessizce karşılanır (hedef eşlemesi bu dalı bozmamalı)."""
        self._yayin_3_06(["LICENSE"])
        self._ertelendi_3_06()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        plan = self.f.plan()
        self.assertIsNone(self._kalem("3-06"))
        self.assertIn("3-06", plan["karsilanan"])
        self.assertNotIn("3-06", plan["karsilanan_atlandi"])

    # --- P1: kapanışta hedefi beyan eden kalem taşıma inmediyse is-yok DEĞİL ------------------------
    def _p1_tur(self, tasinan2_karar: str) -> dict:
        self._yayin_3_06(["docs/tasindi2.md"])
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self._kalem("3-06").get("devredilen"), {"docs/tasinan2.md": "3-04"})
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        kararlar = self.KARARLAR + (("docs/tasinan2.md", tasinan2_karar),)
        for yol, karar in kararlar:
            ek = ["--gerekce", "sonra"] if karar == "ertelendi" else []
            r = self.f.calistir("isaretle", yol, "--karar", karar, *ek)
            self.assertEqual(r.returncode, 0, f"{yol}: {self.cikti(r)}")
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        return json.loads((self.f.durum_dizini() / "uygulanan.json")
                          .read_text(encoding="utf-8"))["kalemler"]

    def test_Z62_P1_tasima_ertelenirse_hedefi_beyan_eden_kalem_is_yok_DEGIL(self):
        kal = self._p1_tur("ertelendi")
        # Z61 (c): docs/tasinan2.md 3-04'ün KENDİ dosyası ve ertelendi ⇒ diğer dosyaları inse de 3-04
        # `atlandi` + `ertelendi` (eskiden `uygulandi`).
        self.assertEqual((kal["3-04"]["durum"], kal["3-04"].get("neden")), ("atlandi", "ertelendi"),
                         "kurgu: 3-04'ün diğer dosyaları indi, tasinan2.md ertelendi")
        self.assertFalse((self.f.tuketici / "docs/tasindi2.md").exists(), "kurgu: taşıma inmedi")
        self.assertEqual((kal["3-06"]["durum"], kal["3-06"].get("neden")), ("atlandi", "ertelendi"),
                         "3-06'nın içeriği inmedi — is-yok sayılırsa bağımlının UYARI'sı kaybolur")

    def test_Z62_P1_KONTROL_tasima_inerse_hedefi_beyan_eden_kalem_is_yok(self):
        kal = self._p1_tur("yeni")
        self.assertTrue((self.f.tuketici / "docs/tasindi2.md").exists(), "kurgu: taşıma indi")
        self.assertEqual((kal["3-06"]["durum"], kal["3-06"].get("neden")), ("atlandi", "is-yok"))

    # --- union-find: sahip YALNIZ kaynağı beyan eder (mini gate EKSİK — M3 mutantı yaşıyordu) ---------
    # Fikstürde 3-04 hem kaynağı hem hedefi beyan ettiği için paket birleşmesi hedef→kaynak
    # genişletmesi olmadan da (ortak `docs/tasindi2.md` beyanıyla) oluşuyordu.
    TASIMASIZ_3_04 = ["skills/silinen-skill/SKILL.md", "docs/silinecek.md", "docs/silinecek2.md",
                      "docs/tasinacak.md", "docs/tasindi.md"]

    def test_Z62_hedefi_beyan_eden_kalem_yalniz_kaynagi_beyan_eden_sahiple_ayni_pakette(self):
        self._yayin_3_06(["docs/tasindi2.md"], dosyalar_3_04=self.TASIMASIZ_3_04 + ["docs/tasinan2.md"])
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        kalem = self._kalem("3-06")
        self.assertIsNotNone(kalem)
        self.assertEqual(kalem.get("devredilen"), {"docs/tasinan2.md": "3-04"})
        self.assertEqual(kalem["paket"], self._kalem("3-04")["paket"],
                         "hedef→kaynak genişletmesi: ortak beyan yokken de sahiple aynı paket")

    # --- sahibi None olan devredilen yol (mini gate EKSİK — M6 mutantı yaşıyordu) -----------------------
    def test_Z62_kaynagi_beyansiz_tasimanin_hedefini_beyan_eden_kalem_ertelendi_is_yok_DEGIL(self):
        """Taşımanın KAYNAĞINI hiçbir kalem beyan etmiyor (beyansız EYLEM ⇒ taşıma uygulanmaz);
        3-06 yalnız HEDEFİ beyan ediyor ⇒ `devredilen {kaynak: None}`; içerik inmez ⇒ kapanış
        `atlandi/ertelendi` (sonraki turda yeniden önerilir), `is-yok` DEĞİL (fail-closed)."""
        self._yayin_3_06(["docs/tasindi2.md"], dosyalar_3_04=self.TASIMASIZ_3_04)
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        kalem = self._kalem("3-06")
        self.assertIsNotNone(kalem)
        self.assertEqual(kalem["dosyalar"], [])
        self.assertEqual(kalem.get("devredilen"), {"docs/tasinan2.md": None})
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        for yol, karar in self.KARARLAR:
            r = self.f.calistir("isaretle", yol, "--karar", karar)
            self.assertEqual(r.returncode, 0, f"{yol}: {self.cikti(r)}")
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        kal = json.loads((self.f.durum_dizini() / "uygulanan.json")
                         .read_text(encoding="utf-8"))["kalemler"]
        self.assertFalse((self.f.tuketici / "docs/tasindi2.md").exists(), "kurgu: taşıma inmedi")
        self.assertEqual((kal["3-06"]["durum"], kal["3-06"].get("neden")), ("atlandi", "ertelendi"))

    # --- `sec` NOT metni: sahip dışarıdayken kalemin kendi dosyası varsa `ertelendi` vaadi YOK ----------
    def _sec_not(self, dosyalar: list[str]) -> str:
        self._yayin_3_06(dosyalar)
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self._kalem("3-06").get("devredilen"), {"docs/tasinan2.md": "3-04"})
        r = self.f.calistir("sec", "--kalem", "3-06", "--cikar", "3-04")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        satir = [s for s in r.stdout.splitlines() if s.startswith("NOT: 3-06")]
        self.assertEqual(len(satir), 1, r.stdout)
        return satir[0]

    def test_Z62_P3_dosyali_kalemde_sec_NOT_ertelendi_vaadi_vermez(self):
        """3-06 kendi dosyası `kur.cmd` (3-05'ten devralır) + taşıma hedefi. Kapanış mührü kendi
        dosyası inerse `uygulandi` olur (`_atlandi_nedeni` yalnız uygulandi OLMAYAN kalemde çağrılır)
        ⇒ `sec` "`ertelendi` mühürlenir" diyemez."""
        not_ = self._sec_not(["docs/tasindi2.md", "kur.cmd"])
        self.assertTrue(self._kalem("3-06")["dosyalar"], "kurgu: 3-06'nın kendi dosyası olmalı")
        self.assertNotIn("ertelendi", not_)
        self.assertIn("3-04", not_)

    def test_Z62_P3_KONTROL_dosyasiz_kalemde_sec_NOT_ertelendi_der(self):
        not_ = self._sec_not(["docs/tasindi2.md"])
        self.assertEqual(self._kalem("3-06")["dosyalar"], [])
        self.assertIn("`ertelendi`", not_)


class Z62SahipCikarilincaTest(Z62Temel):
    """v0.5.5 bug gate P3 (LOW): ertelenmiş 2-02'nin tek yolu 3-02'ye devredildi; kullanıcı
    `sec --kalem 2-02 --cikar 3-02` der ⇒ yol bu turda HİÇ işlenmez. Eskiden kapanış 2-02'yi
    `neden: kabul` mühürlüyordu — Z62'ye göre `kabul` KAPALIDIR, kalem kalıcı kapanıyordu; oysa
    kullanıcı `--kabul` demedi. Doğrusu: iş sahipte hâlâ bekliyor ⇒ `ertelendi` (yeniden önerilir)."""

    def test_Z62_P3_sahip_cikarilinca_devreden_kalem_ertelendi_kalir_kabul_DEGIL(self):
        self._muhur({"2-02": {"etiket": "v2", "durum": "atlandi", "neden": "ertelendi",
                              "zaman": self.T_MUHUR}})
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self._kalem("2-02").get("devredilen"), {"core/00-temel.md": "3-02"})
        r = self.f.calistir("sec", "--kalem", "2-02", "--cikar", "3-02")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("3-02", r.stdout, "sec, devredilen yolun sahibinin dışlandığını söylemeli")
        self.f.calistir("uygula", "--otomatik")
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        kal = json.loads((self.f.durum_dizini() / "uygulanan.json")
                         .read_text(encoding="utf-8"))["kalemler"]
        self.assertNotIn("3-02", kal, "kurgu: sahip seçilmedi, mühürlenmemeli")
        self.assertEqual((kal["2-02"]["durum"], kal["2-02"].get("neden")), ("atlandi", "ertelendi"),
                         "kullanıcı --kabul demedi ⇒ kalem kalıcı KAPANMAMALI")
        # sonraki tur: 2-02 yine önerilir (Z62)
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        kalem = self._kalem("2-02")
        self.assertIsNotNone(kalem, "ertelendi mühürlü kalem sonraki turda yeniden önerilmeli")
        self.assertTrue(kalem.get("yeniden_onerilen"))


# =====================================================================================================
# 5. UYGULA (otomatik vakalar)
# =====================================================================================================
class UygulaTest(GuncelleTemel):
    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def test_otomatik_vakalar_yazilir_ve_dogrulanir(self):
        r = self.f.calistir("uygula", "--otomatik")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        d = self.f.durum()["dosyalar"]
        # V2 — yeni dosya
        self.assertTrue((self.f.tuketici / "scripts/sap_stamp.py").exists())
        self.assertEqual(d["scripts/sap_stamp.py"]["durum"], "dogrulandi")
        # V5 — geri getirildi + görünür log
        self.assertTrue((self.f.tuketici / "skills/silinen-skill/SKILL.md").exists())
        self.assertIn("GERİ GETİRİLDİ", self.cikti(r))
        # V1R — taşındı
        self.assertTrue((self.f.tuketici / "docs/tasindi.md").exists())
        self.assertFalse((self.f.tuketici / "docs/tasinacak.md").exists())

    def test_yargi_vakalarina_uygula_dokunmaz(self):
        self.f.calistir("uygula", "--otomatik")
        # V4c dosyası yerelde kalmalı
        self.assertIn("doctor YEREL", (self.f.tuketici / "scripts/doctor.py").read_text(encoding="utf-8"))
        # V7 dosyası kullanıcınınki kalmalı
        self.assertIn("KULLANICININ",
                      (self.f.tuketici / "skills/cakisan/SKILL.md").read_text(encoding="utf-8"))
        # V6d silinmemeli
        self.assertTrue((self.f.tuketici / "docs/silinecek.md").exists())

    def test_V6d_otomatik_kapanmaz(self):
        """Ad↔içerik uyumu: bu test YALNIZ V6d'yi ölçer (eski adı V6'yı da ölçtüğünü ima
        ediyordu; gövdede tek bir V6 assertion'ı yoktu)."""
        r = self.f.calistir("uygula", "--otomatik")
        # V6d otomatik yola HİÇ girmemeli: dosyanın korunması tek başına kanıt değildir
        # (otomatik yol denenip `git checkout` rastlantıyla patlasa da dosya yerinde kalır).
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("docs/silinecek.md", r.stderr, self.cikti(r))
        d = self.f.durum()["dosyalar"]
        self.assertEqual(d["docs/silinecek.md"]["vaka"], "V6d")
        self.assertEqual(d["docs/silinecek.md"]["durum"], "bekliyor", d["docs/silinecek.md"])
        self.assertNotIn("not_", d["docs/silinecek.md"], "otomatik yol denenmiş")
        self.assertNotIn(d["docs/silinecek.md"]["durum"], ("dogrulandi",),
                         "V6d otomatik kapanamaz — kullanıcıya bilgi vakasıdır")
        self.assertTrue((self.f.tuketici / "docs/silinecek.md").exists())

    def test_V6_otomatik_SILINIR_ve_geri_al_geri_getirir(self):
        """⛔ V6 dalı (`uygula --otomatik`'in SİLME yolu) hiçbir testte KOŞMUYORDU: gate'in M4
        mutasyonu (V6 dalına `AssertionError`) 30 testin hiçbirini kırmadı. Sebep:
        `senaryolari_uygula` tek silinen dosyayı yerelde de değiştirdiği için daima V6d
        çıkıyordu. `docs/silinecek2.md` bu dalı yürüten AYRI fixture dosyasıdır."""
        self.assertEqual(self.f.vakalar().get("docs/silinecek2.md"), "V6")
        r = self.f.calistir("uygula", "--otomatik")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "docs/silinecek2.md").exists(),
                         "V6 = template emekliye ayırdı, sende değişmemiş → otomatik silinir")
        self.assertIn("SİLİNDİ", self.cikti(r))
        d = self.f.durum()["dosyalar"]["docs/silinecek2.md"]
        self.assertEqual(d["vaka"], "V6")
        self.assertEqual(d["durum"], "dogrulandi")
        g = self.f.calistir("geri-al", "docs/silinecek2.md")
        self.assertEqual(g.returncode, 0, self.cikti(g))
        self.assertTrue((self.f.tuketici / "docs/silinecek2.md").exists(),
                        "geri-al silinen dosyayı geri getirmeli")

    def test_uygula_tekrari_VERILMIS_karari_dusurmez(self):
        """`uygula --otomatik` tekrarı, yargı vakalarına koşulsuz `durum="bekliyor"` yazıyordu:
        verilmiş bir karar `dogrulandi`/`atlandi`'dan düşüyor ve geriye ÇELİŞKİLİ bir kayıt
        kalıyordu (`durum=bekliyor` + `karar=yerel`)."""
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self.assertEqual(self.f.calistir("isaretle", "docs/silinecek.md",
                                         "--karar", "yerel").returncode, 0)
        self.assertEqual(self.f.calistir("isaretle", "core/00-temel.md", "--karar", "ertelendi",
                                         "--gerekce", "elle bakılacak").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        d = self.f.durum()["dosyalar"]
        self.assertEqual(d["docs/silinecek.md"]["durum"], "dogrulandi")
        self.assertEqual(d["docs/silinecek.md"]["karar"], "yerel")
        self.assertEqual(d["core/00-temel.md"]["durum"], "atlandi")
        self.assertEqual(d["core/00-temel.md"]["karar"], "ertelendi")

    def test_kontrol_grubu_karar_verilmemis_dosya_bekliyor_kalir(self):
        """Kural daraltma değil ezmeme: hiç karar verilmemiş yargı dosyası yine `bekliyor`."""
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self.assertEqual(self.f.durum()["dosyalar"]["docs/silinecek.md"]["durum"], "bekliyor")

    def test_secilmeyen_pakete_dokunmaz(self):
        # yeniden seç: yalnız 3-03 (kritik) paketi
        self.assertEqual(self.f.calistir("sec", "--kalem", "3-03").returncode, 0)
        self.f.calistir("uygula", "--otomatik")
        self.assertFalse((self.f.tuketici / "scripts/sap_stamp.py").exists())
        self.assertEqual((self.f.tuketici / "config/permissions.json")
                         .read_text(encoding="utf-8"), '{"deny": ["a", "b"]}\n')


class YenidenAdlandirmaCakismasiTest(GuncelleTemel):
    """TASARIM §4 +R son cümlesi: **'Yeni yolda zaten L varsa → V7'**.

    Kullanıcı, template'in taşıyacağı YENİ yola kendi dosyasını koymuşsa taşıma bir ad
    çakışmasıdır; motor sessizce üzerine YAZAMAZ (V1R.md:26-27 kartı da bunu söyler).
    """

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.f.yerel_degistir("docs/tasindi.md", "KULLANICININ 40 sayfalik notu\n")
        r = self.hazirla_ve_planla()
        self.assertEqual(r.returncode, 0, self.cikti(r))

    def test_hedefte_kullanici_dosyasi_varsa_vaka_V7(self):
        self.assertEqual(self.f.vakalar().get("docs/tasinacak.md"), "V7")

    def test_kontrol_grubu_hedef_bossa_vaka_V1R(self):
        """Aynı fixture, yalnız hedefteki kullanıcı dosyası yok → taşıma otomatiktir."""
        (self.f.tuketici / "docs/tasindi.md").unlink()
        self.assertEqual(self.f.calistir("plan").returncode, 0)
        self.assertEqual(self.f.vakalar().get("docs/tasinacak.md"), "V1R")

    def test_uygula_otomatik_hedefteki_kullanici_dosyasini_EZMEZ(self):
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        r = self.f.calistir("uygula", "--otomatik")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual((self.f.tuketici / "docs/tasindi.md").read_text(encoding="utf-8"),
                         "KULLANICININ 40 sayfalik notu\n",
                         "kullanıcının dosyası geri alınamaz biçimde ezildi")

    def test_V7_karari_yeniden_adlandir_kullanici_dosyasini_yerel_olarak_saklar(self):
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        r = self.f.calistir("isaretle", "docs/tasinacak.md", "--karar", "yeniden-adlandir")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("KULLANICININ",
                      (self.f.tuketici / "docs/tasindi.md.yerel").read_text(encoding="utf-8"))
        self.assertEqual((self.f.tuketici / "docs/tasindi.md").read_text(encoding="utf-8"),
                         "tasinan icerik\nA\nB\n")


class EksikYayinEtiketiTest(GuncelleTemel):
    """Bekleyen bir yayının etiketi klonda çözülemezse `_hedef_ref` SESSİZCE bir öncekine düşer:
    v3 kalemleri v2 içeriğiyle uygulanır ve `uygulanan.json`'a "uygulandi" yazılır ⇒ kalıcı kayıp.
    """

    def _hazirla_ve_etiketi_sil(self) -> None:
        self.senaryolari_uygula()
        self.assertEqual(self.f.calistir("hazirla").returncode, 0)
        # `hazirla` fetch --tags yapar; etiketi ONDAN SONRA sil (yoksa geri gelir)
        self.git(self.f.tuketici, "tag", "-d", "v3")

    def test_kontrol_grubu_etiket_yerindeyken_plan_0(self):
        self.senaryolari_uygula()
        self.assertEqual(self.f.calistir("hazirla").returncode, 0)
        self.assertEqual(self.f.calistir("plan").returncode, 0)

    def test_bekleyen_yayin_etiketi_cozulemezse_plan_durur(self):
        self._hazirla_ve_etiketi_sil()
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("v3", self.cikti(r))
        self.assertFalse((self.f.durum_dizini() / "plan.json").is_file(),
                         "eksik etiketle plan YAZILMAMALI — v3 kalemleri v2 içeriğiyle uygulanır")

    def test_gecmis_yeniden_yazildiysa_sifirla_onerilir(self):
        """TASARIM §11 force-push istisnası: bayrak varsa mesaj `-Sifirla` önerir."""
        veri = json.loads(json.dumps(YAYINLAR))
        veri["gecmis_yeniden_yazildi"] = True
        self.f._yaz(self.f.public, {"guncelle/yayinlar.json":
                                    json.dumps(veri, ensure_ascii=False, indent=1) + "\n"})
        self.git(self.f.public, "add", "-A")
        self.git(self.f.public, "commit", "-q", "-m", "gecmis yeniden yazildi")
        self.git(self.f.tuketici, "fetch", "-q", "--tags", "origin")
        self._hazirla_ve_etiketi_sil()
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("-Sifirla", self.cikti(r))


# =====================================================================================================
# 6. ÖNERİ / İŞARETLE
# =====================================================================================================
class OneriIsaretleTest(GuncelleTemel):
    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)

    def test_V4t_temiz_birlesme_cikis_0(self):
        # EK-3: adı V4t diyor → vakanın gerçekten V4t olduğunu da ÖLÇ (yoksa ad bir iddia,
        # gövde başka bir şey ölçüyor olabilir).
        self.assertEqual(self.f.vakalar().get("core/00-temel.md"), "V4t")
        r = self.f.calistir("oneri", "core/00-temel.md")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        o = (self.f.durum_dizini() / "oneri" / "core/00-temel.md").read_text(encoding="utf-8")
        self.assertIn("# Çekirdek v3", o, "bizim değişikliğimiz")
        self.assertIn("son yerel", o, "kullanıcının değişikliği")
        self.assertNotIn("<<<<<<<", o)

    def test_V4t_iki_fark_ayri_ayri_basilir(self):
        self.assertEqual(self.f.vakalar().get("core/00-temel.md"), "V4t")
        c = self.cikti(self.f.calistir("oneri", "core/00-temel.md"))
        self.assertIn("T→L", c)
        self.assertIn("T→Y", c)

    def test_V4c_cakisma_cikis_1_ve_isaretli_dosya(self):
        self.assertEqual(self.f.vakalar().get("scripts/doctor.py"), "V4c")
        r = self.f.calistir("oneri", "scripts/doctor.py")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        o = (self.f.durum_dizini() / "oneri" / "scripts/doctor.py").read_text(encoding="utf-8")
        self.assertIn("<<<<<<<", o)

    def test_esik_asilirsa_cikis_3_ve_elle_diff(self):
        """K6(a): >3 çakışma bloğu ya da yerel fark >%50 → birleştirme denenmez."""
        self.f.yerel_degistir("core/00-temel.md", "tamamen\nbaska\nbir\nicerik\nburada\n")
        self.assertEqual(self.f.calistir("plan").returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        r = self.f.calistir("oneri", "core/00-temel.md")
        self.assertEqual(r.returncode, 3, self.cikti(r))
        self.assertIn("V4c+ESIK", self.cikti(r))
        self.assertIn("birleştirme DENENMEDİ", self.cikti(r))
        self.assertTrue((self.f.durum_dizini() / "elle" / "core/00-temel.md.yerel.diff").exists())
        self.assertTrue((self.f.durum_dizini() / "elle" / "core/00-temel.md.yeni.diff").exists())

    def test_isaretle_birlesik_yazar_ve_geri_okuyup_dogrular(self):
        self.f.calistir("oneri", "core/00-temel.md")
        r = self.f.calistir("isaretle", "core/00-temel.md", "--karar", "birlesik")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(self.f.durum()["dosyalar"]["core/00-temel.md"]["durum"], "dogrulandi")
        disk = (self.f.tuketici / "core/00-temel.md").read_text(encoding="utf-8")
        self.assertIn("# Çekirdek v3", disk)
        self.assertIn("son yerel", disk)

    def test_isaretle_cakisma_isareti_kalirsa_cikis_1(self):
        """§5 V4c adım 5: script çakışma işareti kalmadığını doğrular."""
        self.f.calistir("oneri", "scripts/doctor.py")
        r = self.f.calistir("isaretle", "scripts/doctor.py", "--karar", "birlesik")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertIn("<<<<<<<", self.cikti(r))

    def test_isaretle_diff3_taban_bloku_kalirsa_cikis_1(self):
        """`git merge-file --diff3` DÖRT işaret üretir; dördüncüsü `|||||||  TABAN:`.

        Üçü silinip TABAN bloğu bırakılırsa tabanın ESKİ satırları sessizce birleşmiş içeriğe
        karışır ve motor dosyayı `dogrulandi` sayar. `V4c.md:39-40,52-54` kartı kullanıcıya
        "dördünü de sil, kalırsa FAIL" diye söz verir — söz kodda karşılanmalıdır.
        """
        self.f.calistir("oneri", "scripts/doctor.py")
        o = self.f.durum_dizini() / "oneri" / "scripts/doctor.py"
        metin = o.read_text(encoding="utf-8")
        self.assertIn("|||||||", metin, "fixture diff3 üretmeliydi (yoksa test anlamsız)")
        kirpik = "".join(s for s in metin.splitlines(keepends=True)
                         if not s.startswith(("<<<<<<<", "=======", ">>>>>>>")))
        self.assertIn("|||||||", kirpik, "kırpma dördüncü işareti BIRAKMALI")
        o.write_text(kirpik, encoding="utf-8")
        r = self.f.calistir("isaretle", "scripts/doctor.py", "--karar", "birlesik")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertIn("|||||||", self.cikti(r))
        self.assertNotEqual(self.f.durum()["dosyalar"]["scripts/doctor.py"]["durum"], "dogrulandi")

    def test_isaretle_yeni_ve_yerel_kararlari(self):
        r = self.f.calistir("isaretle", "docs/logo.png", "--karar", "yeni")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual((self.f.tuketici / "docs/logo.png").read_bytes(), b"\x00\x01PNG-v3\x00")
        r = self.f.calistir("isaretle", "docs/silinecek.md", "--karar", "yerel")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual((self.f.tuketici / "docs/silinecek.md").read_text(encoding="utf-8"),
                         "silinecek YEREL\n")

    def test_isaretle_yeniden_adlandir_kullanicinin_dosyasini_korur(self):
        r = self.f.calistir("isaretle", "skills/cakisan/SKILL.md", "--karar", "yeniden-adlandir")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("KULLANICININ", (self.f.tuketici / "skills/cakisan/SKILL.md.yerel")
                      .read_text(encoding="utf-8"))
        self.assertIn("template surumu", (self.f.tuketici / "skills/cakisan/SKILL.md")
                      .read_text(encoding="utf-8"))

    def test_isaretle_gecersiz_karar_cikis_2(self):
        r = self.f.calistir("isaretle", "core/00-temel.md", "--karar", "uydurma")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("geçersiz karar", self.cikti(r))

    def test_V7de_karar_yeni_REDDEDILIR(self):
        """§5 V7 kartı yalnız `yeniden-adlandir|yerel` tanımlar. `GECERLI_KARARLAR` her kararı
        her vakaya uyguladığı için `yeni`, kullanıcının YEDEKLENMEMİŞ dosyasını (izlenmeyen ⇒
        `guncelle-oncesi-*` etiketinde blob'u yok) geri alınamaz biçimde eziyordu."""
        r = self.f.calistir("isaretle", "skills/cakisan/SKILL.md", "--karar", "yeni")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("V7", self.cikti(r))
        self.assertIn("KULLANICININ", (self.f.tuketici / "skills/cakisan/SKILL.md")
                      .read_text(encoding="utf-8"))
        self.assertFalse((self.f.tuketici / "skills/cakisan/SKILL.md.yerel").exists())

    def test_kontrol_grubu_V7de_yeniden_adlandir_KABUL_EDILIR(self):
        """Aynı dosya, aynı yol — yalnız karar izinli. Matris gevşetme değil, daraltmadır."""
        r = self.f.calistir("isaretle", "skills/cakisan/SKILL.md", "--karar", "yeniden-adlandir")
        self.assertEqual(r.returncode, 0, self.cikti(r))

    def test_V6dde_karar_yeni_REDDEDILIR(self):
        """V6d = "template sildi, sende değişmiş → dokunma, bilgi ver" (§5). `yeni` anlamsız."""
        r = self.f.calistir("isaretle", "docs/silinecek.md", "--karar", "yeni")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("V6d", self.cikti(r))

    def test_hazirla_SONRASI_duzenleme_yikici_kararda_yerel_olarak_saklanir(self):
        """`hazirla` etiketi atıldıktan SONRA yapılan düzenlemenin etikette blob'u YOKTUR;
        `--karar yeni` onu yedeksiz ezerdi."""
        self.f.yerel_degistir("core/00-temel.md",
                              "CORE-ID: AXET-CORE-TEST\n# Çekirdek\nsatir1\nsatir2\nsatir3\n"
                              "satir4\nsatir5\nsatir6\nson yerel\nETIKETTEN SONRA EKLENDI\n")
        r = self.f.calistir("isaretle", "core/00-temel.md", "--karar", "yeni")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("ETIKETTEN SONRA EKLENDI", (self.f.tuketici / "core/00-temel.md.yerel")
                      .read_text(encoding="utf-8"))

    def test_kontrol_grubu_etiketli_icerikte_yerel_kopya_URETILMEZ(self):
        """Yedeği olan içerik için `.yerel` gürültüsü üretilmez — kural dar olmalı."""
        r = self.f.calistir("isaretle", "core/00-temel.md", "--karar", "yeni")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "core/00-temel.md.yerel").exists())

    def test_ertelendi_gerekce_ister(self):
        r = self.f.calistir("isaretle", "core/00-temel.md", "--karar", "ertelendi")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("GEREKÇE ister", self.cikti(r))
        r = self.f.calistir("isaretle", "core/00-temel.md", "--karar", "ertelendi",
                            "--gerekce", "elle bakılacak")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(self.f.durum()["dosyalar"]["core/00-temel.md"]["durum"], "atlandi")

    def test_crlf_dosyada_birlesme_satir_sonunu_bozmaz(self):
        """TASARIM §14 DOĞRULANMADI kalemi: `git merge-file` CRLF/LF karışık dosyada.
        `kur.cmd` deposunda LF, çalışma ağacında CRLF (`.gitattributes` eol=crlf)."""
        r = self.f.calistir("oneri", "kur.cmd")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(self.f.calistir("isaretle", "kur.cmd", "--karar", "birlesik").returncode,
                         0)
        ham = (self.f.tuketici / "kur.cmd").read_bytes()
        self.assertIn(b"rem yerelden", ham)
        self.assertIn(b"rem bizden", ham)
        self.assertEqual(ham.count(b"\r\n"), ham.count(b"\n"),
                         "çalışma ağacında HER satır sonu CRLF olmalı (eol=crlf); çıplak LF "
                         "kalırsa cmd.exe goto/etiket satırlarını yanlış okur")
        self.assertNotIn(b"\r\r\n", ham, "satır sonu ikizlenmesi (CR çoğaldı)")


# =====================================================================================================
# 7. ÖLÇÜM / BÜTÜNLÜK / GERİ AL / KAPANIŞ / DURUM
# =====================================================================================================
class AkisTemel(GuncelleTemel):
    """Akış fikstürü + yardımcılar — TEST İÇERMEZ (Z22-A, v0.5.5).

    Alt sınıflar (`AkisTest`, `KapanisYabanciStageTest`, `ButunlukMuhruTest`) bundan türer.
    Eskiden ikisi `AkisTest`'ten türüyordu ⇒ unittest AkisTest'in TÜM testlerini her birinde
    BİREBİR yeniden koşuyordu (setUp/yardımcı override yok ⇒ ek ölçüm yok, yalnız süre).
    ⛔ Buraya `test_*` metodu KOYMA: her alt sınıfta tekrar koşar.
    """

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def birlesik_isaretle(self, yol: str) -> None:
        """`oneri` + `isaretle --karar birlesik`: sonucu `Klon.yaz` ile YALNIZ çalışma ağacına
        yazar (stage ETMEZ) ⇒ kapanışın `git add`i için tek geçerli ölçüm çapası."""
        r = self.f.calistir("oneri", yol)
        self.assertIn(r.returncode, (0, 1), self.cikti(r))
        r = self.f.calistir("isaretle", yol, "--karar", "birlesik")
        self.assertEqual(r.returncode, 0, self.cikti(r))

    def _tum_yargilari_kapat(self, haric: str | None = None) -> None:
        for yol, karar in (("core/00-temel.md", "yeni"), ("scripts/doctor.py", "yeni"),
                           ("kur.cmd", "yeni"), ("docs/logo.png", "yeni"),
                           ("docs/tasinan2.md", "yeni"),
                           ("skills/cakisan/SKILL.md", "yeniden-adlandir"),
                           ("docs/silinecek.md", "yerel")):
            if yol == haric:
                continue
            r = self.f.calistir("isaretle", yol, "--karar", karar)
            self.assertEqual(r.returncode, 0, f"{yol}: {self.cikti(r)}")


class Z241KapanisInstallTest(AkisTemel):
    """Z241 (2026-12-15): `install-sonra-yeni-oturum` gerektiren dosya bu turda indiyse kapanış
    install.py'yi KENDİSİ koşar ve makinece okunur `YENİDEN BAŞLAT:` satırını basar.

    Ölçülen kusur (2026-11-17): akış tablosunun 15. adımı "önce install.py" diyordu, model yalnız
    "kapat-aç" dedi. Kontrol grubu: fixture'ın varsayılan akışında `config/permissions.json`
    yerelde yeniyle aynı (V4e, inmez) ⇒ gereksinim `yeni-oturum`, install KOŞMAZ.
    Gerçek motorun satırı izleyip izlemediği bu testte ÖLÇÜLMEZ (motor ölçümü bekliyor).
    """

    ISARET = "kapanis-install-bozuk.isaret"

    def setUp(self) -> None:
        GuncelleTemel.setUp(self)
        self.senaryolari_uygula()
        if self._config_inmeli():
            # permissions.json yerelde DEĞİŞMEMİŞ ⇒ V1 (iner) ⇒ install-sonra-yeni-oturum
            self.f.yerel_degistir("config/permissions.json", V1_AGAC["config/permissions.json"])
            # sahte install.py: işaret dosyası varsa çıkış 1 (özel adımda değil kapanışta bozulsun)
            self.f.yerel_degistir("scripts/install.py",
                                  "import sys, pathlib\nprint('install v1 calisti')\n"
                                  f"sys.exit(1 if pathlib.Path(r'{self.tmp / self.ISARET}').exists() else 0)\n")
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def _config_inmeli(self) -> bool:
        return not self._testMethodName.startswith("test_kontrol")

    def _kapanis(self) -> subprocess.CompletedProcess:
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat()
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        return self.f.calistir("kapanis")

    def _yb(self, r) -> str:
        satir = [s for s in r.stdout.splitlines() if s.startswith("YENİDEN BAŞLAT: ")]
        self.assertEqual(len(satir), 1, self.cikti(r))
        return satir[0]

    def test_install_gerektiren_dosya_indiyse_kapanis_install_kosar(self):
        self.assertEqual(self.f.vakalar().get("config/permissions.json"), "V1", "fixture kurgusu")
        r = self._kapanis()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertTrue(self._yb(r).startswith("YENİDEN BAŞLAT: yeni-oturum — install.py kapanışta "
                                               "koştu (çıkış 0)"), self.cikti(r))
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn("install.py (kapanışta motor koşturdu): çıkış 0 · install v1 calisti", rapor)

    def test_install_kapanista_bozulursa_komutla_bildirir(self):
        # özel adım da install.py'yi koşar ⇒ işaret yalnız kapanıştan hemen önce konur
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat()
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        (self.tmp / self.ISARET).write_text("x", encoding="utf-8")
        r = self.f.calistir("kapanis")
        yb = self._yb(r)
        self.assertTrue(yb.startswith("YENİDEN BAŞLAT: install-sonra-yeni-oturum — install.py "
                                      "kapanışta BAŞARISIZ (çıkış 1"), yb)
        self.assertIn("scripts", yb)
        self.assertIn("install.py\" — sonra aXet'i kapat-aç", yb)

    def test_F4_RAPOR_kapat_ac_bolumu_YENIDEN_BASLAT_satiriyla_ayni_olcutte(self):
        """Bağımsız inceleme F4: RAPOR.md "aXet'i kapat-aç" bölümü de yalnız bu turda inen dosyalardan."""
        r = self._kapanis()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn("## aXet'i kapat-aç\ngerekli — install-sonra-yeni-oturum", rapor)
        # inmeyen dosyanın sınıfı gerekçe olarak sayılmaz: plan permissions'ı indirdi, durum'dan düşür
        yol = self.f.durum_dizini() / "durum.json"
        dur = json.loads(yol.read_text(encoding="utf-8"))
        self.assertEqual(dur["dosyalar"]["config/permissions.json"]["durum"], "dogrulandi")
        dur["dosyalar"]["config/permissions.json"]["durum"] = "atlandi"
        yol.write_text(json.dumps(dur, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(self.f.plan()["yeniden_baslat"], "install-sonra-yeni-oturum",
                         "kontrol: planın tamamı hâlâ install ister")
        self.f.calistir("kapanis", "--kabul", "F4 testi: dosya atlandı sayıldı")
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertNotIn("gerekli — install-sonra-yeni-oturum", rapor)

    def test_kontrol_grubu_install_gerekmeyen_turda_install_kosmaz(self):
        self.assertNotIn("config/permissions.json", self.f.vakalar(), "fixture kurgusu (V4e)")
        r = self._kapanis()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(self._yb(r), "YENİDEN BAŞLAT: yeni-oturum — aXet'i kapat-aç")
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertNotIn("kapanışta motor koşturdu", rapor)


class P8ButunlukEkKontrolTest(AkisTemel):
    """P8: ek kontroller bütünlük turunda koşar, WARN'ları `butunluk.json` ve RAPOR.md'ye yazar ve çıkış
    kodunu DEĞİŞTİRMEZ (K3: engellemez). Fixture'da `memory/` yok ⇒ B1 ÖLÇÜLEMEDİ (temiz DEĞİL) görünmeli."""

    def setUp(self) -> None:
        GuncelleTemel.setUp(self)
        self.senaryolari_uygula()
        self.f.yerel_degistir("skills/ornek-skill/SKILL.md", V1_AGAC["skills/ornek-skill/SKILL.md"]
                              + "bkz. references/eksik.md ve [kirik](yok.md)\n")
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def test_ek_kontroller_WARN_yazar_engellemez_RAPORa_girer(self):
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat()
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        r = self.f.calistir("butunluk")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("[WARN] B2 skill metninin andığı dosyalar: 1 bulgu (engellemez)", r.stdout)
        self.assertIn("skills/ornek-skill/SKILL.md → yok.md yok", r.stdout)
        self.assertIn("[ÖLÇÜLEMEDİ] B1", r.stdout)
        kayit = json.loads((self.f.durum_dizini() / "butunluk.json").read_text(encoding="utf-8"))
        self.assertEqual([x["kod"] for x in kayit["ek_kontroller"]], ["B1", "B2", "B4"])
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn("## Ek kontroller (P8 — WARN, engellemez)", rapor)
        self.assertIn("references/eksik.md yok", rapor)


class VTBTasimaTest(AkisTemel):
    """Z66 ③: tabanı çözülemeyen (VTB) dosya yayında TAŞINIYORSA hedef yol kaybolmamalı.

    Ölçülen kusur (2026-09-23): `dosya_vakasi` taban None iken `else` dalında `hedef_yol = None`
    yapıyordu ⇒ VTB kaydında `yeni_yol` yok; hedef yol plan döngüsünde "yeniden adlandırma hedefi"
    olarak atlandığı için HİÇBİR kayıtta yok. `--karar yeni` "yeni sürümde yok" DUR'u veriyor,
    kullanıcının yeni içeriği alma yolu kalmıyordu (yalnız `yerel`/`ertelendi` ⇒ Z62 her tur
    yeniden önerir, kalıcı çıkmaz). Vaka VTB KALIR: otomatik birleştirme YASAK (§4).
    Kurgu: `docs/tasinacak.md → docs/tasindi.md` (3-04), `uygulanan.json` kaynağın tabanını klonda
    OLMAYAN bir etikete bağlar (`test_taban_bulunamazsa_VTB` ile aynı teknik); kullanıcı kaynağa
    kendi satırını eklemiş (tabansız gerçek vaka: kimin değişikliği olduğu bilinemez).
    """

    YEREL = "tasinan icerik\nA\nB\nyerel not\n"
    YENI = "tasinan icerik\nA\nB\n"

    def setUp(self) -> None:
        GuncelleTemel.setUp(self)
        self.senaryolari_uygula()
        self.f.yerel_degistir("docs/tasinacak.md", self.YEREL)
        self.assertEqual(self.f.calistir("hazirla").returncode, 0)
        (self.f.durum_dizini() / "uygulanan.json").write_text(json.dumps(
            {"surum": 1, "dosyalar": {"docs/tasinacak.md": "yok-boyle-etiket"}, "kalemler": {}},
            ensure_ascii=False), encoding="utf-8")
        self.plan_r = self.f.calistir("plan")
        self.assertEqual(self.plan_r.returncode, 0, self.cikti(self.plan_r))
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def _kayitlar(self, yol: str) -> list[dict]:
        return [d for k in self.f.plan()["kalemler"] for d in k["dosyalar"] if d["yol"] == yol]

    def test_VTB_tasima_plani_yeni_yolu_tasir(self):
        kayit = self._kayitlar("docs/tasinacak.md")
        self.assertEqual([(d["vaka"], d.get("yeni_yol")) for d in kayit],
                         [("VTB", "docs/tasindi.md")],
                         "VTB taşımasında hedef yol plandan düştü")
        self.assertEqual(self._kayitlar("docs/tasindi.md"), [],
                         "hedef yol ayrıca listelenmemeli (kaynağın `yeni_yol`u taşır)")
        self.assertRegex(self.plan_r.stdout, r"VTB\s+docs/tasinacak\.md → docs/tasindi\.md")
        # fikstürde başka beyansız yollar da var (docs/beyansiz.md …) ⇒ ölçüt taşımanın yollarıdır
        beyansiz = [s for s in self.plan_r.stdout.splitlines() if "beyansız EYLEM" in s]
        self.assertFalse([s for s in beyansiz if "tasin" in s], beyansiz)

    def test_VTB_tasimada_oneri_DUR_hedef_yolu_soyler(self):
        """`oneri` VTB'de yine DUR (taban uydurma yok) ama ajana yeni içeriğin YERİNİ söyler."""
        r = self.f.calistir("oneri", "docs/tasinacak.md")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("taban bilinmiyor (VTB)", r.stderr)
        self.assertIn("docs/tasindi.md", r.stderr)
        self.assertFalse((self.f.durum_dizini() / "oneri" / "docs/tasinacak.md").exists())

    def test_VTB_tasima_karar_yeni_hedefi_yazar_kaynagi_siler_kapanis_dogrular(self):
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        r = self.f.calistir("isaretle", "docs/tasinacak.md", "--karar", "yeni")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual((self.f.tuketici / "docs/tasindi.md").read_text(encoding="utf-8"),
                         self.YENI)
        self.assertFalse((self.f.tuketici / "docs/tasinacak.md").exists(),
                         "taşımanın kaynağı silinmeliydi")
        self.assertFalse((self.f.tuketici / "docs/tasinacak.md.yerel").exists(),
                         "kaynak etikette aynen duruyor — gereksiz `.yerel` üretilmemeli")
        kayit = self.f.durum()["dosyalar"]["docs/tasinacak.md"]
        self.assertEqual((kayit["durum"], kayit["karar"], kayit.get("hedef_yol")),
                         ("dogrulandi", "yeni", "docs/tasindi.md"))

        self._tum_yargilari_kapat()
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("[PASS] 3-04 docs/tasinacak.md VTB yeni", r.stdout)
        agac = self.git(self.f.tuketici, "ls-tree", "-r", "--name-only", "HEAD").stdout.split()
        self.assertIn("docs/tasindi.md", agac, "taşımanın hedefi kapanış commit'inde yok")
        self.assertNotIn("docs/tasinacak.md", agac, "taşımanın kaynağı commit'te duruyor")
        u = json.loads((self.f.durum_dizini() / "uygulanan.json").read_text(encoding="utf-8"))
        self.assertEqual(u["dosyalar"].get("docs/tasindi.md"), "v3",
                         "hedef yolun tabanı bu yayına mühürlenmeli")

    def test_VTB_tasima_karar_yeni_hazirla_sonrasi_kaynak_icerigi_yerel_olarak_saklanir(self):
        """v0.5.6: kaynak `_sil_korunarak` ile silinir — hazirla-sonrası düzenleme kaybolmaz.
        Kontrol grubu `test_VTB_tasima_karar_yeni_hedefi_yazar_...`: düzenleme yok ⇒ `.yerel` yok."""
        sonra = self.YEREL + "hazirla sonrasi satir\n"
        self.f.yerel_degistir("docs/tasinacak.md", sonra)
        r = self.f.calistir("isaretle", "docs/tasinacak.md", "--karar", "yeni")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "docs/tasinacak.md").exists())
        self.assertEqual((self.f.tuketici / "docs/tasinacak.md.yerel").read_text(encoding="utf-8"),
                         sonra, "hazirla-sonrası kaynak içeriği kayboldu")
        self.assertIn("docs/tasinacak.md.yerel", r.stdout)

    def test_kontrol_grubu_VTB_tasima_karar_yerel_kaynagi_korur(self):
        r = self.f.calistir("isaretle", "docs/tasinacak.md", "--karar", "yerel")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual((self.f.tuketici / "docs/tasinacak.md").read_text(encoding="utf-8"),
                         self.YEREL)
        self.assertFalse((self.f.tuketici / "docs/tasindi.md").exists(),
                         "`yerel` taşımayı reddeder — hedef yazılmamalı")
        kayit = self.f.durum()["dosyalar"]["docs/tasinacak.md"]
        self.assertEqual((kayit["durum"], kayit["karar"]), ("dogrulandi", "yerel"))

    def test_VTB_tasimada_tanimsiz_karar_hala_DUR(self):
        """Düzeltme izinli karar kümesini GENİŞLETMEZ (VTB: yerel|yeni|ertelendi)."""
        r = self.f.calistir("isaretle", "docs/tasinacak.md", "--karar", "yeniden-adlandir")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertTrue((self.f.tuketici / "docs/tasinacak.md").exists())

    def test_regresyon_tabanli_tasima_V4R_ayni_planda_degismez(self):
        """Kontrol grubu: tabanı çözülen taşıma (V4R) aynı planda eski davranışında."""
        kayit = self._kayitlar("docs/tasinan2.md")
        self.assertEqual([(d["vaka"], d.get("yeni_yol")) for d in kayit],
                         [("V4R", "docs/tasindi2.md")])

    def test_hedefte_kullanici_dosyasi_varsa_V7_oncelikli(self):
        """§4 +R: yeni yolda L varsa V7 — tabansız taşımada da VTB'den ÖNCE gelir."""
        self.f.yerel_degistir("docs/tasindi.md", "KULLANICININ notu\n")
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual([(d["vaka"], d.get("yeni_yol"))
                          for d in self._kayitlar("docs/tasinacak.md")],
                         [("V7", "docs/tasindi.md")])


class TasimaKaynagiYedekTest(GuncelleTemel):
    """Silinen yolun `hazirla`-SONRASI içeriği sessizce kaybolmamalı (v0.5.6).

    Ölçülen kusur (2026-09-23): taşımanın KAYNAĞI (`yol`) ve otomatik silmeler `_yedeksiz_mi`
    sorulmadan `k.sil` ile siliniyordu; yedek kontrolü yalnız ezilen HEDEF için vardı. Kaynak
    izlendiği için `guncelle-oncesi-*` etiketinde durur — ama yalnız `hazirla` ANINDAKİ hâli;
    sonraki düzenleme ne diskte, ne etikette, ne `.yerel` kopyada kalıyordu. V6/V1R'nin "L == T"
    koşulu PLAN anında ölçülür; plan → uygula arasındaki düzenlemeyi görmez.
    Kontrol grubu (`test_kontrol_*`): hazirla-sonrası değişiklik YOKSA silme bugünkü gibidir,
    `.yerel` üretilmez.
    """

    ISARET = "HAZIRLA-SONRASI-DUZENLEME-7f3a"

    def _kur(self, once_plan: dict[str, str] | None = None) -> None:
        """hazirla → (plan ÖNCESİ düzenlemeler) → plan → sec --hepsi."""
        self.senaryolari_uygula()
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        for yol, icerik in (once_plan or {}).items():
            self.f.yerel_degistir(yol, icerik)
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def _goreli(self, p) -> tuple[str, ...]:
        return p.relative_to(self.f.tuketici).parts

    def _isaretin_yerleri(self) -> list[str]:
        """İşaretin bulunduğu TÜM dosyalar (çalışma ağacı + `.axet-guncelleme`; `.git` hariç)."""
        return sorted("/".join(self._goreli(p)) for p in self.f.tuketici.rglob("*")
                      if p.is_file() and self._goreli(p)[0] != ".git"
                      and self.ISARET.encode() in p.read_bytes())

    def _yerel_kopyalar(self) -> list[str]:
        return sorted("/".join(self._goreli(p)) for p in self.f.tuketici.rglob("*.yerel*")
                      if self._goreli(p)[0] != ".git")

    # --- isaretle --karar yeni (V4R) -----------------------------------------------------------
    def test_V4R_karar_yeni_kaynagin_hazirla_sonrasi_icerigi_korunur(self):
        self._kur({"docs/tasinan2.md": f"ikinci tasinan\nX\nY\nZ yerelden\n{self.ISARET}\n"})
        self.assertEqual(self.f.vakalar().get("docs/tasinan2.md"), "V4R")
        r = self.f.calistir("isaretle", "docs/tasinan2.md", "--karar", "yeni")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "docs/tasinan2.md").exists(),
                         "taşıma tamamlanmalı: kaynak yolda dosya kalmamalı")
        self.assertEqual(self._isaretin_yerleri(), ["docs/tasinan2.md.yerel"],
                         "hazirla-sonrası kaynak içeriği geri alınamaz biçimde kayboldu")
        self.assertIn("docs/tasinan2.md.yerel", r.stdout)
        kayit = self.f.durum()["dosyalar"]["docs/tasinan2.md"]
        self.assertEqual((kayit["durum"], kayit["karar"]), ("dogrulandi", "yeni"))

    def test_kontrol_V4R_karar_yeni_degisiklik_yoksa_yerel_kopya_uretmez(self):
        self._kur()
        r = self.f.calistir("isaretle", "docs/tasinan2.md", "--karar", "yeni")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "docs/tasinan2.md").exists())
        self.assertEqual((self.f.tuketici / "docs/tasindi2.md").read_text(encoding="utf-8"),
                         "ikinci tasinan\nX bizden\nY\nZ\n")
        self.assertEqual(self._yerel_kopyalar(), [],
                         "içerik geri dönüş etiketinde duruyor — gereksiz `.yerel` üretilmemeli")
        kayit = self.f.durum()["dosyalar"]["docs/tasinan2.md"]
        self.assertEqual((kayit["durum"], kayit["karar"]), ("dogrulandi", "yeni"))

    # --- isaretle --karar birlesik (V4R) -------------------------------------------------------
    def test_V4R_karar_birlesik_oneri_sonrasi_kaynak_icerigi_korunur(self):
        self._kur()
        r = self.f.calistir("oneri", "docs/tasinan2.md")
        self.assertIn(r.returncode, (0, 1), self.cikti(r))
        self.f.yerel_degistir("docs/tasinan2.md",
                              f"ikinci tasinan\nX\nY\nZ yerelden\n{self.ISARET}\n")
        r = self.f.calistir("isaretle", "docs/tasinan2.md", "--karar", "birlesik")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "docs/tasinan2.md").exists())
        self.assertEqual(self._isaretin_yerleri(), ["docs/tasinan2.md.yerel"])

    # --- uygula --otomatik V1R / V6 ------------------------------------------------------------
    def test_uygula_V1R_plan_sonrasi_kaynak_icerigi_korunur(self):
        self._kur()
        self.assertEqual(self.f.vakalar().get("docs/tasinacak.md"), "V1R")
        self.f.yerel_degistir("docs/tasinacak.md", f"tasinan icerik\nA\nB\n{self.ISARET}\n")
        r = self.f.calistir("uygula", "--otomatik")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "docs/tasinacak.md").exists())
        self.assertEqual(self._isaretin_yerleri(), ["docs/tasinacak.md.yerel"])
        self.assertIn("docs/tasinacak.md.yerel", r.stdout)

    def test_uygula_V6_plan_sonrasi_icerik_korunur(self):
        self._kur()
        self.assertEqual(self.f.vakalar().get("docs/silinecek2.md"), "V6")
        self.f.yerel_degistir("docs/silinecek2.md", f"{self.ISARET}\n")
        r = self.f.calistir("uygula", "--otomatik")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "docs/silinecek2.md").exists())
        self.assertEqual(self._isaretin_yerleri(), ["docs/silinecek2.md.yerel"])

    def test_kontrol_uygula_otomatik_degisiklik_yoksa_yerel_kopya_uretmez(self):
        self._kur()
        r = self.f.calistir("uygula", "--otomatik")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "docs/tasinacak.md").exists())
        self.assertFalse((self.f.tuketici / "docs/silinecek2.md").exists())
        self.assertEqual(self._yerel_kopyalar(), [])

    # --- isaretle --karar yeniden-adlandir (V7, yol ≠ hedef) -----------------------------------
    def test_V7_yeniden_adlandir_kaynagin_hazirla_sonrasi_icerigi_korunur(self):
        self.f.yerel_degistir("docs/tasindi.md", "KULLANICININ notu\n")
        self._kur()
        self.assertEqual(self.f.vakalar().get("docs/tasinacak.md"), "V7")
        self.f.yerel_degistir("docs/tasinacak.md", f"tasinan icerik\nA\nB\n{self.ISARET}\n")
        r = self.f.calistir("isaretle", "docs/tasinacak.md", "--karar", "yeniden-adlandir")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "docs/tasinacak.md").exists())
        self.assertEqual(self._isaretin_yerleri(), ["docs/tasinacak.md.yerel"])
        self.assertIn("KULLANICININ",
                      (self.f.tuketici / "docs/tasindi.md.yerel").read_text(encoding="utf-8"))

    # --- geri-al: tabanda olmayan yol ----------------------------------------------------------
    def test_geri_al_hepsi_izlenmeyen_kullanici_dosyasini_silmez(self):
        """V7 `skills/cakisan/SKILL.md` kullanıcının İZLENMEYEN dosyası: etikette blob'u yok."""
        self._kur()
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        r = self.f.calistir("geri-al", "--hepsi")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        yerler = [p for p in ("skills/cakisan/SKILL.md", "skills/cakisan/SKILL.md.yerel")
                  if (self.f.tuketici / p).is_file()
                  and "KULLANICININ" in (self.f.tuketici / p).read_text(encoding="utf-8")]
        self.assertTrue(yerler, "geri-al kullanıcının yedeksiz dosyasını sildi")

    def test_kontrol_geri_al_motorun_yazdigi_yeni_dosyayi_yerel_birakmadan_siler(self):
        self._kur()
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        r = self.f.calistir("geri-al", "scripts/sap_stamp.py")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "scripts/sap_stamp.py").exists())
        self.assertEqual(self._yerel_kopyalar(), [])


class AkisTestTaban(AkisTemel):
    # --- Z82: geri-al, uygula SONRASI elle yapılan düzenlemeyi yedeksiz ezmez ------------------
    def _yerel_yedekler(self) -> list[str]:
        return sorted(p.relative_to(self.f.tuketici).as_posix()
                      for p in self.f.tuketici.rglob("*.yerel*")
                      if ".git" not in p.relative_to(self.f.tuketici).parts)

    # --- Z58 bug gate (v0.5.4, MEDIUM, ölçüldü): `is-yok` yalnız DEVREDİLEN dosya gerçekten indiyse --
    # Plan her yolu onu beyan eden EN SON kaleme bağlar ⇒ 2-01'in tek dosyası (doctor.py) 3-01'e geçer,
    # 2-01'in `dosyalar`'ı boş kalır. Eski `_atlandi_nedeni` "dosyasız ⇒ is-yok" diyordu: 3-01'de
    # doctor.py ERTELENSE bile 2-01 `is-yok` mühürleniyor, içeriği diske inmiyor ve 2-01'e bağlı
    # kalemin sonraki turdaki UYARI'sı sessizce kayboluyordu (Z58 öncesi UYARI veriyordu ⇒ gerileme).
    # Kontrol grubu: `test_Z58_kapanis_atlandi_kaleme_neden_yazar_ertelendi_ve_is_yok` — orada
    # doctor.py İNER (3-01 uygulandi) ve 2-01 `is-yok` KALIR.
    def _kapanis_doctor_ertelendi(self) -> dict:
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        kararlar = {"core/00-temel.md": "yeni", "docs/tasinan2.md": "yeni", "kur.cmd": "yeni",
                    "docs/logo.png": "yeni", "skills/cakisan/SKILL.md": "yeniden-adlandir",
                    "docs/silinecek.md": "yerel"}
        for yol, kr in kararlar.items():
            r = self.f.calistir("isaretle", yol, "--karar", kr)
            self.assertEqual(r.returncode, 0, self.cikti(r))
        r = self.f.calistir("isaretle", "scripts/doctor.py", "--karar", "ertelendi",
                            "--gerekce", "sonra")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        return json.loads((self.f.durum_dizini() / "uygulanan.json")
                          .read_text(encoding="utf-8"))


class AkisTest(AkisTestTaban):
    """Z158: `AkisTestTaban` testlerinin 1/3 dilimi (CI parça dengesi; yardımcılar ve hazırlık tabanda)."""

    def test_olc_once_TEST_KOSMAZ_olculmedi_kaydeder(self):
        """Z162: yargı vakalı fixture'da CI tabanı yok ⇒ önce-ölçüm test KOŞMAZ, 'ölçülmedi' yazar."""
        r = self.f.calistir("olc", "--asama", "once")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        veri = json.loads((self.f.durum_dizini() / "olcum-once.json").read_text(encoding="utf-8"))
        self.assertEqual(veri.get("kaynak"), "olculmedi", veri)
        self.assertEqual(veri["testler"], [])
        self.assertIn("[ÖLÇÜLMEDİ]", self.cikti(r))

    def test_geri_al_hepsi_yerel_degisikligi_korur(self):
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        r = self.f.calistir("geri-al", "--hepsi")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual((self.f.tuketici / "LICENSE").read_text(encoding="utf-8"), "MIT yerel\n")
        self.assertIn("doctor YEREL",
                      (self.f.tuketici / "scripts/doctor.py").read_text(encoding="utf-8"))

    def test_durum_tablo_basar(self):
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        r = self.f.calistir("durum")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("scripts/sap_stamp.py", self.cikti(r))
        self.assertIn("dogrulandi", self.cikti(r))

    def test_kapanis_kabul_ile_cikis_3_ve_gerekce_raporda(self):
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        r = self.f.calistir("kapanis", "--kabul", "bilerek yarım bırakıldı")
        self.assertEqual(r.returncode, 3, self.cikti(r))
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn("bilerek yarım bırakıldı", rapor)

    def test_kapanis_tamamlanmis_akista_0_ve_uygulanan_json_guncellenir(self):
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat()
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        u = json.loads((self.f.durum_dizini() / "uygulanan.json").read_text(encoding="utf-8"))
        self.assertEqual(u["dosyalar"]["scripts/sap_stamp.py"], "v3")
        self.assertIn("3-01", u["kalemler"])
        # kapanış commit'i atıldı
        son = self.git(self.f.tuketici, "log", "-1", "--format=%s").stdout
        self.assertTrue(son.startswith("guncelle:"), son)

    def test_Z58_plan_devredilen_yolu_ve_sahibini_kaydeder(self):
        plan_k = {k["id"]: k for k in self.f.plan()["kalemler"]}
        self.assertEqual(plan_k["2-01"]["dosyalar"], [], "kurgu: 2-01'in dosyası sonraki kaleme geçmeli")
        self.assertEqual(plan_k["2-01"].get("devredilen"), {"scripts/doctor.py": "3-01"})
        self.assertEqual(plan_k["3-01"].get("devredilen"), {}, "sahip kalemin devrettiği yol yok")

    def test_kapanis_kullanicinin_izlenmeyen_dosyalarini_COMMITLEMEZ(self):
        """§1/§2a kapsam ihlali: `kapanis`'in `git add -A`'sı kullanıcının izlenmeyen
        dosyalarını klona commit'liyordu. Yan etki: `kullanici_dosya_sayisi()` `--others
        --exclude-standard` kullandığı için ilk kapanıştan sonra VKD sayacı 0'a düşüyordu."""
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self.birlesik_isaretle("core/00-temel.md")
        self._tum_yargilari_kapat(haric="core/00-temel.md")
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))

        izlenen = self.git(self.f.tuketici, "ls-files", "--", "kendi-notum.md").stdout.strip()
        self.assertEqual(izlenen, "", "kullanıcının kendi dosyası klona COMMIT EDİLDİ (§2a)")
        izlenmeyen = self.git(self.f.tuketici, "ls-files", "--others",
                              "--exclude-standard").stdout.split()
        self.assertIn("kendi-notum.md", izlenmeyen,
                      "VKD sayacının okuduğu küme boşaldı — sayaç bir daha hiç saymaz")
        # yine de plandaki dosyalar commit'lendi (kural daraltma, iptal DEĞİL)
        # ⛔ VAKUM KANIT onarımı: eski hâl `scripts/sap_stamp.py`yi arıyordu; o yolu kapanışın
        # `git add`i DEĞİL, `uygula`nın `checkout_yol`u (`git checkout ref -- <yol>`) stage'ler
        # ⇒ `git add` `fatal` ile tamamen düşmüşken bile assertion GEÇİYORDU (ölçüldü).
        # `--karar birlesik` sonucu `Klon.yaz` ile YALNIZ çalışma ağacına yazılır; onu commit'e
        # sokabilen TEK şey kapanışın `git add`idir ⇒ ölçüm çapası odur.
        dosyalar = self.git(self.f.tuketici, "show", "--name-only", "--format=", "HEAD").stdout
        self.assertIn("core/00-temel.md", dosyalar,
                      "`git add` ile stage'lenebilen TEK yol commit'e girmedi")
        # ve `git add`in ÇIKIŞI ayrıca ölçülür — dolaylı kanıt yetmez
        self.assertNotIn("`git add` başarısız", self.cikti(r))
        self.assertNotIn("did not match any files", self.cikti(r))

    def test_kapanis_ozel_adim_kosmamissa_1(self):
        """config/permissions.json sınıfının özel adımı (install.py) koşmadan kapanmaz."""
        # permissions.json'u V4e'den çıkar: yerelde tabana döndür → V1 olur, özel adım gerekir
        self.f.yerel_degistir("config/permissions.json", '{"deny": ["a"]}\n')
        self.assertEqual(self.f.calistir("plan").returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        # ⛔ VAKUM ASSERTION onarımı: "özel adım" dizgesi raporun/çıktının başka yerlerinde de
        # geçiyordu ⇒ ölçüt `EKSİK:` satırının kendisidir.
        eksikler = [x for x in self.cikti(r).splitlines() if x.startswith("EKSİK:")]
        self.assertTrue(any("özel adım koşmadı" in x for x in eksikler), eksikler)

    def test_kapanis_git_add_BASARISIZSA_eksik_olur_ve_1_doner(self):
        """⛔ BLOCKER-2: `git add` başarısızlığı SESSİZ `UYARI:` idi ⇒ `kapanis` 0 dönüyor,
        `uygulanan.json` mühürleniyor, RAPOR.md "KAPANMADI" demiyordu.

        Başarısızlık burada BAŞKA bir yolla zorlanır (düzeltilen kusurla değil): V7 kararı
        `yeniden-adlandir` template dosyasını `skills/cakisan/SKILL.md`'ye yazar (git checkout
        ile ⇒ STAGE'li); test onu `git rm --cached` ile İZLENMEYEN yapıp `.gitignore`a ekler ⇒
        `git add -- <yol>` `rc=1` + "ignored by one of your .gitignore files" verir.
        (Eskiden `yerel` kararı kullanılıyordu: dosya doğal olarak izlenmeyendi. M-6'dan beri
        `yerel` + izlenmeyen dosya kapanışa hiç girmez — bkz.
        test_V7_yerel_izlenmeyen_dosya_kapanis_commitine_GIRMEZ.)
        Ek (P2 kurulum-sonrası ⓐ): başarısızlıktan sonra index'te kapanışın yarım bıraktığı stage
        (`Klon.sil()` silmeleri) KALMAZ.
        """
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat(haric="skills/cakisan/SKILL.md")
        r = self.f.calistir("isaretle", "skills/cakisan/SKILL.md", "--karar", "yeniden-adlandir")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)

        self.git(self.f.tuketici, "rm", "-q", "--cached", "--", "skills/cakisan/SKILL.md")
        # kontrol grubu: yol gerçekten İZLENMİYOR (yoksa .gitignore `git add`i etkilemez)
        self.assertEqual(self.git(self.f.tuketici, "ls-files", "--",
                                  "skills/cakisan/SKILL.md").stdout.strip(), "")
        # kontrol grubu: V6 silmesi kapanıştan ÖNCE stage'li (yoksa aşağıdaki "index temiz" vakum)
        self.assertIn("docs/silinecek2.md",
                      self.git(self.f.tuketici, "diff", "--cached", "--name-only").stdout)
        gi = self.f.tuketici / ".gitignore"
        gi.write_text(gi.read_text(encoding="utf-8") + "/skills/cakisan/\n", encoding="utf-8")

        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        eksikler = [x for x in self.cikti(r).splitlines() if x.startswith("EKSİK:")]
        # ⚠ SEBEP de ölçülür: aksi hâlde test, düzeltilen ESKİ kusur yüzünden de geçerdi
        self.assertTrue(any("`git add` başarısız" in x
                            and "ignored by one of your .gitignore files" in x
                            and "skills/cakisan" in x for x in eksikler), eksikler)
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn("KAPANMADI", rapor)
        self.assertIn("`git add` başarısız", rapor)
        # mühür BASILMAMALI — "uygulandı" yalanı `komut_plan`da kalemi kalıcı olarak düşürür
        self.assertFalse((self.f.durum_dizini() / "uygulanan.json").exists(),
                         "git add patladığı hâlde uygulanan.json mühürlendi")
        # ⓐ index plandaki yollar için HEAD'e geri alındı — yarım stage (V6 silmesi) KALMADI
        self.assertIn("index'i HEAD'e geri alındı", self.cikti(r))
        stage = self.git(self.f.tuketici, "diff", "--cached", "--name-only").stdout.strip()
        self.assertEqual(stage, "", f"başarısız kapanıştan sonra index'te yarım stage kaldı: {stage}")
        # çalışma ağacı ise DEĞİŞMEDİ: silinen dosya diskte yok, yeniden-adlandırılan duruyor
        self.assertFalse((self.f.tuketici / "docs/silinecek2.md").exists())
        self.assertTrue((self.f.tuketici / "skills/cakisan/SKILL.md").exists())

    def test_V4R_birlesik_sonra_yerel_yarim_tasima_uretmez(self):
        """Bug gate 2026-09-19 üçüncü tur (ölçüldü): aynı sınıf `yerel` kararında — süzgeç `yerel` için
        yeni yolu da koruyordu; taşıma motor tarafından yapılmışken bu HEAD'de iki yolu da yok ediyordu."""
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self.birlesik_isaretle("docs/tasinan2.md")
        self._tum_yargilari_kapat(haric="docs/tasinan2.md")
        r = self.f.calistir("isaretle", "docs/tasinan2.md", "--karar", "yerel")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        # kontrol grubu: taşıma gerçekten olmuş (eski yol diskte yok, yeni yol izlenmiyor)
        self.assertFalse((self.f.tuketici / "docs/tasinan2.md").exists())
        self.assertEqual(self.git(self.f.tuketici, "ls-files", "--", "docs/tasindi2.md").stdout.strip(), "")
        self.ozel_adimlari_kostur()
        self.f.calistir("olc", "--asama", "sonra")
        self.f.calistir("butunluk")
        r = self.f.calistir("kapanis")
        agac = self.git(self.f.tuketici, "ls-tree", "-r", "--name-only", "HEAD").stdout.split()
        self.assertTrue("docs/tasindi2.md" in agac or "docs/tasinan2.md" in agac,
                        f"yarım taşıma: iki yol da HEAD'de yok\n{self.cikti(r)}")


class AkisTest2(AkisTestTaban):
    """Z158: `AkisTestTaban` testlerinin 2/3 dilimi (CI parça dengesi; yardımcılar ve hazırlık tabanda)."""

    def test_olc_gecersiz_asama_cikis_2(self):
        self.assertEqual(self.f.calistir("olc", "--asama", "ortada").returncode, 2)

    def test_Z82_geri_al_uygula_sonrasi_elle_duzenlemeyi_yerel_olarak_saklar(self):
        """Etikette blob'u olan yol `git checkout <etiket> --` ile geri yazılır; uygula'dan SONRA
        yapılan düzenlemenin hiçbir yerde kopyası yoktur (ne etikette ne yeni ref'te)."""
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        (self.f.tuketici / "LICENSE").write_text("MIT elle duzenlendi\n", encoding="utf-8")
        r = self.f.calistir("geri-al", "LICENSE")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual((self.f.tuketici / "LICENSE").read_text(encoding="utf-8"), "MIT yerel\n",
                         "geri-al etiketteki hâli geri yazmalı (davranış değişmez)")
        yedekler = self._yerel_yedekler()
        self.assertEqual(yedekler, ["LICENSE.yerel"], self.cikti(r))
        self.assertEqual((self.f.tuketici / "LICENSE.yerel").read_text(encoding="utf-8"),
                         "MIT elle duzenlendi\n", "elle düzenleme geri alınamaz biçimde ezildi")
        self.assertIn("Yedeksiz yerel içerik saklandı: LICENSE.yerel", self.cikti(r))

    # --- §12a KAPANIŞ MUTASYONLARI -------------------------------------------------------------
    def test_kapanis_bekleyen_dosya_varsa_1(self):
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertIn("KAPANMADI", (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8"))

    def test_ozel_adim_kosar_ve_duruma_yazilir(self):
        self.ozel_adimlari_kostur()
        ozel = self.f.durum()["ozel_adimlar"]
        self.assertTrue(ozel)
        self.assertTrue(all(v["durum"] in ("kostu", "manuel") for v in ozel.values()), ozel)

    def test_Z58_kapanis_atlandi_kaleme_neden_yazar_ertelendi_ve_is_yok(self):
        """Z58: 3-05'in üç dosyası da ertelendi ⇒ `neden: ertelendi`. 2-01/2-02'nin dosyaları
        (doctor.py, 00-temel.md) v3'ün 3-01/3-02'sinde yeniden beyan edildiği için plan onları
        SONRAKİ kaleme bağlar (komut_plan adım 3) ⇒ plandaki `dosyalar` boş ⇒ `neden: is-yok`.
        Uygulanmış kalem `neden` taşımaz."""
        plan_k = {k["id"]: k for k in self.f.plan()["kalemler"]}
        self.assertEqual(plan_k["2-01"]["dosyalar"], [], "kurgu: 2-01'in dosyası sonraki kaleme geçmeli")
        self.assertEqual(plan_k["2-02"]["dosyalar"], [], "kurgu: 2-02'nin dosyası sonraki kaleme geçmeli")
        self.assertEqual(sorted(d["yol"] for d in plan_k["3-05"]["dosyalar"]),
                         ["docs/logo.png", "kur.cmd", "skills/cakisan/SKILL.md"])
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        ertelenen = ("docs/logo.png", "kur.cmd", "skills/cakisan/SKILL.md")
        for yol in ("core/00-temel.md", "scripts/doctor.py", "docs/tasinan2.md"):
            self.assertEqual(self.f.calistir("isaretle", yol, "--karar", "yeni").returncode, 0)
        self.assertEqual(self.f.calistir("isaretle", "docs/silinecek.md", "--karar", "yerel").returncode, 0)
        for yol in ertelenen:
            r = self.f.calistir("isaretle", yol, "--karar", "ertelendi", "--gerekce", "sonra")
            self.assertEqual(r.returncode, 0, self.cikti(r))
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        u = json.loads((self.f.durum_dizini() / "uygulanan.json").read_text(encoding="utf-8"))
        kal = u["kalemler"]
        self.assertEqual((kal["3-05"]["durum"], kal["3-05"].get("neden")), ("atlandi", "ertelendi"))
        self.assertEqual((kal["2-01"]["durum"], kal["2-01"].get("neden")), ("atlandi", "is-yok"))
        self.assertEqual((kal["2-02"]["durum"], kal["2-02"].get("neden")), ("atlandi", "is-yok"))
        self.assertEqual(kal["3-01"]["durum"], "uygulandi")
        self.assertNotIn("neden", kal["3-01"], "uygulanmış kalem neden taşımaz")

    def test_Z58_kapanis_sahip_kalemde_dosya_ertelendiyse_devreden_kalem_is_yok_DEGIL(self):
        u = self._kapanis_doctor_ertelendi()
        kal = u["kalemler"]
        # Z61 (c): doctor.py 3-01'in KENDİ dosyası ve ertelendi ⇒ sap_stamp.py inse de 3-01 `atlandi`
        # + `ertelendi` (eskiden `uygulandi`; ertelenen dosya bir daha önerilmiyordu).
        self.assertEqual((kal["3-01"]["durum"], kal["3-01"].get("neden")), ("atlandi", "ertelendi"),
                         "kurgu: 3-01'in sap_stamp.py'si indi, doctor.py'si ertelendi")
        self.assertEqual(u["dosyalar"].get("scripts/sap_stamp.py"), "v3", "inen dosyanın tabanı yazılır")
        self.assertNotIn("scripts/doctor.py", u["dosyalar"], "kurgu: doctor.py diske İNMEDİ")
        self.assertEqual((kal["2-01"]["durum"], kal["2-01"].get("neden")), ("atlandi", "ertelendi"),
                         "2-01'in içeriği inmedi — is-yok sayılırsa bağımlının UYARI'sı kaybolur")

    def test_kapanis_butunluk_kosmamissa_1(self):
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat()
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        # ⛔ VAKUM ASSERTION onarımı: RAPOR.md "## Bütünlük turu" başlığını HER koşulda basar
        # ⇒ `assertIn("bütünlük", ...)` ihlal YOKKEN de geçiyordu. Ölçüt `EKSİK:` satırıdır.
        eksikler = [x for x in self.cikti(r).splitlines() if x.startswith("EKSİK:")]
        self.assertTrue(any("bütünlük turu koşmadı" in x for x in eksikler), eksikler)

    def test_kapanis_TEK_eksik_dosya_icin_bile_1(self):
        """⛔ VAKUM ASSERTION onarımı (gate mutasyonu M1): `kapanis`'in atlanamazlık kuralı
        tamamen kaldırıldığında `AkisTest` 15/15 YEŞİL kalıyordu.

        Sebep: var olan test `uygula` sonrası kapanış çağırıyordu ve o noktada `eksikler` zaten
        "bütünlük turu koşmadı" ile DOLUYDU ⇒ beklenen hata, ölçülmek İSTENENDEN önce
        tetikleniyordu. Burada akışın geri kalanı TAMAM; yalnız TEK dosya `bekliyor`. Kontrol
        grubu aynı testin içinde: o dosya da kapatılınca aynı akış 0 döner.
        """
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat(haric="docs/silinecek.md")
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)

        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        eksikler = [s for s in self.cikti(r).splitlines() if s.startswith("EKSİK:")]
        self.assertEqual(len(eksikler), 1, f"tek eksik bekleniyordu: {eksikler}")
        self.assertIn("docs/silinecek.md", eksikler[0])
        self.assertIn("bekliyor", eksikler[0])

        # kontrol grubu — eksik kapatılınca AYNI akış 0 döner (yani 1'i üreten şey bu kuraldı)
        self.assertEqual(
            self.f.calistir("isaretle", "docs/silinecek.md", "--karar", "yerel").returncode, 0)
        r2 = self.f.calistir("kapanis")
        self.assertEqual(r2.returncode, 0, self.cikti(r2))

    def test_V7_yerel_izlenmeyen_dosya_kapanis_commitine_GIRMEZ(self):
        """M-6 (kullanıcı kararı 2026-09-18, TASARIM §6): `--karar yerel` = "bu dosyaya DOKUNMA".

        Eskiden kapanış, İZLENMEYEN bir kullanıcı dosyasını `git add` ile commit'e alıyordu —
        kullanıcının hiç izletmediği dosya aXet commit'iyle depoya giriyordu. Artık girmez:
        dosya diskte kullanıcının içeriğiyle durur, izlenmeyen kalır, kapanış 0 döner.
        """
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat(haric="skills/cakisan/SKILL.md")
        r = self.f.calistir("isaretle", "skills/cakisan/SKILL.md", "--karar", "yerel")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        # kontrol grubu: yol kapanıştan ÖNCE izlenmiyor ve diskte kullanıcının içeriği var
        self.assertEqual(self.git(self.f.tuketici, "ls-files", "--",
                                  "skills/cakisan/SKILL.md").stdout.strip(), "")
        once = (self.f.tuketici / "skills/cakisan/SKILL.md").read_text(encoding="utf-8")

        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        agac = self.git(self.f.tuketici, "ls-tree", "-r", "--name-only", "HEAD").stdout.split()
        self.assertNotIn("skills/cakisan/SKILL.md", agac,
                         "`yerel` kararlı izlenmeyen dosya kapanış commit'ine girdi")
        self.assertEqual(self.git(self.f.tuketici, "ls-files", "--",
                                  "skills/cakisan/SKILL.md").stdout.strip(), "")
        self.assertEqual((self.f.tuketici / "skills/cakisan/SKILL.md").read_text(encoding="utf-8"),
                         once, "`yerel` kararlı dosyanın içeriği değişti")
        # kontrol grubu: aynı kapanışta DİĞER değişiklikler commit'e girdi (süzgeç aşırı değil)
        self.assertNotIn("docs/silinecek2.md", agac, "V6 silmesi kapanış commit'ine girmedi")

    def test_kapanis_COMMIT_BASARISIZSA_eksik_olur_ve_muhur_basilmaz(self):
        """⛔ BLOCKER-3 (kardeş vaka): commit'in kendisi patlarsa da yalnız `UYARI:` basılıyordu.

        Ayrıca `rc=1` KOŞULSUZ tolere ediliyordu ("commit edilecek bir şey yok" varsayımı).
        Burada stage'de fark VAR ve commit imzalanamadığı için patlar (`gpg.program` yok ⇒
        git rc=128 verir). Hook reddinin ürettiği rc=1 AYRI testte ölçülür
        (`KapanisKabulVeHookTest.test_hook_rc1_...`). `--no-verify` imzalamayı ATLAMAZ.
        """
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self.birlesik_isaretle("core/00-temel.md")
        self._tum_yargilari_kapat(haric="core/00-temel.md")
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        self.git(self.f.tuketici, "config", "commit.gpgsign", "true")
        self.git(self.f.tuketici, "config", "gpg.program", "boyle-bir-program-yok-xyz")

        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        eksikler = [x for x in self.cikti(r).splitlines() if x.startswith("EKSİK:")]
        self.assertTrue(any("commit'i atılamadı" in x for x in eksikler), eksikler)
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn("KAPANMADI", rapor)
        self.assertIn("commit'i atılamadı", rapor)
        self.assertFalse((self.f.durum_dizini() / "uygulanan.json").exists(),
                         "commit patladığı hâlde uygulanan.json mühürlendi")
        # kontrol grubu: imzalama kapatılınca AYNI akış 0 döner ve mühür basılır
        self.git(self.f.tuketici, "config", "commit.gpgsign", "false")
        r2 = self.f.calistir("kapanis")
        self.assertEqual(r2.returncode, 0, self.cikti(r2))
        self.assertTrue((self.f.durum_dizini() / "uygulanan.json").exists())


class AkisTest3(AkisTestTaban):
    """Z158: `AkisTestTaban` testlerinin 3/3 dilimi (CI parça dengesi; yardımcılar ve hazırlık tabanda)."""

    def test_geri_al_tek_dosya(self):
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self.assertTrue((self.f.tuketici / "scripts/sap_stamp.py").exists())
        r = self.f.calistir("geri-al", "scripts/sap_stamp.py")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "scripts/sap_stamp.py").exists(),
                         "tabanda olmayan dosya geri almada silinmeli")

    def test_Z82_kontrol_geri_al_hepsi_elle_duzenleme_yoksa_yerel_uretmez(self):
        """Diskteki içerik motorun yazdığı (yeni ref blob'u ya da birleştirme sonucu) ise
        kurtarılabilir: `.yerel` çöpü üretilmez. Tek beklenen yedek fixture'ın V7 kullanıcı dosyasıdır
        (izlenmeyen; Z82 öncesinden beri saklanır — `test_geri_al_hepsi_izlenmeyen_kullanici_dosyasini_silmez`)."""
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        r = self.f.calistir("geri-al", "--hepsi")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(self._yerel_yedekler(), ["skills/cakisan/SKILL.md.yerel"], self.cikti(r))

    def test_kapanis_durum_json_elle_dogrulandi_yapilirsa_disk_farkli_1(self):
        """§6: ajanın 'yaptım' demesi durum değiştirmez — kapanış diskten yeniden doğrular.

        ⚠ Akışın GERİ KALANI tamamlanır (ölçüm + özel adım + bütünlük), yoksa `kapanis` zaten
        başka bir sebeple 1 döner ve test bu kuralı ölçmemiş olur. Mutasyon M4 ilk hâlinde tam
        olarak bunu gösterdi: disk doğrulaması kapatıldığı hâlde test YEŞİL kalıyordu.
        """
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat()
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        # kontrol grubu: bu noktada akış TEMİZ kapanmalı
        self.assertEqual(self.f.calistir("kapanis").returncode, 0,
                         "kontrol grubu kırmızıysa asıl ölçüm anlamsız")
        d = self.f.durum()
        for k in d["dosyalar"].values():
            k["durum"] = "dogrulandi"
        (self.f.durum_dizini() / "durum.json").write_text(
            json.dumps(d, ensure_ascii=False), encoding="utf-8")
        # diski boz
        self.f.yerel_degistir("scripts/sap_stamp.py", "elle bozuldu\n")
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertIn("scripts/sap_stamp.py", self.cikti(r))

    def test_ozel_adim_bilinmeyen_sinif_cikis_2(self):
        self.assertEqual(self.f.calistir("ozel-adim", "boyle-bir-sinif-yok").returncode, 2)

    def test_Z58_kapanis_kabul_ile_bekleyen_kalem_neden_kabul(self):
        """`kapanis --kabul` (kod 3) da mühür basar; dosyası `bekliyor` kalan kalem `is-yok`
        DEĞİLDİR (yoksa önkoşul uyarısı sessizce kaybolurdu) ⇒ `neden: kabul`."""
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        r = self.f.calistir("kapanis", "--kabul", "bilerek yarım")
        self.assertEqual(r.returncode, 3, self.cikti(r))
        kal = json.loads((self.f.durum_dizini() / "uygulanan.json").read_text(encoding="utf-8"))["kalemler"]
        self.assertEqual(self.f.durum()["dosyalar"]["core/00-temel.md"]["durum"], "bekliyor",
                         "kurgu: 3-02'nin tek dosyası bekliyor kalmalı")
        self.assertEqual((kal["3-02"]["durum"], kal["3-02"].get("neden")), ("atlandi", "kabul"))
        # Z58 bug gate: 2-01'in tek dosyası (doctor.py) 3-01'e devredildi ve orada `bekliyor` kaldı
        # ⇒ 2-01'in içeriği İNMEDİ ⇒ `kabul` (eskiden "dosyasız" diye `is-yok` deniyordu).
        self.assertEqual(self.f.durum()["dosyalar"]["scripts/doctor.py"].get("durum", "bekliyor"),
                         "bekliyor", "kurgu: devredilen doctor.py inmemeli")
        self.assertEqual(kal["2-01"].get("neden"), "kabul")

    def test_Z58_kapanis_eski_plan_devredilen_alani_yok_is_yok_DEMEZ(self):
        """Plan `devredilen` taşımıyorsa (v0.5.4 öncesi motorun planı) dosyasız kalemin iş-yok mu
        devredilmiş mi olduğu ölçülemez ⇒ fail-closed: `neden` bilinmiyor (null), `is-yok` DEĞİL."""
        yol = self.f.durum_dizini() / "plan.json"
        plan = self.f.plan()
        for kalem in plan["kalemler"]:
            kalem.pop("devredilen", None)
        yol.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        kal = self._kapanis_doctor_ertelendi()["kalemler"]
        self.assertEqual(kal["2-01"]["durum"], "atlandi")
        self.assertIn("neden", kal["2-01"], "alan null yazılır: 'bilinmiyor' ≠ alan unutuldu")
        self.assertIsNone(kal["2-01"]["neden"])

    def _kapanisa_kadar(self) -> None:
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat()
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)

    def test_kapanis_test_borcu_varken_0_ve_KAPANDI_satiri(self):
        """Z162 ⓒ: test borcu kapanışı DURDURMAZ ama görünür kalır (çıkış satırı + RAPOR.md)."""
        self._kapanisa_kadar()
        borc = json.loads((self.f.durum_dizini() / "test-borcu.json").read_text(encoding="utf-8"))
        self.assertTrue(borc["takimlar"], "yargı vakalı akışta borç yazılmalıydı (fixture)")
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("KAPANDI — test borcu var: %testler", self.cikti(r))
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn("## Test borcu", rapor)
        self.assertIn(borc["takimlar"][0]["komut"], rapor)
        self.assertIn("sonra-ölçüm: ÖLÇÜLMEDİ", rapor)
        self.assertNotIn("## Yeni kırmızı testler", rapor)

    def test_kapanis_BOZUK_borc_OLCULEMEDI_der(self):
        self._kapanisa_kadar()
        (self.f.durum_dizini() / "test-borcu.json").write_text("{bozuk", encoding="utf-8")
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("KAPANDI — test borcu ÖLÇÜLEMEDİ: %testler --hepsi", self.cikti(r))
        self.assertNotIn("0 takım koşulmadı", self.cikti(r))

    def test_KONTROL_borc_yokken_KAPANDI_test_borcu_satiri_YOK(self):
        self._kapanisa_kadar()
        (self.f.durum_dizini() / "test-borcu.json").unlink()
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("test borcu var", self.cikti(r))
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn("## Test borcu\n- yok", rapor)

    def test_Z163_rapor_butunluk_ATLANDI_ve_OLCULEMEDI_ayri_yazilir(self):
        """Z163: RAPOR.md "Bütünlük turu" satırı adımın `not` alanını taşır — koşul gereği ATLANAN adım
        zaman aşımı / bütçe bitti ÖLÇÜLEMEDİ'si gibi görünmez. Kapanış hükmü (çıkış + KAPANDI satırı)
        üç durumdan da ETKİLENMEZ (kontrol: aynı akışta değiştirilmemiş kayıtla aynı çıkış)."""
        self._kapanisa_kadar()
        yol = self.f.durum_dizini() / "butunluk.json"
        b = json.loads(yol.read_text(encoding="utf-8"))
        b["adimlar"] = [
            {"ad": "doctor", "cikis": 0},
            {"ad": "doctor --skills", "cikis": None, "not": "ATLANDI — koşul sağlanmadı"},
            {"ad": "sap-code-review takımı", "cikis": None, "not": "ÖLÇÜLEMEDİ — 45 sn zaman aşımı (bütçe)"},
            {"ad": "foundation test_static", "cikis": None,
             "not": "ÖLÇÜLEMEDİ — 60 sn bütünlük bütçesi doldu"},
        ]
        yol.write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")  # mühür alanı aynen kalır
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("KAPANDI", self.cikti(r))
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn("- doctor: PASS", rapor)
        self.assertIn("- doctor --skills: ATLANDI — koşul sağlanmadı", rapor)
        self.assertIn("- sap-code-review takımı: ÖLÇÜLEMEDİ — 45 sn zaman aşımı (bütçe)", rapor)
        self.assertIn("- foundation test_static: ÖLÇÜLEMEDİ — 60 sn bütünlük bütçesi doldu", rapor)
        self.assertNotIn("- doctor --skills: ÖLÇÜLEMEDİ", rapor)

    def test_kapanis_BIRLESIK_sonucu_KAPANIS_COMMITINE_girer(self):
        """⛔ SESSİZ VERİ KAYBI kapsayıcısı (BLOCKER-1/4).

        Bugüne dek 146 testin HİÇBİRİ `--karar birlesik` yolunu kapanışa kadar sürmüyordu.
        Ölçülen kusur: `add_yollari` süzgeci `blob_sha("HEAD", y)` kullanıyordu; `Klon.sil()`in
        dokunduğu yol (V6 `docs/silinecek2.md`, V1R `docs/tasinacak.md`) index'ten düşer ama
        HEAD'de DURUR ⇒ süzgeçten geçer ⇒ `git add` `fatal: pathspec … did not match any files`
        der ve o çağrıda HİÇBİR yolu stage etmez ⇒ birleştirilmiş içerik commit'e GİRMEZ,
        `kapanis` yine rc=0 döner ("temiz kapandı" yalanı).
        """
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self.birlesik_isaretle("core/00-temel.md")
        self._tum_yargilari_kapat(haric="core/00-temel.md")
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)

        # kontrol grubu: diskte birleşme GERÇEKTEN var (yoksa aşağıdaki ölçüm anlamsız)
        diskte = (self.f.tuketici / "core/00-temel.md").read_text(encoding="utf-8")
        self.assertIn("Çekirdek v3", diskte)
        self.assertIn("son yerel", diskte)

        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        # ① `git add`in ÇIKIŞI ölçülür
        self.assertNotIn("did not match any files", self.cikti(r))
        self.assertNotIn("`git add` başarısız", self.cikti(r))
        # ② asıl ölçüm: birleştirme sonucu KAPANIŞ COMMİT'İNDE mi
        head = self.git(self.f.tuketici, "show", "HEAD:core/00-temel.md").stdout
        self.assertIn("Çekirdek v3", head, "birleştirme sonucu kapanış commit'ine GİRMEDİ")
        self.assertIn("son yerel", head, "kullanıcının satırı commit'te yok")
        # ③ commit ile çalışma ağacı ayrışmıyor
        kirli = self.git(self.f.tuketici, "status", "--porcelain",
                         "--", "core/00-temel.md").stdout.strip()
        self.assertEqual(kirli, "", "kapanıştan sonra dosya hâlâ değişmiş görünüyor")
        # ④ silmeler ve taşımalar da commit'te (`Klon.sil` stage'lemişti)
        agac = self.git(self.f.tuketici, "ls-tree", "-r", "--name-only", "HEAD").stdout.split()
        self.assertNotIn("docs/silinecek2.md", agac, "V6 silmesi kapanış commit'ine girmedi")
        self.assertNotIn("docs/tasinacak.md", agac, "V1R taşımasının kaynağı commit'te duruyor")
        self.assertIn("docs/tasindi.md", agac, "V1R taşımasının hedefi commit'te yok")

    def test_V4R_birlesik_sonra_ertelendi_yarim_tasima_uretmez(self):
        """Bug gate 2026-09-19 ikinci tur (ölçüldü): "motor yazmadıysa her izlenmeyen yolu koru"
        süzgeci, `birlesik` ile YENİ yola yazılmış V4R dosyası sonradan `ertelendi` yapılınca yeni yolu
        commit dışı bırakıyordu; eski yolun silmesi ise stage'liydi ⇒ HEAD'de İKİ yol da yoktu."""
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self.birlesik_isaretle("docs/tasinan2.md")
        self._tum_yargilari_kapat(haric="docs/tasinan2.md")
        r = self.f.calistir("isaretle", "docs/tasinan2.md", "--karar", "ertelendi", "--gerekce", "vazgectim")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        # kontrol grubu: yeni yol motor tarafından yazıldı ve henüz izlenmiyor
        self.assertTrue((self.f.tuketici / "docs/tasindi2.md").is_file())
        self.assertEqual(self.git(self.f.tuketici, "ls-files", "--", "docs/tasindi2.md").stdout.strip(), "")
        self.ozel_adimlari_kostur()
        self.f.calistir("olc", "--asama", "sonra")
        self.f.calistir("butunluk")
        r = self.f.calistir("kapanis")
        agac = self.git(self.f.tuketici, "ls-tree", "-r", "--name-only", "HEAD").stdout.split()
        self.assertTrue("docs/tasindi2.md" in agac or "docs/tasinan2.md" in agac,
                        f"yarım taşıma: iki yol da HEAD'de yok\n{self.cikti(r)}")

    def test_rapor_kapsam_beyani_iceriyor(self):
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self.f.calistir("kapanis")
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn("KAPSAM —", rapor)
        self.assertIn("bakılmayanlar", rapor)


class Z163ButunlukRaporSatiriTest(unittest.TestCase):
    """Z163 birim ölçümü: `cikis is None` üç ayrı durumdur (ATLANDI · zaman aşımı · bütçe bitti);
    rapor satırı ve özet sayımı bunları ayırır. Akış testi: `AkisTest3.test_Z163_…`."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(AXET_HOME / "scripts"))
        import guncelle  # noqa: PLC0415
        cls.g = guncelle

    def test_Z163_ATLANDI_satiri_alarm_degil(self):
        a = {"ad": "doctor --skills", "cikis": None, "not": self.g.BUTUNLUK_ATLANDI}
        self.assertEqual(self.g.butunluk_durumu(a), "ATLANDI")
        self.assertEqual(self.g.butunluk_rapor_satiri(a), "- doctor --skills: ATLANDI — koşul sağlanmadı")

    def test_Z163_zaman_asimi_OLCULEMEDI_notuyla(self):
        a = {"ad": "doctor", "cikis": None, "not": "ÖLÇÜLEMEDİ — 45 sn zaman aşımı (bütçe)"}
        self.assertEqual(self.g.butunluk_durumu(a), "ÖLÇÜLEMEDİ")
        self.assertEqual(self.g.butunluk_rapor_satiri(a), "- doctor: ÖLÇÜLEMEDİ — 45 sn zaman aşımı (bütçe)")

    def test_Z163_butce_bitti_OLCULEMEDI_notuyla(self):
        a = {"ad": "install --dry-run", "cikis": None, "not": "ÖLÇÜLEMEDİ — 60 sn bütünlük bütçesi doldu"}
        self.assertEqual(self.g.butunluk_durumu(a), "ÖLÇÜLEMEDİ")
        self.assertEqual(self.g.butunluk_rapor_satiri(a),
                         "- install --dry-run: ÖLÇÜLEMEDİ — 60 sn bütünlük bütçesi doldu")

    def test_Z163_KONTROL_notsuz_kayit_ve_kosan_adimlar(self):
        """Notsuz eski kayıt ÖLÇÜLEMEDİ kalır (temiz DEĞİL); koşan adım PASS/FAIL — ayrım onları değiştirmez."""
        self.assertEqual(self.g.butunluk_rapor_satiri({"ad": "x", "cikis": None}), "- x: ÖLÇÜLEMEDİ")
        self.assertEqual(self.g.butunluk_rapor_satiri({"ad": "x", "cikis": 0}), "- x: PASS")
        self.assertEqual(self.g.butunluk_rapor_satiri({"ad": "x", "cikis": 2}), "- x: FAIL")

    def test_Z163_ozet_satiri_ATLANDI_ayri_sayilir(self):
        """`komut_butunluk` özet satırı: koşulu sağlanmayan adım ÖLÇÜLEMEDİ sayısına GİRMEZ."""
        b = mock.MagicMock()
        b.k.durum_dizini = Path(self.enterContext(tempfile.TemporaryDirectory()))
        b.k.kok = b.k.durum_dizini
        b.k.blob_sha.return_value = None
        b.harita = {}
        out = io.StringIO()
        with mock.patch.object(self.g, "_izole_tmp", return_value=({}, str(b.k.durum_dizini / "tmp"))),                 mock.patch.object(self.g, "_plan_muhru", return_value={}),                 mock.patch.object(self.g, "_run", side_effect=AssertionError("koşulmamalıydı")),                 mock.patch.object(self.g, "BUTUNLUK_BUTCE_SN", 0), contextlib.redirect_stdout(out):
            self.g.komut_butunluk(b, argparse.Namespace())
        ozet = [s for s in out.getvalue().splitlines() if s.startswith("Bütünlük:")]
        # plan boş ⇒ üst sınıf yok ⇒ koşullu 3 adım ATLANDI; bütçe 0 ⇒ koşulsuz 2 adım ÖLÇÜLEMEDİ
        self.assertEqual(ozet, ["Bütünlük: 0 geçti · 0 FAIL · 2 ÖLÇÜLEMEDİ · 3 ATLANDI (koşul gereği, alarm değil)"],
                         out.getvalue())


class P8EkKontrolBirimTest(GeciciTest):
    """P8 (K3 kararı): bütünlük turunun B1/B2/B4 ek kontrolleri — her biri için bilinen doğru-pozitif
    (kırık bağ bulunur) + doğru-negatif (sağlam ağaç bulgusuz) + örnek metin (kod içi) bulgu SAYILMAZ."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(AXET_HOME / "scripts"))
        import guncelle  # noqa: PLC0415
        cls.g = guncelle

    def _agac(self, dosyalar: dict) -> Path:
        kok = self.tmp / "agac"
        for yol, icerik in dosyalar.items():
            h = kok / yol
            h.parent.mkdir(parents=True, exist_ok=True)
            h.write_text(icerik, encoding="utf-8")
        return kok

    def test_B1_iki_yonlu_fark_ve_kod_ici_ornek(self):
        kok = self._agac({
            "memory/MEMORY.md": "- [a](feedback_a.md)\n- [yok](feedback_yok.md)\n- örnek `[x](dosya.md)`\n",
            "memory/feedback_a.md": "a\n", "memory/feedback_yetim.md": "y\n"})
        b = self.g.ek_kontrol_b1(kok)["bulgular"]
        self.assertEqual(sorted(b), ["dosya var, indekste yok: memory/feedback_yetim.md",
                                     "indekste var, dosya yok: memory/feedback_yok.md"])

    def test_B1_KONTROL_tutarli_indeks_bulgusuz_ve_indeks_yoksa_OLCULEMEDI(self):
        kok = self._agac({"memory/MEMORY.md": "- [a](feedback_a.md)\n", "memory/feedback_a.md": "a\n"})
        self.assertEqual(self.g.ek_kontrol_b1(kok)["bulgular"], [])
        bos = self.g.ek_kontrol_b1(self.tmp / "yok")
        self.assertTrue(bos["olculemedi"])

    def test_B2_skill_referansi_eksik_ve_capraz_skill_atfi(self):
        kok = self._agac({
            "skills/a/SKILL.md": "bkz. references/var.md ve references/eksik.md ve references/ortak.md\n",
            "skills/a/references/var.md": "x\n",
            "skills-sap/b/SKILL.md": "x\n", "skills-sap/b/references/ortak.md": "x\n"})
        b = self.g.ek_kontrol_b2(kok)["bulgular"]
        self.assertEqual(b, ["skills/a/SKILL.md → references/eksik.md yok"])

    def test_B4_kirik_bag_bulunur_kontrol_grubu_ve_ornekler_atlanir(self):
        kok = self._agac({
            "docs/a.md": "[var](b.md) [kirik](yok.md) [dis](https://example.invalid/x.md) [capa](#baslik)\n"
                         "`[ornek](dosya.md)`\n```\n[blok](blok.md)\n```\n",
            "docs/b.md": "x\n", "skills/s/tests/samples/ornek.md": "[resim](ekran.png)\n"})
        izlenen = ["docs/a.md", "docs/b.md", "skills/s/tests/samples/ornek.md"]
        b = self.g.ek_kontrol_b4(kok, izlenen)["bulgular"]
        self.assertEqual(b, ["docs/a.md → yok.md yok"])

    def test_satirlar_WARN_ve_KAPSAM_basar(self):
        ek = [{"kod": "B4", "ad": "x", "bulgular": ["a", "b"], "olculemedi": None, "kapsam": "K"},
              {"kod": "B1", "ad": "y", "bulgular": [], "olculemedi": "okunamadı", "kapsam": "K1"}]
        satirlar = self.g.ek_kontrol_satirlari(ek)
        self.assertIn("[WARN] B4 x: 2 bulgu (engellemez)", satirlar)
        self.assertTrue(any(s.startswith("[ÖLÇÜLEMEDİ] B1") for s in satirlar), satirlar)
        self.assertEqual(sum(1 for s in satirlar if "KAPSAM —" in s), 2)


class Z58AtlandiNedeniBirimTest(unittest.TestCase):
    """`_atlandi_nedeni` birim ölçümü: akış fikstüründe kurulamayan dal — devredilen yol `dogrulandi`
    ama SAHİBİ bu turda `uygulandi` mühürlenmedi (seçilmedi / durum.json önceki turdan kalma).
    Yolun kendi durumu tek başına "içerik bu turda indi" demez ⇒ `is-yok` DEĞİL."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(AXET_HOME / "scripts"))
        import guncelle  # noqa: PLC0415
        cls.g = guncelle

    KALEM = {"id": "2-01", "dosyalar": [], "devredilen": {"scripts/doctor.py": "3-01"}}
    DURUM = {"dosyalar": {"scripts/doctor.py": {"durum": "dogrulandi"}}}

    def test_Z58_birim_sahip_uygulanmadiysa_dogrulandi_yol_is_yok_DEGIL(self):
        self.assertEqual(self.g._atlandi_nedeni(self.KALEM, self.DURUM, set()), "kabul")

    def test_Z58_birim_KONTROL_sahip_uygulandi_ve_yol_dogrulandi_is_yok(self):
        self.assertEqual(self.g._atlandi_nedeni(self.KALEM, self.DURUM, {"3-01"}), "is-yok")

    def test_Z58_birim_islemsiz_kalem_devredilen_bos_is_yok(self):
        kalem = {"id": "2-09", "dosyalar": [], "devredilen": {}}
        self.assertEqual(self.g._atlandi_nedeni(kalem, {"dosyalar": {}}, set()), "is-yok")

    # --- v0.5.5 bug gate P3: `kabul` yalnız kullanıcı `--kabul` dediğinde --------------------------
    # Sahip bu turda SEÇİLMEDİYSE devredilen yolun işi sahipte hâlâ bekliyor (sahip mühürlenmez, plana
    # yine girer) ⇒ devreden kalem de `ertelendi` (yeniden önerilir). `kabul` KAPALIDIR (Z62): onu
    # kullanıcının açıkça vermediği bir kapanışta basmak kalemi kalıcı kapatırdı.
    def test_Z62_birim_sahip_secilmediyse_ertelendi_kabul_DEGIL(self):
        self.assertEqual(self.g._atlandi_nedeni(self.KALEM, {"dosyalar": {}}, set(),
                                                secili={"2-01"}), "ertelendi")

    def test_Z62_birim_sahip_secilmedi_bayat_dogrulandi_kayit_da_ertelendi(self):
        self.assertEqual(self.g._atlandi_nedeni(self.KALEM, self.DURUM, set(),
                                                secili={"2-01"}), "ertelendi")

    def test_Z62_birim_KONTROL_sahip_secildi_yol_bekliyor_kabul(self):
        """Sahip seçildi, yol inmedi, ertelenmedi ⇒ kapanışa yalnız `--kabul` ile gelinir ⇒ `kabul`."""
        self.assertEqual(self.g._atlandi_nedeni(self.KALEM, {"dosyalar": {}}, set(),
                                                secili={"2-01", "3-01"}), "kabul")


class Z65ZamanKarsilastirmaBirimTest(unittest.TestCase):
    """Z65: `_kayit_tuketildi_mi` zaman damgalarını METİN olarak karşılaştırıyordu ve `_simdi()` saat
    dilimsiz yazıyordu ⇒ iki damga farklı dilimde yazıldıysa (dilim değişimi, makine taşınması) sıra
    yanlış okunur: mühürden SONRAKİ karar tüketilmiş sayılıp silinir ya da mühürden ÖNCEKİ bayat karar
    korunur ve `uygula` dosyayı bir tur sessizce atlar. Karşılaştırma ANI kıyaslamalıdır.

    KAPSAM — bakılmayan: gerçek saat geri gitmesi (NTP/DST) — aynı dilimde saatin kendisi geri
    giderse ANI karşılaştırma da yanlış sıra görür; bu testler yalnız DİLİM farkını ölçer."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(AXET_HOME / "scripts"))
        import guncelle  # noqa: PLC0415
        cls.g = guncelle

    MUHUR = "2026-09-23T10:00:00+03:00"   # = 07:00 UTC

    def test_Z65_farkli_dilim_muhurden_SONRAKI_karar_tuketilmedi(self):
        # 08:00 UTC = mühürden 1 saat SONRA; metinde "08" < "10" olduğu için eski kod "önce" okurdu.
        self.assertFalse(self.g._kayit_tuketildi_mi("2026-09-23T08:00:00+00:00", self.MUHUR))

    def test_Z65_farkli_dilim_muhurden_ONCEKI_karar_tuketildi(self):
        # 10:00+03 = 07:00 UTC, mühür 07:30 UTC ⇒ kayıt ÖNCE; metinde "10" > "07" ⇒ eski kod "sonra" okurdu.
        self.assertTrue(self.g._kayit_tuketildi_mi(self.MUHUR, "2026-09-23T07:30:00+00:00"))

    def test_Z65_ayni_an_farkli_dilim_esitlik_tuketildi(self):
        self.assertTrue(self.g._kayit_tuketildi_mi("2026-09-23T07:00:00+00:00", self.MUHUR))

    def test_Z65_KONTROL_ayni_saniye_ayni_metin_tuketildi(self):
        self.assertTrue(self.g._kayit_tuketildi_mi(self.MUHUR, self.MUHUR))
        self.assertTrue(self.g._kayit_tuketildi_mi("2026-02-02T10:00:00", "2026-02-02T10:00:00"))

    def test_Z65_KONTROL_iki_naive_eski_kayit_sozlesmesi_korunur(self):
        self.assertTrue(self.g._kayit_tuketildi_mi("2026-02-02T10:00:00", "2026-02-02T10:05:00"))
        self.assertFalse(self.g._kayit_tuketildi_mi("2026-02-02T10:06:00", "2026-02-02T10:05:00"))

    def test_Z65_naive_eski_kayit_yerel_saat_kabul_edilir_TypeError_yok(self):
        import datetime  # noqa: PLC0415
        muhur = datetime.datetime(2026, 9, 23, 10, 0, tzinfo=datetime.timezone.utc)

        def naive_yerel(an):  # eski `_simdi()` biçimi: bu makinenin yerel saati, dilimsiz
            return an.astimezone().replace(tzinfo=None).isoformat(timespec="seconds")
        m = muhur.isoformat(timespec="seconds")
        once = naive_yerel(muhur - datetime.timedelta(hours=1))
        sonra = naive_yerel(muhur + datetime.timedelta(hours=1))
        self.assertTrue(self.g._kayit_tuketildi_mi(once, m))
        self.assertFalse(self.g._kayit_tuketildi_mi(sonra, m))
        # ters yön: kayıt aware, mühür naive (eski mühür, yeni karar)
        self.assertFalse(self.g._kayit_tuketildi_mi(m, once))
        self.assertTrue(self.g._kayit_tuketildi_mi(m, sonra))

    def test_Z65_okunamaz_zaman_tuketildi(self):
        for kotu in (None, 123, "", "bozuk", "0001-01-01T00:00:00", "9999-12-31T23:59:59"):
            with self.subTest(kotu=kotu):
                self.assertTrue(self.g._kayit_tuketildi_mi(kotu, self.MUHUR))
                self.assertTrue(self.g._kayit_tuketildi_mi(self.MUHUR, kotu))

    def test_Z65_simdi_saat_dilimli_yazar(self):
        import datetime  # noqa: PLC0415
        an = datetime.datetime.fromisoformat(self.g._simdi())
        self.assertIsNotNone(an.tzinfo, self.g._simdi())


class KapanisKabulVeHookTest(GuncelleTemel):
    """P2 ⓑ: `kapanis --kabul` altında git tarafının davranışı + hook reddi (rc=1).

    M-1: `--kabul` verilip git tarafı (add/commit) PATLARSA kapanış 1 döner; rapor aynı anda
    hem "KAPANMADI" hem "Kullanıcı onaylı açık FAIL ile kapandı" diyordu — "onaylı kapandı"
    satırı yalnız kod=3'te (onaylı açık FAIL, git tarafı TEMİZ) basılır.
    Ön-eksik burada `butunluk`un KOŞTURULMAMASIYLA üretilir ⇒ `--kabul` olmadan kapanış reddeder.
    """

    # AkisTest'ten MİRAS DEĞİL (miras onun tüm testlerini ikinci kez koşturur) — yalnız yardımcılar
    birlesik_isaretle = AkisTest.birlesik_isaretle
    _tum_yargilari_kapat = AkisTest._tum_yargilari_kapat

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def _hazirla(self, *, butunluk: bool, birlesik: str | None = None,
                 haric: str | None = None, karar: tuple[str, str] | None = None) -> None:
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        if birlesik:
            self.birlesik_isaretle(birlesik)
        self._tum_yargilari_kapat(haric=haric)
        if karar:
            r = self.f.calistir("isaretle", karar[0], "--karar", karar[1])
            self.assertEqual(r.returncode, 0, self.cikti(r))
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        if butunluk:
            self.assertEqual(self.f.calistir("butunluk").returncode, 0)

    def _rapor(self) -> str:
        return (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")

    def _muhur(self) -> bool:
        return (self.f.durum_dizini() / "uygulanan.json").exists()

    def test_kabul_ile_ADD_hatasi_ortulmez(self):
        self._hazirla(butunluk=False, haric="skills/cakisan/SKILL.md",
                      karar=("skills/cakisan/SKILL.md", "yeniden-adlandir"))
        self.git(self.f.tuketici, "rm", "-q", "--cached", "--", "skills/cakisan/SKILL.md")
        gi = self.f.tuketici / ".gitignore"
        gi.write_text(gi.read_text(encoding="utf-8") + "/skills/cakisan/\n", encoding="utf-8")
        r = self.f.calistir("kapanis", "--kabul", "bilerek-kabul")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertFalse(self._muhur(), "git add patladığı hâlde mühür basıldı")
        rapor = self._rapor()
        self.assertIn("`git add` başarısız", rapor)
        self.assertIn("KAPANMADI", rapor)
        self.assertNotIn("Kullanıcı onaylı açık FAIL ile kapandı", rapor,
                         "git tarafı patladığı hâlde rapor 'onaylı kapandı' diyor (M-1)")

    def test_kabul_ile_COMMIT_hatasi_ortulmez(self):
        self._hazirla(butunluk=False, birlesik="core/00-temel.md", haric="core/00-temel.md")
        self.git(self.f.tuketici, "config", "commit.gpgsign", "true")
        self.git(self.f.tuketici, "config", "gpg.program", "boyle-bir-program-yok-xyz")
        r = self.f.calistir("kapanis", "--kabul", "bilerek-kabul")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertFalse(self._muhur(), "commit patladığı hâlde mühür basıldı")
        rapor = self._rapor()
        self.assertIn("commit'i atılamadı", rapor)
        self.assertNotIn("Kullanıcı onaylı açık FAIL ile kapandı", rapor,
                         "commit patladığı hâlde rapor 'onaylı kapandı' diyor (M-1)")

    def test_kabul_ile_git_tarafi_kosar_ve_3_doner(self):
        """Kontrol grubu: git tarafı temizken `--kabul` = rc 3 + mühür + "onaylı" satırı."""
        self._hazirla(butunluk=False, birlesik="core/00-temel.md", haric="core/00-temel.md")
        r = self.f.calistir("kapanis", "--kabul", "bilerek-kabul")
        self.assertEqual(r.returncode, 3, self.cikti(r))
        self.assertTrue(self._muhur())
        self.assertIn("Kullanıcı onaylı açık FAIL ile kapandı", self._rapor())
        head = self.git(self.f.tuketici, "show", "HEAD:core/00-temel.md").stdout
        self.assertIn("Çekirdek v3", head)
        self.assertIn("son yerel", head)

    def test_izlenen_yol_diskte_yoksa_silmesi_commite_girer(self):
        """Plan yolu index'te var, diskte yok (elle silindi) ⇒ silme stage'lenir ve commit'e girer."""
        self._hazirla(butunluk=True)
        izli = self.git(self.f.tuketici, "ls-files", "--", "scripts/sap_stamp.py").stdout.strip()
        self.assertEqual(izli, "scripts/sap_stamp.py", "kontrol: yol index'te olmalı")
        (self.f.tuketici / "scripts/sap_stamp.py").unlink()
        r = self.f.calistir("kapanis", "--kabul", "bilerek-kabul")
        self.assertIn(r.returncode, (0, 3), self.cikti(r))
        agac = self.git(self.f.tuketici, "ls-tree", "-r", "--name-only", "HEAD").stdout.split()
        self.assertNotIn("scripts/sap_stamp.py", agac,
                         "index'te olup diskte olmayan yolun silmesi commit'e girmedi")

    def test_hook_rc1_commiti_durdurursa_eksik_olur_ve_muhur_basilmaz(self):
        """`--no-verify` prepare-commit-msg'i ATLAMAZ; hook exit 1 ⇒ git commit rc=1 + stage'de
        fark var ⇒ "commit edilecek bir şey yok" sanılıp tolere EDİLMEZ."""
        self._hazirla(butunluk=True, birlesik="core/00-temel.md", haric="core/00-temel.md")
        hp = self.git(self.f.tuketici, "rev-parse", "--git-path", "hooks").stdout.strip()
        hd = Path(hp) if Path(hp).is_absolute() else self.f.tuketici / hp
        hd.mkdir(parents=True, exist_ok=True)
        (hd / "prepare-commit-msg").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        once = self.git(self.f.tuketici, "rev-parse", "HEAD").stdout.strip()
        r = self.f.calistir("kapanis")
        self.assertEqual(once, self.git(self.f.tuketici, "rev-parse", "HEAD").stdout.strip(),
                         "kontrol: hook commit'i engellemeliydi")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertFalse(self._muhur(), "commit atılmadığı hâlde mühür basıldı")
        self.assertIn("commit'i atılamadı", self._rapor())


class Z162OlcTestKosmazTest(GuncelleTemel):
    """Z162 ⓐ (kullanıcı kararı 2026-09-27): `olc` HİÇBİR koşulda test takımı koşmaz.

    Vaka: tek bir yerel artık CI ikamesini kapattı, önce-ölçüm tam takımları yerelde koşturdu
    (11 dk sonra hâlâ bitmemişti). Artık CI'nın kefil olmadığı ağaçta etkilenen takımlar
    `test-borcu.json`a yazılır; `%testler` sonradan koşar. Kanıt motorun izidir: fixture'ın
    `tests/run_tests.py`'si koşarsa bir İZ DOSYASI yazar (kapanış ölçütü ①: akışta tam takım
    çağrısı 0). Kontrol grubu: aynı betik doğrudan koşturulunca izi yazıyor (betik bozuk değil).
    """

    IZLI = ("import pathlib, sys\npathlib.Path(__file__).resolve().parent.parent.joinpath("
            "'KOSU_IZI.txt').write_text('kostu')\nprint('SONUÇ: 1 test · 0 failure')\nsys.exit(0)\n")

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.f.yerel_degistir("tests/run_tests.py", self.IZLI)
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def _iz(self) -> Path:
        return self.f.tuketici / "KOSU_IZI.txt"

    def _borc(self) -> dict:
        return json.loads((self.f.durum_dizini() / "test-borcu.json").read_text(encoding="utf-8"))

    def test_KONTROL_iz_betigi_dogrudan_kosunca_iz_yazar(self):
        subprocess.run([sys.executable, str(self.f.tuketici / "tests" / "run_tests.py")],
                       check=True, capture_output=True)
        self.assertTrue(self._iz().exists(), "kontrol grubu çöktü: iz betiği iz yazmıyor")

    def test_once_ve_sonra_TEST_KOSMAZ_borc_yazar(self):
        for asama in ("once", "sonra"):
            r = self.f.calistir("olc", "--asama", asama)
            self.assertEqual(r.returncode, 0, self.cikti(r))
            self.assertIn("[ÖLÇÜLMEDİ]", self.cikti(r))
        self.assertFalse(self._iz().exists(), "olc test takımı KOŞTU (Z162 ihlali)")
        borc = self._borc()
        komutlar = [t["komut"] for t in borc["takimlar"]]
        self.assertIn("python tests/run_tests.py", komutlar)
        self.assertTrue(all(t["kaynak_yollar"] for t in borc["takimlar"]), borc["takimlar"])
        self.assertIn("yargı", borc["neden"])
        self.assertIn("TEST BORCU", self.cikti(r))

    def test_haritada_hic_test_komutu_yoksa_cikis_0_borc_yok(self):
        harita = json.loads(HARITA.read_text(encoding="utf-8"))
        for s in harita["siniflar"]:
            s["test"] = []
        kirpik = self.tmp / "harita-testsiz.json"
        kirpik.write_text(json.dumps(harita, ensure_ascii=False), encoding="utf-8")
        r = self.f.calistir("--harita", str(kirpik), "olc", "--asama", "sonra")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.durum_dizini() / "test-borcu.json").exists())
        self.assertIn("TEST BORCU — yok", self.cikti(r))

    # --- Z16/A: ayıklama borçta da devrede ----------------------------------------------------
    def _filtreli_harita(self) -> str:
        """Seçili bir sınıfa, filtresiz komutun `-k`'lı eşini EKLE."""
        harita = json.loads(HARITA.read_text(encoding="utf-8"))
        eklendi = False
        for s in harita["siniflar"]:
            for kom in [x["komut"] for x in s.get("test", [])]:
                if kom == "python tests/run_tests.py":
                    s["test"].append({"komut": "python tests/run_tests.py -k ornek",
                                      "cwd": ".", "on_kosul": None})
                    eklendi = True
                    break
        self.assertTrue(eklendi, "fixture geçersiz: haritada filtresiz kök komutu yok")
        kirpik = self.tmp / "harita-filtreli.json"
        kirpik.write_text(json.dumps(harita, ensure_ascii=False), encoding="utf-8")
        return str(kirpik)

    def test_kapsanan_filtreli_komut_BORCA_girmez(self):
        r = self.f.calistir("--harita", self._filtreli_harita(), "olc", "--asama", "sonra")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        komutlar = [t["komut"] for t in self._borc()["takimlar"]]
        self.assertIn("python tests/run_tests.py", komutlar)
        self.assertNotIn("python tests/run_tests.py -k ornek", komutlar)

    def test_KONTROL_filtresiz_es_yokken_filtreli_komut_BORCA_girer(self):
        harita = json.loads(HARITA.read_text(encoding="utf-8"))
        for s in harita["siniflar"]:
            s["test"] = [{"komut": "python tests/run_tests.py -k ornek", "cwd": ".",
                          "on_kosul": None}] if s.get("test") else []
        kirpik = self.tmp / "harita-yalniz-filtreli.json"
        kirpik.write_text(json.dumps(harita, ensure_ascii=False), encoding="utf-8")
        r = self.f.calistir("--harita", str(kirpik), "olc", "--asama", "sonra")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual([t["komut"] for t in self._borc()["takimlar"]],
                         ["python tests/run_tests.py -k ornek"])

    def test_BOZUK_onceki_borc_EZILMEZ_ve_kapanis_OLCULEMEDI_der(self):
        """Okunamayan borç "borç yok"a çevrilmez: doctor/kapanış sessizleşirdi (ölçülemedi ≠ temiz)."""
        d = self.f.durum_dizini()
        d.mkdir(parents=True, exist_ok=True)
        (d / "test-borcu.json").write_text("{bozuk", encoding="utf-8")
        r = self.f.calistir("olc", "--asama", "sonra")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("[TEST BORCU ÖLÇÜLEMEDİ]", self.cikti(r))
        self.assertEqual((d / "test-borcu.json").read_text(encoding="utf-8"), "{bozuk")
        self.assertIn("%testler --hepsi", self.cikti(r))

    def test_onceki_borc_DUSMEZ_birlesir(self):
        """Önceki güncellemenin koşulmamış takımı yeni turda kaybolmamalı."""
        self.f.durum_dizini().mkdir(parents=True, exist_ok=True)
        (self.f.durum_dizini() / "test-borcu.json").write_text(json.dumps({
            "surum": 1, "ilk_kayit": "2026-01-01T00:00:00+03:00",
            "takimlar": [{"ad": "eski", "komut": "python skills/eski/tests/run_tests.py", "cwd": ".",
                          "kaynak_yollar": ["skills/eski/x.py"]}]}), encoding="utf-8")
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        borc = self._borc()
        komutlar = [t["komut"] for t in borc["takimlar"]]
        self.assertIn("python skills/eski/tests/run_tests.py", komutlar)
        self.assertIn("python tests/run_tests.py", komutlar)
        self.assertEqual(borc["ilk_kayit"], "2026-01-01T00:00:00+03:00")


class HazirlaStatusRcTest(GuncelleTemel):
    """rc taraması 2026-09-18 (Z15): `hazirla` `git status` rc'sini okumuyordu ⇒ bozuk index'te
    "temiz" sanılıp anlık commit atlanıyor, geri dönüş etiketi kullanıcının izlenen
    değişikliğini İÇERMİYORDU (ölçüldü: etiketteki LICENSE = eski sürüm).
    KAPSAM — bakılmayan: onkontrol'ün sığ-klon rc dalı (sahte klon gerektirir; kod okumasıyla)."""

    def test_status_basarisizsa_DUR_ve_etiket_atilmaz(self):
        self.f.yerel_degistir("LICENSE", "MIT yerel\n")
        (self.f.tuketici / ".git" / "index").write_bytes(b"bozuk")
        r = self.f.calistir("hazirla")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("git status", self.cikti(r))
        etiketler = self.git(self.f.tuketici, "tag", "-l", "guncelle-oncesi-*").stdout.split()
        self.assertEqual(etiketler, [], "ölçülemeyen durumda geri dönüş noktası atıldı")


class BirlestirRcTest(unittest.TestCase):
    """`git merge-file` hata kodu (Windows'ta 255) "255 çakışma" sayılıyordu ⇒ yanlış teşhis
    ("ayrışma eşiği aşıldı"). Hata taklitle üretilir; kontrol grubu gerçek merge-file'dır."""

    def test_127_ustu_rc_hata_sayilir(self):
        import guncelle  # noqa: PLC0415
        from unittest import mock
        sahte = subprocess.CompletedProcess([], 255, stdout=b"", stderr=b"error: kirik")
        with mock.patch.object(guncelle.subprocess, "run", return_value=sahte):
            with self.assertRaises(guncelle.Dur) as bag:
                guncelle.birlestir(None, "a.md", b"t\n", b"l\n", b"y\n")
        self.assertIn("rc=255", str(bag.exception))

    def test_kontrol_grubu_gercek_cakisma_sayisi(self):
        import guncelle  # noqa: PLC0415
        icerik, cakisma = guncelle.birlestir(None, "a.md", b"x\n", b"yerel\n", b"yeni\n")
        self.assertEqual(cakisma, 1)
        self.assertIn(b"YEREL:a.md", icerik)


class DiskShaOlculemediTest(GuncelleTemel):
    """rc taraması 2026-09-18 (ZARARLI-1): `Klon.disk_sha` `git hash-object` rc≠0'ını yutup
    `None` ("dosya yok") döndürüyordu ⇒ kullanıcının İZLENMEYEN dosyası V7 (yargı) yerine V2
    (otomatik) sınıflanıyor, `_yedeksiz_mi` "ezilecek içerik yok" diyor ve `uygula --otomatik`
    dosyayı YEDEKSİZ eziyordu (ölçüldü: `ALINDI … (V2)`, `.yerel` yok).

    Arıza enjeksiyonu: yalnız o yola bağlı, `required` ve clean komutu başarısız bir filtre —
    `hash-object --path`'i rc≠0 yaptırmanın deterministik yolu (gerçek karşılığı: okunamayan
    dosya, eksik LFS/filtre, kilit).
    KAPSAM — bakılmayan: `stdin_sha` dalı (aynı düzeltme, ayrı test yok) · yazım sonrası geri
    okumanın hash'leyemediği dal (`_yazim_sonrasi_sha`).
    """

    YOL = "skills/cakisan/SKILL.md"
    KULLANICI = "---\nname: cakisan\n---\nKULLANICININ dosyasi\n"

    def _filtreyi_boz(self) -> None:
        t = self.f.tuketici
        (t / ".git" / "info").mkdir(exist_ok=True)
        (t / ".git" / "info" / "attributes").write_text(f"{self.YOL} filter=kirik\n", encoding="utf-8")
        self.git(t, "config", "filter.kirik.clean", "false")
        self.git(t, "config", "filter.kirik.smudge", "cat")
        self.git(t, "config", "filter.kirik.required", "true")
        r = self.git(t, "hash-object", "--path", self.YOL, "--", str(t / self.YOL), kontrol=False)
        self.assertNotEqual(r.returncode, 0, "enjeksiyon tutmadı — test hiçbir şey ölçmez")

    def test_kontrol_grubu_saglam_gitte_yerel_dosya_V7(self):
        self.f.yerel_degistir(self.YOL, self.KULLANICI)
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.vakalar().get(self.YOL), "V7")

    def test_hash_object_duserse_plan_DUR_ve_dosya_dokunulmaz(self):
        self.f.yerel_degistir(self.YOL, self.KULLANICI)
        self._filtreyi_boz()
        r = self.hazirla_ve_planla()
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("ÖLÇÜLEMEDİ", self.cikti(r))
        if (self.f.durum_dizini() / "plan.json").is_file():
            self.assertNotEqual(self.f.vakalar().get(self.YOL), "V2",
                                "okunamayan yerel dosya otomatik ezme vakasına düştü")
        self.assertEqual((self.f.tuketici / self.YOL).read_text(encoding="utf-8"), self.KULLANICI)


class ButunlukTest(GuncelleTemel):
    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def test_butunluk_install_dry_run_ve_doctor_kosar(self):
        r = self.f.calistir("butunluk")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        b = json.loads((self.f.durum_dizini() / "butunluk.json").read_text(encoding="utf-8"))
        adlar = [x["ad"] for x in b["adimlar"]]
        self.assertIn("install --dry-run", adlar)
        self.assertIn("doctor", adlar)

    def test_doctor_kirmiziysa_butunluk_1(self):
        self.f.yerel_degistir("scripts/doctor.py", "import sys\nprint('kirmizi')\nsys.exit(1)\n")
        r = self.f.calistir("butunluk")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        # EK-3: 1'i ÜRETEN adımı da ölç — başka bir adımın FAIL'i de 1 döndürürdü ve test
        # "beklediğim sebepten kırmızı" diyemezdi. ÖLÇÜLDÜ: `doctor` ve `doctor --skills`
        # AYNI betiği çağırdığı için ikisi birden kırmızıya döner; `install --dry-run` yeşil kalır.
        b = json.loads((self.f.durum_dizini() / "butunluk.json").read_text(encoding="utf-8"))
        kirmizi = [a["ad"] for a in b["adimlar"] if a.get("cikis") not in (0, None)]
        self.assertIn("doctor", kirmizi)
        self.assertTrue(all(a.startswith("doctor") for a in kirmizi), b["adimlar"])

    def _guvence(self) -> list[str]:
        b = json.loads((self.f.durum_dizini() / "butunluk.json").read_text(encoding="utf-8"))
        return b["asgari_guvence"]

    def test_asgari_guvence_yerelde_degismis_kanonigi_bildirir(self):
        """§8 adım 7: engellemez ama WARN satırı yazar.

        ⛔ VAKUM ASSERTION onarımı (gate mutasyonu M2): iki `guvence.append("WARN …")` `pass`e
        çevrildiğinde `ButunlukTest` 3/3 YEŞİL kalıyordu — üstelik mutasyon "hiçbirinde sapma
        yok" diye GÜVEN VEREN YANLIŞ satır üretiyordu. Eski assertion yalnız "asgari güvence"
        dizgesini arıyordu ve o dizge sapmasız satırda da geçiyor. Burada bir asgari güvence
        yolu BİLEREK saptırılıyor.
        """
        self.f.yerel_degistir("config/permissions.json", '{"deny": ["a", "b", "KULLANICI"]}\n')
        r = self.f.calistir("butunluk")
        c = self.cikti(r)
        self.assertIn("WARN asgari güvence", c)
        self.assertIn("config/permissions.json", c)
        self.assertIn("FARKLI", c)
        g = " | ".join(self._guvence())
        self.assertIn("config/permissions.json", g)
        self.assertNotIn("sapma yok", g, "sapma varken 'sapma yok' satırı YAZILAMAZ")

    def test_asgari_guvence_yerelde_yoksa_WARN(self):
        (self.f.tuketici / "config" / "permissions.json").unlink()
        r = self.f.calistir("butunluk")
        self.assertIn("YERELDE YOK", self.cikti(r))
        self.assertNotIn("sapma yok", " | ".join(self._guvence()))

    # --- Z162 ⓑ: bütünlük turu süre bütçeli; aşan adım ÖLÇÜLEMEDİ olur, akış DURMAZ ------------
    def _butunluk_ic(self, **sabitler):
        """Motoru süreç İÇİNDE koşturur ki süre sabitleri yamalanabilsin (alt süreçte yamanmaz)."""
        p = str(AXET_HOME / "scripts")
        if p not in sys.path:
            sys.path.insert(0, p)
        import guncelle as g  # noqa: PLC0415
        b = g.Baglam(g.Klon(self.f.tuketici), g.harita_yukle())
        out = io.StringIO()
        yama = mock.patch.multiple(g, **sabitler) if sabitler else contextlib.nullcontext()
        with yama, contextlib.redirect_stdout(out):
            rc = g.komut_butunluk(b, argparse.Namespace())
        veri = json.loads((self.f.durum_dizini() / "butunluk.json").read_text(encoding="utf-8"))
        return rc, out.getvalue(), {a["ad"]: a for a in veri["adimlar"]}

    def test_Z162_adim_zaman_asiminda_OLCULEMEDI_ve_akis_durmaz(self):
        self.f.yerel_degistir("scripts/doctor.py", "import time\ntime.sleep(20)\n")
        rc, out, adim = self._butunluk_ic(BUTUNLUK_ADIM_SN=2)
        self.assertEqual(rc, 0, out)
        self.assertIsNone(adim["doctor"]["cikis"], adim["doctor"])
        self.assertIn("zaman aşımı", adim["doctor"]["not"])
        # akış durmadı: doctor'dan SONRAKİ adımlar da kayda girdi
        self.assertEqual(adim["install --dry-run"]["cikis"], 0, adim)
        self.assertIn("foundation test_static", adim)
        self.assertIn("ÖLÇÜLEMEDİ", out)

    def test_Z162_butce_dolunca_kalan_adimlar_KOSULMAZ_OLCULEMEDI(self):
        rc, out, adim = self._butunluk_ic(BUTUNLUK_BUTCE_SN=0)
        self.assertEqual(rc, 0, out)
        kosulan = [a for a in adim.values() if a.get("cikis") is not None]
        self.assertEqual(kosulan, [], "bütçe 0 iken hiçbir adım koşmamalıydı")
        self.assertIn("bütçesi doldu", adim["install --dry-run"]["not"])

    def test_Z162_KONTROL_varsayilan_butcede_adimlar_KOSAR(self):
        rc, out, adim = self._butunluk_ic()
        self.assertEqual(adim["install --dry-run"]["cikis"], 0, out)
        self.assertEqual(adim["doctor"]["cikis"], 0, out)

    def test_kontrol_grubu_sapma_yokken_WARN_URETILMEZ(self):
        """`senaryolari_uygula` config/permissions.json'u v3 ile AYNI yapar (V4e) ⇒ sapma yok.
        Kontrol grubu olmadan yukarıdaki iki test 'her koşulda WARN yazan' bir koddan da
        geçerdi."""
        self.f.calistir("butunluk")
        g = " | ".join(self._guvence())
        self.assertNotIn("WARN", g)
        self.assertIn("sapma yok", g)


class SurumSozlesmesiTest(GuncelleTemel):
    """`surum` alanı YAZILIYOR ama hiç OKUNMUYORDU.

    Ölçülen sonuç: `uygulanan.json`'a `surum: 2` verilince motor onu sessizce v1 gibi okuyor,
    beklediği alanları bulamayınca `dosyalar` BOŞ dönüyor ⇒ dosya-başı taban sessizce
    merge-base'e düşüyor ⇒ §2a'nın ÖNLEMEK için var olduğu yanlış çakışma geri geliyor.
    """

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.f.calistir("hazirla").returncode, 0)

    def _durum_dosyasi(self, ad: str, veri) -> None:
        d = self.f.durum_dizini()
        d.mkdir(exist_ok=True)
        (d / ad).write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")

    def test_kontrol_grubu_surum_1_okunur_ve_taban_tasinir(self):
        self._durum_dosyasi("uygulanan.json", {"surum": 1,
                                               "dosyalar": {"scripts/doctor.py": "v2"},
                                               "kalemler": {}})
        self.f.yerel_degistir("scripts/doctor.py", V2_DEGISIM["scripts/doctor.py"])
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(self.f.vakalar().get("scripts/doctor.py"), "V1")

    def test_uygulanan_json_gelecek_surumu_plani_DURDURUR(self):
        self._durum_dosyasi("uygulanan.json", {"surum": 2,
                                               "dosyalar": {"scripts/doctor.py": "v2"},
                                               "kalemler": {}})
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("uygulanan.json", self.cikti(r))
        self.assertIn("surum", self.cikti(r).lower())

    def test_plan_json_gelecek_surumu_DURDURUR(self):
        self.assertEqual(self.f.calistir("plan").returncode, 0)
        p = self.f.plan()
        p["surum"] = 2
        self._durum_dosyasi("plan.json", p)
        r = self.f.calistir("sec", "--hepsi")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("plan.json", self.cikti(r))

    def test_durum_json_gelecek_surumu_DURDURUR(self):
        self.assertEqual(self.f.calistir("plan").returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        self._durum_dosyasi("durum.json", {"surum": 2, "dosyalar": {}, "ozel_adimlar": {}})
        r = self.f.calistir("uygula", "--otomatik")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("durum.json", self.cikti(r))


class KartVarligiTest(GuncelleTemel):
    """Plan bir kart ADI veriyor ama kartın `origin/main:guncelle/kartlar/` altında var olduğunu
    hiç doğrulamıyordu: ajan `kart <KOD>` deyince çıkış 2 alır ve §7 adım 8 orada tıkanır."""

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)

    def test_olmayan_kart_icin_WARN(self):
        # sahte public deposunda hiç kart yok
        uyarilar = " | ".join(self.f.plan()["uyarilar"])
        self.assertIn("kart bulunamadı", uyarilar)
        self.assertIn("V4c", uyarilar)

    def test_kontrol_grubu_kart_varsa_WARN_YOK(self):
        self.f._yaz(self.f.public, {"guncelle/kartlar/V4c.md": "# V4c\n"})
        self.git(self.f.public, "add", "-A")
        self.git(self.f.public, "commit", "-q", "-m", "V4c karti")
        self.git(self.f.tuketici, "fetch", "-q", "--tags", "origin")
        self.assertEqual(self.f.calistir("plan").returncode, 0)
        eksik = [u for u in self.f.plan()["uyarilar"] if "kart bulunamadı" in u]
        self.assertFalse([u for u in eksik if "V4c.md" in u], eksik)
        self.assertTrue(eksik, "diğer kartlar hâlâ eksik olmalı (test kendini kandırmasın)")


class OzelAdimIzinTest(GuncelleTemel):
    """`ozel-adim`, serbest metinden çıkardığı `python …` komutunu izin kontrolü olmadan
    koşuyordu. Kabuk enjeksiyonu YOK (`shell=` hiç kullanılmıyor) — sorun başkadır:
    `harita.json`'daki bir Türkçe cümleye `python scripts/install.py --sap-write` yazılması,
    `config/permissions.json`'ın `deny`'ını TEK bir izinli `guncelle.py` çağrısı içinden
    atlatırdı.
    """

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def _harita(self, ozel_adim: str) -> str:
        harita = json.loads(HARITA.read_text(encoding="utf-8"))
        for s in harita["siniflar"]:
            if s["sinif"] == "config-izin-kok":
                s["ozel_adim"] = ozel_adim
        yol = self.tmp / "harita-ozel.json"
        yol.write_text(json.dumps(harita, ensure_ascii=False), encoding="utf-8")
        return str(yol)

    def test_kontrol_grubu_izinli_komut_KOSAR(self):
        h = self._harita("python scripts/install.py --dry-run")
        r = self.f.calistir("--harita", h, "ozel-adim", "config-izin-kok")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(self.f.durum()["ozel_adimlar"]["config-izin-kok"]["durum"], "kostu")

    def test_deny_edilmis_bayrak_KOSTURULMAZ_manuel_adim_olur(self):
        h = self._harita("İzinleri tazele: python scripts/install.py --sap-write yapılmalı")
        # fixture install.py'si koşarsa işaret bıraksın — "koşmadı"yı KANITLA
        self.f.yerel_degistir("scripts/install.py",
                              "import pathlib\n"
                              "pathlib.Path('KOSTU.txt').write_text('kostu')\n")
        r = self.f.calistir("--harita", h, "ozel-adim", "config-izin-kok")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("MANUEL ADIM", self.cikti(r))
        self.assertIn("--sap-write", self.cikti(r))
        self.assertFalse((self.f.tuketici / "KOSTU.txt").exists(),
                         "betik KOŞTU — izin kontrolü atlandı")
        self.assertEqual(self.f.durum()["ozel_adimlar"]["config-izin-kok"]["durum"], "manuel")

    def test_izinli_betik_izinsiz_BAYRAKLA_KOSTURULMAZ_bayrak_kolu_izole(self):
        """⛔ LOW-2: `--sap-write`i allowlist'e EKLEMEK hiçbir testi kırmıyordu.

        Sebep: var olan testte metin `… --sap-write yapılmalı` idi ve `_PY_KOMUT`in
        `[^,;\\n]*` kuyruğu cümlenin son kelimesini de komuta katıyordu ⇒ ret, bayrak
        allowlist'inden DEĞİL, `yapılmalı` argümanından geliyordu (bayrak kolu ÖLÇÜLMEMİŞTİ).
        Burada komut VİRGÜLDE biter ⇒ çıkarılan dizge tam olarak üç parçadır ve reddin TEK
        sebebi bayrak allowlist'idir. Kontrol grubu: `test_kontrol_grubu_izinli_komut_KOSAR`
        (aynı betik, `--dry-run` ile KOŞAR).
        """
        h = self._harita("İzinleri tazele: python scripts/install.py --sap-write, sonra devam et")
        self.f.yerel_degistir("scripts/install.py",
                              "import pathlib\n"
                              "pathlib.Path('KOSTU.txt').write_text('kostu')\n")
        r = self.f.calistir("--harita", h, "ozel-adim", "config-izin-kok")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        # çıkarılan komutun SINIRI ölçülür: cümlenin kalanı komuta KARIŞMAMIŞ
        self.assertIn("`python scripts/install.py --sap-write` →", self.cikti(r))
        # ve ret sebebi BAYRAK kolu
        self.assertIn("izinli olmayan bayrak/argüman: --sap-write", self.cikti(r))
        self.assertFalse((self.f.tuketici / "KOSTU.txt").exists(),
                         "betik KOŞTU — bayrak allowlist'i atlandı")
        self.assertEqual(self.f.durum()["ozel_adimlar"]["config-izin-kok"]["durum"], "manuel")

    def test_allowlist_disi_betik_KOSTURULMAZ(self):
        h = self._harita("python scripts/kotu.py çalıştır")
        (self.f.tuketici / "scripts" / "kotu.py").write_text(
            "import pathlib\npathlib.Path('KOSTU.txt').write_text('kostu')\n", encoding="utf-8")
        r = self.f.calistir("--harita", h, "ozel-adim", "config-izin-kok")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("MANUEL ADIM", self.cikti(r))
        self.assertFalse((self.f.tuketici / "KOSTU.txt").exists())


class OlcKapsamBeyaniTest(GuncelleTemel):
    """⭐ MEDIUM-2 — `OZEL_ADIM_IZINLI` allowlist'i YALNIZ `ozel-adim` yüzeyini kapsar.

    Ölçülen boşluk: `komut_olc`, `harita.json`daki `test[].komut`u `_ozel_adim_izinli_mi`den
    GEÇİRMEDEN koşturur. Seçilen çözüm allowlist'i `olc`e yaymak DEĞİL, kapsamı AÇIKÇA
    daraltmaktır (asimetri bilinçli). Gerekçe ölçüldü: haritadaki 44 test komutunun çoğu
    `python -m unittest discover -s …` / `python skills-sap/…/tests/run_tests.py` biçiminde ve
    allowlist'e sığmıyor ⇒ ① seçeneği `olc`u her sınıfta rc=2 (DUR) yapar, yani ölçüm
    mekanizmasını kapatırdı. Ayrıca `harita_yukle` motorun KENDİ kopyasını okur (K4), `olc`
    komutları serbest METİNDEN çıkarılmaz, ve `olc` zaten klonda duran test betiklerini koşar
    (içerikleri motorca denetlenemez ⇒ dizge allowlist'i orada sahte güvence olurdu).

    Bu sınıf iki şeyi birden çivi ler: ① kaynaktaki KAPSAM BEYANI metni duruyor mu
    ② beyan edilen sınır GERÇEK sınır mı (davranışsal karakterizasyon).
    """

    @classmethod
    def setUpClass(cls):
        for p in (AXET_HOME / "scripts",):
            if str(p) not in sys.path:
                sys.path.insert(0, str(p))
        import guncelle  # noqa: PLC0415
        cls.g = guncelle

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def _harita_test(self, komut: str) -> str:
        harita = json.loads(HARITA.read_text(encoding="utf-8"))
        for s in harita["siniflar"]:
            if s.get("test"):
                s["test"] = [{"komut": komut, "cwd": "."}]
        yol = self.tmp / "harita-olc.json"
        yol.write_text(json.dumps(harita, ensure_ascii=False), encoding="utf-8")
        return str(yol)

    def test_kaynakta_KAPSAM_BEYANI_yazili(self):
        """Beyan sessizce silinemesin: metin mekanik olarak çivilenir."""
        metin = GUNCELLE_PY.read_text(encoding="utf-8")
        self.assertIn("KAPSAM BEYANI — bu allowlist YALNIZ `ozel-adim` yüzeyini kapsar", metin)
        self.assertIn("BAKILMAYAN", metin)

    def test_olc_harita_komutunu_KOSMAZ_Z162(self):
        """Z162'den beri `olc` haritadaki `test[].komut`u HİÇ koşmaz (yalnız borca yazar); harita
        komutlarını yalnız kullanıcı isteğiyle `scripts/testler.py` koşar. Allowlist asimetrisi
        bu yüzden artık `olc` için değil `testler.py` için geçerlidir (KAPSAM BEYANI metni)."""
        # ① kontrol grubu: aynı dizge `ozel-adim` yüzeyinde REDDEDİLİR
        ok, sebep = self.g._ozel_adim_izinli_mi("python scripts/olc_isareti.py")
        self.assertFalse(ok, f"kontrol grubu çöktü — dizge allowlist'ten geçti: {sebep}")
        # ② aynı dizge `olc` yüzeyinde de KOŞMAZ — borca yazılır
        h = self._harita_test("python scripts/olc_isareti.py")
        (self.f.tuketici / "scripts" / "olc_isareti.py").write_text(
            "import pathlib\npathlib.Path('OLC_KOSTU.txt').write_text('kostu')\n",
            encoding="utf-8")
        for asama in ("once", "sonra"):
            r = self.f.calistir("--harita", h, "olc", "--asama", asama)
            self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.f.tuketici / "OLC_KOSTU.txt").exists(),
                         "`olc` haritadaki komutu KOŞTU — Z162 ihlali")
        borc = json.loads((self.f.durum_dizini() / "test-borcu.json").read_text(encoding="utf-8"))
        self.assertIn("python scripts/olc_isareti.py", [t["komut"] for t in borc["takimlar"]])


class MotorBagimsizligiTest(GuncelleTemel):
    """K4 lider notu: motor klondaki (eski olabilecek) `scripts/*.py`'yi IMPORT ETMEZ."""

    def test_klondaki_bozuk_modul_plani_etkilemez(self):
        self.senaryolari_uygula()
        for ad in ("behavior_manifest.py", "doctor.py", "install.py", "siniflandir.py"):
            hedef = self.f.tuketici / ("guncelle/" + ad if ad == "siniflandir.py"
                                       else "scripts/" + ad)
            hedef.parent.mkdir(parents=True, exist_ok=True)
            hedef.write_text("raise RuntimeError('eski bozuk motor')\n", encoding="utf-8")
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.vakalar().get("core/00-temel.md"), "V4t")

    def test_kaynak_metninde_klon_scriptleri_import_edilmiyor(self):
        metin = GUNCELLE_PY.read_text(encoding="utf-8")
        for yasak in ("import doctor", "import install", "import behavior_manifest",
                      "import new_project", "import session_brief"):
            self.assertNotIn(yasak, metin, f"K4 ihlali: {yasak}")


class SiniflandirmaTekKaynakTest(unittest.TestCase):
    """`guncelle.sinif_bul` ile `guncelle/siniflandir.siniflandir` aynı haritayı aynı kuralla
    okur ama İKİ AYRI GÖVDEDİR (biri KAYDI, diğeri SINIF ADINI döndürür ⇒ imzaları farklı,
    tek fonksiyona indirilemez). Docstring uzun süre "siniflandir.py import edilir" diyordu;
    edilmiyordu. Doğru çare adı düzeltmek DEĞİL, sapmayı MEKANİK olarak ölçmektir.
    """

    @classmethod
    def setUpClass(cls):
        for p in (AXET_HOME / "scripts", AXET_HOME / "guncelle"):
            if str(p) not in sys.path:
                sys.path.insert(0, str(p))
        import guncelle  # noqa: PLC0415
        import siniflandir  # noqa: PLC0415
        cls.g, cls.s = guncelle, siniflandir
        cls.harita = json.loads(HARITA.read_text(encoding="utf-8"))

    def test_iki_gerceklestirim_TUM_izlenen_yollarda_ayni_sinifi_verir(self):
        yollar = subprocess.run(["git", "ls-files"], cwd=str(AXET_HOME), capture_output=True,
                                text=True, encoding="utf-8", errors="replace").stdout.split()
        self.assertGreater(len(yollar), 100, "evren boş ya da git yok — test anlamsız")
        for y in yollar:
            kayit = self.g.sinif_bul(y, self.harita)
            self.assertEqual(kayit["sinif"] if kayit else None,
                             self.s.siniflandir(y, self.harita), y)


class KartTest(GuncelleTemel):
    def test_kart_yoksa_cikis_2(self):
        r = self.f.calistir("kart", "V4c")
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("kart yok", self.cikti(r))
        self.assertIn("guncelle/kartlar/V4c.md", self.cikti(r))

    def test_kart_yeni_surumden_okunur(self):
        self.f._yaz(self.f.public, {"guncelle/kartlar/V4c.md": "# V4c\nkart gövdesi\n"})
        self.git(self.f.public, "add", "-A")
        self.git(self.f.public, "commit", "-q", "-m", "kart")
        self.git(self.f.tuketici, "fetch", "-q", "--tags", "origin")
        # yerel kopya BOZUK olsun — kart yine de yeni sürümden gelmeli
        self.f.yerel_degistir("guncelle/kartlar/V4c.md", "BOZUK YEREL\n")
        r = self.f.calistir("kart", "V4c")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("kart gövdesi", self.cikti(r))
        self.assertNotIn("BOZUK", self.cikti(r))


class M6YenidenAdlandirmaTest(GuncelleTemel):
    """M-6'nın yeniden adlandırmalı V7 kolu (bug gate 2026-09-19, BLOCKER #1-#2 — ölçüldü).

    Template `docs/tasinacak.md`'yi `docs/tasindi.md`'ye taşır; kullanıcının yeni yolda
    İZLENMEYEN kendi dosyası vardır ⇒ V7. Eski süzgeç yalnız `karar == yerel` kaydının `hedef_yol`unu
    koruyordu ve o alan ESKİ yolu tutuyordu ⇒ kullanıcının dosyası kapanış commit'ine giriyordu.
    `ertelendi` kararında süzgeç hiç devreye girmiyordu. Taban AkisTest DEĞİL: onun testleri
    V1R taşımasını varsayar, bu fikstürde aynı yol V7'dir.
    """
    OZEL = "KULLANICININ OZEL NOTU\n"

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.f.yerel_degistir("docs/tasindi.md", self.OZEL)
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def _karar_ver_ve_kapat(self, *karar: str):
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.f.calistir("uygula", "--otomatik")
        AkisTest._tum_yargilari_kapat(self)
        r = self.f.calistir("isaretle", "docs/tasinacak.md", *karar)
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.ozel_adimlari_kostur()
        self.f.calistir("olc", "--asama", "sonra")
        self.f.calistir("butunluk")
        # kontrol grubu: vaka gerçekten V7 ve kullanıcının dosyası kapanıştan ÖNCE izlenmiyor
        plan = json.loads((self.f.durum_dizini() / "plan.json").read_text(encoding="utf-8"))
        kayit = [d for k in plan["kalemler"] for d in k["dosyalar"] if d["yol"] == "docs/tasinacak.md"]
        self.assertEqual([(d["vaka"], d.get("yeni_yol")) for d in kayit], [("V7", "docs/tasindi.md")])
        self.assertEqual(self.git(self.f.tuketici, "ls-files", "--", "docs/tasindi.md").stdout.strip(), "")
        return self.f.calistir("kapanis")

    def _kullanici_dosyasi_commite_girmedi(self, r) -> None:
        agac = self.git(self.f.tuketici, "ls-tree", "-r", "--name-only", "HEAD").stdout.split()
        self.assertNotIn("docs/tasindi.md", agac,
                         f"kullanıcının izlenmeyen dosyası kapanış commit'ine girdi:\n{self.cikti(r)}")
        self.assertEqual((self.f.tuketici / "docs/tasindi.md").read_text(encoding="utf-8"), self.OZEL)

    def test_V7_yeniden_adlandirmali_yerel_yeni_yolu_korur(self):
        r = self._karar_ver_ve_kapat("--karar", "yerel")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self._kullanici_dosyasi_commite_girmedi(r)
        # kontrol grubu: süzgeç aşırı değil — aynı kapanışta V6 silmesi commit'e girdi
        agac = self.git(self.f.tuketici, "ls-tree", "-r", "--name-only", "HEAD").stdout.split()
        self.assertNotIn("docs/silinecek2.md", agac)

    def test_V7_yeniden_adlandirmali_ertelendi_yeni_yolu_korur(self):
        r = self._karar_ver_ve_kapat("--karar", "ertelendi", "--gerekce", "sonra bakarim")
        self._kullanici_dosyasi_commite_girmedi(r)

    def test_V7_karar_verilmeden_kabul_ile_kapanis_yeni_yolu_korur(self):
        """Bug gate 2026-09-19 #2'nin üçüncü kolu: yargı verilmemiş (`bekliyor`) V7 + `kapanis --kabul`."""
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.f.calistir("uygula", "--otomatik")
        AkisTest._tum_yargilari_kapat(self)
        self.ozel_adimlari_kostur()
        self.f.calistir("olc", "--asama", "sonra")
        self.f.calistir("butunluk")
        self.assertEqual(self.git(self.f.tuketici, "ls-files", "--", "docs/tasindi.md").stdout.strip(), "")
        r = self.f.calistir("kapanis", "--kabul", "kabul ediyorum")
        self.assertEqual(r.returncode, 3, self.cikti(r))   # kullanıcı onaylı açık FAIL ile kapandı
        self._kullanici_dosyasi_commite_girmedi(r)


class M6EskiYolSilinmisTest(M6YenidenAdlandirmaTest):
    """Bug gate 2026-09-19 dördüncü tur (ölçüldü): aynı üç karar, ama kullanıcı template'in ESKİ yolunu
    önceden kendisi silip commit'lemiş. "Eski yol duruyor mu" işareti burada "taşındı" diyordu ⇒
    kullanıcının yeni yoldaki izlenmeyen dosyası üç kararda da commit'e giriyordu. Testler üst sınıftan."""

    def setUp(self) -> None:
        GuncelleTemel.setUp(self)
        self.senaryolari_uygula()
        self.git(self.f.tuketici, "rm", "-q", "docs/tasinacak.md")
        self.git(self.f.tuketici, "commit", "-qm", "kullanici eski yolu sildi")
        self.f.yerel_degistir("docs/tasindi.md", self.OZEL)
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)


def _uret_elle(hedef: str) -> int:
    """`python tests/test_guncelle.py --uret <dizin>` — fixture'ı elle inceleme için üretir."""
    import tempfile

    class _Sahte(GeciciTest):
        def runTest(self):  # pragma: no cover
            pass

    t = _Sahte()
    t.setUp()
    try:
        kok = Path(hedef).resolve()
        kok.mkdir(parents=True, exist_ok=True)
        t.tmp = kok
        f = SahteYayin(t, kok).uret()
        print(f"public : {f.public}\ntüketici: {f.tuketici}")
        print(f"dene   : python {GUNCELLE_PY} --klon {f.tuketici} plan")
        return 0
    finally:
        tempfile  # noqa: B018


class V4YayinKarisimi:
    """Sahte `fetch`: plan kurulduktan SONRA public'in v4 basmasi.

    Iki karar da ayni suruklenmeyi kurar (madde 7 plana-sabitleme, madde 4 K2 muhur)
    => kurulum tek yerde durur, kopyalanmaz.
    """

    def _v4_yayinla(self) -> None:
        """Sahte `fetch`: public v4 basar, tüketici onu görür (plan ZATEN kurulmuştu)."""
        yayinlar = json.loads(json.dumps(YAYINLAR))
        yayinlar["yayinlar"].append({
            "etiket": "v4", "tarih": "2026-03-01", "min_axet": "1.0.0",
            "kalemler": [{"id": "4-01", "baslik": "çekirdek v4", "tur": "kural", "kritik": False,
                          "neden": "—", "dosyalar": ["core/00-temel.md"], "gerektirir": [],
                          "test": []}],
        })
        self.f._yaz(self.f.public, {
            "core/00-temel.md": "# Çekirdek v4\nsatır1\nsatır2 net\n",
            "guncelle/yayinlar.json": json.dumps(yayinlar, ensure_ascii=False, indent=1) + "\n",
        })
        self.git(self.f.public, "add", "-A")
        self.git(self.f.public, "commit", "-q", "-m", "v4")
        self.git(self.f.public, "tag", "v4")
        self.git(self.f.tuketici, "fetch", "-q", "--tags", "origin")



class IsaretlemePlanaSabitTest(V4YayinKarisimi, GuncelleTemel):
    """Madde 7 (karar 2026-09-20) — `isaretle` PLANIN hedefini uygular, canlı ref'i değil.

    Kusur: plan `yeni_etiket`i çiviliyordu (`plan["yeni_etiket"] = b.yeni_ref`) ama
    `komut_isaretle` `b.yeni_ref`i okuyordu; `Baglam` her çağrıda onu YENİDEN hesaplar.
    Plan ile işaretleme arasında bir `fetch` olursa İÇERİK yeni sürümden yazılır, MÜHÜR
    eski sürümü der. Geriye sürüklenme için DUR vardı; İLERİ sürüklenme korumasızdı.

    KONTROL GRUBU: ① sürüklenme YOKken davranış değişmemeli ② sürüklenmenin GERÇEKTEN
    oluştuğu ölçülmeli (yoksa test sürüklenmeyi hiç kurmamış olabilir ve boşuna yeşil kalır).
    """

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)

    def test_1_fetch_plandan_SONRA_gelirse_plan_surumu_uygulanir(self):
        self.assertEqual(self.f.plan()["yeni_etiket"], "v3", "ön koşul: plan v3 ile kuruldu")
        self._v4_yayinla()
        r = self.f.calistir("isaretle", "core/00-temel.md", "--karar", "yeni")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        govde = (self.f.tuketici / "core/00-temel.md").read_text(encoding="utf-8")
        self.assertIn("# Çekirdek v3", govde, "PLANIN hedefi uygulanmalı")
        self.assertNotIn("# Çekirdek v4", govde, "canlı ref SESSİZCE uygulanmamalı")

    def test_2_suruklenme_kullaniciya_SOYLENIR(self):
        self._v4_yayinla()
        r = self.f.calistir("isaretle", "core/00-temel.md", "--karar", "yeni")
        self.assertIn("PLANA sabitlendi", r.stderr, self.cikti(r))
        self.assertIn("v3", r.stderr)

    def test_3_KONTROL_suruklenme_GERCEKTEN_olustu(self):
        """Sürüklenme kurulmadıysa test 1 boşuna yeşil kalır: v4'ün sonra GÖRÜNDÜĞÜNÜ ölç."""
        onceki = self.git(self.f.tuketici, "tag", "-l").stdout
        self._v4_yayinla()
        sonraki = self.git(self.f.tuketici, "tag", "-l").stdout
        self.assertNotIn("v4", onceki, "plan kurulurken v4 GÖRÜNMEMELİYDİ")
        self.assertIn("v4", sonraki, "sahte fetch v4'ü getirmeliydi")

    def test_4_KONTROL_suruklenme_YOKken_davranis_ayni(self):
        """Yanlış pozitif yok: fetch olmadan not basılmaz, içerik yine v3."""
        r = self.f.calistir("isaretle", "core/00-temel.md", "--karar", "yeni")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn("PLANA sabitlendi", r.stderr)
        self.assertIn("# Çekirdek v3", (self.f.tuketici / "core/00-temel.md").read_text(encoding="utf-8"))


class KapanisYabanciStageTest(AkisTemel):
    """Madde 6 (karar B — "DUR + uyar", 2026-09-20) — kapanış commit'i pathspec ALMAZ.

    `git commit --no-verify -q -m <mesaj>` index'te NE VARSA commit'ler. Kullanıcının
    kapanıştan ÖNCE stage'lediği iş, ARACIN mesajıyla ve pre-commit KOŞMADAN commit'e
    girerdi (PRE-EXISTING). Seçenek A (commit'e pathspec vermek) reddedildi: aracın kendi
    listesi eksik kalırsa kendi değişikliğini sessizce commit'lemezdi = YENİ sessiz kayıp.

    KONTROL GRUBU: yabancı stage YOKken kapanış eskisi gibi commit atmalı — yoksa bu test
    "kapanış artık hiç commit atmıyor"u da yeşil sayardı.
    """

    def _kapanisa_hazirla(self) -> None:
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat()
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)

    def _head(self) -> str:
        return self.git(self.f.tuketici, "rev-parse", "HEAD").stdout.strip()

    def test_1_KONTROL_yabanci_stage_YOKken_kapanis_commit_atar(self):
        self._kapanisa_hazirla()
        once = self._head()
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotEqual(self._head(), once, "kapanış commit'i atılmalıydı")

    def test_2_yabanci_stage_varsa_commit_ATILMAZ(self):
        self._kapanisa_hazirla()
        benim = self.f.tuketici / "benim-isim.txt"
        benim.write_text("kullanıcının kendi işi\n", encoding="utf-8")
        self.git(self.f.tuketici, "add", "--", "benim-isim.txt")
        once = self._head()
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertEqual(self._head(), once, "HEAD ilerlemiş = yabancı iş commit'lendi")

    def test_3_mesaj_yolu_ve_cozumu_soyler(self):
        self._kapanisa_hazirla()
        (self.f.tuketici / "benim-isim.txt").write_text("x\n", encoding="utf-8")
        self.git(self.f.tuketici, "add", "--", "benim-isim.txt")
        r = self.f.calistir("kapanis")
        cikti = r.stdout + r.stderr
        self.assertIn("ATILMADI", cikti)
        self.assertIn("benim-isim.txt", cikti, "hangi yol yüzünden durdu SÖYLENMELİ")
        self.assertIn("git restore --staged", cikti, "çözüm adımı SÖYLENMELİ")

    def test_4_kullanicinin_isi_index_te_DURUR(self):
        """Araç kullanıcının stage'ine DOKUNMAZ: reddeder, ama işini index'ten atmaz."""
        self._kapanisa_hazirla()
        (self.f.tuketici / "benim-isim.txt").write_text("x\n", encoding="utf-8")
        self.git(self.f.tuketici, "add", "--", "benim-isim.txt")
        self.f.calistir("kapanis")
        stage = self.git(self.f.tuketici, "diff", "--cached", "--name-only").stdout
        self.assertIn("benim-isim.txt", stage, "kullanıcının stage'i korunmalı")


class ButunlukMuhruTest(V4YayinKarisimi, AkisTemel):
    """Madde 4 / K2 (karar: "mühürle, fail-closed", 2026-09-20).

    `durum_dizini` döngüler arası TEMİZLENMİYOR ve bu bilerçedir (`uygulanan.json`
    döngüler-üstü, `:458`). Sonuç: ÖNCEKİ turdan kalan `butunluk.json` kapanışta
    "bütünlük turu koştu" sayılıyordu = SAHTE YEŞİL — üstelik NORMAL akışla tetikleniyordu
    (`%guncelle`'yi ikinci kez koşmak). Çare SİLMEK değil MÜHÜRLEMEK: döngü-kapsamlı dosya
    kendi plan kimliğini taşır; uymayan "ölçülmedi"dir (ölçülmedi ≠ temiz).
    """

    BAYAT = "BU TUR İÇİN ÖLÇÜLMEDİ"

    def _tur1_butunluge_kadar(self) -> None:
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat()
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)

    def _kapanis_ciktisi(self):
        r = self.f.calistir("kapanis")
        return r, r.stdout + r.stderr

    def test_1_KONTROL_ayni_turda_bayat_uyarisi_YOK(self):
        """Yanlış pozitif kontrolü: damga uyuyorsa kapanış eskisi gibi geçer."""
        self._tur1_butunluge_kadar()
        r, cikti = self._kapanis_ciktisi()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertNotIn(self.BAYAT, cikti)

    def test_2_onceki_turdan_kalan_butunluk_SAHTE_YESIL_vermez(self):
        self._tur1_butunluge_kadar()
        self.assertEqual(self.f.calistir("kapanis").returncode, 0, "ön koşul: tur 1 temiz kapanır")
        self._v4_yayinla()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0, "tur 2 planı kurulmalı")
        self.assertEqual(self.f.plan()["yeni_etiket"], "v4", "ön koşul: tur 2 hedefi v4")
        # tur 2'de `butunluk` KOŞULMADI — eski butunluk.json hâlâ diskte
        r, cikti = self._kapanis_ciktisi()
        self.assertNotEqual(r.returncode, 0, self.cikti(r))
        self.assertIn(self.BAYAT, cikti, "bayat bütünlük 'koştu' sayılmamalı")
        self.assertIn("v3", cikti, "hangi turun damgası olduğu söylenmeli")

    def test_3_tur2de_butunluk_kosunca_bayat_uyarisi_KALKAR(self):
        """Mühür bir duvar değil kapı: doğru turda koşulunca geçer."""
        self._tur1_butunluge_kadar()
        self.assertEqual(self.f.calistir("kapanis").returncode, 0)
        self._v4_yayinla()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.f.calistir("butunluk")
        _r, cikti = self._kapanis_ciktisi()
        self.assertNotIn(self.BAYAT, cikti, "bu turda koşan bütünlük bayat SAYILMAMALI")

    def test_4_damga_dosyaya_gercekten_yaziliyor(self):
        """Kablolama: kapanışın okuduğu alan gerçekten ÜRETİLİYOR mu (kod ≠ kablolama)."""
        self._tur1_butunluge_kadar()
        b = json.loads((self.f.durum_dizini() / "butunluk.json").read_text(encoding="utf-8"))
        self.assertEqual(b.get("plan", {}).get("yeni_etiket"), "v3")
        d = json.loads((self.f.durum_dizini() / "durum.json").read_text(encoding="utf-8"))
        self.assertEqual(d.get("plan", {}).get("yeni_etiket"), "v3")


class CiTabaniTest(GuncelleTemel):
    """Z16 — `once` turu, YARGI VAKASI YOKKEN yayının CI hükmüyle ikame edilir (2026-09-20).

    ⛔ ÖLÇÜLEN SINIF (hız değil, DOĞRULUK): `once` ve `sonra` aynı testleri koşmuyor.
    `komut_olc` testleri klon kökünde koşar ve `tests/**` güncellemenin parçası olabilir ⇒
    `once` ESKİ test kodunu, `sonra` YENİ test kodunu ölçerdi; testlerin kendisi değişirken
    "fark = regresyon" çıkarımı kurulamaz. CI ise yeni testleri yeni ürüne karşı temiz ortamda
    ölçmüştür. Z162'den beri ikame yoksa da test KOŞULMAZ: tur `kaynak: olculmedi` yazar.

    Kontrol grubu fixture'a gömülü: `senaryolari_uygula()` ÇAĞRILMAZSA yargı vakası yoktur
    (ikame beklenir), ÇAĞRILIRSA vardır ("ölçülmedi" beklenir).

    KAPSAM — bakılmayan: gerçek `gh` çağrısı (yayın tarafı ayrı ölçülür) · `sonra` turunun
    süresi · CI kaydının doğruluğu (yayıncı kendi hükmünü beyan eder, bu bir güven sınırıdır).
    """

    ETIKET = "v3"
    YESIL_TAKIMLAR = [{"ad": "Testler (kok · Python 3.12)", "sonuc": "success"},
                      {"ad": "Testler (foundation · Python 3.12)", "sonuc": "success"}]

    def _ci_yayinla(self, kayit) -> None:
        """Sahte public'e `guncelle/ci-durum.json` koyar; v3 etiketini o commit'e taşır."""
        h = self.f.public / "guncelle" / "ci-durum.json"
        h.parent.mkdir(parents=True, exist_ok=True)
        h.write_text(json.dumps({"surum": 1, "yayinlar": kayit}, ensure_ascii=False, indent=1) + "\n",
                     encoding="utf-8", newline="\n")
        self.git(self.f.public, "add", "-A")
        self.git(self.f.public, "commit", "-q", "-m", "ci-durum")
        self.git(self.f.public, "tag", "-f", "v3")
        self.git(self.f.tuketici, "fetch", "-q", "--tags", "--force", "origin")

    def _yesil(self) -> dict:
        return {self.ETIKET: {"kaynak_commit": "abc1234", "hepsi_yesil": True,
                              "isletim_sistemi": "windows-latest", "python": ["3.12"],
                              # derin kopya: testler takım sözlüğünü yerinde bozar (test_4);
                              # sığ kopya sınıf sabitini kirletip sonraki sınıfları kırmızı yapıyordu
                              "takimlar": [dict(t) for t in self.YESIL_TAKIMLAR]}}

    def _olc_once(self) -> tuple[subprocess.CompletedProcess, dict]:
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        r = self.f.calistir("olc", "--asama", "once")
        veri = json.loads((self.f.durum_dizini() / "olcum-once.json").read_text(encoding="utf-8"))
        return r, veri

    # --- ① ikame OLMALI --------------------------------------------------------------------
    def test_1_yesil_ci_ve_yargi_yokken_IKAME_EDILIR(self):
        self._ci_yayinla(self._yesil())
        r, veri = self._olc_once()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(veri.get("kaynak"), "ci", veri)
        self.assertEqual(veri.get("testler"), [], "ikamede hiçbir test KOŞMAMALI")
        self.assertEqual(veri.get("etiket"), self.ETIKET)
        self.assertIn("İKAME", self.cikti(r))
        self.assertIn("KAPSAM", self.cikti(r), "ikame de kapsam beyanı basmalı")

    # --- ② KONTROL: ikame OLMAMALI (dördü de fail-safe dalı) --------------------------------
    def test_2_KONTROL_ci_durumu_YOKKEN_olculmedi(self):
        r, veri = self._olc_once()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(veri.get("kaynak"), "olculmedi", "ci-durum.json yokken ikame OLMAMALI")
        self.assertEqual(veri["testler"], [], "Z162: ikame olmasa da test KOŞULMAZ")
        self.assertIn("CI kaydı", veri.get("neden", ""))

    def test_3_KONTROL_hepsi_yesil_False_ise_olcer(self):
        kayit = self._yesil()
        kayit[self.ETIKET]["hepsi_yesil"] = False
        self._ci_yayinla(kayit)
        _r, veri = self._olc_once()
        self.assertEqual(veri.get("kaynak"), "olculmedi", "hepsi_yesil False iken ikame OLMAMALI")

    def test_4_KONTROL_takimlardan_biri_kirmiziysa_olcer(self):
        kayit = self._yesil()
        kayit[self.ETIKET]["takimlar"][0]["sonuc"] = "failure"
        self._ci_yayinla(kayit)
        _r, veri = self._olc_once()
        self.assertEqual(veri.get("kaynak"), "olculmedi",
                         "hepsi_yesil True olsa BİLE tek kırmızı takım ikameyi engellemeli")

    def test_5_KONTROL_baska_etiketin_kaydi_ISE_YARAMAZ(self):
        self._ci_yayinla({"v99": self._yesil()[self.ETIKET]})
        _r, veri = self._olc_once()
        self.assertEqual(veri.get("kaynak"), "olculmedi", "etiket tutmuyorsa ikame OLMAMALI")

    def test_6_KONTROL_yargi_vakasi_VARSA_yesil_CI_ye_ragmen_olcer(self):
        self._ci_yayinla(self._yesil())
        self.senaryolari_uygula()          # yerel değişiklikler ⇒ yargı vakaları
        _r, veri = self._olc_once()
        self.assertEqual(veri.get("kaynak"), "olculmedi",
                         "yerel değişiklik varsa birleşmiş ağaç hiç test edilmemiştir ⇒ borç")


class CiSonrasiTest(GuncelleTemel):
    """Z26 — `sonra` turu da CI ile ikame edilir: yargı vakası yok + CI yeşil + DİSK AĞACI =
    yayın ağacı (2026-09-21). Kullanıcı hedefi: yerel değişikliği olmayan güncelleme dakikalar sürsün.

    ⛔ Şart 2 plan beyanı DEĞİL, disk ölçümüdür: kontrol grupları diske tek dosya ekleyerek /
    uygulamayı atlayarak "plan temiz ama ağaç farklı" vakasını kurar ⇒ ölçüm beklenir.

    KAPSAM — bakılmayan: gerçek CI kaydının doğruluğu (güven sınırı) · satır sonu farkı
    (⚠ `git add` normalize eder ⇒ CRLF/LF farkı GÖRÜNMEZ, "aynı" sayılır — ölçüldü, bug gate
    2026-09-21; davranışı değiştiren bir satır sonu vakası bilinmiyor) · gitignore'lu dosyalar
    (karşılaştırma dışı) · yerel ortam sapması (bütünlük turunun işi).
    """

    ETIKET = CiTabaniTest.ETIKET
    YESIL_TAKIMLAR = CiTabaniTest.YESIL_TAKIMLAR
    _yesil = CiTabaniTest._yesil

    def _ci_yayinla(self, kayit) -> None:
        """Ortak fixture'ın kasıtlı 'beyansız dosya' vakasını kaldırıp yayınlar: o dosya hiçbir
        kaleme bağlı olmadığı için tüketiciye UYGULANMAZ ⇒ ağaç yayından farklı kalır ve ölçüme
        düşülür (doğru davranış, ölçüldü). Burada ölçülen değişken o değil."""
        (self.f.public / "docs" / "beyansiz.md").unlink()
        CiTabaniTest._ci_yayinla(self, kayit)

    def _akis(self, uygula: bool = True, bozucu=None) -> tuple[subprocess.CompletedProcess, dict]:
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        if uygula:
            r = self.f.calistir("uygula", "--otomatik")
            self.assertEqual(r.returncode, 0, self.cikti(r))
        if bozucu:
            bozucu()
        r = self.f.calistir("olc", "--asama", "sonra")
        veri = json.loads((self.f.durum_dizini() / "olcum-sonra.json").read_text(encoding="utf-8"))
        return r, veri

    def test_1_yesil_ci_yargi_yok_agac_ayni_IKAME_EDILIR(self):
        self._ci_yayinla(self._yesil())
        r, veri = self._akis()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(veri.get("kaynak"), "ci", self.cikti(r))
        self.assertEqual(veri.get("testler"), [], "ikamede hiçbir test KOŞMAMALI")
        self.assertIn("İKAME", self.cikti(r))
        self.assertIn("KAPSAM", self.cikti(r))

    def test_6_RAPOR_ikameyi_KALICI_olarak_soyler(self):
        """Kapanış raporu 'Yeni kırmızı: yok' ile yetinmemeli; yerelde test KOŞULMADIĞINI yazmalı."""
        self._ci_yayinla(self._yesil())
        self._akis()
        self.f.calistir("kapanis")
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn("sonra-ölçüm: yerelde test KOŞULMADI", rapor)
        self.assertIn("once-ölçüm: yerelde test KOŞULMADI", rapor)

    def test_2_KONTROL_ci_durumu_YOKKEN_borc(self):
        r, veri = self._akis()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(veri.get("kaynak"), "olculmedi")
        self.assertEqual(veri["testler"], [], "Z162: test KOŞULMAZ")
        self.assertTrue((self.f.durum_dizini() / "test-borcu.json").exists(), self.cikti(r))

    def test_7_ikamede_ONCEKI_borc_kapanir(self):
        """Ağaç CI'nın yeşil ölçtüğü yayın ağacının aynısıysa önceki turun borcu karşılanmıştır."""
        self._ci_yayinla(self._yesil())
        d = self.f.durum_dizini()
        d.mkdir(parents=True, exist_ok=True)
        (d / "test-borcu.json").write_text(json.dumps({"surum": 1, "takimlar": [
            {"ad": "kok", "komut": "python tests/run_tests.py", "cwd": ".", "kaynak_yollar": []}]}),
            encoding="utf-8")
        r, veri = self._akis()
        self.assertEqual(veri.get("kaynak"), "ci", self.cikti(r))
        self.assertFalse((d / "test-borcu.json").exists(), self.cikti(r))
        self.assertIn("TEST BORCU KAPANDI", self.cikti(r))

    def test_7b_KONTROL_ikame_yoksa_onceki_borc_KALIR(self):
        d = self.f.durum_dizini()
        d.mkdir(parents=True, exist_ok=True)
        (d / "test-borcu.json").write_text(json.dumps({"surum": 1, "takimlar": [
            {"ad": "eski", "komut": "python skills/eski/tests/run_tests.py", "cwd": ".",
             "kaynak_yollar": []}]}), encoding="utf-8")
        self._akis()
        borc = json.loads((d / "test-borcu.json").read_text(encoding="utf-8"))
        self.assertIn("python skills/eski/tests/run_tests.py", [t["komut"] for t in borc["takimlar"]])

    def test_3_KONTROL_diske_fazla_dosya_girdiyse_olcer(self):
        self._ci_yayinla(self._yesil())
        r, veri = self._akis(bozucu=lambda: (self.f.tuketici / "fazla.md").write_text(
            "yerel\n", encoding="utf-8"))
        self.assertEqual(veri.get("kaynak"), "olculmedi",
                         "disk ağacı yayından farklıysa ikame OLMAMALI")
        self.assertIn("yerel ağaç CI'da ölçülmedi", self.cikti(r))
        self.assertIn("fazla.md", self.cikti(r))
        self.assertTrue(any("fazla.md" in s for s in veri.get("farkli_yollar") or []), veri)

    def test_4_KONTROL_uygulama_yapilmadiysa_olcer(self):
        self._ci_yayinla(self._yesil())
        _r, veri = self._akis(uygula=False)
        self.assertEqual(veri.get("kaynak"), "olculmedi",
                         "ağaç hâlâ eski sürümdeyken ikame OLMAMALI")

    def test_5_KONTROL_yargi_vakasi_varsa_olcer(self):
        self._ci_yayinla(self._yesil())
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        self.f.calistir("olc", "--asama", "once")
        self.f.calistir("olc", "--asama", "sonra")
        veri = json.loads((self.f.durum_dizini() / "olcum-sonra.json").read_text(encoding="utf-8"))
        self.assertEqual(veri.get("kaynak"), "olculmedi")


class CakismaIsaretiTest(unittest.TestCase):
    """v0.4.2 — çakışma işareti YALNIZ satır başında aranır (git'in yazdığı biçim).

    ⛔ ÖLÇÜLEN KUSUR (v0.4.1, gerçek tüketici güncellemesi 2026-09-21): kapanış `=======`
    alt-dizisini dosyanın HER YERİNDE arıyordu ⇒ `# =====…` bölüm ayracı taşıyan 7 dosya
    (motorun kendisi dahil, yayın blob'uyla bayt-bayt aynı) FAIL verdi. Testler yakalamadı:
    fixture dosyaları tek satırlık sentetik içerikti, gerçek ürün dosyası HİÇ taranmıyordu.
    ⇒ pozitif kontrol olarak GERÇEK ürün dosyaları kullanılır.
    """

    def _f(self):
        import guncelle  # noqa: PLC0415
        return guncelle.cakisma_isaretleri

    def test_1_GERCEK_urun_dosyalari_temiz_sayilir(self):
        kok = BURASI.parent
        yollar = ["scripts/guncelle.py", "scripts/guncelle_proje.py", "kur.ps1",
                  "tests/test_guncelle.py", "skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py"]
        for yol in yollar:
            with self.subTest(yol=yol):
                metin = (kok / yol).read_text(encoding="utf-8", errors="replace")
                self.assertIn("=======", metin, "kalibrasyon: dosya alt-diziyi taşımalı")
                self.assertEqual([], self._f()(metin))

    def test_2_KONTROL_gercek_git_cakisma_blogu_YAKALANIR(self):
        blok = "a\n<<<<<<< yerel\nbizim\n||||||| taban\neski\n=======\nonlarin\n>>>>>>> v3\nb\n"
        self.assertEqual(4, len(self._f()(blok)), self._f()(blok))
        self.assertTrue(self._f()("x\r\n=======\r\ny\r\n"), "CRLF'li ayraç satırı da yakalanmalı")
        self.assertTrue(self._f()("<<<<<<<\n"), "etiketsiz işaret de yakalanmalı")

    def test_3_KONTROL_satir_ortasindaki_alt_dizi_isaret_DEGILDIR(self):
        for metin in ("# =========\n", "x = '======='\n", "  =======\n", "a >>>>>>> b\n"):
            with self.subTest(metin=metin):
                self.assertEqual([], self._f()(metin))

    def test_4_urunun_KENDI_isaretleri_referansla_temiz_sayilir(self):
        """Bug gate 2026-09-21: `guncelle/kartlar/V4c.md` örnek bloğu satır başında GERÇEK işaret
        taşır ⇒ yalnız satır başı kuralı o kart değiştiği ilk yayında her tüketicide sahte FAIL
        verirdi. Yayın içeriği referans verilince yalnız FAZLA işaretler sayılır."""
        kart = (BURASI.parent / "guncelle" / "kartlar" / "V4c.md").read_text(encoding="utf-8")
        self.assertTrue(self._f()(kart), "kalibrasyon: kart satır başı işaret taşımalı")
        self.assertEqual([], self._f()(kart, kart), "yayınla aynı kart temiz sayılmalı")
        cakisik = kart + "\n<<<<<<< YEREL:x\nbiz\n||||||| TABAN:x\n=======\nonlar\n>>>>>>> YENİ:x\n"
        self.assertEqual(4, len(self._f()(cakisik, kart)),
                         "KONTROL: referansın üstüne eklenen gerçek çakışma bloğu yakalanmalı")

    def test_5_ayrac_sonrasi_bosluk_da_yakalanir(self):
        self.assertTrue(self._f()("a\n======= \nb\n"), "elle çözümde kalan '======= ' yakalanmalı")


class TopluOkumaTest(GeciciTest):
    """Z31 (2026-09-21): plan turu 1455 git süreci başlatıyordu (76 sn, ölçüldü) → toplu okuma.

    Sözleşme: ① blok içinde cevaplar tek-tek yolla AYNI (dizin yolu, olmayan yol, değişmiş dosya)
    ② önbellek YALNIZ blok içinde yaşar — bloktan sonra yazılan dosyanın hash'i TAZE okunur
    (bayat hash doğrulamayı sessizce körleştirirdi).
    """

    def _klon(self):
        import guncelle  # noqa: PLC0415
        kok = self.tmp / "k"
        kok.mkdir()
        self.git(kok, "init", "-q", "-b", "main")
        self.yaz(kok / "a.txt", "bir\n")
        self.yaz(kok / "d" / "b.txt", "iki\n")
        self.git(kok, "add", "-A")
        self.git(kok, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "c1")
        self.yaz(kok / "a.txt", "degisti\n")
        return guncelle.Klon(kok), kok

    def test_1_blok_icinde_cevaplar_tek_tek_yolla_ayni(self):
        k, _ = self._klon()
        yollar = ["a.txt", "d/b.txt", "d", "yok.txt"]
        tek = {y: (k.blob_sha("HEAD", y), k.disk_sha(y) if y != "d" else None) for y in yollar}
        with k.toplu_okuma(yollar):
            # Kalibrasyon SOMUT (bug gate 2026-09-21): `_disk` toplu çağrı düşse de `{}` olur ve
            # her soru tek-tek yola düşse bile "cevaplar aynı" kendiliğinden doğru çıkar ⇒ önbelleğin
            # GERÇEKTEN dolduğu ölçülmezse hız kazancı (Z31) sessizce geri kayabilir.
            self.assertEqual({"a.txt", "d/b.txt"}, set(k._disk), "disk önbelleği dolmadı")
            toplu = {y: (k.blob_sha("HEAD", y), k.disk_sha(y) if y != "d" else None)
                     for y in yollar}
            self.assertTrue(k._agaclar, "ağaç önbelleği kullanılmadı")
        self.assertEqual(tek, toplu)
        self.assertIsNotNone(tek["d"][0], "dizin yolu tree sha döndürmeli (rev-parse ile aynı)")

    def test_2_bloktan_sonra_disk_hash_TAZE(self):
        k, kok = self._klon()
        with k.toplu_okuma(["a.txt"]):
            once = k.disk_sha("a.txt")
        self.yaz(kok / "a.txt", "yeniden yazildi\n")
        self.assertIsNone(k._disk, "önbellek blok dışında KAPALI olmalı")
        self.assertNotEqual(once, k.disk_sha("a.txt"), "yazımdan sonra bayat hash dönmemeli")


class KapsananKomutTest(unittest.TestCase):
    """Z16/A — filtresiz eşi koşarken `-k` filtreli komut TEKRAR koşulmamalı.

    Ölçülmüş israf (2026-09-20, v0.3.0 planı, gerçek klon): tur başına 18 komuttan 6'sı
    `python tests/run_tests.py -k …` ve listede FİLTRESİZ `python tests/run_tests.py` de var.
    Kapsama ilişkisi çalıştırıcının semantiğinden gelir (`run_tests.py` `-k`'yı
    `testNamePatterns` yapar = yalnız süzer), sezgiden değil.
    """

    def _ayikla(self, komutlar):
        import guncelle  # noqa: PLC0415
        testler = [{"komut": k, "cwd": c} for c, k in komutlar]
        kalan, dusen = guncelle._kapsananlari_ayikla(testler)
        return [t["komut"] for t in kalan], dusen

    def test_1_filtresiz_es_varsa_filtreli_DUSER(self):
        kalan, dusen = self._ayikla([
            (".", "python tests/run_tests.py -k kur"),
            (".", "python tests/run_tests.py"),
            (".", "python tests/run_tests.py -k install"),
        ])
        self.assertEqual(kalan, ["python tests/run_tests.py"])
        self.assertEqual(len(dusen), 2, f"iki filtreli komut düşmeliydi: {dusen}")

    def test_2_KONTROL_filtresiz_es_YOKSA_filtreli_KALIR(self):
        kalan, dusen = self._ayikla([
            (".", "python tests/run_tests.py -k kur"),
            (".", "python tests/run_tests.py -k install"),
        ])
        self.assertEqual(len(kalan), 2, "filtresiz eş yokken hiçbir şey düşmemeli")
        self.assertEqual(dusen, [])

    def test_3_KONTROL_farkli_cwd_KAPSAMAZ(self):
        kalan, _ = self._ayikla([
            ("skills/x", "python tests/run_tests.py -k kur"),
            (".", "python tests/run_tests.py"),
        ])
        self.assertEqual(len(kalan), 2, "farklı cwd farklı ağaçtır; kapsama iddiası kurulamaz")

    def test_4_KONTROL_farkli_calistirici_KAPSAMAZ(self):
        kalan, _ = self._ayikla([
            (".", "python skills-sap/sap-adt-foundation/tests/run_tests.py -k a"),
            (".", "python tests/run_tests.py"),
        ])
        self.assertEqual(len(kalan), 2, "başka çalıştırıcının filtresi bu çalıştırıcıyla kapsanmaz")

    def test_5_KONTROL_degersiz_k_DUSURULMEZ(self):
        kalan, dusen = self._ayikla([
            (".", "python tests/run_tests.py -k"),
            (".", "python tests/run_tests.py"),
        ])
        self.assertEqual(len(kalan), 2, "değersiz `-k` süzme iddiası kurmaz; dokunulmaz")
        self.assertEqual(dusen, [])

    def test_6_KONTROL_filtresiz_komut_ASLA_dusmez(self):
        kalan, dusen = self._ayikla([
            (".", "python tests/run_tests.py"),
            (".", "python scripts/doctor.py"),
            (".", "python -m unittest discover -s skills-sap/sap-code-review/tests"),
        ])
        self.assertEqual(len(kalan), 3)
        self.assertEqual(dusen, [])

    def test_7_gercek_haritada_israf_OLCULUR_ve_ayiklanir(self):
        """Kanıt testi: gerçek `harita.json`'daki komut evreninde ayıklama bir şeyi düşürüyor mu?"""
        import guncelle  # noqa: PLC0415
        harita = json.loads((BURASI.parent / "guncelle" / "harita.json").read_text(encoding="utf-8"))
        gorulen, testler = set(), []
        for s in harita["siniflar"]:
            for t in s.get("test", []):
                anahtar = (t["komut"], t.get("cwd", "."))
                if anahtar not in gorulen:
                    gorulen.add(anahtar)
                    testler.append(t)
        kalan, dusen = guncelle._kapsananlari_ayikla(testler)
        self.assertGreater(len(dusen), 0,
                           "gerçek haritada filtresiz `tests/run_tests.py` ile birlikte gelen "
                           "filtreli komutlar var; hiçbiri düşmediyse ayıklama kablolanmamıştır")
        self.assertTrue(all("-k" in d for d in dusen), f"yalnız filtreli komut düşmeli: {dusen}")
        self.assertEqual(len(kalan) + len(dusen), len(testler))
class Z54ModulKomutuOlculurTest(GuncelleTemel):
    """⛔ Z54 (2026-09-22, canlı `butunluk.json`): `python -m unittest discover -s X` biçimli ölçüm
    komutları HİÇ koşmuyordu. Üç çağrı yeri `parcalar[1]`i betik yolu sayıp `<kök>/-m` var mı diye
    bakıyordu ⇒ "ÖLÇÜLEMEDİ — -m yok". Canlıda `sap-code-review takımı` adımı böyle düştü;
    harita.json'da aynı biçimde 5 sınıf / 6 test komutu var (skill-test ×2, validator-zincir-map,
    validator-runner, validator, validator-diger-skill).

    Çağrı yerleri ayrı ayrı ölçülür: `butunluk` (test_3) · `testler.py` (tests/test_testler.py —
    Z162'den beri harita test komutlarını `olc` değil o koşar). `ozel-adim` bu biçimi
    YAPISAL olarak göremez (`_PY_KOMUT` yalnız `python <yol>.py` çıkarır + allowlist yalnız
    `scripts/install.py`) ⇒ orada kırmızı-önce test kurulamaz; test_4 davranışın DEĞİŞMEDİĞİNİ ölçer.
    KAPSAM — bakılmayan: gerçek sap-code-review takımının içeriği (fixture'da tek sahte test koşar).
    """

    MTEST = "import unittest\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n"

    def setUp(self) -> None:
        super().setUp()
        self.senaryolari_uygula()
        self.assertEqual(self.hazirla_ve_planla().returncode, 0)
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        for s in ("scripts",):
            p = str(AXET_HOME / s)
            if p not in sys.path:
                sys.path.insert(0, p)
        import guncelle  # noqa: PLC0415
        self.g = guncelle

    def test_1_betik_yolu_birim(self):
        by = self.g._betik_yolu
        self.assertEqual(by(["py", "-m", "unittest", "discover", "-s", "a/b", "-t", "a/b"]), "a/b")
        self.assertIsNone(by(["py", "-m", "unittest"]), "-s yoksa ön denetim yok (rc hükmeder)")
        self.assertIsNone(by(["py", "-m", "unittest", "discover", "-s"]))
        self.assertIsNone(by(["py", "-m", "pytest", "-s", "tests"]),
                          "`-s` yalnız `unittest discover`da dizindir (pytest'te çıktı yakalama bayrağı)")
        self.assertEqual(by(["py", "scripts/doctor.py", "--x"]), "scripts/doctor.py")
        self.assertIsNone(by(["py"]))

    def _harita(self, komut: str, validator_ailesi: bool = False) -> str:
        harita = json.loads(HARITA.read_text(encoding="utf-8"))
        hedef = self.g.sinif_bul("core/00-temel.md", harita)
        self.assertIsNotNone(hedef, "fixture geçersiz: core/00-temel.md sınıfsız")
        for s in harita["siniflar"]:
            if s.get("test"):
                s["test"] = [{"komut": komut, "cwd": ".", "on_kosul": None}]
        if validator_ailesi:
            hedef["ust_sinif"] = "validator-ailesi"
        yol = self.tmp / "harita-z54.json"
        yol.write_text(json.dumps(harita, ensure_ascii=False), encoding="utf-8")
        return str(yol)

    def test_3_butunluk_sap_code_review_adimi_KOSAR(self):
        self.f.yerel_degistir("skills-sap/sap-code-review/tests/test_m.py", self.MTEST)
        h = self._harita("python tests/run_tests.py", validator_ailesi=True)
        r = self.f.calistir("--harita", h, "butunluk")
        b = json.loads((self.f.durum_dizini() / "butunluk.json").read_text(encoding="utf-8"))
        adim = [a for a in b["adimlar"] if a["ad"] == "sap-code-review takımı"]
        self.assertEqual(len(adim), 1, b["adimlar"])
        self.assertEqual(adim[0]["cikis"], 0, adim[0])
        self.assertIn("Ran 1 test", adim[0]["cikti"])
        self.assertEqual(r.returncode, 0, self.cikti(r))

    def test_3b_KONTROL_butunluk_takim_dizini_yoksa_OLCULEMEDI(self):
        h = self._harita("python tests/run_tests.py", validator_ailesi=True)
        self.f.calistir("--harita", h, "butunluk")
        b = json.loads((self.f.durum_dizini() / "butunluk.json").read_text(encoding="utf-8"))
        adim = [a for a in b["adimlar"] if a["ad"] == "sap-code-review takımı"][0]
        self.assertIsNone(adim["cikis"])
        self.assertIn("skills-sap/sap-code-review/tests yok", adim["not"])

    def test_4_ozel_adim_betik_komutu_davranisi_DEGISMEDI(self):
        """`ozel-adim` `-m` biçimini hiç görmez (yapısal); betik yolu denetimi eskisi gibi."""
        self.assertIsNone(self.g._PY_KOMUT.search("python -m unittest discover -s x"))
        harita = json.loads(HARITA.read_text(encoding="utf-8"))
        for s in harita["siniflar"]:
            if s["sinif"] == "config-izin-kok":
                s["ozel_adim"] = "python scripts/install.py --dry-run"
        yol = self.tmp / "harita-ozel-z54.json"
        yol.write_text(json.dumps(harita, ensure_ascii=False), encoding="utf-8")
        (self.f.tuketici / "scripts" / "install.py").unlink()
        r = self.f.calistir("--harita", str(yol), "ozel-adim", "config-izin-kok")
        self.assertIn("betik yok", self.cikti(r))


# =====================================================================================================
# Z61 — kapanışın disk doğrulaması + turlar arası bayat `dogrulandi` kaydı
# =====================================================================================================
class Z61KapanisDiskTutmazTest(AkisTemel):
    """Z61 (a): `durum.json` `dogrulandi` diyor, disk başka (kullanıcı `isaretle`den SONRA dosyayı
    elle değiştirdi/sildi). Kapanış bunu EKSİK olarak basıyordu ama yalnız YEREL `dv`yi düşürüyordu;
    aynı sözlüğü okuyan `_kapanis_git` kaydı hâlâ `dogrulandi` görüp `--kabul`de kalemi `uygulandi`
    mühürlüyor, `uygulanan.json`'a dosyayı "indi" diye yazıyordu; devreden kalemi de `_atlandi_nedeni`
    `is-yok` sayıyordu ⇒ içerik diskte yokken kalem kalıcı kapanır (bir daha önerilmez).

    Kurgu: 3-02'nin TEK dosyası `core/00-temel.md` (V4t, `--karar yeni`); 2-02 aynı yolu 3-02'ye
    devreder. KONTROL: disk bozulmazsa 3-02 `uygulandi`, 2-02 `is-yok` (kusursuz hâl yeşil)."""

    YOL = "core/00-temel.md"

    def _kapanisa_hazirla(self) -> None:
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        self._tum_yargilari_kapat()
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        self.assertEqual(self.f.durum()["dosyalar"][self.YOL]["durum"], "dogrulandi",
                         "kurgu: dosya isaretle ile doğrulanmış olmalı")

    def _uygulanan(self) -> dict:
        return json.loads((self.f.durum_dizini() / "uygulanan.json").read_text(encoding="utf-8"))

    def _disk_tutmaz_kabul(self, boz) -> None:
        self._kapanisa_hazirla()
        boz()
        r = self.f.calistir("kapanis", "--kabul", "bilerek")
        self.assertEqual(r.returncode, 3, self.cikti(r))
        self.assertIn(self.YOL, r.stderr, "EKSİK satırı dosyayı adıyla söylemeli")
        rapor = (self.f.durum_dizini() / "RAPOR.md").read_text(encoding="utf-8")
        self.assertIn(f"[FAIL] 3-02 {self.YOL}", rapor, "rapor dosyayı açık madde göstermeli")
        u = self._uygulanan()
        kal = u["kalemler"]
        self.assertEqual((kal["3-02"]["durum"], kal["3-02"].get("neden")), ("atlandi", "kabul"),
                         "disk tutmayan tek dosyalı kalem --kabul ile UYGULANDI mühürlenmemeli; "
                         "kullanıcının açık kararı `atlandi` + `neden: kabul`")
        self.assertNotIn(self.YOL, u["dosyalar"], "diske inmeyen içerik 'indi' diye kaydedilmemeli")
        self.assertNotEqual(kal["2-02"].get("neden"), "is-yok",
                            "devredilen yol inmedi — devreden kalem is-yok SAYILMAZ")
        self.assertNotEqual(self.f.durum()["dosyalar"][self.YOL]["durum"], "dogrulandi",
                            "durum.json kaydı da disk ölçümüyle güncellenmeli")

    def test_Z61_a_elle_degistirilen_dosya_kabul_ile_uygulandi_muhurlenmez(self):
        self._disk_tutmaz_kabul(lambda: self.f.yerel_degistir(self.YOL, "elle bozuldu\n"))

    def test_Z61_a_elle_silinen_dosya_kabul_ile_uygulandi_muhurlenmez(self):
        self._disk_tutmaz_kabul(lambda: self.f.yerel_sil(self.YOL))

    def test_Z61_a_disk_tutmazsa_kabulsuz_kapanis_1_ve_durum_json_guncellenir(self):
        self._kapanisa_hazirla()
        self.f.yerel_degistir(self.YOL, "elle bozuldu\n")
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 1, self.cikti(r))
        self.assertNotEqual(self.f.durum()["dosyalar"][self.YOL]["durum"], "dogrulandi")
        # kalıcı düşüş kullanıcıya söylenir: diski geri düzeltmek artık yetmez (v0.5.6 gate)
        self.assertIn("yeniden işaretle", self.cikti(r))
        u_yol = self.f.durum_dizini() / "uygulanan.json"
        u = self._uygulanan() if u_yol.exists() else {"kalemler": {}, "dosyalar": {}}
        self.assertNotIn("3-02", u.get("kalemler", {}), "--kabul yoksa mühür BASILMAZ")
        self.assertNotIn(self.YOL, u.get("dosyalar", {}))

    def test_Z61_a_KONTROL_disk_tutarsa_uygulandi_ve_devreden_is_yok(self):
        self._kapanisa_hazirla()
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        u = self._uygulanan()
        self.assertEqual(u["kalemler"]["3-02"]["durum"], "uygulandi")
        self.assertEqual(u["dosyalar"][self.YOL], "v3")
        self.assertEqual(u["kalemler"]["2-02"].get("neden"), "is-yok")
        self.assertEqual(self.f.durum()["dosyalar"][self.YOL]["durum"], "dogrulandi")


class Z61BayatDogrulandiTest(AkisTemel):
    """Z61 (b): önceki turun `dogrulandi` kaydı turlar arasında silinmez (`_plan_muhru`); Z62
    temizliği yalnız `atlandi/ertelendi`yi siler. `komut_uygula` yargı vakasında önceki
    `dogrulandi`yi "verilmiş karar" sayıp dosyayı `bekliyor` AÇMADAN atlıyordu ⇒ sonraki yayının
    AYNI dosyadaki yargı vakası kullanıcıya hiç sorulmuyordu; `yerel`/`birlesik` kararında disk =
    eski `beklenen_sha` olduğundan kapanış da onu PASS sayıp yeni kalemi `uygulandi` mühürlüyordu.

    Kurgu: tur 1'de `core/00-temel.md` (3-02, V4t) `--karar yerel` → kapanış 0. Sonra public v4
    aynı dosyayı yeniden değiştirir (kalem 4-01) ⇒ tur 2'de taban v3, yerel ≠ v3, yeni v4 ⇒ yargı.
    """

    YOL = "core/00-temel.md"

    def _tur1(self) -> None:
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        for yol, karar in (("core/00-temel.md", "yerel"), ("scripts/doctor.py", "yeni"),
                           ("kur.cmd", "yeni"), ("docs/logo.png", "yeni"),
                           ("docs/tasinan2.md", "yeni"),
                           ("skills/cakisan/SKILL.md", "yeniden-adlandir"),
                           ("docs/silinecek.md", "yerel")):
            r = self.f.calistir("isaretle", yol, "--karar", karar)
            self.assertEqual(r.returncode, 0, f"{yol}: {self.cikti(r)}")
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        r = self.f.calistir("kapanis")
        self.assertEqual(r.returncode, 0, self.cikti(r))

    def _v4_yayinla(self) -> None:
        f = self.f
        f._yaz(f.public, {self.YOL: "CORE-ID: AXET-CORE-TEST\n# Çekirdek v3\nsatir1\nsatir2 v4\n"
                                    "satir3\nsatir4\nsatir5\nsatir6\nson\n"})
        yayinlar = json.loads(json.dumps(YAYINLAR))
        yayinlar["yayinlar"].append({
            "etiket": "v4", "tarih": "2026-03-01", "min_axet": "1.0.0",
            "kalemler": [{"id": "4-01", "baslik": "çekirdek v4", "tur": "kural", "kritik": False,
                          "neden": "—", "dosyalar": [self.YOL], "gerektirir": [], "test": []}]})
        f._yaz(f.public, {"guncelle/yayinlar.json":
                          json.dumps(yayinlar, ensure_ascii=False, indent=1) + "\n"})
        self.git(f.public, "add", "-A")
        self.git(f.public, "commit", "-q", "-m", "v4")
        self.git(f.public, "tag", "v4")
        self.git(f.tuketici, "fetch", "-q", "--tags", "origin")

    def _tur2_plan(self) -> None:
        self._tur1()
        self.assertEqual(self.f.durum()["dosyalar"][self.YOL]["durum"], "dogrulandi",
                         "kurgu: tur 1'in yerel kararı dogrulandi kalmalı")
        self._v4_yayinla()
        r = self.hazirla_ve_planla()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        vakalar = self.f.vakalar()
        self.assertIn(vakalar.get(self.YOL), ("V4t", "V4c"),
                      f"kurgu: tur 2'de dosya YARGI vakası olmalı — {vakalar}")

    def test_Z61_b_bayat_dogrulandi_yeni_turun_yargi_vakasini_atlatmaz(self):
        self._tur2_plan()
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        r = self.f.calistir("uygula", "--otomatik")
        kayit = self.f.durum()["dosyalar"].get(self.YOL, {})
        self.assertEqual(kayit.get("durum"), "bekliyor",
                         f"tur 1'in dogrulandi kaydı tur 2'nin yargı vakasını atlatmamalı — "
                         f"{kayit} {self.cikti(r)}")
        self.assertEqual(kayit.get("kalem"), "4-01")

    def test_Z61_b_KONTROL_bu_turun_dogrulandi_karari_yeniden_plan_ile_silinmez(self):
        """Mühürden SONRA verilmiş karar bu turundur; `plan`ı aynı turda yeniden koşmak onu
        silmemeli (Z62 KONTROL'ün `dogrulandi` karşılığı). Saat çözünürlüğü saniye olduğundan
        kaydın zamanı mühürden açıkça sonraya çekilir (Z62Temel'in sabit-zaman yöntemi)."""
        self._tur2_plan()
        self.assertEqual(self.f.calistir("sec", "--hepsi").returncode, 0)
        r = self.f.calistir("isaretle", self.YOL, "--karar", "yerel")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        yol = self.f.durum_dizini() / "durum.json"
        d = self.f.durum()
        d["dosyalar"][self.YOL]["zaman"] = "2999-01-01T00:00:00"
        yol.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        r = self.f.calistir("plan")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        kayit = self.f.durum()["dosyalar"][self.YOL]
        self.assertEqual((kayit.get("durum"), kayit.get("kalem")), ("dogrulandi", "4-01"), kayit)


class Z61KismiKalemTest(AkisTemel):
    """Z61 (c) (kullanıcı kararı 2026-09-23, seçenek 1): kalemin KENDİ dosyası `ertelendi` ise — başka
    dosyası `dogrulandi` olsa bile — kalem `atlandi` + `neden: ertelendi` mühürlenir ⇒ Z62 sonraki
    `plan`'da yeniden önerir. Eskiden tek `dogrulandi` dosya kalemi `uygulandi` mühürlüyordu; ertelenen
    dosya bir daha hiç önerilmiyordu (ölçüldü: tur 2 `plan` "Klon güncel", v3 içeriği diskte yok).
    Z66 ①'den AYRIMI: orada inmeyen yol BAŞKA kaleme devredilmiştir (sahibi Z62 ile geri gelir); burada
    inmeyen dosya kalemin KENDİSİNİN.

    Kurgu: 3-05 = logo.png (V4B) · kur.cmd (V4t) · cakisan (V7). 3-05 → 3-01'i gerektirir. 2-01'in
    doctor.py'si 3-01'e devredilmiştir (3-01 = doctor.py + sap_stamp.py)."""

    def _kapat(self, kararlar: dict, *, kabul: str | None = None, sonra=None) -> tuple:
        self.assertEqual(self.f.calistir("olc", "--asama", "once").returncode, 0)
        self.assertEqual(self.f.calistir("uygula", "--otomatik").returncode, 0)
        tam = {"core/00-temel.md": "yeni", "scripts/doctor.py": "yeni", "kur.cmd": "yeni",
               "docs/logo.png": "yeni", "docs/tasinan2.md": "yeni",
               "skills/cakisan/SKILL.md": "yeniden-adlandir", "docs/silinecek.md": "yerel"}
        tam.update(kararlar)
        for yol, karar in tam.items():
            ek = ["--gerekce", "sonra"] if karar == "ertelendi" else []
            r = self.f.calistir("isaretle", yol, "--karar", karar, *ek)
            self.assertEqual(r.returncode, 0, f"{yol}: {self.cikti(r)}")
        self.ozel_adimlari_kostur()
        self.assertEqual(self.f.calistir("olc", "--asama", "sonra").returncode, 0)
        self.assertEqual(self.f.calistir("butunluk").returncode, 0)
        if sonra:
            sonra()
        r = self.f.calistir("kapanis", *(["--kabul", kabul] if kabul else []))
        self.assertEqual(r.returncode, 3 if kabul else 0, self.cikti(r))
        u = json.loads((self.f.durum_dizini() / "uygulanan.json").read_text(encoding="utf-8"))
        return u, r

    def _tur2(self) -> dict:
        r = self.hazirla_ve_planla()
        self.assertEqual(r.returncode, 0, f"tur 2 plan: {self.cikti(r)}")
        return {k["id"]: k for k in self.f.plan()["kalemler"]}

    def test_Z61_c_kendi_dosyasi_ertelenen_kalem_uygulandi_muhurlenmez_ve_yeniden_onerilir(self):
        u, _ = self._kapat({"kur.cmd": "ertelendi"})
        kal = u["kalemler"]
        self.assertEqual((kal["3-05"]["durum"], kal["3-05"].get("neden")), ("atlandi", "ertelendi"))
        # inen dosyaların tabanı dosya başına yazılır, ertelenenin YAZILMAZ
        self.assertEqual(u["dosyalar"].get("docs/logo.png"), "v3")
        self.assertEqual(u["dosyalar"].get("skills/cakisan/SKILL.md"), "v3")
        self.assertNotIn("kur.cmd", u["dosyalar"])
        plan = self._tur2()
        self.assertIn("3-05", plan, "ertelenen dosyalı kalem tur 2'de yeniden önerilmeli")
        self.assertTrue(plan["3-05"].get("yeniden_onerilen"))
        # inen dosyalar tur 2'de YENİDEN yargı/eylem vakası üretmez (taban v3 ⇒ işlemsiz)
        self.assertEqual({d["yol"]: d["vaka"] for d in plan["3-05"]["dosyalar"]}.keys(), {"kur.cmd"},
                         plan["3-05"]["dosyalar"])
        self.assertIn(plan["3-05"]["dosyalar"][0]["vaka"], ("V4t", "V4c"))

    def test_Z61_c_KONTROL_kalemin_tum_dosyalari_inerse_uygulandi(self):
        u, _ = self._kapat({})
        self.assertEqual(u["kalemler"]["3-05"]["durum"], "uygulandi")
        self.assertNotIn("neden", u["kalemler"]["3-05"])

    def test_Z61_c_kabul_altinda_disk_tutmayan_dosya_cok_dosyali_kalemi_uygulandi_yapmaz(self):
        """Lider notu: `--kabul` + kalemin bir dosyası disk doğrulamasını tutmadı + diğerleri indi ⇒
        kalem `atlandi` + `neden: kabul` (kullanıcının açık FAIL kabulü; ertelenmiş dosya yok)."""
        u, r = self._kapat({}, kabul="bilerek",
                           sonra=lambda: self.f.yerel_degistir("kur.cmd", "elle bozuldu\r\n"))
        self.assertIn("kur.cmd", r.stderr)
        kal = u["kalemler"]
        self.assertEqual((kal["3-05"]["durum"], kal["3-05"].get("neden")), ("atlandi", "kabul"))
        self.assertNotIn("kur.cmd", u["dosyalar"])
        self.assertEqual(u["dosyalar"].get("docs/logo.png"), "v3")

    def test_Z61_c_sahip_kismi_ertelendiyse_indigi_devredilen_yol_devreden_kalemi_kapatir(self):
        """3-01'in sap_stamp.py'si ertelendi, doctor.py indi ⇒ 3-01 `atlandi/ertelendi`. 2-01'in tek
        işi (doctor.py, 3-01'e devredilmiş) İNDİ ⇒ 2-01 `is-yok` kalmalı (sahibin tamamı değil, YOLUN
        inmesi ölçüttür); `kabul` basılsaydı 2-01 kalıcı kapanırdı ama gerekçesi yanlış olurdu."""
        u, _ = self._kapat({"scripts/sap_stamp.py": "ertelendi"})
        kal = u["kalemler"]
        self.assertEqual((kal["3-01"]["durum"], kal["3-01"].get("neden")), ("atlandi", "ertelendi"))
        self.assertEqual((kal["2-01"]["durum"], kal["2-01"].get("neden")), ("atlandi", "is-yok"))
        self.assertEqual(u["dosyalar"].get("scripts/doctor.py"), "v3")

    def test_Z61_c_bagimli_kalem_yan_etkisi_tur2_onkosul_yeniden_onerilir(self):
        """Yan etki ölçümü: 3-01 (3-05'in önkoşulu) kısmi — doctor.py (V4c, yargı) ertelendi,
        sap_stamp.py indi ⇒ 3-01 `atlandi/ertelendi`; doctor.py'yi 3-01'e devreden 2-01 de
        `ertelendi` (yol inmedi). Aynı turda seçili bağımlı 3-05 `uygulandi` kalır. Tur 2'de 3-01
        yalnız ertelenen dosyasıyla yeniden önerilir (sap_stamp tabanı v3 ⇒ işlemsiz), `sec` DUR
        vermez."""
        u, _ = self._kapat({"scripts/doctor.py": "ertelendi"})
        kal = u["kalemler"]
        self.assertEqual((kal["3-01"]["durum"], kal["3-01"].get("neden")), ("atlandi", "ertelendi"))
        self.assertEqual((kal["2-01"]["durum"], kal["2-01"].get("neden")), ("atlandi", "ertelendi"))
        self.assertEqual(kal["3-05"]["durum"], "uygulandi")
        self.assertEqual(u["dosyalar"].get("scripts/sap_stamp.py"), "v3")
        plan = self._tur2()
        self.assertIn("3-01", plan)
        self.assertNotIn("3-05", plan)
        self.assertEqual([d["yol"] for d in plan["3-01"]["dosyalar"]], ["scripts/doctor.py"],
                         plan["3-01"]["dosyalar"])
        r = self.f.calistir("sec", "--hepsi")
        self.assertEqual(r.returncode, 0, self.cikti(r))
        print(f"[Z61c yan etki] tur2 kalemler={sorted(plan)} sec stdout={r.stdout.strip()!r}")


if __name__ == "__main__":
    if "--uret" in sys.argv:
        raise SystemExit(_uret_elle(sys.argv[sys.argv.index("--uret") + 1]))
    unittest.main()

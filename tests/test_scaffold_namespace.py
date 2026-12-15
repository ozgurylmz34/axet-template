# -*- coding: utf-8 -*-
"""Z226: `sap-classic-abap/scripts/scaffold_classic_program.py` namespace'li program adı — ad kararı foundation
`ad_politikasi`'ndan.

Sözleşme:
  · Bildirilmiş `/NSPC/` (`sap-project.json` → `customer_namespaces`, proje = çalışma dizini; Z257: `.conn_adt`
    GEREKMEZ — bağlantısız projede de bildirim yeterli): `/NSPC/SD001_P_X` → include `/NSPC/SD001_I_X_T01` …;
    yerel dosya `#nspc#sd001_p_x.prog.abap`;
    REPORT/INCLUDE satırları namespace'li ad; CLI planında MSYS_NO_PATHCONV notu.
  · Bildirilmemiş namespace · SAP namespace'i · bağlantısız + bildirimsiz → rc 2, dosya YOK, red metninde gerekçe.
  · Z/Y adında hüküm ve çıktı eski desenle aynı (dosya adı harfi korunur, CLI'de namespace notu yok).

Gerçek SAP'ye GİTMEZ; betik yalnız yerel dosya yazar. KAPSAM — bakılmayan: SAP'nin namespace'li program/include
adı uzunluk sınırı (betik 26/30'u namespace DAHİL sayar; ÖLÇÜLMEDİ) · Git Bash yol dönüşümü (alt süreç doğrudan
Python'la çağrılır, MSYS yok).
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

from _helpers import AXET_HOME, GeciciTest

SCAFFOLD = AXET_HOME / "skills-sap" / "sap-classic-abap" / "scripts" / "scaffold_classic_program.py"


def _modul():
    spec = importlib.util.spec_from_file_location("scaffold_ns_t", SCAFFOLD)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class ScaffoldNamespaceTest(GeciciTest):
    def _proje(self, namespaces=("/NSPC/",), conn=True, ad="proje") -> Path:
        d = self.tmp / ad
        d.mkdir(exist_ok=True)
        (d / "sap-project.json").write_text(json.dumps({"customer_namespaces": list(namespaces)}), encoding="utf-8")
        if conn:
            (d / ".conn_adt").write_text("", encoding="utf-8")
        return d

    def test_scaffold_bildirilmis_namespace_iskelet_uretir(self):
        d = self._proje()
        out = self.tmp / "out"
        r = self.calistir(SCAFFOLD, "/NSPC/SD001_P_DENEME", "--title", "Deneme", "--out", str(out), "--dialog",
                          cwd=d)
        self.assertEqual(r.returncode, 0, self.cikti(r))
        dosyalar = sorted(p.name for p in out.iterdir())
        beklenen = sorted(["#nspc#sd001_p_deneme.prog.abap"] + [f"#nspc#sd001_i_deneme_{k}.prog.abap"
                                                                for k in ("t01", "c01", "f01", "o01", "i01")])
        self.assertEqual(dosyalar, beklenen)
        ana = (out / "#nspc#sd001_p_deneme.prog.abap").read_text(encoding="utf-8")
        self.assertIn("REPORT /nspc/sd001_p_deneme.", ana)
        self.assertIn("INCLUDE /nspc/sd001_i_deneme_t01.", ana)
        top = (out / "#nspc#sd001_i_deneme_t01.prog.abap").read_text(encoding="utf-8")
        self.assertIn("*& Include /NSPC/SD001_I_DENEME_T01", top)
        self.assertIn("adt_post_shell  object_type=prog  /NSPC/SD001_P_DENEME", r.stdout)
        self.assertIn("MSYS_NO_PATHCONV=1", r.stdout)
        self.assertNotIn("HATIRLATMA", self.cikti(r))

    def test_scaffold_namespace_reddi_fail_closed(self):
        vakalar = {
            "bildirilmemis": (self._proje(namespaces=("/OTHER/",), ad="p1"), "/NSPC/SD001_P_X", "bildirilmemiş"),
            "sap_namespace": (self._proje(ad="p2"), "/SCWM/SD001_P_X", "bildirilmemiş"),
        }
        sonuc = {}
        for ad, (proje, prog, beklenen_metin) in vakalar.items():
            out = self.tmp / f"out_{ad}"
            r = self.calistir(SCAFFOLD, prog, "--title", "Deneme", "--out", str(out), cwd=proje)
            sonuc[ad] = (r.returncode, beklenen_metin in r.stderr, out.exists() and any(out.iterdir()))
            self.assertIn("MSYS_NO_PATHCONV=1", r.stderr, self.cikti(r))
        # Z257: bağlantısız + bildirim YOK → RED (bildirim yoksa davranış değişmedi)
        d = self._proje(namespaces=(), conn=False, ad="connsuz")
        out = self.tmp / "out_connsuz"
        r = self.calistir(SCAFFOLD, "/NSPC/SD001_P_X", "--title", "Deneme", "--out", str(out), cwd=d)
        sonuc["connsuz_bildirimsiz"] = (r.returncode, "bildirilmemiş" in r.stderr, out.exists() and any(out.iterdir()))
        self.assertEqual(sonuc, {k: (2, True, False)
                                 for k in ("bildirilmemis", "sap_namespace", "connsuz_bildirimsiz")})

    def test_scaffold_baglantisiz_bildirim_yeterli(self):
        """Z257 (kullanıcı kararı 2026-12-15 "bildirim yeterli"): `.conn_adt` YOKKEN `sap-project.json` bildirimi
        namespace'li iskeleti açar; bildirilmemiş `/ZNS/` (Z229) yine RED. KONTROL GRUBU: bağlantılı projede aynı."""
        sonuc = {}
        for etiket, conn in (("baglantisiz", False), ("baglantili", True)):
            d = self._proje(conn=conn, ad=f"z257_{etiket}")
            out = self.tmp / f"out_z257_{etiket}"
            r = self.calistir(SCAFFOLD, "/NSPC/SD001_P_X", "--title", "Deneme", "--out", str(out), cwd=d)
            out2 = self.tmp / f"out_z257_zns_{etiket}"
            r2 = self.calistir(SCAFFOLD, "/ZNS/SD001_P_X", "--title", "Deneme", "--out", str(out2), cwd=d)
            sonuc[etiket] = (r.returncode, (out / "#nspc#sd001_p_x.prog.abap").is_file(),
                             r2.returncode, "bildirilmemiş" in r2.stderr, out2.exists() and any(out2.iterdir()))
        self.assertEqual(sonuc, {k: (0, True, 2, True, False) for k in ("baglantisiz", "baglantili")}, sonuc)

    def test_scaffold_namespace_govde_deseni_uygulanir(self):
        d = self._proje()
        for prog in ("/NSPC/SD001_X_DENEME", "/NSPC/_P_X", "/NSPC/"):
            out = self.tmp / "out_g"
            r = self.calistir(SCAFFOLD, prog, "--title", "Deneme", "--out", str(out), cwd=d)
            self.assertEqual(r.returncode, 2, prog + " " + self.cikti(r))
            self.assertFalse(out.exists() and any(out.iterdir()), prog)

    def test_scaffold_ascii_disi_ad_buyutulmeden_reddedilir(self):
        """F2: `.upper()` ASCII dışı harfi başka bir ASCII ada çevirir (`ß`→`SS`, `ﬁ`→`FI`, `ſ`→`S`, `ı`→`I`); denetim
        büyütmeden önceki ada uygulanır ⇒ rc 2, dosya YOK. KONTROL GRUBU: ASCII Z ve bildirilmiş /NSPC/ adı KABUL."""
        d = self._proje()
        sonuc = {}
        for i, prog in enumerate(["ZSD001_P_\u00df", "ZSD001_P_\ufb01X", "/N\u017fPC/SD001_P_X", "zsd001_p_\u0131x"]):
            out = self.tmp / f"out_a{i}"
            r = self.calistir(SCAFFOLD, prog, "--title", "Deneme", "--out", str(out), cwd=d)
            sonuc[prog] = (r.returncode, "ASCII dışı" in r.stderr, out.exists() and any(out.iterdir()))
        self.assertEqual(sonuc, {k: (2, True, False) for k in sonuc})
        for i, prog in enumerate(["ZSD001_P_ASCII", "/NSPC/SD001_P_ASCII"]):
            r = self.calistir(SCAFFOLD, prog, "--title", "Deneme", "--out", str(self.tmp / f"out_k{i}"), cwd=d)
            self.assertEqual(r.returncode, 0, prog + " " + self.cikti(r))

    def test_scaffold_politika_yuklenemezse_namespace_red_zy_devam(self):
        """Foundation yoksa (kopya betik): Z/Y eski yerel desenle sürer, namespace'li ad RED (fail-closed) — abapGit
        `test_policy_unavailable_namespace_fail_closed` karşılığı."""
        kopya = self.tmp / "kopya" / "skills-sap" / "sap-classic-abap" / "scripts" / SCAFFOLD.name
        kopya.parent.mkdir(parents=True)
        shutil.copy(SCAFFOLD, kopya)
        d = self._proje()
        out_ns = self.tmp / "out_pns"
        r = self.calistir(kopya, "/NSPC/SD001_P_X", "--title", "Deneme", "--out", str(out_ns), cwd=d)
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("ad politikası yüklenemedi", r.stderr)
        self.assertFalse(out_ns.exists() and any(out_ns.iterdir()))
        out_zy = self.tmp / "out_pzy"
        r = self.calistir(kopya, "ZSD001_P_DENEME", "--title", "Deneme", "--out", str(out_zy), cwd=d)
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(sorted(p.name for p in out_zy.iterdir()),
                         sorted(["ZSD001_P_DENEME.prog.abap", "ZSD001_I_DENEME_T01.prog.abap",
                                 "ZSD001_I_DENEME_C01.prog.abap", "ZSD001_I_DENEME_F01.prog.abap"]))

    def test_scaffold_zy_hukmu_eski_desenle_ayni(self):
        """KONTROL GRUBU: politika yolunun Z/Y hükmü eski yerel desenle (AD_DESENI) aynı; yapılandırma OKUNMAZ."""
        m = _modul()
        adlar = ["ZSD001_P_X", "YSD001_R_LIST", "ZSD001_I_X", "Z_P_X", "ZSD001P_X", "ZSD-001_P_X", "ASD001_P_X",
                 "ZSD001_P_", "ZSD001_P_A_B", "Z1_P_1", "zsd001_p_x".upper(), "ZSD001__P_X"]
        farkli = []
        for ad in adlar:
            onek, govde, parca, red = m.program_adi_coz(ad)
            eski = m.AD_DESENI.match(ad)
            yeni_kabul = red is None
            if yeni_kabul != bool(eski) or (eski and (onek, govde, parca) != ("", eski["govde"], eski["ad"])):
                farkli.append(ad)
        self.assertEqual(farkli, [])

    def test_scaffold_zy_dosya_adi_ve_cli_degismez(self):
        out = self.tmp / "out_zy"
        r = self.calistir(SCAFFOLD, "ZSD001_P_DENEME", "--title", "Deneme", "--out", str(out))
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertEqual(sorted(p.name for p in out.iterdir()),
                         sorted(["ZSD001_P_DENEME.prog.abap", "ZSD001_I_DENEME_T01.prog.abap",
                                 "ZSD001_I_DENEME_C01.prog.abap", "ZSD001_I_DENEME_F01.prog.abap"]))
        self.assertNotIn("MSYS_NO_PATHCONV", self.cikti(r))


if __name__ == "__main__":
    import unittest
    sys.exit(unittest.main())

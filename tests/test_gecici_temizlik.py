# -*- coding: utf-8 -*-
"""gecici_temizlik.py (Z259 C3, 2026-12-15) — listele → plan → `--sil` yalnız son planı uygular; ön koşul reddi,
izin kuralı ön koşulu, bağ güvenliği, çapa ve KORU taraması.

YALITIM (test edilen koddan BAĞIMSIZ): gerçek silme yalnız `self.tmp` altındaki proje kopyasında koşar; ev dizini
(USERPROFILE/HOME), LOCALAPPDATA ve XDG_CONFIG_HOME test tarafında `self.tmp` altına yamalanır — araç bir korumayı
kaybetse bile gerçek kullanıcı dizinlerine erişecek yol bulamaz.

KAPSAM — bakılmayanlar: aXet motorunun `ask` desenini fiilen nasıl eşlediği (fnmatchcase simülasyonu) · TUI'de onay
penceresi · Linux/macOS bağ türleri (Windows junction ölçülür; symlink yalnız yetki varsa) · salt okunur dizin dalı.
"""
from __future__ import annotations

import json
import os
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

from _helpers import AXET_HOME, SCRIPTS, GeciciTest

sys.path.insert(0, str(SCRIPTS))
import gecici_temizlik as gt  # noqa: E402

BETIK = "gecici_temizlik.py"
ESKI = 30  # gün


def eskit(p: Path, gun: int = ESKI) -> None:
    """`p` ve altındaki her şeyin mtime'ını `gun` gün geriye alır (bağ izlenmez)."""
    t = time.time() - gun * 86400
    for kok, dizinler, dosyalar in os.walk(p, topdown=False):
        for ad in dosyalar + dizinler:
            os.utime(os.path.join(kok, ad), (t, t))
    os.utime(p, (t, t))


def junction(bag: Path, hedef: Path) -> bool:
    if os.name != "nt":
        try:
            os.symlink(hedef, bag, target_is_directory=True)
            return True
        except OSError:
            return False
    import _winapi
    _winapi.CreateJunction(str(hedef), str(bag))
    return True


class GeciciTemizlikTest(GeciciTest):
    def setUp(self) -> None:
        super().setUp()
        for ad, anahtarlar in (("_ev", ("USERPROFILE", "HOME")), ("_lad", ("LOCALAPPDATA",))):
            d = self.tmp / ad
            d.mkdir()
            for k in anahtarlar:
                self.env[k] = str(d)
        self.p = self.tmp / "proje"
        self.p.mkdir()
        self.git(self.p, "init", "-q")
        self.t = self.p / ".tmp"
        self.t.mkdir()

    # --- yardımcılar ---------------------------------------------------------------------------------------------
    def listele(self, *ek: str):
        r = self.calistir(BETIK, "--project-dir", str(self.p), *ek)
        self.assertEqual(r.returncode, 0, self.cikti(r))
        return r

    def sil(self, *ek: str):
        return self.calistir(BETIK, "--sil", "--project-dir", str(self.p), *ek)

    def izin_ver(self) -> None:
        self.global_config()

    def plan(self) -> dict:
        return json.loads((self.t / gt.PLAN_ADI).read_text(encoding="utf-8"))

    def kur(self) -> None:
        """eski klasör + eski dosya + yeni dosya + KORU (sap_scratch, eski) + .tmp dışı eski dosya."""
        (self.t / "eski").mkdir()
        self.yaz(self.t / "eski" / "a.txt", "a")
        self.yaz(self.t / "kok.log", "k")
        self.yaz(self.t / "yeni.txt", "y")
        (self.t / "sap_scratch").mkdir()
        self.yaz(self.t / "sap_scratch" / "x.abap", "x")
        self.yaz(self.p / "dis.txt", "d")
        for ad in ("eski", "kok.log", "sap_scratch"):
            eskit(self.t / ad)
        eskit(self.p / "dis.txt")

    # --- listele -------------------------------------------------------------------------------------------------
    def test_listele_silmez_plan_yalniz_eski_ve_korusuz(self):
        self.kur()
        r = self.listele()
        self.assertTrue(r.stdout.startswith("SİLME ALANI:"), r.stdout[:200])
        self.assertIn("KAPSAM: BAKTI:", r.stdout)
        for ad in ("eski", "kok.log", "yeni.txt", "sap_scratch"):
            self.assertTrue((self.t / ad).exists(), ad)
        self.assertEqual(sorted(a["yol"] for a in self.plan()["adaylar"]), ["eski", "kok.log"])
        for komut in ('.py" --sil', ".py --sil", "gecici_temizlik.py"):   # Ö1: hazır silme komutu basılmaz
            self.assertNotIn(komut, r.stdout)
        self.assertIn("PLAN: yazıldı:", r.stdout)

    def test_tmp_yoksa_plan_yazilmaz(self):
        os.rmdir(self.t)
        r = self.listele()
        self.assertIn(".tmp YOK", r.stdout)
        self.assertFalse(self.t.exists())

    # --- sil -----------------------------------------------------------------------------------------------------
    def test_sil_yalniz_plani_uygular(self):
        self.kur()
        self.izin_ver()
        self.listele()
        self.yaz(self.t / "sonradan.txt", "s")       # plan SONRASI gelen eski girdi: planda yok → silinmez
        eskit(self.t / "sonradan.txt")
        r = self.sil()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertFalse((self.t / "eski").exists())
        self.assertFalse((self.t / "kok.log").exists())
        for kalan in (self.t / "yeni.txt", self.t / "sap_scratch" / "x.abap", self.t / "sonradan.txt",
                      self.p / "dis.txt", self.t):
            self.assertTrue(kalan.exists(), kalan)
        self.assertIn("SİLİNEN: 2", r.stdout)

    def test_sil_izin_kurali_yoksa_red_kontrol_grubu_ile(self):
        self.kur()
        self.listele()
        r = self.sil()
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("izin kuralı YOK", r.stderr)
        self.assertTrue((self.t / "eski").exists())
        self.izin_ver()                                   # kontrol grubu: kural kurulunca aynı plan silinir
        self.assertEqual(self.sil().returncode, 0)
        self.assertFalse((self.t / "eski").exists())

    def test_sil_ilk_arguman_degilse_ve_kisaltmada_red(self):
        self.kur()
        self.izin_ver()
        self.listele()
        for args in (("--project-dir", str(self.p), "--sil"), ("--json", "--sil", "--project-dir", str(self.p)),
                     ("--si", "--project-dir", str(self.p)), ("--sil", "--gun", "3", "--project-dir", str(self.p))):
            r = self.calistir(BETIK, *args)
            self.assertEqual(r.returncode, 2, (args, self.cikti(r)))
        self.assertTrue((self.t / "eski").exists())

    def test_plan_alan_disi_tek_yol_tum_silmeyi_reddeder(self):
        self.kur()
        self.izin_ver()
        self.listele()
        for kotu in ("../dis.txt", "eski/a.txt", "..", "C:dis"):
            plan = self.plan()
            plan["adaylar"].append({"yol": kotu, "tur": "dosya", "boyut": 1, "en_yeni_mtime": 0})
            (self.t / gt.PLAN_ADI).write_text(json.dumps(plan), encoding="utf-8")
            r = self.sil()
            self.assertEqual(r.returncode, 2, (kotu, self.cikti(r)))
            self.assertIn("silme alanı dışında", r.stderr)
            self.assertTrue((self.t / "eski" / "a.txt").exists() and (self.p / "dis.txt").exists(), kotu)
            self.listele()

    def test_plana_elle_eklenen_koru_ve_capali_ad_silinmez(self):
        self.kur()
        self.izin_ver()
        self.listele()
        plan = self.plan()
        plan["adaylar"].append({"yol": "sap_scratch", "tur": "klasor", "boyut": 1, "en_yeni_mtime": 0})
        (self.t / gt.PLAN_ADI).write_text(json.dumps(plan), encoding="utf-8")
        self.yaz(self.p / ".axet-code" / "memory" / "project_is-listesi.md", "- iş — ayrıntı: .tmp/kok.log\n")
        r = self.sil()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn(".tmp/sap_scratch  — KORU", r.stdout)
        self.assertIn(".tmp/kok.log  — açık iş çapası", r.stdout)
        self.assertTrue((self.t / "sap_scratch" / "x.abap").exists() and (self.t / "kok.log").exists())
        self.assertFalse((self.t / "eski").exists())

    # --- F1 (bağımsız inceleme 2026-12-15): plandaki takma ad KORU / çapa / ters bağ korumasını atlatmamalı ---
    def takma_ad_kur(self) -> None:
        self.kur()
        self.yaz(self.p / ".axet-code" / "memory" / "project_is-listesi.md", "- iş — ayrıntı: .tmp/keepme\n")
        (self.t / "keepme").mkdir()
        (self.t / "target").mkdir()
        self.yaz(self.t / "keepme" / "k.txt", "k")
        self.yaz(self.t / "target" / "t.txt", "t")
        eskit(self.t / "keepme")
        eskit(self.t / "target")
        self.bag_var = junction(self.p / "baglanti", self.t / "target")
        self.izin_ver()

    def plana_ekle(self, ad: str) -> None:
        self.listele()
        plan = self.plan()
        plan["adaylar"].append({"yol": ad, "tur": "klasor", "boyut": 1, "en_yeni_mtime": 0})
        (self.t / gt.PLAN_ADI).write_text(json.dumps(plan), encoding="utf-8")

    def test_F1_takma_ad_tum_silmeyi_reddeder_birebir_ad_kontrol_grubu(self):
        self.takma_ad_kur()
        vakalar = [("sap_scratch", "sap_scratch/x.abap", "KORU"), ("keepme", "keepme/k.txt", "açık iş çapası")]
        if self.bag_var:
            vakalar.append(("target", "target/t.txt", "şu bağ buraya işaret ediyor"))
        for ad, kanit, sebep in vakalar:
            for takma in (ad + ".", ad.upper()):
                self.plana_ekle(takma)
                r = self.sil()
                self.assertEqual(r.returncode, 2, (takma, self.cikti(r)))
                self.assertIn("takma ad", r.stderr)
                self.assertTrue((self.t / kanit).exists(), takma)
                self.assertTrue((self.t / "kok.log").exists(), takma)       # tüm silme reddedildi
            self.plana_ekle(ad)                                               # kontrol grubu: birebir ad
            r = self.sil()
            self.assertEqual(r.returncode, 0, (ad, self.cikti(r)))
            self.assertIn(f".tmp/{ad}  — {sebep}", r.stdout)
            self.assertTrue((self.t / kanit).exists(), ad)
            self.yaz(self.t / "kok.log", "k")
            eskit(self.t / "kok.log")
        if not self.bag_var:
            self.skipTest("ters bağ vakası ÖLÇÜLEMEDİ: bağ yaratılamadı (KORU + çapa vakaları koştu)")

    def test_F1_kisa_ad_8_3_reddedilir(self):
        if os.name != "nt":
            self.skipTest("8.3 kısa ad yalnız Windows")
        import ctypes
        self.takma_ad_kur()
        tampon = ctypes.create_unicode_buffer(1024)
        n = ctypes.windll.kernel32.GetShortPathNameW(str(self.t / "sap_scratch"), tampon, 1024)
        kisa = Path(tampon.value).name if n else ""
        if not kisa or kisa == "sap_scratch":
            self.skipTest("ÖLÇÜLEMEDİ: bu birimde 8.3 kısa ad kapalı")
        self.plana_ekle(kisa)
        r = self.sil()
        self.assertEqual(r.returncode, 2, (kisa, self.cikti(r)))
        self.assertIn("takma ad", r.stderr)
        self.assertTrue((self.t / "sap_scratch" / "x.abap").exists())

    def test_F1_kalkmis_girdi_artik_yok_tum_silmeyi_reddetmez(self):
        self.kur()
        self.izin_ver()
        self.listele()
        os.unlink(self.t / "kok.log")
        r = self.sil()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn(".tmp/kok.log  — artık yok", r.stdout)
        self.assertFalse((self.t / "eski").exists())

    # --- Ö2: sağ kalan mutantları öldüren testler ---
    def test_olc_bagin_icine_girmez(self):
        hedef = self.tmp / "dis-hedef"
        hedef.mkdir()
        self.yaz(hedef / "buyuk.bin", "x" * 1000)
        (self.t / "aday").mkdir()
        self.yaz(self.t / "aday" / "f.txt", "f")
        if not junction(self.t / "aday" / "bag", hedef):
            self.skipTest("ÖLÇÜLEMEDİ: bağ yaratılamadı (yetki)")
        o = gt.olc(str(self.t / "aday"))
        self.assertEqual((o["dosya"], o["boyut"], o["bag"]), (1, 1, 1), o)

    def test_on_kosul_realpath_dali_bag_tespiti_kacirsa_da_reddeder(self):
        os.rmdir(self.t)
        hedef = self.tmp / "baska"
        hedef.mkdir()
        if not junction(self.t, hedef):
            self.skipTest("ÖLÇÜLEMEDİ: bağ yaratılamadı (yetki)")
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(gt, "bag_mi", return_value=False):
            with self.assertRaises(gt.Red) as cm:
                gt.on_kosul(self.p)
        self.assertIn("proje kökü dışında", str(cm.exception))

    def test_plan_bayat_ve_uygulanmis_plan_red(self):
        self.kur()
        self.izin_ver()
        self.listele()
        plan = self.plan()
        plan["zaman"] -= (gt.PLAN_OMRU_DK + 1) * 60
        (self.t / gt.PLAN_ADI).write_text(json.dumps(plan), encoding="utf-8")
        r = self.sil()
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("dk eski", r.stderr)
        self.assertTrue((self.t / "eski").exists())
        self.listele()
        self.assertEqual(self.sil().returncode, 0)
        r = self.sil()
        self.assertEqual(r.returncode, 2)
        self.assertIn("zaten uygulandı", r.stderr)

    def test_plan_sonrasi_degisen_aday_atlanir(self):
        self.kur()
        self.izin_ver()
        self.listele()
        self.yaz(self.t / "eski" / "taze.txt", "t")        # aday plan sonrası değişti
        r = self.sil()
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("plan sonrası değişti", r.stdout)
        self.assertTrue((self.t / "eski" / "a.txt").exists())
        self.assertFalse((self.t / "kok.log").exists())

    # --- korumalar ------------------------------------------------------------------------------------------------
    def test_is_listesi_ve_devir_notu_capasi_korur(self):
        self.kur()
        hafiza = self.p / ".axet-code" / "memory"
        self.yaz(hafiza / "project_is-listesi.md", "- rapor — durum: test · ayrıntı: `.tmp/eski/a.txt`\n")
        self.yaz(hafiza / "project_devir-x.md", "Kanıt .tmp/kok.log içinde.\n")
        r = self.listele()
        self.assertEqual(self.plan()["adaylar"], [])
        self.assertIn("capa       .tmp/eski", r.stdout)
        self.assertIn("capa       .tmp/kok.log", r.stdout)

    def test_ters_bag_adayi_korur_ve_hedefe_dokunulmaz(self):
        self.kur()
        if not junction(self.p / "bag", self.t / "eski"):
            self.skipTest("ÖLÇÜLEMEDİ: bağ yaratılamadı (yetki)")
        self.izin_ver()
        r = self.listele()
        self.assertIn("ters-bag   .tmp/eski", r.stdout)
        self.assertEqual([a["yol"] for a in self.plan()["adaylar"]], ["kok.log"])
        self.assertEqual(self.sil().returncode, 0)
        self.assertTrue((self.t / "eski" / "a.txt").exists())

    def test_kaldir_bagin_icine_girmez_hedef_korunur(self):
        hedef = self.tmp / "dis-hedef"
        hedef.mkdir()
        self.yaz(hedef / "degerli.txt", "v")
        (self.t / "aday").mkdir()
        self.yaz(self.t / "aday" / "f.txt", "f")
        if not junction(self.t / "aday" / "bag", hedef):
            self.skipTest("ÖLÇÜLEMEDİ: bağ yaratılamadı (yetki)")
        hatalar: list[str] = []
        baglar: list[str] = []
        with mock.patch.dict(os.environ, self.env, clear=True):
            gt.kaldir(str(self.t / "aday"), os.path.realpath(self.t), hatalar, baglar)
        self.assertEqual(hatalar, [])
        self.assertFalse((self.t / "aday").exists())
        self.assertTrue((hedef / "degerli.txt").exists())
        self.assertEqual(len(baglar), 1, baglar)

    def test_kaldir_tmp_disina_cozulen_yolu_silmez(self):
        self.yaz(self.p / "dis.txt", "d")
        hatalar: list[str] = []
        with mock.patch.dict(os.environ, self.env, clear=True):
            gt.kaldir(str(self.p / "dis.txt"), os.path.realpath(self.t), hatalar)
            gt.kaldir(str(self.t), os.path.realpath(self.t), hatalar)       # .tmp'nin kendisi
        self.assertTrue((self.p / "dis.txt").exists() and self.t.is_dir())
        self.assertEqual(len(hatalar), 2, hatalar)

    # --- ön koşul reddi -------------------------------------------------------------------------------------------
    def red(self, proje: Path, *ek: str):
        r = self.calistir(BETIK, "--project-dir", str(proje), *ek)
        self.assertEqual(r.returncode, 2, self.cikti(r))
        return r.stderr

    def test_on_kosul_ev_dizini_kanitsiz_ve_template(self):
        self.env["USERPROFILE"] = self.env["HOME"] = str(self.p)
        self.assertIn("ev dizini", self.red(self.p))
        self.env["USERPROFILE"] = self.env["HOME"] = str(self.tmp / "_ev")
        kanitsiz = self.tmp / "kanitsiz"
        (kanitsiz / ".tmp").mkdir(parents=True)
        self.assertIn("kanıtlanamıyor", self.red(kanitsiz))
        # Gerçek dizinler: `--plan-yok` — koruma bir mutasyonla düşse bile oraya plan dosyası yazılmaz.
        self.assertIn("template klonunun kendisi", self.red(AXET_HOME, "--plan-yok"))
        self.assertIn("sürücü kökü", self.red(Path(os.path.abspath(os.sep)), "--plan-yok"))
        self.listele()                                                     # kontrol grubu: geçerli proje

    def test_on_kosul_tmp_bag_ya_da_dosya(self):
        os.rmdir(self.t)
        hedef = self.tmp / "baska"
        hedef.mkdir()
        if not junction(self.t, hedef):
            self.skipTest("ÖLÇÜLEMEDİ: bağ yaratılamadı (yetki)")
        self.assertIn("bir bağ", self.red(self.p))
        os.rmdir(self.t) if os.name == "nt" else os.unlink(self.t)
        self.yaz(self.t, "dosya")
        self.assertIn("dizin değil", self.red(self.p))

    # --- izin kuralı -----------------------------------------------------------------------------------------------
    def test_izin_desenleri_permissions_json_ile_ayni_ve_config_yolu_install_ile_ayni(self):
        import install
        kurallar = json.loads((AXET_HOME / "config" / "permissions.json").read_text(encoding="utf-8"))["rules"]
        for d in gt.SIL_IZIN_DESENLERI:
            self.assertEqual(kurallar["bash"].get(d), "ask", d)
        with mock.patch.dict(os.environ, self.env, clear=True):
            self.assertEqual(gt.global_config_yolu(), install.config_path())
            del os.environ["XDG_CONFIG_HOME"]
            self.assertEqual(gt.global_config_yolu(), install.config_path())

    def test_kazanan_karar_uzunluk_ve_esitlik(self):
        m = 'python "x/gecici_temizlik.py" --sil'
        self.assertEqual(gt.kazanan_karar({'*py" --sil*': "ask"}, m), "ask")
        self.assertIsNone(gt.kazanan_karar({"*rm -r *": "ask"}, m))
        self.assertEqual(gt.kazanan_karar({'*py" --sil*': "ask", "*temizlik.py*": "deny"}, m), "deny")
        self.assertEqual(gt.kazanan_karar({'*py" --sil*': "ask", "*x/gecici_*": "allow"}, m), "belirsiz")

    def test_proje_configindeki_uzun_allow_ask_i_ezerse_red(self):
        self.kur()
        self.izin_ver()
        self.yaz(self.p / ".axet-code.json", json.dumps(
            {"permissions": {"rules": {"bash": {"*gecici_temizlik.py*": "allow"}}}}))
        self.listele()
        r = self.sil()
        self.assertEqual(r.returncode, 2, self.cikti(r))
        self.assertIn("kazanan karar: allow", r.stderr)
        self.assertTrue((self.t / "eski").exists())

    # --- KORU taraması ---------------------------------------------------------------------------------------------
    def test_koru_taramasi_siniflanmamis_ad_yok_ve_kalibre(self):
        bulunan = gt.koru_taramasi(AXET_HOME)
        self.assertIn("sap_scratch", {a for a, _ in bulunan})              # doğru-pozitif: bilinen araç adı
        self.assertEqual(gt.siniflanmamis(bulunan), [], "yeni .tmp adı → SINIFLAMA'ya sınıfıyla ekle")
        sahte = self.tmp / "sahte"
        self.yaz(sahte / "scripts" / "a.py", 'p = kok / ".tmp" / "yeni_durum.json"\nq = ".tmp/baska-ad"\n')
        self.yaz(sahte / "scripts" / "tests" / "t.py", 'x = ".tmp/test-fikstur"\n')    # tests hariç
        eksik = {a for a, _ in gt.siniflanmamis(gt.koru_taramasi(sahte))}
        self.assertEqual(eksik, {"yeni_durum.json", "baska-ad"})


if __name__ == "__main__":
    unittest.main()

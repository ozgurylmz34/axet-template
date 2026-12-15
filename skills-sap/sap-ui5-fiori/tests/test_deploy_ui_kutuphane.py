#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""deploy_ui.py + verify_ui_static_assets.py — UI5 reuse library (`ui5.yaml type: library`) kipi (çevrimdışı).

  L1 proje_tipi: library / application / şema dışı tip / yinelenen anahtar (okunamazsa None ⇒ uygulama yolu)
  L2 prepare (`.library` zorunlu tanım dosyası stray sayılmaz): Flat dist HAZIR · Namespace dist (`dist/resources/`) İHLAL (deploy KOŞMAZ) · tip okunamayan library İHLAL + ipucu
  L3 verify: canlı library-preload.js == dist OK · farklı STALE
  L6 anlık görüntü yok iletisi kütüphanede `--anliksiz` yolunu gösterir; `anlik-kur` ÖLÇÜLEMEDİ (`.canli/` yazılmaz)
  L4 ⭐ `verify --tam` library'de ÖLÇÜLEMEDİ (rc=2) — sessizce PASS DEĞİL (anlık görüntü / tam liste library için ÖLÇÜLMEZ)
  L5 verify_ui_static_assets: kaynak kökü `src/<ns-yolu>` · Flat dist; Namespace dist OLCULEMEDI
KAPSAM — bakılmayan: gerçek BSP/ICF'de library yayını · `ui5 build` · deploy sonrası `.canli/` anlık görüntüsü (library'de yok).
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
import shutil
from pathlib import Path

import _helpers as H

sys.path.insert(0, str(H.SCRIPTS))


def _modul(ad, dosya):
    spec = importlib.util.spec_from_file_location(ad, H.SCRIPTS / dosya)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


D = _modul("deploy_ui_lib_t", "deploy_ui.py")
NS = "com/example/sd/reuse"
LIB_PRELOAD = b"//@ui5-bundle com/example/sd/reuse/library-preload.js\nsap.ui.require.preload({});\n"
LIB_YAML = 'specVersion: "4.0"\nmetadata:\n  name: com.example.sd.reuse\ntype: {tip}\n'


def lib_app(url: str = "http://127.0.0.1:1", tip: str = "library", flat: bool = True, ns_dist: bool = False,
            help_dosya: bytes | None = None) -> Path:
    kok = Path(tempfile.mkdtemp(prefix="ui5lib_")) / "ui_lib"
    kok.mkdir(parents=True)
    (kok / "ui5.yaml").write_text(LIB_YAML.format(tip=tip), encoding="utf-8")
    (kok / "ui5-deploy.yaml").write_text(H.DEPLOY_YAML.format(url=url, name="ZXX001_UILIB"), encoding="utf-8")
    (kok / "package.json").write_text('{"name":"ui_lib","scripts":{"build":"ui5 build --output-style Flat --dest dist"}}',
                                      encoding="utf-8")
    src = kok / "src" / NS
    src.mkdir(parents=True)
    (src / ".library").write_text("<library/>\n", encoding="utf-8")
    (src / "library.js").write_text("sap.ui.define([],function(){});\n", encoding="utf-8")
    if help_dosya is not None:
        (src / "help").mkdir()
        (src / "help" / "a.html").write_bytes(help_dosya)
    dist = kok / "dist"
    dist.mkdir()
    if ns_dist:
        (dist / "resources" / NS).mkdir(parents=True)
        (dist / "resources" / NS / "library-preload.js").write_bytes(LIB_PRELOAD)
    if flat:
        (dist / "library-preload.js").write_bytes(LIB_PRELOAD)
        (dist / ".library").write_text("<library/>\n", encoding="utf-8")
        if help_dosya is not None:
            (dist / "help").mkdir()
            (dist / "help" / "a.html").write_bytes(help_dosya)
    return kok


def sil(app: Path) -> None:
    shutil.rmtree(app.parent, ignore_errors=True)


class TestKutuphaneKipi(unittest.TestCase):
    def test_L1_proje_tipi(self):
        """stdlib okuma (PyYAML'sız da çalışır — L1b): okunamayan her şey None ⇒ uygulama yolu, SESSİZ KÜTÜPHANE YOK."""
        app = lib_app()
        vaka = {}
        try:
            def tip(metin: str, bayt: bytes | None = None):
                (app / "ui5.yaml").write_bytes(bayt if bayt is not None else metin.encode("utf-8"))
                return D.proje_tipi(app)[0]
            vaka["library"] = tip(LIB_YAML.format(tip="library")) == "library"
            vaka["application"] = tip(LIB_YAML.format(tip="application")) == "application"
            vaka["şema dışı tip"] = tip(LIB_YAML.format(tip="Library")) is None
            vaka["yinelenen anahtar"] = tip(LIB_YAML.format(tip="library") + "type: application\n") is None
            vaka["tırnaklı + satır sonu yorumu"] = tip('specVersion: "4.0"\ntype: "library"   # kütüphane\n') == "library"
            vaka["--- ile başlayan tek belge"] = tip("---\n" + LIB_YAML.format(tip="library")) == "library"
            vaka["çoklu belge: biri extension"] = tip(LIB_YAML.format(tip="library") + "---\nspecVersion: \"4.0\"\nkind: extension\ntype: task\nmetadata:\n  name: x\n") == "library"
            vaka["çoklu belge: iki project"] = tip(LIB_YAML.format(tip="library") + "---\n" + LIB_YAML.format(tip="application")) is None
            vaka["boş belge"] = tip(LIB_YAML.format(tip="library") + "---\n") is None
            vaka["type yok"] = tip('specVersion: "4.0"\nmetadata:\n  name: x\n') is None
            vaka["akış stili {type: library}"] = tip("{type: library, specVersion: '4.0'}\n") is None
            vaka["alt anahtar type (üst seviye değil)"] = tip('specVersion: "4.0"\nbuilder:\n  type: library\n') is None
            vaka["okunamayan bayt (UTF-8 değil)"] = tip("", bytes([0xff, 0xfe, 0x00, 0x80, 0x81])) is None
            (app / "ui5.yaml").unlink()
            vaka["ui5.yaml yok"] = D.proje_tipi(app)[0] is None
        finally:
            sil(app)
        dus = [k for k, v in vaka.items() if not v]
        H.kaydet("library L1: proje_tipi stdlib — library/application/şema dışı/yinelenen/çoklu belge/boş/okunamayan", "OK", str(dus)[:60], not dus)
        self.assertFalse(dus, dus)

    def test_L1b_proje_tipi_pyyaml_olmadan_calisir(self):
        """F1: tip tespiti PyYAML'a bağlı DEĞİL — `import yaml` engellenmiş süreçte library tanınır."""
        app = lib_app()
        try:
            kod = ("import sys; sys.modules['yaml'] = None; sys.path.insert(0, sys.argv[1]); import deploy_ui as D; "
                   "print(D.proje_tipi(__import__('pathlib').Path(sys.argv[2]))[0]); print('yaml' in sys.modules and sys.modules['yaml'] is not None)")
            r = subprocess.run([sys.executable, "-c", kod, str(H.SCRIPTS), str(app)], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=60)
        finally:
            sil(app)
        satir = (r.stdout or "").split()
        ok = r.returncode == 0 and satir[:2] == ["library", "False"]
        H.kaydet("library L1b: proje_tipi PyYAML'sız (import yaml engelli) library tanır", "library", str(satir)[:40], ok)
        self.assertTrue(ok, (r.stdout, r.stderr[-300:]))

    def test_L2_prepare_flat_hazir_namespace_ihlal(self):
        app, ns = lib_app(), lib_app(flat=False, ns_dist=True)
        bozuk = lib_app(tip="Library")      # tip okunamaz ⇒ uygulama yolu ⇒ Component-preload.js yok
        try:
            rc1, o1 = H.kos("deploy_ui.py", "prepare", app, "--no-build")
            rc2, o2 = H.kos("deploy_ui.py", "prepare", ns, "--no-build")
            rc3, o3 = H.kos("deploy_ui.py", "prepare", bozuk, "--no-build")
        finally:
            sil(app); sil(ns); sil(bozuk)
        ok1 = rc1 == 0 and "[HAZIR]" in o1 and "[İHLAL]" not in o1
        ok2 = rc2 == 1 and "dist/resources/ VAR" in o2 and "Flat" in o2
        ok3 = rc3 == 1 and "webapp/ yok" in o3 and "library ise ui5.yaml tipi okunamadı" in o3
        H.kaydet("library L2: prepare Flat HAZIR · Namespace İHLAL · tipi okunamayan library İHLAL+ipucu", "OK", str((rc1, rc2, rc3)), ok1 and ok2 and ok3)
        self.assertTrue(ok1, o1)
        self.assertTrue(ok2, o2)
        self.assertTrue(ok3, o3)

    def _verify(self, canli: bytes | None, *ek):
        yol = "/sap/bc/ui5_ui5/sap/zxx001_uilib/library-preload.js"
        with H.SahteSunucu({} if canli is None else {yol: canli}) as srv:
            app = lib_app(url=srv.url)
            try:
                return H.kos("deploy_ui.py", "verify", app, *ek, kimlik=True)
            finally:
                sil(app)

    def test_L3_verify_ok_ve_stale(self):
        rc1, o1 = self._verify(LIB_PRELOAD)
        rc2, o2 = self._verify(LIB_PRELOAD.replace(b"preload({})", b"preload({'x':1})"))
        ok = rc1 == 0 and "[OK]" in o1 and rc2 == 1 and "[STALE]" in o2
        H.kaydet("library L3: verify library-preload.js == dist OK · farklı STALE", "OK", str((rc1, rc2)), ok)
        self.assertTrue(ok, (o1, o2))

    def test_L4_verify_tam_kutuphanede_olculemedi_sessiz_pass_degil(self):
        rc, out = self._verify(LIB_PRELOAD, "--tam")
        ok = rc == 2 and "[ÖLÇÜLEMEDİ]" in out and "library: tam dosya listesi kıyası aXet'te desteklenmiyor" in out \
            and "[OK]" not in out
        H.kaydet("library L4: verify --tam library'de ÖLÇÜLEMEDİ (rc=2), sessiz PASS değil", "rc=2", f"rc={rc}", ok)
        self.assertTrue(ok, out)

    def test_L4b_tam_liste_fonksiyonu_olculemedi_doner(self):
        app = lib_app()
        try:
            durum, not_, canli = D.tam_liste(app, {}, ("u", "p"), False, D.preload_karsilastir)
        finally:
            sil(app)
        ok = durum == "OLCULEMEDI" and canli is None
        H.kaydet("library L4b: tam_liste(library) → OLCULEMEDI, canlı yok (anlık görüntü yazılamaz)", "OLCULEMEDI", durum, ok)
        self.assertTrue(ok)

    def test_L5_statik_varlik_kaynak_koku_src_ns(self):
        html = b"<html>a</html>\n"
        yol = "/sap/bc/ui5_ui5/sap/zxx001_uilib/help/a.html"
        with H.SahteSunucu({yol: html}) as srv:
            ok_app = lib_app(url=srv.url, help_dosya=html)
            ns_app = lib_app(url=srv.url, help_dosya=html, flat=False, ns_dist=True)
            try:
                rc1, o1 = H.kos("verify_ui_static_assets.py", ok_app, kimlik=True)
                rc2, o2 = H.kos("verify_ui_static_assets.py", ns_app, kimlik=True)
            finally:
                sil(ok_app); sil(ns_app)
        ok = rc1 == 0 and "1/1 dosya canlıda AYNI" in o1 and rc2 == 2 and "Namespace düzeninde" in o2
        H.kaydet("library L5: statik varlık src/<ns> kaynak kökü OK · Namespace dist ÖLÇÜLEMEDİ", "OK", str((rc1, rc2)), ok)
        self.assertTrue(ok, (o1, o2))

    def test_L6_anlik_goruntu_yok_iletisi_kutuphanede_anliksiz_yolunu_gosterir(self):
        """F2/F3: kütüphanede FAIL iletisi `anlik-kur`/`indir` ÖNERMEZ (çıkmaz), `--anliksiz` + teyit yolunu gösterir;
        'deploy sonrası anlık görüntü kurulur' yalnız uygulamada basılır."""
        lib, uyg = lib_app(), H.gecici_app()
        try:
            l_fail = D.anliksiz_mesaji(lib)
            u_fail = D.anliksiz_mesaji(uyg)
            l_ilk, u_ilk = D.anliksiz_mesaji(lib, ilk_deploy=True), D.anliksiz_mesaji(uyg, ilk_deploy=True)
            l_ack, u_ack = D.anliksiz_mesaji(lib, anliksiz=True), D.anliksiz_mesaji(uyg, anliksiz=True)
        finally:
            sil(lib)
            H.temizle(uyg)
        ok = ("--anliksiz" in l_fail and "KURULMAZ" in l_fail and "indir" in l_fail and "anlik-kur" in l_fail
              and "Önce:" not in l_fail                                   # uygulamadaki "Önce: python …anlik-kur" komutu YOK
              and "Önce:" in u_fail and 'fetch_ui_source.py' in u_fail    # uygulama iletisi değişmedi
              and "anlık görüntü kurulur" not in l_ilk and "anlık görüntü kurulur" in u_ilk
              and "anlık görüntü kurulur" not in l_ack and "anlık görüntü kurulur" in u_ack)
        H.kaydet("library L6: anlık görüntü yok iletisi kütüphanede --anliksiz yolu, anlik-kur önerilmez; 'kurulur' yalnız uygulamada", "OK", "OK" if ok else "FAIL", ok)
        self.assertTrue(ok, (l_fail, l_ilk, l_ack))

    def test_L6b_anlik_kur_kutuphanede_olculemedi_canli_yazmaz(self):
        """F2: `fetch_ui_source.py anlik-kur` kütüphanede `deploy_ui.tam_liste` ile AYNI kural: ÖLÇÜLEMEDİ (rc=2), `.canli/` YAZMAZ."""
        app = lib_app()
        try:
            rc, out = H.kos("fetch_ui_source.py", "anlik-kur", app, kimlik=True)
            canli_var = (app / ".canli").exists()
        finally:
            sil(app)
        ok = rc == 2 and "[ÖLÇÜLEMEDİ]" in out and "--anliksiz" in out and not canli_var
        H.kaydet("library L6b: anlik-kur kütüphanede ÖLÇÜLEMEDİ rc=2, .canli/ yazılmaz", "rc=2", f"rc={rc} canli={canli_var}", ok)
        self.assertTrue(ok, out)


if __name__ == "__main__":
    unittest.main()

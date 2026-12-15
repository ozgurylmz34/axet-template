#!/usr/bin/env python3
"""sap-abapgit-delivery çevrimdışı testleri (stdlib unittest; SAP bağlantısı yok).

    python skills-sap/sap-abapgit-delivery/tests/run_tests.py

Fikstürler SENTETİKTİR: abapGit dosya adı kalıbına uyan, denetim kurallarını tetiklemeye yetecek kadar XML/ABAP;
gerçek bir SAP dışa aktarımının tam şeması değildir. Çıkış: 0 tümü geçti · 1 en az bir başarısız.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "abapgit_zip.py"

DOT = """<?xml version="1.0" encoding="utf-8"?>
<asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
 <asx:values>
  <DATA>
   <MASTER_LANGUAGE>{lang}</MASTER_LANGUAGE>
   <STARTING_FOLDER>/src/</STARTING_FOLDER>
   <FOLDER_LOGIC>PREFIX</FOLDER_LOGIC>
  </DATA>
 </asx:values>
</asx:abap>
"""
CLAS_XML = """<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_CLAS">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <VSEOCLASS>
    <CLSNAME>{name}</CLSNAME>
    <LANGU>{lang}</LANGU>
    <DESCRIPT>{descript}</DESCRIPT>
   </VSEOCLASS>
  </asx:values>
 </asx:abap>
</abapGit>
"""
DTEL_XML = """<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DTEL">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD04V>
    <ROLLNAME>ZDEMO_DTEL</ROLLNAME>
    <DDLANGUAGE>T</DDLANGUAGE>
    <DDTEXT>Demo alanı</DDTEXT>
{labels}
   </DD04V>
  </asx:values>
 </asx:abap>
</abapGit>
"""
FULL_LABELS = ("    <REPTEXT>Demo</REPTEXT>\n    <SCRTEXT_S>Demo</SCRTEXT_S>\n"
               "    <SCRTEXT_M>Demo alan</SCRTEXT_M>\n    <SCRTEXT_L>Demo alanı</SCRTEXT_L>")
ABAP_OK = "CLASS zcl_demo DEFINITION.\nENDCLASS.\nCLASS zcl_demo IMPLEMENTATION.\nENDCLASS.\n"


def run(*args, script: Path = SCRIPT, env_extra: dict | None = None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    env.pop("AXET_SAP_PROJECT_DIR", None)   # Z229: ad politikasının proje kökü testte açıkça verilir
    env.update(env_extra or {})
    p = subprocess.run([sys.executable, str(script)] + [str(a) for a in args], capture_output=True, text=True,
                       encoding="utf-8", stdin=subprocess.DEVNULL, env=env, timeout=120)
    return p.returncode, p.stdout, p.stderr


def make_export(path: Path, lang: str = "T", extra: dict | None = None) -> None:
    members = {
        ".abapgit.xml": DOT.format(lang=lang),
        "src/zcl_demo.clas.abap": ABAP_OK,
        "src/zcl_demo.clas.xml": CLAS_XML.format(name="ZCL_DEMO", lang="T", descript="Demo sınıfı"),
        "src/zdemo_dtel.dtel.xml": DTEL_XML.format(labels=FULL_LABELS),
        "README.md": "kök dosyası: başlangıç klasörü dışında, alınmamalı\n",
    }
    members.update(extra or {})
    with zipfile.ZipFile(path, "w") as zf:
        for name, text in members.items():
            zf.writestr(name, text)


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.d = Path(self._tmp.name)
        self.ws = self.d / "ws"
        self.project = self.d / "proje"
        self.project.mkdir()
        self.set_language("TR")
        self.export = self.d / "export.zip"
        make_export(self.export)
        rc, out, err = run("unpack", self.export, "--root", self.ws)
        self.assertEqual(rc, 0, err)

    def tearDown(self):
        self._tmp.cleanup()

    def set_language(self, value: str) -> None:
        (self.project / "sap-project.json").write_text(json.dumps({"master_language": value}), encoding="utf-8")

    def write(self, rel: str, text: str, newline: str = "\n") -> None:
        p = self.ws / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.replace("\n", newline).encode("utf-8"))

    def check(self, *args):
        # Z229: ad politikası proje kökünü env'den (yoksa cwd'den) çözer ve `--project-dir` ondan farklıysa namespace
        # kabulünü KAPATIR ⇒ test kökü açıkça verilir (çalışma dizinindeki olası `.conn_adt` sonucu değiştirmesin).
        rc, out, err = run("check", "--root", self.ws, "--project-dir", self.project, "--json", *args,
                           env_extra={"AXET_SAP_PROJECT_DIR": str(self.project)})
        self.assertIn(rc, (0, 2), err)
        data = json.loads(out)
        return rc, data, {f["code"] for f in data["findings"] if f["level"] == "FAIL"}, \
            {f["code"] for f in data["findings"] if f["level"] == "WARN"}


class UnpackTests(Base):
    def test_baseline_and_starting_folder(self):
        base = json.loads((self.ws / ".abapgit-baseline.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(base["files"]), [".abapgit.xml", "src/zcl_demo.clas.abap", "src/zcl_demo.clas.xml",
                                                 "src/zdemo_dtel.dtel.xml"])
        self.assertFalse((self.ws / "README.md").exists())

    def test_zip_slip_refused_before_writing(self):
        evil = self.d / "evil.zip"
        with zipfile.ZipFile(evil, "w") as zf:
            zf.writestr(".abapgit.xml", DOT.format(lang="T"))
            zf.writestr("src/zok.clas.abap", ABAP_OK)
            zf.writestr("../kacak.txt", "x")
        target = self.d / "ws2"
        rc, _, err = run("unpack", evil, "--root", target)
        self.assertEqual(rc, 2)
        self.assertIn("güvensiz", err)
        self.assertFalse(target.exists())
        self.assertFalse((self.d / "kacak.txt").exists())

    def test_local_change_not_overwritten_without_force(self):
        self.write("src/zcl_demo.clas.abap", ABAP_OK + "* yerel\n")
        rc, _, err = run("unpack", self.export, "--root", self.ws)
        self.assertEqual(rc, 2)
        self.assertIn("* yerel", (self.ws / "src/zcl_demo.clas.abap").read_text(encoding="utf-8"))
        self.assertEqual(run("unpack", self.export, "--root", self.ws, "--force")[0], 0)
        self.assertNotIn("* yerel", (self.ws / "src/zcl_demo.clas.abap").read_text(encoding="utf-8"))

    def test_not_an_abapgit_zip(self):
        bad = self.d / "bad.zip"
        with zipfile.ZipFile(bad, "w") as zf:
            zf.writestr("src/x.txt", "x")
        self.assertEqual(run("unpack", bad, "--root", self.d / "ws3")[0], 1)


class PackTests(Base):
    def test_happy_path_lf_siblings_manifest(self):
        self.write("src/zcl_demo.clas.abap", ABAP_OK + "METHOD x.\n  UPDATE zdemo_tab SET durum = 'A'.\nENDMETHOD.\n",
                   newline="\r\n")
        out_zip = self.d / "teslim.zip"
        rc, out, err = run("pack", "--root", self.ws, "--all", "--project-dir", self.project, "--out", out_zip, "-m", "test")
        self.assertEqual(rc, 0, out + err)
        self.assertIn("KAPSAM", out)
        self.assertIn("Import zip", out)
        with zipfile.ZipFile(out_zip) as zf:
            names = sorted(zf.namelist())
            self.assertEqual(names, [".abapgit.xml", ".axet-abapgit-manifest.json", "src/zcl_demo.clas.abap",
                                     "src/zcl_demo.clas.xml"])
            self.assertNotIn(b"\r", zf.read("src/zcl_demo.clas.abap"))
            manifest = json.loads(zf.read(".axet-abapgit-manifest.json"))
        self.assertEqual(manifest["note"], "test")
        self.assertEqual(sorted(manifest["files"]), ["src/zcl_demo.clas.abap", "src/zcl_demo.clas.xml"])
        rc, _, _ = run("pack", "--root", self.ws, "--all", "--project-dir", self.project, "--out", out_zip)
        self.assertEqual(rc, 3)  # var olan çıktı --force olmadan ezilmez

    def test_nothing_changed_is_denied(self):
        rc, data, fails, _ = self.check("--all")
        self.assertEqual(rc, 2)
        self.assertIn("empty_selection", fails)

    def test_fail_blocks_zip(self):
        self.write("src/mara.tabl.xml", "<abapGit><DD02V><TABNAME>MARA</TABNAME></DD02V></abapGit>\n")
        rc, out, err = run("pack", "--root", self.ws, "--files", "src/mara.tabl.xml", "--project-dir", self.project)
        self.assertEqual(rc, 2)
        self.assertIn("ADR_0005_A", out)
        self.assertFalse((self.ws / "dist").exists())


class RuleTests(Base):
    def test_standard_object_A(self):
        self.write("src/mara.tabl.xml", "<abapGit><DD02V><DDTEXT>x</DDTEXT></DD02V></abapGit>\n")
        self.assertIn("ADR_0005_A", self.check("--files", "src/mara.tabl.xml")[2])

    def declare_namespaces(self, *namespaces: str, conn: bool = True) -> None:
        (self.project / "sap-project.json").write_text(
            json.dumps({"master_language": "TR", "customer_namespaces": list(namespaces)}), encoding="utf-8")
        if conn:
            (self.project / ".conn_adt").write_text("", encoding="utf-8")

    def a_fail_messages(self, *files: str) -> list[str]:
        _, data, _, _ = self.check("--files", *files)
        return [f["message"] for f in data["findings"] if f["code"] == "ADR_0005_A"]

    @staticmethod
    def denied_objects(msgs: list[str]) -> set[str]:
        """FAIL mesajındaki nesne adları (aynı nesnenin kardeş dosyası da seçime eklenir → nesne başına tekilleşir)."""
        return {m.split(" ", 1)[0] for m in msgs}

    def test_customer_namespaces_and_lock_object_allowed(self):
        """Z229: namespace kararı foundation `ad_politikasi`'ndan — bildirilmiş `/NSPC/` (XML `#ns#` ve JSON `(ns)`)
        ve EZ kilit nesnesi kabul; bildirilmemiş SAP namespace'i RED."""
        self.declare_namespaces("/NSPC/")
        self.write("src/#nspc#cl_x.clas.abap", ABAP_OK)
        self.write("src/#nspc#cl_x.clas.xml", CLAS_XML.format(name="/NSPC/CL_X", lang="T", descript="x"))
        self.write("src/(nspc)demo.intf.json", "{}\n")
        self.write("src/ezdemo_lock.enqu.xml", "<abapGit><DD25V><DDTEXT>Kilit</DDTEXT></DD25V></abapGit>\n")
        self.write("src/#sapns#cl_y.clas.xml", CLAS_XML.format(name="/SAPNS/CL_Y", lang="T", descript="y"))
        self.assertEqual(self.a_fail_messages("src/#nspc#cl_x.clas.abap", "src/(nspc)demo.intf.json",
                                              "src/ezdemo_lock.enqu.xml"), [])
        msgs = self.a_fail_messages("src/#sapns#cl_y.clas.xml")
        self.assertEqual(self.denied_objects(msgs), {"/SAPNS/CL_Y"}, msgs)
        self.assertTrue(all("bildirilmemiş" in m for m in msgs), msgs)

    def test_undeclared_z_namespace_is_denied(self):
        """Z229 DAVRANIŞ DEĞİŞİKLİĞİ: eski kod namespace'in ilk harfine bakıyordu (`/ZNS/` Z ile başlıyor → kabul;
        fail-open). Namespace müşteriye ait olduğunu `customer_namespaces` bildirimi söyler, harfi değil."""
        self.declare_namespaces("/NSPC/")
        self.write("src/#zns#cl_x.clas.abap", ABAP_OK)
        self.write("src/#zns#cl_x.clas.xml", CLAS_XML.format(name="/ZNS/CL_X", lang="T", descript="x"))
        msgs = self.a_fail_messages("src/#zns#cl_x.clas.abap")
        self.assertEqual(self.denied_objects(msgs), {"/ZNS/CL_X"}, msgs)
        self.assertTrue(all("bildirilmemiş" in m for m in msgs), msgs)

    def test_namespace_without_connection_file_declaration_suffices(self):
        """Z257 (kullanıcı kararı 2026-12-15 "bildirim yeterli"): bağlantısız (`.conn_adt` yok) projede
        `sap-project.json` bildirimi yeterli → bildirilmiş `/NSPC/` KABUL; bildirilmemiş `/ZNS/` (Z229) RED."""
        self.declare_namespaces("/NSPC/", conn=False)
        self.write("src/#nspc#cl_x.clas.abap", ABAP_OK)
        self.write("src/#nspc#cl_x.clas.xml", CLAS_XML.format(name="/NSPC/CL_X", lang="T", descript="x"))
        self.write("src/#zns#cl_x.clas.abap", ABAP_OK)
        self.write("src/#zns#cl_x.clas.xml", CLAS_XML.format(name="/ZNS/CL_X", lang="T", descript="x"))
        self.write("src/zcl_demo.clas.abap", ABAP_OK + "* değişti\n")
        self.assertFalse((self.project / ".conn_adt").exists())
        msgs = self.a_fail_messages("src/#nspc#cl_x.clas.abap", "src/#zns#cl_x.clas.abap", "src/zcl_demo.clas.abap")
        self.assertEqual(self.denied_objects(msgs), {"/ZNS/CL_X"}, msgs)
        self.assertTrue(all("bildirilmemiş" in m for m in msgs), msgs)

    def test_namespace_without_connection_file_and_declaration_is_denied(self):
        """Z257 kontrol grubu: bağlantısız + bildirim YOK → namespace RED (davranış değişmedi); Z/Y etkilenmez."""
        (self.project / "sap-project.json").write_text(json.dumps({"master_language": "TR"}), encoding="utf-8")
        self.write("src/#nspc#cl_x.clas.abap", ABAP_OK)
        self.write("src/#nspc#cl_x.clas.xml", CLAS_XML.format(name="/NSPC/CL_X", lang="T", descript="x"))
        self.write("src/zcl_demo.clas.abap", ABAP_OK + "* değişti\n")
        self.assertFalse((self.project / ".conn_adt").exists())
        msgs = self.a_fail_messages("src/#nspc#cl_x.clas.abap", "src/zcl_demo.clas.abap")
        self.assertEqual(self.denied_objects(msgs), {"/NSPC/CL_X"}, msgs)
        self.assertTrue(all("bildirilmemiş" in m for m in msgs), msgs)

    def _two_projects_check(self, *extra: str, env_project: Path) -> list[str]:
        """A = self.project (`/NSA/` bildirili), B = başka proje (`/NSB/` bildirili); ikisi de bağlantısız. Çalışma
        alanında iki namespace'li nesne var; `check` env'i B'yi gösterirken koşar."""
        self.declare_namespaces("/NSA/", conn=False)
        b = self.d / "B"
        b.mkdir(exist_ok=True)
        (b / "sap-project.json").write_text(
            json.dumps({"master_language": "TR", "customer_namespaces": ["/NSB/"]}), encoding="utf-8")
        for ns in ("nsa", "nsb"):
            self.write(f"src/#{ns}#cl_x.clas.abap", ABAP_OK)
            self.write(f"src/#{ns}#cl_x.clas.xml", CLAS_XML.format(name=f"/{ns.upper()}/CL_X", lang="T", descript="x"))
        rc, out, err = run("check", "--root", self.ws, "--json", "--files", "src/#nsa#cl_x.clas.abap",
                           "src/#nsb#cl_x.clas.abap", *extra, env_extra={"AXET_SAP_PROJECT_DIR": str(env_project)})
        self.assertIn(rc, (0, 2), err)
        return [f["message"] for f in json.loads(out)["findings"] if f["code"] == "ADR_0005_A"]

    def test_project_dir_overrides_env_project(self):
        """N2b (inceleme E2): `--project-dir A` verilir, env başka projeyi (B) gösterir → karar A'nın bildirimiyle:
        `/NSA/` KABUL, `/NSB/` RED (bildirilmemiş). Eskiden verilen kök env kökünden ayrıştığı için A'nın kendi
        namespace'i de RED alıyordu ('farklı — KAPALI')."""
        msgs = self._two_projects_check("--project-dir", self.project, env_project=self.d / "B")
        self.assertEqual(self.denied_objects(msgs), {"/NSB/CL_X"}, msgs)
        self.assertTrue(all("bildirilmemiş" in m for m in msgs), msgs)

    def test_without_project_dir_running_project_declaration_applies(self):
        """N2b (inceleme Ö1/E5): `--project-dir` verilmezse karar komutun koştuğu projenin (env → cwd) bildirimiyle
        verilir — burada B: `/NSB/` KABUL, `/NSA/` RED. Bu yüzden başka projenin çalışma alanı denetlenirken
        `--project-dir` verilmelidir (SKILL.md §Rules A)."""
        msgs = self._two_projects_check(env_project=self.d / "B")
        self.assertEqual(self.denied_objects(msgs), {"/NSA/CL_X"}, msgs)

    def test_namespace_body_must_be_valid(self):
        """Bildirilmiş namespace'te de gövde A-Z 0-9 _ olmalı (`musteri_adi_mi`)."""
        self.declare_namespaces("/NSPC/")
        self.write("src/#nspc#cl-x.clas.xml", CLAS_XML.format(name="/NSPC/CL-X", lang="T", descript="x"))
        self.assertEqual(self.denied_objects(self.a_fail_messages("src/#nspc#cl-x.clas.xml")), {"/NSPC/CL-X"})

    def test_non_ascii_name_denied_before_upper(self):
        """F2: `.upper()` ASCII dışı harfi başka bir ASCII ada çevirir (`ß`→`SS`, `ﬁ`→`FI`, `ſ`→`S`, `ı`→`I`); ad
        büyütülmeden önce denetlenir ⇒ RED. KONTROL GRUBU: ASCII Z/Y ve bildirilmiş `#nspc#` adı aynen KABUL."""
        self.declare_namespaces("/NSPC/")
        dort = ["src/zcl_\u00df.clas.abap", "src/zcl_\ufb01x.clas.abap", "src/#n\u017fpc#cl_x.clas.abap",
                "src/zcl_\u0131x.clas.abap"]
        kontrol = ["src/zcl_ascii.clas.abap", "src/#nspc#cl_x.clas.abap"]
        for rel in dort + kontrol:
            self.write(rel, ABAP_OK + "* değişti\n")
        _, data, _, _ = self.check("--files", *dort, *kontrol)
        reddedilen = {f["file"] for f in data["findings"] if f["code"] == "ADR_0005_A"}
        self.assertEqual(reddedilen, set(dort), data["findings"])
        mesaj = [f["message"] for f in data["findings"] if f["code"] == "ADR_0005_A"]
        self.assertTrue(all("ASCII dışı" in m for m in mesaj), mesaj)

    def test_policy_unavailable_namespace_fail_closed(self):
        """Foundation yoksa (kopya betik): Z/Y yerel desenle sürer, namespace'li nesne RED."""
        fake = self.d / "kopya_ns" / "skills-sap" / "sap-abapgit-delivery" / "scripts" / "abapgit_zip.py"
        fake.parent.mkdir(parents=True)
        shutil.copy(SCRIPT, fake)
        self.declare_namespaces("/NSPC/")
        self.write("src/#nspc#cl_x.clas.xml", CLAS_XML.format(name="/NSPC/CL_X", lang="T", descript="x"))
        self.write("src/zdemo_dtel.dtel.xml", DTEL_XML.format(labels=FULL_LABELS).replace("Demo alanı<", "Demo 2<"))
        rc, out, err = run("check", "--root", self.ws, "--files", "src/#nspc#cl_x.clas.xml", "src/zdemo_dtel.dtel.xml",
                           "--project-dir", self.project, "--json", script=fake,
                           env_extra={"AXET_SAP_PROJECT_DIR": str(self.project)})
        a = [f for f in json.loads(out)["findings"] if f["code"] == "ADR_0005_A"]
        self.assertEqual([f["file"] for f in a], ["src/#nspc#cl_x.clas.xml"], (out, err))
        self.assertIn("ad politikası", a[0]["message"])

    def test_package_definition_C(self):
        self.write("src/package.devc.xml", "<abapGit><DEVC><CTEXT>Paket</CTEXT></DEVC></abapGit>\n")
        self.assertIn("ADR_0005_C_package", self.check("--files", "src/package.devc.xml")[2])

    def test_new_subfolder_C(self):
        self.write("src/alt/zcl_yeni.clas.abap", ABAP_OK)
        self.write("src/alt/zcl_yeni.clas.xml", CLAS_XML.format(name="ZCL_YENI", lang="T", descript="Yeni"))
        _, _, fails, _ = self.check("--all")
        self.assertIn("ADR_0005_C_subpackage", fails)
        rc, _, fails, _ = self.check("--all", "--subpackages-exist")
        self.assertNotIn("ADR_0005_C_subpackage", fails)
        self.assertEqual(rc, 0)

    def test_metadata_missing(self):
        self.write("src/zcl_metasiz.clas.abap", ABAP_OK)
        self.assertIn("metadata_missing", self.check("--files", "src/zcl_metasiz.clas.abap")[2])

    def test_direct_standard_table_write_B(self):
        self.write("src/zcl_demo.clas.abap", ABAP_OK + "METHOD x.\n  UPDATE mara SET matkl = 'X' WHERE matnr = '1'.\nENDMETHOD.\n")
        rc, data, fails, _ = self.check("--all")
        self.assertIn("ADR_0005_B", fails)
        self.assertEqual(rc, 2)

    def test_scanner_unavailable_is_fail_closed(self):
        fake = self.d / "kopya" / "skills-sap" / "sap-abapgit-delivery" / "scripts" / "abapgit_zip.py"
        fake.parent.mkdir(parents=True)
        shutil.copy(SCRIPT, fake)
        self.write("src/zcl_demo.clas.abap", ABAP_OK + "* değişti\n")
        rc, out, _ = run("check", "--root", self.ws, "--all", "--project-dir", self.project, "--json", script=fake)
        self.assertEqual(rc, 2)
        self.assertIn("std_dml_scan_unavailable", {f["code"] for f in json.loads(out)["findings"]})

    def test_dml_scanner_runtime_error_is_structured_fail(self):
        """Z117ⓔ: Yasak B tarayıcısı YÜKLENİR ama `tara` çalışırken patlar → traceback + rc=1 değil (önceki hâl:
        `hits = tara(text, None)` try'sızdı), yapılandırılmış `std_dml_scan_unavailable` FAIL; ZIP üretilmez."""
        base = self.d / "kopya4" / "skills-sap"
        fake = base / "sap-abapgit-delivery" / "scripts" / "abapgit_zip.py"
        fake.parent.mkdir(parents=True)
        shutil.copy(SCRIPT, fake)
        pkg = base / "sap-adt-foundation" / "scripts" / "sapadt"
        pkg.mkdir(parents=True)
        (pkg / "__init__.py").write_text("", encoding="utf-8")
        (pkg / "std_dml_scan.py").write_text(
            "def tara(kaynak, object_type=None):\n    raise RuntimeError('bozuk tarayici')\n\n"
            "def mesaj(bulgular):\n    return ''\n", encoding="utf-8")
        self.write("src/zcl_demo.clas.abap", ABAP_OK + "* değişti\n")
        rc, out, err = run("check", "--root", self.ws, "--files", "src/zcl_demo.clas.abap", "--project-dir",
                           self.project, "--json", script=fake)
        self.assertEqual(rc, 2, (out, err))
        self.assertNotIn("Traceback", err)
        bulgu = [f for f in json.loads(out)["findings"] if f["code"] == "std_dml_scan_unavailable"]
        self.assertTrue(bulgu, out)
        self.assertEqual(bulgu[0]["level"], "FAIL", bulgu)
        self.assertIn("RuntimeError", bulgu[0]["message"])
        rc, out, err = run("pack", "--root", self.ws, "--files", "src/zcl_demo.clas.abap", "--project-dir",
                           self.project, script=fake)
        self.assertEqual(rc, 2, (out, err))
        self.assertNotIn("Traceback", err)
        self.assertFalse((self.ws / "dist").exists())

    def test_standard_extension_A(self):
        """Z104: Z adlı obje içinden standart objeyi genişletme — foundation tarayıcısı (yazma kapısıyla aynı)."""
        self.write("src/zzavbak.tabl.xml", "<abapGit><DD02V><TABNAME>ZZAVBAK</TABNAME><DDTEXT>Ek</DDTEXT>"
                   "<TABCLASS>APPEND</TABCLASS><SQLTAB>VBAK</SQLTAB></DD02V></abapGit>\n")
        self.write("src/ze_i_so.ddls.asddls", "extend view entity I_SalesOrder with {\n  zz_x\n}\n")
        self.write("src/ze_i_so.ddls.xml", "<abapGit><DDLS><DDTEXT>Ek</DDTEXT></DDLS></abapGit>\n")
        self.write("src/zc_prod_mde.ddlx.asddlxs", "annotate entity I_Product with {\n  @UI.hidden: true Product;\n}\n")
        self.write("src/zc_prod_mde.ddlx.xml", "<abapGit><DDLX><DDTEXT>Ek</DDTEXT></DDLX></abapGit>\n")
        for rel in ("src/zzavbak.tabl.xml", "src/ze_i_so.ddls.asddls", "src/zc_prod_mde.ddlx.asddlxs"):
            rc, _, fails, _ = self.check("--files", rel)
            self.assertIn("ADR_0005_A", fails, rel)
            self.assertEqual(rc, 2, rel)
        rc, out, _ = run("pack", "--root", self.ws, "--files", "src/ze_i_so.ddls.asddls", "--project-dir", self.project)
        self.assertEqual(rc, 2)
        self.assertIn("hedef I_SALESORDER", out)
        self.assertFalse((self.ws / "dist").exists())

    def test_customer_extension_allowed_A(self):
        """Z104 kontrol grubu: Z hedefli append/extend ve yorumdaki metin serbest."""
        self.write("src/zzaxet_t_ek.tabl.xml", "<abapGit><DD02V><TABNAME>ZZAXET_T_EK</TABNAME><DDTEXT>Ek</DDTEXT>"
                   "<TABCLASS>APPEND</TABCLASS><SQLTAB>ZAXET_T</SQLTAB></DD02V></abapGit>\n")
        self.write("src/ze_i_x.ddls.asddls", "// extend view entity I_SalesOrder with\nextend view entity ZI_X with {\n  a\n}\n")
        self.write("src/ze_i_x.ddls.xml", "<abapGit><DDLS><DDTEXT>Ek</DDTEXT></DDLS></abapGit>\n")
        _, _, fails, _ = self.check("--files", "src/zzaxet_t_ek.tabl.xml", "src/ze_i_x.ddls.asddls")
        self.assertNotIn("ADR_0005_A", fails)
        self.assertNotIn("std_ext_scan_unavailable", fails)

    def test_extension_scanner_unavailable_is_fail_closed(self):
        fake = self.d / "kopya2" / "skills-sap" / "sap-abapgit-delivery" / "scripts" / "abapgit_zip.py"
        fake.parent.mkdir(parents=True)
        shutil.copy(SCRIPT, fake)
        self.write("src/ze_i_x.ddls.asddls", "extend view entity ZI_X with {\n  a\n}\n")
        self.write("src/ze_i_x.ddls.xml", "<abapGit><DDLS><DDTEXT>Ek</DDTEXT></DDLS></abapGit>\n")
        rc, out, _ = run("check", "--root", self.ws, "--files", "src/ze_i_x.ddls.asddls", "--project-dir", self.project,
                         "--json", script=fake)
        self.assertEqual(rc, 2)
        self.assertIn("std_ext_scan_unavailable", {f["code"] for f in json.loads(out)["findings"]})

    def test_extension_scanner_runtime_error_is_structured_fail(self):
        """Tarayıcı YÜKLENİR ama çalışırken patlar (ör. `izinli` → `std_dml_scan` eksik → ModuleNotFoundError):
        traceback + rc=1 değil, yapılandırılmış `std_ext_scan_unavailable` FAIL; ZIP üretilmez."""
        base = self.d / "kopya3" / "skills-sap"
        fake = base / "sap-abapgit-delivery" / "scripts" / "abapgit_zip.py"
        fake.parent.mkdir(parents=True)
        shutil.copy(SCRIPT, fake)
        real_pkg = SCRIPT.resolve().parents[2] / "sap-adt-foundation" / "scripts" / "sapadt"
        pkg = base / "sap-adt-foundation" / "scripts" / "sapadt"
        pkg.mkdir(parents=True)
        for ad in ("__init__.py", "std_ext_scan.py"):          # std_dml_scan.py BİLEREK yok
            shutil.copy(real_pkg / ad, pkg / ad)
        self.write("src/ze_i_x.ddls.asddls", "extend view entity ZI_X with {\n  a\n}\n")
        self.write("src/ze_i_x.ddls.xml", "<abapGit><DDLS><DDTEXT>Ek</DDTEXT></DDLS></abapGit>\n")
        rc, out, err = run("check", "--root", self.ws, "--files", "src/ze_i_x.ddls.asddls", "--project-dir",
                           self.project, "--json", script=fake)
        self.assertEqual(rc, 2, (out, err))
        self.assertNotIn("Traceback", err)
        bulgu = [f for f in json.loads(out)["findings"] if f["code"] == "std_ext_scan_unavailable"]
        self.assertTrue(bulgu, out)
        self.assertEqual(bulgu[0]["level"], "FAIL", bulgu)
        self.assertIn("ModuleNotFoundError", bulgu[0]["message"])
        rc, out, err = run("pack", "--root", self.ws, "--files", "src/ze_i_x.ddls.asddls", "--project-dir",
                           self.project, script=fake)
        self.assertEqual(rc, 2, (out, err))
        self.assertNotIn("Traceback", err)
        self.assertFalse((self.ws / "dist").exists())

    def test_repo_language_mismatch_D(self):
        self.write(".abapgit.xml", DOT.format(lang="E"))
        self.write("src/zcl_demo.clas.abap", ABAP_OK + "* değişti\n")
        self.assertIn("language_mismatch", self.check("--all")[2])

    def test_unknown_language_mapping_warns_until_letter_given(self):
        self.set_language("DE")
        self.write(".abapgit.xml", DOT.format(lang="D"))
        self.write("src/zcl_demo.clas.abap", ABAP_OK + "* değişti\n")
        _, _, fails, warns = self.check("--all")
        self.assertIn("language_unverified", warns)
        _, _, fails, warns = self.check("--all", "--main-language-letter", "D")
        self.assertNotIn("language_unverified", warns)
        self.assertNotIn("language_mismatch", fails)
        self.assertIn("ADR_0005_D_language", fails)  # sınıf XML'i LANGU=T, proje D

    def test_dtel_labels_D(self):
        partial = FULL_LABELS.replace("<SCRTEXT_M>Demo alan</SCRTEXT_M>", "<SCRTEXT_M></SCRTEXT_M>")
        self.write("src/zdemo_dtel.dtel.xml", DTEL_XML.format(labels=partial))
        self.assertIn("ADR_0005_D_text", self.check("--all")[2])
        self.write("src/zdemo_dtel.dtel.xml", DTEL_XML.format(labels=""))
        rc, _, fails, warns = self.check("--all")
        self.assertIn("ADR_0005_D_labels_unverified", warns)
        self.assertNotIn("ADR_0005_D_text", fails)

    def test_empty_description_and_wrong_object_language_D(self):
        self.write("src/zcl_demo.clas.xml", CLAS_XML.format(name="ZCL_DEMO", lang="E", descript=""))
        fails = self.check("--all")[2]
        self.assertIn("ADR_0005_D_text", fails)
        self.assertIn("ADR_0005_D_language", fails)

    def test_outside_starting_folder_and_name_pattern(self):
        self.write("diger/zcl_demo.clas.abap", ABAP_OK)
        self.write("src/notlar.txt", "x")
        fails = self.check("--files", "diger/zcl_demo.clas.abap", "src/notlar.txt")[2]
        self.assertIn("outside_starting_folder", fails)
        self.assertIn("name_pattern", fails)

    def test_baseline_warnings(self):
        path = self.ws / ".abapgit-baseline.json"
        base = json.loads(path.read_text(encoding="utf-8"))
        base["created_utc"] = "2020-01-01T00:00:00+00:00"
        path.write_text(json.dumps(base), encoding="utf-8")
        (self.ws / "src/zdemo_dtel.dtel.xml").unlink()
        self.write("src/zcl_demo.clas.abap", ABAP_OK + "* değişti\n")
        rc, _, fails, warns = self.check("--all")
        self.assertEqual(rc, 0)
        self.assertTrue({"baseline_stale", "deleted_locally"} <= warns)
        _, _, _, warns = self.check("--files", "src/zcl_demo.clas.xml")
        self.assertIn("unchanged_selected", warns)

    def test_scope_statement_always_printed(self):
        rc, out, _ = run("check", "--root", self.ws, "--all", "--project-dir", self.project)
        self.assertIn("BAKILMAYANLAR", out)


class StatusInTests(Base):
    def test_zip_filters_text_outside_src(self):
        art = self.d / "donus.zip"
        with zipfile.ZipFile(art, "w") as zf:
            zf.writestr("aktivasyon.log", "Satır 12: hata")
            zf.writestr("src/zcl_demo.clas.abap", ABAP_OK)
            zf.writestr("ekran.bin", b"\x00\x01")
        rc, out, err = run("status-in", art, "--root", self.ws, "--label", "pull 1")
        self.assertEqual(rc, 0, err)
        saved = list((self.ws / ".abapgit-status").iterdir())
        self.assertEqual(len(saved), 1)
        self.assertTrue(saved[0].name.endswith("-pull-1-aktivasyon.log"))

    def test_text_file_and_unsupported(self):
        log = self.d / "hata.txt"
        log.write_text("hata", encoding="utf-8")
        self.assertEqual(run("status-in", log, "--root", self.ws)[0], 0)
        exe = self.d / "x.exe"
        exe.write_bytes(b"MZ")
        self.assertEqual(run("status-in", exe, "--root", self.ws)[0], 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)

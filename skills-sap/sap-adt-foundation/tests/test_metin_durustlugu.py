# -*- coding: utf-8 -*-
"""Ölçülen davranışla çelişen metinler geri gelmesin — kaynak metni pinleri (ağ YOK).

  · E071 — push'un R3TR ön kaydı yalnız HTTP 2xx'i görür (`register_object_in_transport` E071 OKUMAZ); ekip çekirdeğinde
    2xx'e rağmen E071'de kayıt oluşmayan vaka ölçüldü ⇒ çıktı `[OK] … registered` demez, `[INFO] … DOGRULANMADI` der.
  · AKT — `SAPClient.syntax_check` / `syntax_check_via_activation` aktivasyon ucunu kullanır ve TEMİZ inaktif sürümü
    AKTİVE EDER (ölçüm 2026-07-31, inaktif 1→0). "without activating" / "syntax check only" / "non-destructive" metni
    bu yolu salt-okur sandırır ⇒ talimat olarak geri gelmez (yalnız "önceki metin YANLIŞTI" alıntısı olarak durabilir).
"""
from __future__ import annotations

import ast
import unittest

import _helpers as H

LIB = H.SCRIPTS / "sapadt" / "lib"


def _metin(ad: str) -> str:
    return (LIB / ad).read_text(encoding="utf-8")


def _docstring(dosya: str, sinif: str, metot: str) -> str:
    agac = ast.parse(_metin(dosya))
    for d in ast.walk(agac):
        if isinstance(d, ast.ClassDef) and d.name == sinif:
            for m in d.body:
                if isinstance(m, ast.FunctionDef) and m.name == metot:
                    return ast.get_docstring(m) or ""
    raise AssertionError(f"{sinif}.{metot} bulunamadı")


class MetinDurustlugu(unittest.TestCase):
    def test_metin_E071_on_kayit_ok_demez(self):
        s = _metin("sap_client.py")
        self.assertNotIn("[OK] R3TR entry registered", s)
        self.assertIn("E071 kaydi DOGRULANMADI", s)
        self.assertNotIn("Idempotent — safe to call every push.\n", s)

    def test_metin_E071_register_docstring(self):
        # `register_object_in_transport` yalnız 2xx'e bakar; "kayıt eklendi" ya da "idempotent no-op" demez.
        doc = _docstring("sap_adt_lib.py", "SAPADTClient", "register_object_in_transport")
        self.assertIn("E071 OKUNMAZ", doc)
        self.assertNotIn("True if R3TR entry was added", doc)
        self.assertNotIn("every subsequent include change to the caller's transport. Idempotent", doc)
        s = _metin("sap_adt_lib.py")
        self.assertNotIn("# Returns 200 on success. Creates an R3TR CLAS entry", s)
        self.assertIn("E071 kaydi OLCULMEDI", s)

    def test_metin_AKT_syntax_check_docstring(self):
        doc = _docstring("sap_client.py", "SAPClient", "syntax_check")
        self.assertIn("NOT read-only", doc)
        self.assertIn("AKTİVE EDER", doc)
        self.assertFalse(doc.splitlines()[0].lower().startswith("check syntax of abap code without activating"), doc)

    def test_metin_AKT_yasak_talimatlar_yalniz_alinti(self):
        # Eski talimat cümleleri birebir dönmemeli (alıntı satırı "YANLIŞ" sözünü taşır).
        for dosya, eski in (("sap_client.py", "# Use activation pre-audit to check syntax without activating"),
                            ("sap_client.py", "kernel, non-destructive: lock/yazma yok) -> aktivasyondan ONCE yakalar"),
                            ("sap_adt_lib.py", "# Build activation request for pre-audit (syntax check only)"),
                            ("sap_adt_lib.py", "endpoint in pre-audit mode to perform syntax checks.")):
            self.assertNotIn(eski, _metin(dosya), (dosya, eski))
        doc = _docstring("sap_adt_lib.py", "SAPADTClient", "syntax_check_via_activation")
        self.assertIn("NOT READ-ONLY", doc)


if __name__ == "__main__":
    unittest.main()

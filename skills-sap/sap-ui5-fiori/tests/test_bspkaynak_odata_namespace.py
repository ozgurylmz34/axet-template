#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Z232: `_bspkaynak` UI5 repository OData yolu — namespace'li BSP adı anahtar literaline KODLANARAK yazılır.

Sözleşme:
  · `/NSPC/ORDER` → `Repositories('%2FNSPC%2FORDER')` (ADT yedek yolu gibi `quote(safe="")`; harf korunur).
  · Z/Y adında yol eskisiyle bayt bayt aynı: `Repositories('ZXX001_ORDER')` (küçük harfe ÇEVRİLMEZ).
  · İki çağıran da (`odata_indir`, `bsp_canlida_mi`) aynı yolu kullanır.

Ağa GİTMEZ: `get` sahte fonksiyonla yakalanır. KAPSAM — bakılmayan: namespace'li gerçek bir BSP'ye canlı OData
isteği (ÖLÇÜLMEDİ, Z231) · sorgu dizesinin kodlanması (`_url`, değişmedi).
"""
from __future__ import annotations

import base64
import importlib.util
import io
import json
import sys
import unittest
import urllib.parse
import zipfile

import _helpers as H

sys.path.insert(0, str(H.SCRIPTS))


def _modul(ad, dosya):
    spec = importlib.util.spec_from_file_location(ad, H.SCRIPTS / dosya)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


K = _modul("_bspkaynak_ns_t", "_bspkaynak.py")
TABAN = "https://sap-demo.invalid:44300"


def _yol(url: str) -> str:
    return urllib.parse.urlsplit(url).path


def _zip_yaniti() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("manifest.json", b"{}")
    return json.dumps({"d": {"Name": "x", "Package": "", "Description": "", "Info": "",
                             "ZipArchive": base64.b64encode(buf.getvalue()).decode()}}).encode()


class TestOdataRepoYolu(unittest.TestCase):
    def test_bspkaynak_namespace_adi_kodlanir(self):
        yol = K.odata_repo_yolu("/NSPC/ORDER")
        beklenen = "/sap/opu/odata/UI5/ABAP_REPOSITORY_SRV/Repositories('%2FNSPC%2FORDER')"
        ok = yol == beklenen
        H.kaydet("Z232 OData repo yolu: /NS/APP kodlanır", "%2FNSPC%2FORDER", yol, ok)
        self.assertEqual(yol, beklenen)

    def test_bspkaynak_zy_adi_eski_yolla_bayt_bayt_ayni(self):
        adlar = ("ZXX001_ORDER", "YXX001_ORDER", "zxx001_order")
        sonuc = [K.odata_repo_yolu(a) for a in adlar]
        eski = [K.ODATA_REPO.format(bsp=a) for a in adlar]
        ok = sonuc == eski
        H.kaydet("Z232 OData repo yolu: Z/Y adı değişmez (harf korunur)", "3/3 eski yol", str(sonuc), ok)
        self.assertEqual(sonuc, eski)

    def test_bspkaynak_odata_indir_ve_canlida_mi_kodlu_yol(self):
        istenen = []

        def get(url, kimlik, sertifika_yok_say):
            istenen.append(_yol(url))
            return _zip_yaniti()

        K.odata_indir(TABAN, "100", "/NSPC/ORDER", None, get=get)
        var, _not = K.bsp_canlida_mi(TABAN, "100", "/NSPC/ORDER", None, get=get)
        beklenen = "/sap/opu/odata/UI5/ABAP_REPOSITORY_SRV/Repositories('%2FNSPC%2FORDER')"
        ok = istenen == [beklenen, beklenen] and var is True
        H.kaydet("Z232 odata_indir + bsp_canlida_mi kodlu yolu ister", "2 istek, kodlu", str(istenen), ok)
        self.assertEqual(istenen, [beklenen, beklenen])
        self.assertIs(var, True)


if __name__ == "__main__":
    unittest.main()

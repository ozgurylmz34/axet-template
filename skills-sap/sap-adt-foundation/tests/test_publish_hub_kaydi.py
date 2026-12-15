# -*- coding: utf-8 -*-
"""Yayın sonrası Gateway hub kaydı ölçümü — süreç içi, ağ YOK (sahte datapreview veritabanı).

`rap_service.hub_kaydi_olc` yayından sonra IWSG/IWOM'un paketini (TADIR) ve isteğini (E071) SALT OKUR
ölçer; ad önce `/IWFND/I_MED_SRH` → `/IWFND/I_MED_SRG` zincirinden okunur, zincir boş/okunamazsa addan
türetilir. `adt_publish_service` bunu yalnız `published is True` iken çağırır; uyarı `ok`'u düşürmez.

  · H — saf ölçüm (eski yol: zincir boş) · Z — SRH→SRG zinciri · A — araç (`adt_publish_service`).
Kaynak: ekip çekirdeğindeki aynı ölçümün çevrimdışı vektörleri (aXet'e uyarlandı). Canlı SAP'de ÖLÇÜLMEDİ.
"""
from __future__ import annotations

import contextlib
import io
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

import _helpers as H

sys.dont_write_bytecode = True
if str(H.SCRIPTS) not in sys.path:
    sys.path.insert(0, str(H.SCRIPTS))

import sapadt  # noqa: E402,F401
import rap_service as RS  # noqa: E402
from sap_adt_lib import SAPADTError  # noqa: E402

_NS = 'xmlns:dataPreview="http://www.sap.com/adt/dataPreview"'


def _xml(kolonlar, satirlar):
    govde = ""
    for k in kolonlar:
        veri = "".join(f"<dataPreview:data>{xml_escape(s.get(k, ''))}</dataPreview:data>" for s in satirlar)
        govde += (f'<dataPreview:columns><dataPreview:metadata dataPreview:name="{k}"/>'
                  f"<dataPreview:dataSet>{veri}</dataPreview:dataSet></dataPreview:columns>")
    return (f'<?xml version="1.0" encoding="utf-8"?><dataPreview:tableData {_NS}>'
            f"<dataPreview:totalRows>{len(satirlar)}</dataPreview:totalRows>{govde}"
            "</dataPreview:tableData>")


def _in_liste(sorgu, alan):
    m = re.search(alan + r"\s+IN\s*\((.*?)\)", sorgu)
    return set(re.findall(r"'([^']*)'", m.group(1))) if m else set()


class SahteDb:
    """datapreview/freestyle taklidi. `srh_hata` yalnız zincir sorgularında fırlar."""

    def __init__(self, tadir=(), e071=(), hata=None, ham=None, srh=(), srg=(), srh_hata=None):
        self.tadir, self.e071, self.hata, self.ham = list(tadir), list(e071), hata, ham
        self.srh, self.srg, self.srh_hata = list(srh), list(srg), srh_hata
        self.sorgular = []

    def run_query(self, sql_query, row_number=100, decode=False):
        self.sorgular.append(sql_query)
        if self.hata:
            raise self.hata
        if self.ham is not None:
            return self.ham
        kolonlar = [k.strip() for k in re.match(r"\s*SELECT\s+(.*?)\s+FROM", sql_query).group(1).split(",")]
        if " FROM /IWFND/I_MED_SRH " in sql_query or " FROM /IWFND/I_MED_SRG " in sql_query:
            if self.srh_hata:
                raise self.srh_hata
            if "I_MED_SRH" in sql_query:
                m = re.search(r"OBJECT_NAME\s*=\s*'([^']*)'", sql_query)
                secilen = [s for s in self.srh if m and s["OBJECT_NAME"] == m.group(1)]
            else:
                ids = _in_liste(sql_query, "SRV_IDENTIFIER")
                secilen = [s for s in self.srg if s["SRV_IDENTIFIER"] in ids]
            return _xml(kolonlar, secilen)
        tablo = self.tadir if " FROM TADIR " in sql_query else self.e071
        turler, adlar = _in_liste(sql_query, "OBJECT"), _in_liste(sql_query, "OBJ_NAME")
        return _xml(kolonlar, [s for s in tablo if s["OBJECT"] in turler and s["OBJ_NAME"] in adlar])


def _t(ob, ad, paket):
    return {"OBJECT": ob, "OBJ_NAME": ad, "DEVCLASS": paket}


def _e(ob, ad, tr="SAHTE_TR_1"):
    return {"TRKORR": tr, "OBJECT": ob, "OBJ_NAME": ad}


def _srh(srvb, srv_id, surum="0001"):
    return {"SRV_IDENTIFIER": srv_id, "OBJECT_NAME": srvb, "SERVICE_VERSION": surum}


def _srg(srv_id, model, aktif="A"):
    return {"SRV_IDENTIFIER": srv_id, "MODEL_IDENTIFIER": model, "IS_ACTIVE": aktif}


B = "ZSD000_UI_X_O2"
G, M = B + "_0001", B + "_0001_BE"
PK = "ZSD000_PKG"
NSB, NSG = "/NSPC/" + B, "/NSPC/" + G
NSM = "/NSPC/" + B + "_MDL_0001_BE"
NSPK = "/NSPC/SD000_PKG"
ZMDL = B + "_MDL_0001_BE"
M2 = B + "_0001_EK_BE"
ZSRV = B + "_SRV"


def kusurlu_db():
    return SahteDb(tadir=[_t("IWSG", G, "$TMP"), _t("IWOM", M, "$TMP"), _t("OA2S", G, "$TMP")])


def saglikli_db():
    return SahteDb(tadir=[_t("IWSG", G, PK), _t("IWOM", M, PK), _t("OA2S", G, "$TMP")],
                   e071=[_e("IWSG", G), _e("IWOM", M), _e("IWSG", G, "SAHTE_TR_2")])


def _adlar(o, alan="nesneler"):
    return sorted(x["obj_name"] for x in o.get(alan, []))


class HubOlcumEskiYol(unittest.TestCase):
    def test_hub_H1_kusur_tmp_istekte_degil(self):
        o = RS.hub_kaydi_olc(kusurlu_db(), B, "0001")
        n = o.get("notice", "")
        self.assertEqual(o.get("hukum"), "uyari", o)
        for parca in ("yerel pakette ($TMP)", "istekte", "publish_locally", "SE03"):
            self.assertIn(parca, n)
        self.assertNotIn("unpublish", n)

    def test_hub_H2_saglikli_kontrol(self):
        o = RS.hub_kaydi_olc(saglikli_db(), B, "0001")
        self.assertEqual(o.get("hukum"), "tasinabilir", o)
        self.assertNotIn("notice", o)
        self.assertEqual([b["object"] for b in o.get("bilgi", [])], ["OA2S"])

    def test_hub_H3_paketli_istekte_degil(self):
        o = RS.hub_kaydi_olc(SahteDb(tadir=[_t("IWSG", G, PK), _t("IWOM", M, PK)]), B, "0001")
        self.assertEqual(o.get("hukum"), "uyari", o)
        self.assertIn("istekte", o.get("notice", ""))

    def test_hub_H4_tmp_ama_istekte(self):
        db = SahteDb(tadir=[_t("IWSG", G, "$TMP"), _t("IWOM", M, "$TMP")], e071=[_e("IWSG", G), _e("IWOM", M)])
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual(o.get("hukum"), "uyari", o)
        self.assertIn("yerel pakette", o.get("notice", ""))

    def test_hub_H5_bulunamadi_olculemedi(self):
        o = RS.hub_kaydi_olc(SahteDb(), B, "0001")
        self.assertEqual(o.get("hukum"), "olculemedi", o)
        self.assertIn("ÖLÇÜLEMEDİ", o.get("notice", ""))

    def test_hub_H6_sql_hatasi_istisna_firlatmaz(self):
        db = SahteDb(hata=SAPADTError("Failed to run query", status_code=400, response_text="x"))
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual(o.get("hukum"), "olculemedi", o)

    def test_hub_H7_iwom_eksik(self):
        o = RS.hub_kaydi_olc(SahteDb(tadir=[_t("IWSG", G, PK)], e071=[_e("IWSG", G)]), B, "0001")
        self.assertEqual(o.get("hukum"), "olculemedi", o)
        self.assertIn("IWOM", o.get("notice", ""))

    def test_hub_H8_namespace_z_artigi_tmp(self):
        db = SahteDb(tadir=[_t("IWSG", G, "$TMP"), _t("IWOM", M, "$TMP")])
        o = RS.hub_kaydi_olc(db, NSB, "0001")
        sorgu = next((q for q in db.sorgular if " FROM TADIR " in q), "")
        n = o.get("notice", "")
        self.assertEqual(o.get("hukum"), "uyari", o)
        self.assertIn(f"'{NSG}'", sorgu)
        self.assertIn(f"'{G}'", sorgu)
        for parca in ("Z→NS", "MAINT_SERVICE", "/NSPC/", "türetilemez"):
            self.assertIn(parca, n)

    def test_hub_H8b_namespace_dogru_kayit_iwom_olculemedi(self):
        db = SahteDb(tadir=[_t("IWSG", NSG, NSPK), _t("IWOM", NSM, NSPK), _t("IWSG", G, "$TMP"), _t("IWOM", M, "$TMP")],
                     e071=[_e("IWSG", NSG), _e("IWOM", NSM)])
        o = RS.hub_kaydi_olc(db, NSB, "0001")
        n = o.get("notice", "")
        self.assertEqual(o.get("hukum"), "olculemedi", o)
        self.assertNotIn("TAŞINAMAZ", n)
        self.assertIn("türetilemez", n)
        self.assertEqual(_adlar(o), [NSG])
        self.assertEqual([b["obj_name"] for b in o.get("bilgi", []) if b.get("artik")], [G])

    def test_hub_H8c_namespace_artik_paketli_tahmin_yok(self):
        db = SahteDb(tadir=[_t("IWSG", NSG, NSPK), _t("IWSG", G, PK), _t("IWOM", M, PK)],
                     e071=[_e("IWSG", NSG), _e("IWSG", G), _e("IWOM", M)])
        o = RS.hub_kaydi_olc(db, NSB, "0001")
        self.assertEqual(o.get("hukum"), "olculemedi", o)
        self.assertIn("türetilemez", o.get("notice", ""))

    def test_hub_H10_kolonsuz_govde(self):
        ham = f'<?xml version="1.0"?><dataPreview:tableData {_NS}></dataPreview:tableData>'
        o = RS.hub_kaydi_olc(SahteDb(ham=ham), B, "0001")
        self.assertEqual(o.get("hukum"), "olculemedi", o)
        self.assertIn("düştü", o.get("notice", ""))

    def test_hub_H12_tirnakli_ad_sorgu_gitmez(self):
        db = kusurlu_db()
        o = RS.hub_kaydi_olc(db, "ZSD000_X'O2", "0001")
        self.assertEqual(o.get("hukum"), "olculemedi", o)
        self.assertEqual(db.sorgular, [])
        self.assertEqual(o.get("ad_kaynagi"), "ad_gecersiz")

    def test_hub_H13_surum_ve_salt_okur(self):
        db = kusurlu_db()
        o = RS.hub_kaydi_olc(db, B.lower(), "1")
        self.assertEqual(o.get("hukum"), "uyari", o)
        self.assertTrue(all(q.lstrip().startswith("SELECT ") for q in db.sorgular), db.sorgular)
        self.assertEqual(len(db.sorgular), 3, db.sorgular)
        self.assertIn("I_MED_SRH", db.sorgular[0])
        self.assertIn(f"'{B}'", db.sorgular[0])
        self.assertEqual(o.get("ad_kaynagi"), "turetildi_bos")

    def test_hub_H14_unicode_rakam_surum(self):
        # Yalnız ASCII rakam: "١" (Arap-Hint 1) `\d`/isdigit()'ten geçer, int() onu 1 yapar → sorgu gitmemeli.
        db = kusurlu_db()
        o = RS.hub_kaydi_olc(db, B, "\u0661")
        self.assertEqual(o.get("hukum"), "olculemedi", o)
        self.assertEqual(o.get("ad_kaynagi"), "ad_gecersiz")
        self.assertEqual(db.sorgular, [])
        self.assertFalse(RS._srh_surumu_uyar({"SERVICE_VERSION": "\u0661"}, "0001"))
        self.assertTrue(RS._srh_surumu_uyar({"SERVICE_VERSION": "1"}, "0001"))   # kontrol: ASCII aynı değer eşleşir
        db = kusurlu_db()                                         # zincir okuyucu sürümü kendisi de doğrular
        with self.assertRaises(ValueError):
            RS.hub_zinciri_oku(db, B, "\u0661")
        self.assertEqual(db.sorgular, [])

    def test_hub_H15_ascii_disi_ad_katlanmaz(self):
        # upper() ASCII dışı harfi ASCII'ye katlar ('ı'→'I', 'ſ'→'S', 'ﬀ'→'FF') → başka nesne ölçülmemeli.
        for ham in ("zu\u0131_srv", "\u017f", "\ufb00"):
            db = kusurlu_db()
            o = RS.hub_kaydi_olc(db, ham, "0001")
            self.assertEqual((o.get("hukum"), o.get("ad_kaynagi")), ("olculemedi", "ad_gecersiz"), (ham, o))
            self.assertEqual(db.sorgular, [], ham)
        with self.assertRaises(ValueError):
            RS._hub_ad("zu\u0131_srv")                          # SAP'den okunan ad da aynı süzgeçten
        self.assertFalse(RS._srh_surumu_uyar({"SERVICE_VERSION": "1"}, "\u0661"))
        db = kusurlu_db()                                         # kontrol grubu: ASCII ad normal akış
        o = RS.hub_kaydi_olc(db, "zui_srv", "0001")
        self.assertNotEqual(o.get("ad_kaynagi"), "ad_gecersiz", o)
        self.assertIn("'ZUI_SRV'", db.sorgular[0])


class HubOlcumZincir(unittest.TestCase):
    def test_hub_Z1_zincir_z_saglikli(self):
        db = SahteDb(tadir=saglikli_db().tadir, e071=saglikli_db().e071, srh=[_srh(B, G)], srg=[_srg(G, M)])
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual((o.get("hukum"), o.get("ad_kaynagi")), ("tasinabilir", "zincir"), o)
        self.assertTrue(any("I_MED_SRG" in q and f"'{G}'" in q for q in db.sorgular))

    def test_hub_Z2_zincir_farkli_model_tmp(self):
        db = SahteDb(tadir=[_t("IWSG", G, PK), _t("IWOM", ZMDL, "$TMP")], e071=[_e("IWSG", G)],
                     srh=[_srh(B, G)], srg=[_srg(G, ZMDL)])
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual(o.get("hukum"), "uyari", o)
        self.assertIn(ZMDL, o.get("notice", ""))
        self.assertEqual([x["obj_name"] for x in o.get("nesneler", [])], [G, ZMDL])

    def test_hub_Z3_zincir_namespace_saglikli(self):
        db = SahteDb(tadir=[_t("IWSG", NSG, NSPK), _t("IWOM", NSM, NSPK), _t("IWSG", G, "$TMP")],
                     e071=[_e("IWSG", NSG), _e("IWOM", NSM)], srh=[_srh(NSB, NSG)], srg=[_srg(NSG, NSM)])
        o = RS.hub_kaydi_olc(db, NSB, "0001")
        self.assertEqual((o.get("hukum"), o.get("ad_kaynagi")), ("tasinabilir", "zincir"), o)
        self.assertEqual(_adlar(o), sorted([NSG, NSM]))
        self.assertEqual([b["obj_name"] for b in o.get("bilgi", []) if b.get("artik")], [G])

    def test_hub_Z4_zincir_namespace_tmp(self):
        db = SahteDb(tadir=[_t("IWSG", NSG, "$TMP"), _t("IWOM", NSM, "$TMP")],
                     srh=[_srh(NSB, NSG)], srg=[_srg(NSG, NSM)])
        o = RS.hub_kaydi_olc(db, NSB, "0001")
        n = o.get("notice", "")
        self.assertEqual(o.get("hukum"), "uyari", o)
        for parca in ("publish_locally", "unpublish", "MAINT_SERVICE", "/NSPC/", "403", NSM):
            self.assertIn(parca, n)
        self.assertNotIn("türetilemez", n)

    def test_hub_Z5_srg_coklu_aktif_hepsi_zorunlu(self):
        db = SahteDb(tadir=[_t("IWSG", G, PK), _t("IWOM", M, PK), _t("IWOM", M2, "$TMP")],
                     e071=[_e("IWSG", G), _e("IWOM", M), _e("IWOM", M2)],
                     srh=[_srh(B, G)], srg=[_srg(G, M), _srg(G, M2)])
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual(o.get("hukum"), "uyari", o)
        self.assertIn(M2, o.get("notice", ""))
        self.assertEqual(_adlar(o), sorted([G, M, M2]))

    def test_hub_Z6_srg_pasif_model_duser(self):
        db = SahteDb(tadir=[_t("IWSG", G, PK), _t("IWOM", M, PK), _t("IWOM", M2, "$TMP")],
                     e071=[_e("IWSG", G), _e("IWOM", M)],
                     srh=[_srh(B, G)], srg=[_srg(G, M2, aktif="I"), _srg(G, M)])
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual(o.get("hukum"), "tasinabilir", o)
        self.assertEqual(_adlar(o), sorted([G, M]))

    def test_hub_Z7_zincir_okunamadi_eski_yol(self):
        db = SahteDb(tadir=saglikli_db().tadir, e071=saglikli_db().e071,
                     srh_hata=SAPADTError("Failed to run query", status_code=400, response_text="x"))
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual((o.get("hukum"), o.get("ad_kaynagi")), ("tasinabilir", "turetildi_okunamadi"), o)
        self.assertIn("OKUNAMADI", o.get("ad_kaynagi_notu", ""))
        self.assertIn("released", o.get("ad_kaynagi_notu", ""))

    def test_hub_Z8_srh_baska_surum(self):
        db = SahteDb(tadir=kusurlu_db().tadir, srh=[_srh(B, B + "_0002", "0002"), _srh(B, G, "0002")],
                     srg=[_srg(B + "_0002", B + "_0002_BE"), _srg(G, M)])
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual((o.get("hukum"), o.get("ad_kaynagi")), ("uyari", "turetildi_bos"), o)
        self.assertFalse(any("I_MED_SRG" in q for q in db.sorgular))

    def test_hub_Z9_srh_tirnakli_ad_sqle_girmez(self):
        kotu = "ZSD000_X'_0001"
        db = SahteDb(tadir=kusurlu_db().tadir, srh=[_srh(B, kotu)], srg=[_srg(kotu, "ZSD000_Y_BE")])
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual((o.get("hukum"), o.get("ad_kaynagi")), ("uyari", "turetildi_okunamadi"), o)
        self.assertFalse(any("X'_" in q for q in db.sorgular))

    def test_hub_Z10_srh_surum_kolonu(self):
        db = SahteDb(tadir=[_t("IWSG", ZSRV, PK), _t("IWOM", ZSRV + "_BE", PK)],
                     e071=[_e("IWSG", ZSRV), _e("IWOM", ZSRV + "_BE")],
                     srh=[_srh(B, ZSRV, "1")], srg=[_srg(ZSRV, ZSRV + "_BE")])
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual((o.get("hukum"), o.get("ad_kaynagi")), ("tasinabilir", "zincir"), o)
        self.assertEqual(_adlar(o), sorted([ZSRV, ZSRV + "_BE"]))

    def test_hub_Z11_srg_bos_aktiflik_siki(self):
        db = SahteDb(tadir=[_t("IWSG", G, PK), _t("IWOM", M, PK), _t("IWOM", M2, "$TMP")],
                     e071=[_e("IWSG", G), _e("IWOM", M), _e("IWOM", M2)],
                     srh=[_srh(B, G)], srg=[_srg(G, M), _srg(G, M2, aktif="")])
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual(o.get("hukum"), "uyari", o)
        self.assertIn(M2, o.get("notice", ""))

    def test_hub_Z12_srg_iki_aktif_biri_yok(self):
        db = SahteDb(tadir=[_t("IWSG", G, PK), _t("IWOM", M, PK)], e071=[_e("IWSG", G), _e("IWOM", M)],
                     srh=[_srh(B, G)], srg=[_srg(G, M), _srg(G, M2)])
        o = RS.hub_kaydi_olc(db, B, "0001")
        n = o.get("notice", "")
        self.assertEqual(o.get("hukum"), "olculemedi", o)
        self.assertIn(f"IWOM={M2}", n)
        self.assertNotIn(f"{M}|", n)
        self.assertNotIn(f"|{M2}", n)

    def test_hub_Z13_srg_tek_pasif_model_yine_zorunlu(self):
        db = SahteDb(tadir=[_t("IWSG", G, PK), _t("IWOM", ZMDL, "$TMP")], e071=[_e("IWSG", G), _e("IWOM", ZMDL)],
                     srh=[_srh(B, G)], srg=[_srg(G, ZMDL, aktif="I")])
        o = RS.hub_kaydi_olc(db, B, "0001")
        self.assertEqual(o.get("hukum"), "uyari", o)
        self.assertIn(ZMDL, [x["obj_name"] for x in o.get("nesneler", [])])


# ─────────────────────────── A — araç: adt_publish_service ───────────────────────────
GOVDE_OK = ('<?xml version="1.0" encoding="utf-8"?><asx:abap xmlns:asx="http://www.sap.com/abapxml">'
            "<asx:values><DATA><SEVERITY>OK</SEVERITY><SHORT_TEXT>activated locally</SHORT_TEXT>"
            "</DATA></asx:values></asx:abap>")
GOVDE_ERROR = GOVDE_OK.replace("<SEVERITY>OK", "<SEVERITY>ERROR")


class _Yanit:
    def __init__(self, status_code, text):
        self.status_code, self.text = status_code, text


class _Oturum:
    verify = False

    def __init__(self, yanit):
        self.yanit, self.post_sayisi = yanit, 0

    def post(self, url, **k):
        self.post_sayisi += 1
        return self.yanit


class _Adt:
    url = "http://sahte.invalid"
    client = "100"
    language = "TR"

    def __init__(self, db, govde):
        self.session = _Oturum(_Yanit(200, govde))
        if db is not None:
            self.run_query = db.run_query


class _Istemci:
    def __init__(self, adt):
        self.adt_client = adt


class _SohbetliDb(SahteDb):
    def run_query(self, sql_query, row_number=100, decode=False):
        print("SAHTE_SOHBET sorgu kosuyor")
        return super().run_query(sql_query, row_number, decode)


def _arac(db, govde=GOVDE_OK, name=B):
    import rap_service
    from sapadt.tools import atom
    ist = _Istemci(_Adt(db, govde))
    eski = (atom._get_client, atom.require_writable_tier, atom.require_customer_namespace, rap_service.csrf)
    kok = Path(tempfile.mkdtemp(prefix="axet_hub_"))
    env_eski = {k: os.environ.get(k) for k in ("AXET_SAP_PROJECT_DIR", "ADT_SAP_TIER")}
    try:
        atom._get_client = lambda: ist
        atom.require_writable_tier = lambda *a, **k: None
        atom.require_customer_namespace = lambda *a, **k: None
        rap_service.csrf = lambda adt: "T"
        os.environ.pop("ADT_SAP_TIER", None)
        os.environ["AXET_SAP_PROJECT_DIR"] = str(H.make_project(kok, "p"))
        return atom.adt_publish_service(name)
    finally:
        atom._get_client, atom.require_writable_tier, atom.require_customer_namespace, rap_service.csrf = eski
        for k, v in env_eski.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(kok, ignore_errors=True)


class HubOlcumArac(unittest.TestCase):
    def test_hub_A1_arac_kusur_ok_kalir(self):
        r = _arac(kusurlu_db())
        self.assertIs(r.get("ok"), True, r)
        self.assertIs(r.get("published"), True, r)
        self.assertEqual((r.get("hub_kaydi") or {}).get("hukum"), "uyari", r)
        self.assertIn("yerel pakette ($TMP)", r.get("hub_kaydi_notice", ""))
        self.assertNotIn("publish_notice", r)

    def test_hub_A2_arac_saglikli_kontrol(self):
        r = _arac(saglikli_db())
        self.assertIs(r.get("ok"), True, r)
        self.assertEqual((r.get("hub_kaydi") or {}).get("hukum"), "tasinabilir", r)
        self.assertNotIn("hub_kaydi_notice", r)

    def test_hub_A3_yayin_basarisizsa_olculmez(self):
        db = kusurlu_db()
        r = _arac(db, GOVDE_ERROR)
        self.assertIs(r.get("ok"), False, r)
        self.assertNotIn("hub_kaydi", r)
        self.assertEqual(db.sorgular, [])

    def test_hub_A4_sorgu_ucu_olmayan_istemci(self):
        r = _arac(None)
        self.assertIs(r.get("ok"), True, r)
        self.assertEqual((r.get("hub_kaydi") or {}).get("hukum"), "olculemedi", r)

    def test_hub_A5_tek_kaynak(self):
        from sapadt.tools import atom
        asil, isaret = RS.hub_kaydi_olc, {"hukum": "isaret"}
        try:
            RS.hub_kaydi_olc = lambda a, n, v: isaret
            self.assertIs(atom._hub_kaydi_olc(None, B, "0001"), isaret)
        finally:
            RS.hub_kaydi_olc = asil
        for ad in ("hub_kaydi_hukmu", "hub_zinciri_oku", "_datapreview_satirlari", "HUB_HUKUM_TURLERI"):
            self.assertFalse(hasattr(atom, ad), ad)

    def test_hub_A6_stdout_kirletmez(self):
        db = _SohbetliDb(tadir=kusurlu_db().tadir)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            r = _arac(db)
        self.assertNotIn("SAHTE_SOHBET", buf.getvalue())
        self.assertIn("SAHTE_SOHBET", r.get("client_log", ""))
        self.assertEqual((r.get("hub_kaydi") or {}).get("hukum"), "uyari", r)


if __name__ == "__main__":
    unittest.main()

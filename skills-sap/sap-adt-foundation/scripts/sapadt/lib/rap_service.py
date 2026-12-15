# -*- coding: utf-8 -*-
"""Aktivasyon / publish yardımcıları — kaynak çekirdekteki `create_rap_service.py`'den KESİT.

Yalnız araç katmanının (tools/atom.py, tools/query.py) kullandığı fonksiyonlar taşındı:
`csrf`, `activate_and_verify` (+ `_activation_failures`, `_aktivasyon_yaniti_ok`),
`publish_xml`, `PUBLISH_V2`, `publish_hukmu` (+ gövde okuyucu), `hub_kaydi_olc` (yayın sonrası
hub kaydı IWSG/IWOM paket + istek ölçümü — salt okur SELECT'ler; ayrıntı dosya sonunda).

Bilinçli olarak TAŞINMAYANLAR: `step_*` adımları ve modül sabitleri (paket/servis/CDS adları
belirli bir müşteri projesine gömülüydü) ve `__main__` CLI'si. aXet'te SRVD/SRVB/BDEF yaratma
akışı bu CLI'nin kapsamında değildir.

DEĞİŞİKLİKLER (kaynağa göre):
  • `csrf`: `sap-client` sabit "100" ve `sap-language` sabit "TR" yerine bağlantının kendi
    client/language değeri (yazma çağrılarında gate, bağlantı dili == master_language'i zorlar).
  • `csrf`: token'ın ilk 20 karakterini stdout'a basıyordu (araçlar stdout'u `client_log`
    alanına topluyor ⇒ token çıktıya sızıyordu) → maskelendi.
  • `verify=False` → `verify=client.session.verify` (ADT_SAP_SSL_VERIFY tek yerden geçerli;
    varsayılan false olduğundan varsayılan davranış AYNI).
"""
from __future__ import annotations

import re

from utils.ad_politikasi import url_segmenti as _adt_seg  # noqa: E402 — ADT yol parcasi tek kaynak

from sap_adt_lib import (SAPADTError, aktivasyon_govde_hukmu, aktivasyon_hedefleri_govdeden,
                         aktivasyon_worklist_sondasi)

SRVB_BASE = "/sap/bc/adt/businessservices/bindings"
PUBLISH_V2 = "/sap/bc/adt/businessservices/odatav2/publishjobs"
ACTIVATION = "/sap/bc/adt/activation"


def csrf(client):
    """CSRF token al. Alınamazsa SAPADTError (SystemExit DEĞİL — araçlar `except Exception`
    ile yapılandırılmış `{ok:false}` döndürebilsin)."""
    client._invalidate_csrf_cache()
    r = client.session.get(
        client.url + "/sap/bc/adt/discovery",
        params={"sap-client": str(client.client or ""), "sap-language": str(client.language or "")},
        headers={"X-CSRF-Token": "Fetch"}, verify=client.session.verify, timeout=30,
    )
    tok = r.headers.get("X-CSRF-Token", "")
    if not tok:
        raise SAPADTError(
            "CSRF token alınamadı (discovery yanıtında X-CSRF-Token yok) — aktivasyon/"
            "publish/unit-run ÇALIŞTIRILAMADI. Bu 'başarısız oldu' değil 'hiç koşmadı'dır.",
            status_code=getattr(r, "status_code", None),
            response_text=(getattr(r, "text", "") or "")[:300],
        )
    print("[OK] CSRF token alındı (değer maskelendi)")
    return tok


def publish_xml(binding):
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<adtcore:objectReferences xmlns:adtcore="http://www.sap.com/adt/core">\n'
        f'  <adtcore:objectReference adtcore:uri="{SRVB_BASE}/{_adt_seg(binding)}"\n'
        f'      adtcore:name="{binding.upper()}"/>\n'
        '</adtcore:objectReferences>'
    )


def _activation_failures(resp_text):
    """Aktivasyon yanıtından gerçek durum. HTTP 200 KANIT DEĞİL.
    Döner (executed: True|False|None, errors: list[str]). Aktif = executed True ve errors boş.

    Hüküm TEK KAYNAKTAN gelir: `sap_adt_lib.aktivasyon_govde_hukmu`. Bu dosya eskiden kendi
    kopya sözleşmesini taşıyordu ve lib'le ayrışmıştı (bayraksız ADT gövdesi burada BAŞARI,
    lib'de BAŞARISIZ; yalnız-generation gövdesi burada BAŞARISIZ, lib'de BAŞARI).
    `None` = gövde hüküm taşımıyor → çağıran BAĞIMSIZ worklist sondası koşar
    (`_hukmu_kesinlestir`); sonda ölçemezse başarı SAYILMAZ. Korunan kurallar kanonik
    sözleşmenin içindedir: `activationExecuted=false` → başarısız · tanınmayan/boş gövde =
    kanıt yok = başarısız.
    """
    hk = aktivasyon_govde_hukmu(resp_text)
    errs = [(e.get("message") or f"(metinsiz {e.get('type')} mesajı)") for e in hk["errors"]]
    if hk["hukum"] is False and not errs and hk["sebep"] != "activation_not_executed":
        errs = [f"aktivasyon yanıtı kanıt taşımıyor ({hk['sebep']})"]
    return hk["hukum"], errs


def _hukmu_kesinlestir(client, executed, errs, hedefler, etiket):
    """Gövde hüküm TAŞIMIYORSA (executed None, hata yok) BAĞIMSIZ worklist sondası karar verir.

    Döner (executed: bool, errs). Sonda ölçemezse (HTTP hata, istisna, ioc olmayan ya da
    ayrıştırılamayan gövde) `False` + DOĞRULANAMADI mesajı — "ölçemedim" asla "aktive
    edildi"ye katlanmaz. Sınır: obje aktivasyondan ÖNCE worklist'te değilse "listede yok"
    ayırt edici değildir (`sap_adt_lib.aktivasyon_worklist_sondasi`).
    """
    if executed is not None or errs:
        return executed is True, errs
    dog, sonda, kalan = aktivasyon_worklist_sondasi(client, hedefler)
    if dog is True:
        print(f"   [DOGRULANDI] {etiket}: gövde hüküm taşımıyordu; worklist sondası aktif gördü ({sonda})")
        return True, errs
    if dog is False:
        return False, ["aktivasyon GERÇEKLEŞMEDİ — worklist'te hâlâ inaktif: "
                       + ", ".join(f"{k['name']} ({k['type']})" for k in kalan)]
    return False, [f"aktivasyon DOĞRULANAMADI — gövde hüküm taşımıyordu, worklist sondası ölçemedi ({sonda})"]


def _aktivasyon_yaniti_ok(r, client=None, istek_govdesi=None):
    """Aktivasyon POST yanıtının TEK karar noktası (bool döner, exception atmaz).

    Gövde hüküm taşımıyorsa hedefler gönderilen istek gövdesinden türetilir ve worklist
    sondası koşar; `client` ya da hedef yoksa sonda ölçemez ⇒ başarı DEĞİL.
    """
    executed, errs = _activation_failures(r.text)
    if r.status_code in (200, 202):
        executed, errs = _hukmu_kesinlestir(client, executed, errs,
                                            aktivasyon_hedefleri_govdeden(istek_govdesi), "aktivasyon")
    ok = r.status_code in (200, 202) and executed is True and not errs
    if not ok and errs:
        for e in errs[:6]:
            print("   E: " + e)
    return ok


def activate_and_verify(client, tok, refs):
    """Çoklu obje aktivasyonu + ZORUNLU doğrulama. refs: [(uri, NAME), ...].
    HTTP 2xx değil / activationExecuted!="true" / type=E mesajı → RuntimeError."""
    body = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<adtcore:objectReferences xmlns:adtcore="http://www.sap.com/adt/core">\n'
            + "".join(f'  <adtcore:objectReference adtcore:uri="{u}" adtcore:name="{n.upper()}"/>\n'
                      for u, n in refs)
            + '</adtcore:objectReferences>')
    r = client.session.post(
        client.url + ACTIVATION,
        params={"method": "activate", "preauditRequested": "false"},
        headers={"X-CSRF-Token": tok, "Content-Type": "application/xml", "Accept": "application/xml"},
        data=body.encode("utf-8"), verify=client.session.verify, timeout=120,
    )
    names = ", ".join(n for _, n in refs)
    if not (200 <= int(getattr(r, "status_code", 0) or 0) < 300):
        raise RuntimeError(
            f"AKTİVASYON BAŞARISIZ ({names}): HTTP {getattr(r, 'status_code', '?')} — "
            f"bu bir aktivasyon yanıtı DEĞİL. Gövde: {(r.text or '')[:200]}")
    executed, errs = _activation_failures(r.text)
    govde_hukmu = executed
    executed, errs = _hukmu_kesinlestir(client, executed, errs,
                                        [{"uri": u, "name": n.upper()} for u, n in refs], names)
    if not executed or errs:
        raise RuntimeError(
            f"AKTİVASYON BAŞARISIZ ({names}): activationExecuted={govde_hukmu}; hatalar={errs[:6]}")
    kanit = "activationExecuted=true" if govde_hukmu is True else "worklist sondası"
    print(f"[OK] activate+verify: {names} ({kanit}, hata yok)")
    return True


# ── PUBLISH HÜKMÜ — gövdedeki SAP SEVERITY'sinden kurulur, HTTP kodundan DEĞİL ─────────────
# published üç değerlidir: True (SEVERITY=OK) · False (HTTP hata / SEVERITY=ERROR) ·
# None (gövde hüküm taşımıyor / tanınmayan değer ⇒ ÖLÇÜLEMEDİ; ok yine False).
PUBLISH_SEVERITY_BASARI = frozenset({"OK"})
PUBLISH_SEVERITY_HATA = frozenset({"ERROR"})
_PUBLISH_MESAJ_ETIKETLERI = ("LONG_TEXT", "SHORT_TEXT", "TEXT", "MESSAGE")
_SEVERITY_RE = re.compile(r"<(?:[\w.-]+:)?SEVERITY\b[^>]*>\s*([^<]*?)\s*</", re.IGNORECASE)
_MESAJ_RE = re.compile(r"<(?:[\w.-]+:)?(LONG_TEXT|SHORT_TEXT)\b[^>]*>\s*([^<]*?)\s*</",
                       re.IGNORECASE)


def _publish_govdesi_oku(body: str) -> tuple:
    """Publish yanıt gövdesinden (SEVERITY değerleri, mesajlar, okuma yolu) çıkar."""
    severities: list = []
    mesajlar: list = []
    metin = body or ""
    if not metin.strip():
        return severities, mesajlar, "bos"
    try:
        import xml.etree.ElementTree as ET
        root = ET.fromstring(metin)
        for el in root.iter():
            yerel = str(el.tag).rsplit("}", 1)[-1].split(":")[-1].upper()
            deger = (el.text or "").strip()
            if yerel == "SEVERITY":
                severities.append(deger.upper())
            elif yerel in _PUBLISH_MESAJ_ETIKETLERI and deger:
                mesajlar.append(deger)
        return severities, mesajlar, "xml"
    except Exception:  # noqa: BLE001 — kırpılmış/XML-olmayan gövde: regex yolu
        severities = [m.group(1).strip().upper() for m in _SEVERITY_RE.finditer(metin)]
        mesajlar = [m.group(2).strip() for m in _MESAJ_RE.finditer(metin) if m.group(2).strip()]
        return severities, mesajlar, "regex"


def publish_hukmu(status_code, body: str) -> dict:
    """Publish sonucunu HTTP kodu + GÖVDEDEKİ SAP hükmünden kur.

    Returns: {ok, published (True|False|None), severity (list), sap_message (str|None),
              body_parse, publish_probe (str)[, publish_notice (str)]}
    """
    severities, mesajlar, yol = _publish_govdesi_oku(body)
    mesaj = " | ".join(dict.fromkeys(mesajlar)) or None
    out: dict = {"severity": severities, "sap_message": mesaj, "body_parse": yol}
    if status_code not in (200, 201, 202):
        out.update(ok=False, published=False, publish_probe="http_hata")
        out["publish_notice"] = "PUBLISH BAŞARISIZ — HTTP %s. %s" % (status_code, mesaj or "")
        return out
    if any(s in PUBLISH_SEVERITY_HATA for s in severities):
        out.update(ok=False, published=False, publish_probe="severity_error")
        out["publish_notice"] = (
            "PUBLISH BAŞARISIZ — HTTP %s ama gövdede SEVERITY=ERROR: %s. HTTP kodu başarı "
            "KANITI DEĞİLDİR. SRVB adını ölç (SRVD adı ≠ SRVB adı olabilir; binding aktif mi?)."
            % (status_code, mesaj or "mesaj yok"))
        return out
    if severities and all(s in PUBLISH_SEVERITY_BASARI for s in severities):
        out.update(ok=True, published=True, publish_probe="severity_ok")
        return out
    if not severities:
        out.update(ok=False, published=None, publish_probe="severity_yok")
        out["publish_notice"] = (
            "PUBLISH ÖLÇÜLEMEDİ — HTTP %s ama gövde SEVERITY taşımıyor (okuma yolu: %s). "
            "Bu 'publish edildi' DEĞİLDİR: `GET <metadata_path>` ile teyit et (Z/Y: `/sap/opu/odata/sap/<SRVB>/$metadata`)."
            % (status_code, yol))
        return out
    out.update(ok=False, published=None, publish_probe="severity_taninmadi")
    out["publish_notice"] = (
        "PUBLISH ÖLÇÜLEMEDİ — gövdede TANINMAYAN SEVERITY %s (tanınan: OK/ERROR). Başarı "
        "SAYILMADI: `$metadata` ile teyit et. %s" % (severities, mesaj or ""))
    return out


# ── YAYIN SONRASI GATEWAY HUB KAYDI: PAKET + İSTEK ÖLÇÜMÜ (salt okur) ─────────────────────────────
# Kaynak: ekip çekirdeğindeki `create_rap_service.hub_kaydi_olc` (2026-11/12); aXet uyarlaması aşağıda.
# ÖLÇÜLEN KUSUR (çekirdekte, DEV, salt okur): ADT publish (`publishjobs`) SEVERITY=OK döner, `$metadata`
# 200 verir, ama hub kaydını (R3TR IWSG + R3TR IWOM) `$TMP`'de ve hiçbir isteğe girmemiş bırakır ⇒
# paketten kurulan taşıma servisi hedefe GÖTÜRMEZ; kusur yalnız taşımada görünür.
# NEDEN `$TMP` (SAP standart kaynağı okundu, S/4 2025): SAP TASARIMIDIR — `CL_ADT_ODATAV2_PUBLISH_RES`
# → `CL_ODATAV2_BINDING_TYPE_IMPL.publish_service` → `CL_RAP_SERVICE_BINDING_V2~publish_locally`;
# `publish_locally` imzasında paket/istek parametresi YOK, gövdede `iv_package = '$TMP'`. ⇒ İsteğe
# paket/istek eklemek işe YARAMAZ; pakete alma AYRI bir adımdır (her yayından sonra, taşımadan önce).
# KARAR: OA2S hükme GİRMEZ, yalnız bilgi (sağlıklı serviste de `$TMP`'de ölçüldü — her yayında gürültü olurdu).
# KARAR: uyarıdır, `ok`/dönüş DÜŞMEZ (`$TMP` deneme servisi meşrudur). Bulunamayan kayıt "taşınabilir"
# SAYILMAZ ⇒ ÖLÇÜLEMEDİ (bulunamadı ≠ yok).
# AD KAYNAĞI: IWSG/IWOM adı önce OKUNUR — `/IWFND/I_MED_SRH` (`OBJECT_NAME` = SRVB adı → `SRV_IDENTIFIER`
# = TADIR IWSG adı) → `/IWFND/I_MED_SRG` (`SRV_IDENTIFIER` → `MODEL_IDENTIFIER` = TADIR IWOM adı; birden
# çok model varsa HEPSİ zorunlu). `IS_ACTIVE` (domain `/IWFND/MED_MDL_ACTIVE_FLAG`): `A` = Active,
# `I` = Inactive; yalnız `I` hükümden düşer, boş/bilinmeyen değer SIKI yönde zorunlu kalır, hepsi `I`
# ise hepsi zorunlu. Sürüm SRH `SERVICE_VERSION` kolonundan; kolon boşsa `SRV_IDENTIFIER` sonundaki `_<VER>`.
# ⚠ SRH/SRG SAP İÇ tablolarıdır, released DEĞİL — sürüm değişiminde kırılabilir. Zincir okunamazsa ya da
# kayıt döndürmezse ESKİ yol: Z adı türetilir (`<SRVB>_<VER>`, IWOM `…_BE`); namespace'li binding'de IWOM
# adı TAHMİN EDİLMEZ (model adı servis adından çıkmaz, emsal `…_MDL_<VER>_BE`) ⇒ IWOM ÖLÇÜLEMEDİ.
# Namespace'li binding (`/<NS>/X`): IWSG/OA2S adayları `/<NS>/X_<VER>` (birincil) + namespace'siz
# `X_<VER>` (artık adayı; bildirimde gözlendi, SAP kaynağında yeniden üretilemedi). Birincil bulunursa
# hüküm yalnız ondan kurulur, artık `bilgi`ye `artik: True` ile düşer.
# Bu ölçüm `$metadata` HTTP probunun yerini TUTMAZ (tablo kaydı ≠ servis çalışıyor).
# aXet: sorgular `adt.run_query` (ADT datapreview/freestyle — `adt_sql_query` okuma aracıyla AYNI
# kütüphane ucu); yalnız SELECT; ad SQL'e girmeden süzülür. Canlı sistemde aXet tarafında ÖLÇÜLMEDİ
# (çevrimdışı testler: tests/test_publish_hub_kaydi.py).
HUB_HUKUM_TURLERI = ("IWSG", "IWOM")
HUB_BILGI_TURLERI = ("OA2S",)
_HUB_AD_RE = re.compile(r"^[A-Z0-9_/]{1,40}$")
_DP_NS = "{http://www.sap.com/adt/dataPreview}"
_HUB_SRH = "/IWFND/I_MED_SRH"     # SRVB adı → hub servis kimliği (= TADIR IWSG adı); released DEĞİL
_HUB_SRG = "/IWFND/I_MED_SRG"     # hub servis kimliği → model kimliği (= TADIR IWOM adı); released DEĞİL
_SRG_PASIF = frozenset({"I"})     # /IWFND/MED_MDL_ACTIVE_FLAG: I = Inactive (A = Active)


def _datapreview_satirlari(xml_metni):
    """`datapreview/freestyle` yanıtı → satır sözlükleri. Değer `<dataSet><data>` ELEMAN METNİNDEDİR;
    kolonsuz gövde yalnız `totalRows`=0 diyorsa meşru boştur, aksi hâlde tanınmayan yanıttır (ValueError)."""
    import xml.etree.ElementTree as ET
    root = ET.fromstring(xml_metni)
    kolonlar = {}
    for col in root.iter(_DP_NS + "columns"):
        meta = col.find(_DP_NS + "metadata")
        ad = (meta.get(_DP_NS + "name") if meta is not None else "") or ""
        kolonlar[ad.upper()] = [(d.text or "").strip() for d in col.iter(_DP_NS + "data")]
    if not kolonlar:
        toplam = root.find(".//" + _DP_NS + "totalRows")
        if toplam is not None and (toplam.text or "").strip() == "0":
            return []
        raise ValueError("datapreview yanıtında kolon yok")
    n = max(len(v) for v in kolonlar.values())
    return [{k: (v[i] if i < len(v) else "") for k, v in kolonlar.items()} for i in range(n)]


def hub_kaydi_adlari(srvb, version="0001"):
    """{tür: [aday OBJ_NAME…]} — listenin İLK elemanı BİRİNCİL addır, kalanı artık adayıdır.
    TÜRETİLMİŞ adlar (zincir boş/okunamazken eski yol; ad doğrulaması her durumda burada).
    Geçersiz ad/sürüm → ValueError (SQL'e literal girmez)."""
    from utils.ad_politikasi import ad_namespace
    ad = _ascii_buyuk(srvb)
    ver = str(version or "").strip()
    # `[0-9]`, `\d` DEĞİL: `\d` Unicode rakamı ("١") da kabul eder ve `int()` onu sayıya çevirir.
    if not _HUB_AD_RE.match(ad) or not re.fullmatch(r"[0-9]{1,4}", ver):
        raise ValueError("binding adı/sürümü ölçüme uygun değil: %r / %r" % (srvb, version))
    ver = ver.zfill(4)
    kokler = [ad]
    ns = ad_namespace(ad)
    if ns:
        kokler.append(ad[len(ns):])         # namespace'siz artık adayı
    iwsg = ["%s_%s" % (k, ver) for k in kokler]
    iwom = [] if ns else [iwsg[0] + "_BE"]  # namespace'li model adı türetilemez — tahmin YOK
    return {"IWSG": iwsg, "IWOM": iwom, "OA2S": list(iwsg)}


def _ascii_buyuk(deger):
    """Ad büyük harfe ÇEVRİLMEDEN ÖNCE ASCII denetlenir: `upper()` ASCII dışı harfi ASCII'ye katlar
    ('zuı_srv' → 'ZUI_SRV', 'ſ' → 'S', 'ﬀ' → 'FF') ve BAŞKA bir nesnenin kaydı ölçülür. ASCII değilse "" döner
    (`_HUB_AD_RE` boşu reddeder → çağıran ValueError fırlatır)."""
    s = str(deger or "").strip()
    return s.upper() if s.isascii() else ""


def _sql_liste(degerler):
    return ", ".join("'%s'" % d for d in degerler)


def _hub_ad(deger):
    """SAP'den okunan ad SQL literaline girmeden aynı süzgeçten geçer (tırnak/uzunluk)."""
    a = _ascii_buyuk(deger)
    if not _HUB_AD_RE.match(a):
        raise ValueError("SRH/SRG'den okunan ad ölçüme uygun değil: %r" % (deger,))
    return a


def _srh_surumu_uyar(satir, ver):
    """SRH satırı istenen sürümde mi: `SERVICE_VERSION` doluysa ondan (sayısal kıyas), boşsa
    `SRV_IDENTIFIER` sonundaki `_<VER>` ekinden."""
    if not re.fullmatch(r"[0-9]{1,4}", str(ver)):   # int(ver) yalnız ASCII sürümle
        return False
    sv = str(satir.get("SERVICE_VERSION", "")).strip()
    if sv:
        return bool(re.fullmatch(r"[0-9]+", sv)) and int(sv) == int(ver)   # isdigit() Unicode rakamı kabul eder
    return str(satir.get("SRV_IDENTIFIER", "")).strip().upper().endswith("_" + ver)


def hub_zinciri_oku(adt, srvb, version="0001"):
    """SRH → SRG zinciri: {"IWSG": [...], "IWOM": [...]} — boş liste = o eksende kayıt YOK.
    İki salt okur SELECT; SRH boşsa SRG sorgulanmaz. Hata/tanınmayan yanıt istisna olarak ÇAĞIRANA
    gider (`hub_kaydi_olc` eski yola düşer)."""
    ad = _hub_ad(srvb)
    ver = str(version or "").strip()
    if not re.fullmatch(r"[0-9]{1,4}", ver):        # savunma derinliği: çağıran doğrulamış olsa da
        raise ValueError("sürüm ölçüme uygun değil: %r" % (version,))
    ver = ver.zfill(4)
    srh = _datapreview_satirlari(adt.run_query(
        "SELECT SRV_IDENTIFIER, OBJECT_NAME, SERVICE_VERSION FROM %s WHERE OBJECT_NAME = '%s'"
        % (_HUB_SRH, ad), row_number=50))
    iwsg = sorted({_hub_ad(s.get("SRV_IDENTIFIER")) for s in srh
                   if str(s.get("OBJECT_NAME", "")).strip().upper() == ad and _srh_surumu_uyar(s, ver)})
    if not iwsg:
        return {"IWSG": [], "IWOM": []}
    srg = _datapreview_satirlari(adt.run_query(
        "SELECT SRV_IDENTIFIER, MODEL_IDENTIFIER, IS_ACTIVE FROM %s WHERE SRV_IDENTIFIER IN ( %s )"
        % (_HUB_SRG, _sql_liste(iwsg)), row_number=50))
    ilgili = [s for s in srg if str(s.get("SRV_IDENTIFIER", "")).strip().upper() in iwsg
              and str(s.get("MODEL_IDENTIFIER", "")).strip()]
    secili = [s for s in ilgili if str(s.get("IS_ACTIVE", "")).strip().upper() not in _SRG_PASIF] or ilgili
    iwom = sorted({_hub_ad(s.get("MODEL_IDENTIFIER")) for s in secili})
    return {"IWSG": iwsg, "IWOM": iwom}


_HUB_TMP_TASARIM = (
    "`$TMP` SAP tasarımıdır: ADT local publish hub kaydını `$TMP`'ye yazar "
    "(`CL_RAP_SERVICE_BINDING_V2~publish_locally`, `iv_package = '$TMP'`; paket/istek parametresi yok) "
    "⇒ pakete alma AYRI adımdır, her yayından sonra ve taşımadan önce yapılır. ")
_Z_ELLE_YOL = (
    "Z adlı servis: SE03 ile mevcut IWSG/IWOM'u servisin paketine ve bir isteğe al → TADIR/E071 ile "
    "doğrula; reddedilirse kaydı /IWFND/MAINT_SERVICE ile yeniden yap.")
_NS_ELLE_YOL = (
    "Namespace'li servis: elle yol unpublish → /IWFND/MAINT_SERVICE'te `%s` teknik ad + model + paket + "
    "istek → TADIR/E071/`$metadata` ile doğrula (yayınlıyken SRVB paketi değiştirilemez; servis arada 403 "
    "ile kapalı kalır). Namespace'siz (Z→NS) kaydı NS paketine almak reddedilebilir; böyle bir kayıt "
    "oluşmuşsa IWSG/IWOM TADIR artığı `$TMP`'de kalır (bu ölçüm onu `bilgi`de artık olarak gösterir).")
_IWOM_TURETILEMEZ = (
    "IWOM ÖLÇÜLEMEDİ: SRH→SRG zinciri model kaydı döndürmedi ve namespace'li binding'de model adı servis "
    "adından türetilemez (emsal `…_MDL_<VER>_BE`) — TADIR IWOM'u elle kontrol et.")


def hub_kaydi_hukmu(tadir, e071, adlar, srvb, zorunlu=None):
    """Saf hüküm: TADIR + E071 satırları → {hukum, nesneler, bilgi, aranan[, notice]}.

    `zorunlu` ({tür: [ad…]}, zincirden OKUNAN adlar) verilen türde listedeki HER ad hükme girer;
    verilmeyen türde aday listesinin ilk elemanı BİRİNCİL addır (bulunursa artık hükme girmez).
    hukum: `tasinabilir` (IWSG ve IWOM bulundu, ikisi de `$` ile başlamayan pakette ve en az bir
           istekte) · `uyari` (hükme giren bir hub nesnesi yerel pakette ya da hiçbir istekte değil)
           · `olculemedi` (hükme giren türlerden biri bulunamadı ya da adı türetilemedi)."""
    from utils.ad_politikasi import ad_namespace
    ns = ad_namespace(str(srvb or "").strip().upper())
    zorunlu = zorunlu or {}
    istekler = {}
    for s in e071:
        istekler.setdefault((s.get("OBJECT", ""), s.get("OBJ_NAME", "")), set()).add(s.get("TRKORR", ""))
    nesneler, bilgi, sorunlar, eksik, turetilemez, eksik_adlar = [], [], [], [], [], {}
    for tur in HUB_HUKUM_TURLERI + HUB_BILGI_TURLERI:
        adaylar = adlar.get(tur, [])
        if tur in HUB_HUKUM_TURLERI and not adaylar:
            turetilemez.append(tur)
            continue
        bulunan = [s for s in tadir if s.get("OBJECT") == tur and s.get("OBJ_NAME") in adaylar]
        if tur in zorunlu:                          # zincirden okunan ad: HER biri zorunlu
            hukme = [s for s in bulunan if s.get("OBJ_NAME") in zorunlu[tur]]
            kayip = sorted(set(zorunlu[tur]) - {s.get("OBJ_NAME") for s in hukme})
        else:
            birincil = [s for s in bulunan if s.get("OBJ_NAME") == adaylar[0]]
            hukme = birincil or bulunan             # birincil varsa artık hükme GİRMEZ
            kayip = [] if bulunan else list(adaylar)
        for s in bulunan:
            paket = s.get("DEVCLASS", "")
            ist = sorted(i for i in istekler.get((tur, s.get("OBJ_NAME")), set()) if i)
            kayit = {"object": tur, "obj_name": s.get("OBJ_NAME"), "devclass": paket,
                     "yerel_paket": paket.startswith("$"), "istekler": ist}
            if s not in hukme:
                kayit["artik"] = True
            if tur not in HUB_HUKUM_TURLERI or s not in hukme:
                bilgi.append(kayit)
                continue
            nesneler.append(kayit)
            if kayit["yerel_paket"]:
                sorunlar.append("%s %s yerel pakette (%s)" % (tur, kayit["obj_name"], paket))
            if not ist:
                sorunlar.append("%s %s hiçbir istekte değil (E071)" % (tur, kayit["obj_name"]))
        if tur in HUB_HUKUM_TURLERI and kayip:
            eksik.append(tur)
            eksik_adlar[tur] = kayip                # notice yalnız BULUNAMAYAN adları yazar
    out = {"nesneler": nesneler, "bilgi": bilgi, "aranan": adlar}
    if sorunlar:
        out["hukum"] = "uyari"
        out["notice"] = (
            "HUB KAYDI TAŞINAMAZ OLABİLİR (%s): %s. Yayın başarılı ve `$metadata` 200 olsa da paketten "
            "kurulan taşıma bu kaydı hedefe götürmez. " % (srvb, "; ".join(sorunlar)))
        if any(n["yerel_paket"] for n in nesneler):
            out["notice"] += _HUB_TMP_TASARIM
        out["notice"] += (_NS_ELLE_YOL % ns if ns else _Z_ELLE_YOL)
        if eksik:
            out["notice"] += " Ayrıca bulunamadı: %s." % "; ".join(
                "%s=%s" % (t, "|".join(eksik_adlar[t])) for t in eksik)
        if turetilemez:
            out["notice"] += " " + _IWOM_TURETILEMEZ
    elif eksik or turetilemez:
        out["hukum"] = "olculemedi"
        parcalar = []
        if eksik:
            parcalar.append(
                "%s TADIR'da aranan adla bulunamadı (%s) — kayıt başka adla mı, yayından sonra mı "
                "yazıldı ÖLÇÜLMEDİ, TADIR IWSG/IWOM'u elle kontrol et." % (
                    ", ".join(eksik),
                    "; ".join("%s=%s" % (t, "|".join(eksik_adlar[t])) for t in eksik)))
        if turetilemez:
            parcalar.append(_IWOM_TURETILEMEZ)
        if nesneler:
            parcalar.append("Ölçülen: " + ", ".join(
                "%s %s → %s (%d istek)" % (n["object"], n["obj_name"], n["devclass"], len(n["istekler"]))
                for n in nesneler) + ".")
        out["notice"] = "HUB KAYDI ÖLÇÜLEMEDİ (%s): Bu bir 'taşınabilir' hükmü DEĞİLDİR — taşınabilir olduğu ölçülmedi. %s" % (srvb, " ".join(parcalar))
    else:
        out["hukum"] = "tasinabilir"
    return out


_AD_KAYNAGI_NOTU = {
    "zincir": "IWSG/IWOM adı %s → %s zincirinden OKUNDU (SAP iç tabloları, released değil — sürüm "
              "değişiminde kırılabilir)." % (_HUB_SRH, _HUB_SRG),
    "turetildi_bos": "SRH→SRG zinciri bu binding için kayıt döndürmedi → ESKİ yol: ad servis adından "
                     "türetildi (Z: `<SRVB>_<VER>` / `…_BE`; namespace'li IWOM türetilmez).",
}


def _zincirli_adlar(adlar, zincir):
    """Zincirden okunan adları aday listesine işler → (adlar, zorunlu). Zincirin boş döndüğü eksen
    ESKİ aday listesiyle kalır."""
    yeni, zorunlu = dict(adlar), {}
    if zincir.get("IWSG"):
        artik = [a for a in adlar.get("IWSG", [])[1:] if a not in zincir["IWSG"]]
        yeni["IWSG"] = list(zincir["IWSG"]) + artik
        yeni["OA2S"] = list(yeni["IWSG"])
        zorunlu["IWSG"] = list(zincir["IWSG"])
    if zincir.get("IWOM"):
        yeni["IWOM"] = list(zincir["IWOM"])
        zorunlu["IWOM"] = list(zincir["IWOM"])
    return yeni, zorunlu


def hub_kaydi_olc(adt, srvb, version="0001"):
    """Yayın sonrası hub kaydını ölç (salt okur SELECT'ler, `adt.run_query`): önce SRH→SRG zinciri
    (ad OKUNUR), sonra TADIR + E071. ASLA istisna fırlatmaz: ölçüm düşerse `hukum: olculemedi` +
    notice döner (yayının kendi hükmüne dokunmaz). `ad_kaynagi`: `zincir` | `turetildi_bos` |
    `turetildi_okunamadi` | `ad_gecersiz` (+ `ad_kaynagi_notu`)."""
    try:
        adlar = hub_kaydi_adlari(srvb, version)
    except ValueError as exc:
        return {"hukum": "olculemedi", "nesneler": [], "bilgi": [], "ad_kaynagi": "ad_gecersiz",
                "ad_kaynagi_notu": "binding adı/sürümü ölçüme uygun değil — hiçbir sorgu gönderilmedi.",
                "notice": "HUB KAYDI ÖLÇÜLEMEDİ: %s" % exc}
    zorunlu, kaynak, notu = {}, "turetildi_bos", _AD_KAYNAGI_NOTU["turetildi_bos"]
    try:
        zincir = hub_zinciri_oku(adt, srvb, version)
        if zincir["IWSG"]:
            adlar, zorunlu = _zincirli_adlar(adlar, zincir)
            kaynak, notu = "zincir", _AD_KAYNAGI_NOTU["zincir"]
            if not zincir["IWOM"]:
                notu += " SRG model kaydı döndürmedi → IWOM ekseni eski yolla."
    except Exception as exc:                                     # noqa: BLE001 — zincir yan kanaldır
        kaynak = "turetildi_okunamadi"
        notu = ("SRH→SRG zinciri OKUNAMADI (%s: %s; SAP iç tabloları, released değil — sürüm "
                "değişiminde kırılabilir) → ESKİ yol: ad servis adından türetildi."
                % (type(exc).__name__, str(exc)[:120]))
    ek = {"ad_kaynagi": kaynak, "ad_kaynagi_notu": notu}
    tumu = sorted({a for v in adlar.values() for a in v})
    turler = _sql_liste(HUB_HUKUM_TURLERI + HUB_BILGI_TURLERI)
    try:
        tadir = _datapreview_satirlari(adt.run_query(
            "SELECT OBJECT, OBJ_NAME, DEVCLASS FROM TADIR WHERE PGMID = 'R3TR' AND OBJECT IN ( %s ) "
            "AND OBJ_NAME IN ( %s )" % (turler, _sql_liste(tumu)), row_number=50))
        e071 = _datapreview_satirlari(adt.run_query(
            "SELECT TRKORR, OBJECT, OBJ_NAME FROM E071 WHERE PGMID = 'R3TR' AND OBJECT IN ( %s ) "
            "AND OBJ_NAME IN ( %s )" % (turler, _sql_liste(tumu)), row_number=500))
        out = hub_kaydi_hukmu(tadir, e071, adlar, srvb, zorunlu)
    except Exception as exc:                                     # noqa: BLE001 — ölçüm yan kanaldır
        out = {"hukum": "olculemedi", "nesneler": [], "bilgi": [], "aranan": adlar,
               "notice": "HUB KAYDI ÖLÇÜLEMEDİ (%s): TADIR/E071 ölçümü düştü — %s: %s"
                         % (srvb, type(exc).__name__, str(exc)[:200])}
    out.update(ek)
    if out.get("notice"):
        out["notice"] += " Ad kaynağı: " + notu
    return out

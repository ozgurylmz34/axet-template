#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""UI5 ortak kütüphane şablonu (`templates/ui5-freestyle/library/` + tüketici `app/`) — tutarlılık + bağlama sözleşmesi.

Kütüphane (`library/`) ve onu BAĞLAYAN rapor uygulaması (`app/`) geçici bir klasöre kopyalanır; çevrimdışı, statik ölçülür
(README §7 · §8, references/ortak-kutuphane.md). Kontroller:
  K1 kütüphane kimliği altı yerde aynı · K2 sürüm dört yerde aynı · K3 messagebundle iki dil + andığı anahtarlar
  K4 kütüphane içi define/fragment çözülür · K5 `.library` bağımlılıkları == library.js ⊇ kodun kullandığı
  A1 manifest libs (minVersion) + ortak model · A2 index.html resource-roots · A3 ui5.yaml servestatic + build-lib
  A4 app'te kütüphane modülüyle aynı adlı dosya YOK (kopya yasağı) · A5 app bağımlılıkları çözülür
  A6 app util/SurumParca.js == surum/1.120 parçası · A7 Toplam'lı grid satır modu (`visibleRowCountMode`, `rowMode` yok)
  A8 app i18n · A9 Excel "Uygulanan Filtre" tarih aralığı · A10 tutar hücresi Currency, miktar Decimal
  A11 seçim varyantı bağlantısı (kimlik BÜYÜK ≠ PERSO_KEY, kirliMi, ★ yalnız doldurur, Temizle → standart())
  I1 şablonda kimlik izi yok · V1 statik kontroller kütüphane kaynağını TARAR · T1 TarihKurali gerçek kodla (node varsa)
NEGATİF KONTROL: her mutasyon bozulmuş bir kopya kurar; İLAN edilen kontrol(ler) düşer, başkası düşmez.
KAPSAM — bakılmayan: tarayıcıda çalışma · gerçek backend/BSP · `ui5 build` (CLI yok; README §7) · kütüphane sürüm
davranışı 1.120 dışında.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import _helpers as H

SABLON = H.SKILL / "templates" / "ui5-freestyle"
LIB_ID = "com.example.sd.reuse"
LIB_YOL = LIB_ID.replace(".", "/")
APP_ID = "com.example.alan.uygulama"
APP_YOL = APP_ID.replace(".", "/")

# Mutasyon → düşmesi İLAN edilen kontroller (tek değişken)
ILAN = {
    "kopya-util": {"A4"}, "libs-yok": {"A1"}, "minversion-yok": {"A1"}, "resource-root": {"A2", "A3"},
    "vrcm-yok": {"A7"}, "satirmodu-cagri": {"A7"}, "rowmode-ekle": {"A7"}, "ns-ayrisik": {"K1"},
    "bundle-anahtar": {"K3"}, "kimlik-izi": {"I1", "A1"}, "parca-ayrisik": {"A6"}, "secim-tarihsiz": {"A9"},
    "tutar-decimal": {"A10"}, "secim-kimlik-ayni": {"A11"}, "secim-navto": {"A11"}, "secim-kirlimi-yok": {"A11"},
    "sv-anahtar": {"K3"}, "tarih-ms": {"T1"},
}

T1_JS = r"""
process.env.TZ = "America/Los_Angeles";
const fs = require("fs"), path = require("path");
const util = process.argv[2];
function yukle(ad, bag, arama) {
  global.window = { location: { search: arama || "" } };
  let mod;
  const sap = { ui: { define: (deps, fn) => { mod = fn.apply(null, deps.map((d) => bag[d])); } } };
  new Function("sap", fs.readFileSync(path.join(util, ad + ".js"), "utf8"))(sap);
  return mod;
}
const Log = { warning() {}, error() {} };
function kur(arama) {
  const Config = yukle("Config", { "sap/base/Log": Log }, arama);
  return yukle("TarihKurali", { "./Config": Config }, arama);
}
const K = kur("");
const D = (y, m, d) => new Date(y, m - 1, d);
const s = (r) => K.dizeye(r.from) + ".." + K.dizeye(r.to);
const T = D(2026, 12, 10);
const vaka = [];
const esit = (ad, gercek, beklenen) => vaka.push({ ad, ok: gercek === beklenen, gercek, beklenen });
const atar = (ad, fn) => { let ok = false; try { fn(); } catch (e) { ok = true; } vaka.push({ ad, ok, gercek: ok ? "istisna" : "istisna yok", beklenen: "istisna" }); };
esit("bugun", s(K.hesapla("bugun", undefined, T)), "2026-12-10..2026-12-10");
esit("dun", s(K.hesapla("dun", undefined, T)), "2026-12-09..2026-12-09");
esit("buHafta (Perşembe)", s(K.hesapla("buHafta", undefined, T)), "2026-12-07..2026-12-13");
esit("buHafta (Pazar)", s(K.hesapla("buHafta", undefined, D(2026, 12, 13))), "2026-12-07..2026-12-13");
esit("buHafta (Pazartesi)", s(K.hesapla("buHafta", undefined, D(2026, 12, 7))), "2026-12-07..2026-12-13");
esit("buAy", s(K.hesapla("buAy", undefined, T)), "2026-12-01..2026-12-31");
esit("gecenAy", s(K.hesapla("gecenAy", undefined, T)), "2026-11-01..2026-11-30");
esit("gecenAy (Ocak)", s(K.hesapla("gecenAy", undefined, D(2027, 1, 15))), "2026-12-01..2026-12-31");
esit("buYil", s(K.hesapla("buYil", undefined, T)), "2026-01-01..2026-12-31");
esit("sonNGun 7", s(K.hesapla("sonNGun", 7, T)), "2026-12-04..2026-12-10");
esit("sonNGun 1", s(K.hesapla("sonNGun", 1, T)), "2026-12-10..2026-12-10");
esit("sonNGun 366", s(K.hesapla("sonNGun", 366, D(2026, 12, 31))), "2025-12-31..2026-12-31");
esit("sonNGun 7 yaz saati (08.03.2026)", s(K.hesapla("sonNGun", 7, D(2026, 3, 10))), "2026-03-04..2026-03-10");
atar("sonNGun 0", () => K.hesapla("sonNGun", 0, T));
atar("sonNGun 367", () => K.hesapla("sonNGun", 367, T));
atar("bilinmeyen tip", () => K.hesapla("xyz", undefined, T));
esit("diziden taşan gün", K.diziden("2026-02-30"), null);
esit("diziden ↔ dizeye", K.dizeye(K.diziden("2026-12-10")), "2026-12-10");
esit("gecerliN 1.5", K.gecerliN(1.5), false);
esit("uygunTipler tek", K.uygunTipler("tek").join(","), "bugun,dun");
esit("ortak-bugun geçerli", K.dizeye(kur("?ortak-bugun=2026-03-10").bugun()), "2026-03-10");
esit("ortak-bugun taşan → gerçek bugün", K.dizeye(kur("?ortak-bugun=2026-02-30").bugun()), K.dizeye(K.bugun()));
const dst = D(2026, 3, 8).getTimezoneOffset() !== D(2026, 3, 9).getTimezoneOffset();
console.log(JSON.stringify({ dst, vaka }));
"""


def oku(p: Path) -> str:
    return p.read_bytes().decode("utf-8")


def yaz(p: Path, s: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(s.encode("utf-8"))


def degistir(p: Path, eski: str, yeni: str) -> None:
    s = oku(p)
    if "\r\n" in s:
        eski, yeni = eski.replace("\n", "\r\n"), yeni.replace("\n", "\r\n")
    assert s.count(eski) == 1, f"mutasyon çapası {p.name} içinde {s.count(eski)} kez: {eski[:70]!r}"
    yaz(p, s.replace(eski, yeni))


def yorumsuz_js(s: str) -> str:
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    return re.sub(r"(^|\s)//[^\n]*", r"\1", s)


def define_bagimliliklari(js: str) -> list[str]:
    m = re.search(r"sap\.ui\.define\(\s*\[(.*?)\]", js, flags=re.S)
    return re.findall(r"""["']([^"']+)["']""", yorumsuz_js(m.group(1))) if m else []


def anahtarlar(p: Path) -> set[str]:
    out = set()
    for ln in oku(p).splitlines():
        t = ln.strip()
        if t and not t.startswith("#") and "=" in t:
            out.add(t.split("=", 1)[0].strip())
    return out


def _ilk(rx: str, s: str):
    m = re.search(rx, s)
    return m.group(1) if m else None


def _govde(js: str, ad: str) -> str:
    m = re.search(re.escape(ad) + r"\s*:\s*function\s*\([^)]*\)\s*\{", js)
    if not m:
        return ""
    d, i = 1, m.end()
    while i < len(js) and d:
        d += {"{": 1, "}": -1}.get(js[i], 0)
        i += 1
    return js[m.end():i - 1]


def _ad(y: Path):
    m = re.search(r"^metadata:\s*\n\s+name:\s*(\S+)", oku(y), flags=re.M)
    return m.group(1) if m else None


def _surum_t(v):
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", v or "")
    return tuple(int(x) for x in m.groups()) if m else None


def kur(kok: Path) -> tuple[Path, Path]:
    """Kütüphane + tüketici app'i sentetik proje ağacına kopyalar → (LIB, APP)."""
    ui = kok / "proje" / "SOURCE_CODES" / "SD" / "ZSD001_CLC" / "ui"
    haric = shutil.ignore_patterns("node_modules", "dist")
    shutil.copytree(SABLON / "library", ui / "ui_lib", ignore=haric)
    shutil.copytree(SABLON / "app", ui / "rapor", ignore=haric)
    return ui / "ui_lib", ui / "rapor"


def mutasyon(ad: str, LIB: Path, APP: Path) -> None:
    LS, W = LIB / "src" / LIB_YOL, APP / "webapp"
    lib_bag = re.compile(r',\r?\n\s*"' + re.escape(LIB_ID) + r'":\s*\{[^{}]*\}')
    if ad == "kopya-util":
        shutil.copy2(LS / "util" / "TablePersonalizer.js", W / "util" / "TablePersonalizer.js")
    elif ad == "libs-yok":
        s = oku(W / "manifest.json")
        assert len(lib_bag.findall(s)) == 1
        yaz(W / "manifest.json", lib_bag.sub("", s))
    elif ad == "minversion-yok":
        s = oku(W / "manifest.json")
        yeni = re.sub(r'("' + re.escape(LIB_ID) + r'":\s*)\{[^{}]*"minVersion"[^{}]*\}', r"\1{}", s)
        assert yeni != s
        yaz(W / "manifest.json", yeni)
    elif ad == "resource-root":
        s = oku(W / "index.html")
        yeni = re.sub(r',\s*"' + re.escape(LIB_ID) + r'":\s*"[^"]*"', "", s)
        assert yeni != s
        yaz(W / "index.html", yeni)
    elif ad == "vrcm-yok":
        degistir(W / "view" / "List.view.xml", '                   visibleRowCountMode="Auto"\n', "")
    elif ad == "satirmodu-cagri":
        degistir(W / "controller" / "List.controller.js", "      SurumParca.bosDurum(oTable, {",
                 "      SurumParca.satirModu(oTable, 10);\n      SurumParca.bosDurum(oTable, {")
    elif ad == "rowmode-ekle":
        degistir(W / "view" / "List.view.xml", "        <table:extension>",
                 '        <table:rowMode><rowmodes:Auto xmlns:rowmodes="sap.ui.table.rowmodes" minRowCount="5"/></table:rowMode>\n'
                 "        <table:extension>")
    elif ad == "ns-ayrisik":
        degistir(LIB / "ui5.yaml", f"  name: {LIB_ID}", "  name: com.example.sd.baska")
    elif ad in ("bundle-anahtar", "sv-anahtar"):
        anahtar = "tot.grandLabel=" if ad == "bundle-anahtar" else "sv.err.dateN="
        p = LS / "messagebundle_tr.properties"
        once = oku(p)
        sonra = "".join(ln for ln in once.splitlines(keepends=True) if not ln.startswith(anahtar))
        assert sonra.count("\n") != once.count("\n"), anahtar
        yaz(p, sonra)
    elif ad == "kimlik-izi":
        degistir(W / "manifest.json", f'"{LIB_ID}": {{', '"com.acme.sd.reuse": {')
    elif ad == "parca-ayrisik":
        yaz(W / "util" / "SurumParca.js", oku(W / "util" / "SurumParca.js") + "// ayrisik\n")
    elif ad == "secim-tarihsiz":
        s = oku(W / "controller" / "List.controller.js")
        m = re.search(r"\n[ \t]*var dFrom = this\.utcGun\(f\.dateFrom\), dTo = this\.utcGun\(f\.dateTo\);\r?\n"
                      r"[ \t]*if \(dFrom && dTo\) \{\r?\n[ \t]*var oFmt[^\n]*\n[ \t]*aOut\.push[^\n]*\n[ \t]*\}", s)
        assert m and s.count("aOut.push(") >= 2
        yaz(W / "controller" / "List.controller.js", s[:m.start()] + s[m.end():])
    elif ad == "tutar-decimal":
        degistir(W / "view" / "List.view.xml",
                 "text=\"{ parts: [{ path: 'NetAmount' }, { path: 'Currency' }], type: 'Currency', formatOptions: { showMeasure: false } }\"",
                 "text=\"{ path: 'NetAmount', type: 'Decimal' }\"")
    elif ad == "secim-kimlik-ayni":
        degistir(W / "util" / "Config.js", 'SECIM_KIMLIGI: "ZSD001LISTSEL"', 'SECIM_KIMLIGI: "ZSD001_LIST"')
    elif ad == "secim-kirlimi-yok":
        degistir(W / "controller" / "Filter.controller.js", "        kirliMi: this._secimKirliMi.bind(this),\n", "")
    elif ad == "secim-navto":
        degistir(W / "controller" / "Filter.controller.js", "      return aTanimsiz;\n    },",
                 "      this.navTo(\"list\");\n      return aTanimsiz;\n    },")
    elif ad == "tarih-ms":
        degistir(LS / "util" / "TarihKurali.js",
                 "        return { from: new Date(y, m, d - (n - 1)), to: new Date(y, m, d) };",
                 "        return { from: new Date(T.getTime() - (n - 1) * 86400000), to: new Date(y, m, d) };")
    else:
        raise AssertionError(ad)


def olc(kok: Path, LIB: Path, APP: Path, t1: bool = False) -> dict[str, tuple[bool, str]]:
    """Kontrol → (geçti, ayrıntı). t1=True ise TarihKurali node koşusu da yapılır (node yoksa 'T1' eklenmez)."""
    s: dict[str, tuple[bool, str]] = {}
    LS, W = LIB / "src" / LIB_YOL, APP / "webapp"
    dotlib, libjs = oku(LS / ".library"), oku(LS / "library.js")
    pkg = json.loads(oku(LIB / "package.json"))
    kimlikler = {".library": _ilk(r"<name>([^<]+)</name>", dotlib), "library.js": _ilk(r'name:\s*"([^"]+)"', libjs),
                 "src-yolu": ".".join(LS.relative_to(LIB / "src").parts), "ui5.yaml": _ad(LIB / "ui5.yaml"),
                 "ui5-deploy.yaml": _ad(LIB / "ui5-deploy.yaml"), "package.json": pkg.get("name")}
    s["K1"] = (set(kimlikler.values()) == {LIB_ID}, repr(kimlikler))
    surumler = {".library": _ilk(r"<version>([^<]+)</version>", dotlib), "library.js": _ilk(r'version:\s*"([^"]+)"', libjs),
                "Surum.js": _ilk(r'SURUM:\s*"([^"]+)"', oku(LS / "util" / "Surum.js")), "package.json": pkg.get("version")}
    s["K2"] = (len(set(surumler.values())) == 1 and None not in surumler.values(), repr(surumler))

    b_en, b_tr = anahtarlar(LS / "messagebundle.properties"), anahtarlar(LS / "messagebundle_tr.properties")
    lib_anahtar, lib_onek = set(), set()
    for p in list(LS.rglob("*.js")) + list(LS.rglob("*.xml")):
        x = oku(p)
        if p.suffix == ".js":
            x = yorumsuz_js(x)
        for k in re.findall(r"""["']((?:flt|kfp|tot|var|exp|cols|sv)\.[A-Za-z0-9_.]*)["']""", x):
            (lib_onek if k.endswith(".") else lib_anahtar).add(k)
        lib_anahtar |= set(re.findall(r"\{ortak>([A-Za-z0-9_.]+)\}", x))
    eksik = sorted(k for k in lib_anahtar if k not in b_en or k not in b_tr)
    onek_eksik = sorted(o for o in lib_onek if not any(k.startswith(o) for k in b_tr) or not any(k.startswith(o) for k in b_en))
    s["K3"] = (b_en == b_tr and len(lib_anahtar) > 50 and not eksik and not onek_eksik,
               f"fark={sorted(b_en ^ b_tr)[:5]} eksik={eksik[:5]} önek={onek_eksik}")

    cozulmeyen = []
    for p in LS.rglob("*.js"):
        x = oku(p)
        for d in define_bagimliliklari(x):
            if d.startswith("./"):
                hedef = p.parent / (d[2:] + ".js")
            elif d.startswith(LIB_YOL + "/"):
                hedef = LS / (d[len(LIB_YOL) + 1:] + ".js")
            else:
                continue
            if not hedef.is_file():
                cozulmeyen.append(f"{p.name}:{d}")
        for f in re.findall(r'name:\s*"' + re.escape(LIB_ID) + r'\.fragment\.([A-Za-z0-9_]+)"', x):
            if not (LS / "fragment" / f"{f}.fragment.xml").is_file():
                cozulmeyen.append(f"{p.name}:fragment.{f}")
    s["K4"] = (not cozulmeyen, repr(cozulmeyen[:5]))

    dot_dep = set(re.findall(r"<libraryName>([^<]+)</libraryName>", dotlib))
    dep_m = re.search(r"dependencies:\s*\[([^\]]*)\]", libjs)
    js_dep = set(re.findall(r'"([a-z.]+)"', dep_m.group(1) if dep_m else ""))
    onek_lib = (("sap/m/", "sap.m"), ("sap/ui/table/", "sap.ui.table"), ("sap/ui/layout/", "sap.ui.layout"),
                ("sap/ui/unified/", "sap.ui.unified"), ("sap/ui/export/", "sap.ui.export"), ("sap/ui/core/", "sap.ui.core"),
                ("sap/ui/model/", "sap.ui.core"), ("sap/ui/base/", "sap.ui.core"), ("sap/base/", "sap.ui.core"))
    kullanilan = set()
    for p in LS.rglob("*.js"):
        for d in define_bagimliliklari(oku(p)):
            for on, lb in onek_lib:
                if d.startswith(on):
                    kullanilan.add(lb)
                    break
    s["K5"] = (bool(dot_dep) and dot_dep == js_dep and kullanilan <= dot_dep, f"{sorted(dot_dep)} {sorted(js_dep)} {sorted(kullanilan)}")

    man = json.loads(oku(W / "manifest.json"))
    libs = man.get("sap.ui5", {}).get("dependencies", {}).get("libs", {})
    ortak = man.get("sap.ui5", {}).get("models", {}).get("ortak", {})
    minv = (libs.get(LIB_ID) or {}).get("minVersion") if isinstance(libs.get(LIB_ID), dict) else None
    minv_ok = _surum_t(minv) is not None and _surum_t(surumler["Surum.js"]) is not None and _surum_t(minv) <= _surum_t(surumler["Surum.js"])
    s["A1"] = (LIB_ID in libs and minv_ok and ortak.get("settings", {}).get("bundleName") == LIB_ID + ".messagebundle"
               and ortak.get("type") == "sap.ui.model.resource.ResourceModel", f"libs={sorted(libs)} minVersion={minv!r}")

    idx = oku(W / "index.html")
    rr_m = re.search(r"data-sap-ui-resource-roots='([^']*)'", idx)
    try:
        rr = json.loads(rr_m.group(1)) if rr_m else {}
    except ValueError:
        rr = {}
    lib_kok = rr.get(LIB_ID, "")
    s["A2"] = (lib_kok.startswith("/sap/bc/ui5_ui5/sap/") and lib_kok.endswith("/") and APP_ID in rr
               and "data-sap-ui-on-init=" in idx and "data-sap-ui-compat-version=" in idx, f"resource-roots={rr}")

    y = oku(APP / "ui5.yaml")
    ss_m = re.search(r"- name: fiori-tools-servestatic\s*\n\s+beforeMiddleware: fiori-tools-proxy\s*\n"
                     r"\s+configuration:\s*\n\s+paths:\s*\n\s+- path: (\S+)\s*\n\s+src: (\S+)", y)
    bl = json.loads(oku(APP / "package.json")).get("scripts", {}).get("build-lib", "")
    s["A3"] = (bool(ss_m) and bool(lib_kok) and ss_m.group(1) == lib_kok.rstrip("/")
               and 0 <= y.find("- name: fiori-tools-proxy") < y.find("- name: fiori-tools-servestatic") and "run build" in bl,
               f"servestatic={ss_m.group(1) if ss_m else None} kök={lib_kok!r} build-lib={bl!r}")

    lib_moduller = ({p.name for p in (LS / "util").glob("*.js")} | {p.name for p in (LS / "fragment").glob("*.xml")}) - {"Config.js"}
    kopya = sorted(p.relative_to(W).as_posix() for p in W.rglob("*") if p.is_file() and p.name in lib_moduller)
    s["A4"] = (not kopya and len(lib_moduller) > 10, repr(kopya))

    cozul_a, lib_dep_say = [], 0
    for p in W.rglob("*.js"):
        for d in define_bagimliliklari(oku(p)):
            if d.startswith(LIB_YOL + "/"):
                lib_dep_say += 1
                if not (LS / (d[len(LIB_YOL) + 1:] + ".js")).is_file():
                    cozul_a.append(f"{p.name}:{d}")
            elif d.startswith(APP_YOL + "/"):
                if not (W / (d[len(APP_YOL) + 1:] + ".js")).is_file():
                    cozul_a.append(f"{p.name}:{d}")
    for v in (W / "view").glob("*.view.xml"):
        x = oku(v)
        cn = _ilk(r'controllerName="([^"]+)"', x)
        if cn:
            cdos = W / (cn[len(APP_ID) + 1:].replace(".", "/") + ".controller.js")
            if not cdos.is_file():
                cozul_a.append(f"{v.name}:controller")
                continue
            govde = oku(cdos) + oku(W / "controller" / "BaseController.js")
            for h in set(re.findall(r'="\.(on[A-Za-z0-9_]+)"', x)):
                if not re.search(r"\b" + h + r"\s*:\s*function", govde):
                    cozul_a.append(f"{v.name}:.{h}")
    s["A5"] = (not cozul_a and lib_dep_say >= 4, repr(cozul_a[:6]))

    norm = lambda x: x.replace("\r\n", "\n")  # noqa: E731
    s["A6"] = (norm(oku(W / "util" / "SurumParca.js")) == norm(oku(SABLON / "surum" / "1.120" / "webapp" / "util" / "SurumParca.js")), "")

    lv = oku(W / "view" / "List.view.xml")
    lv_kod = re.sub(r"<!--.*?-->", "", lv, flags=re.S)
    lc = yorumsuz_js(oku(W / "controller" / "List.controller.js"))
    s["A7"] = ('visibleRowCountMode="Auto"' in lv_kod and "rowMode" not in lv_kod and "rowmodes" not in lv_kod
               and 'rowsUpdated=".onUpdateFinished"' in lv_kod and "satirModu(" not in lc and "rowsGuncellendi()" in lc, "")

    fv = re.sub(r"<!--.*?-->", "", oku(W / "view" / "Filter.view.xml"), flags=re.S)
    tm = re.search(r'<f:FormElement\s+label="\{i18n>([A-Za-z0-9_.]+)\}">(?:(?!</f:FormElement>).)*<DateRangeSelection\b', fv, flags=re.S)
    tarih_lbl = tm.group(1) if tm else None
    sec = _govde(lc, "_secimFiltreleri")
    s["A9"] = (bool(sec) and bool(tarih_lbl) and "f.dateFrom" in sec and "f.dateTo" in sec
               and re.search(r"""i18n\(\s*["']""" + re.escape(tarih_lbl or "-") + r"""["']\s*\)""", sec) is not None,
               f"etiket={tarih_lbl!r}")

    tm2 = re.search(r"var TOPLANAN\s*=\s*\{([^}]*)\}", lc)
    toplanan = dict(re.findall(r'(\w+)\s*:\s*"([^"]+)"', tm2.group(1))) if tm2 else {}
    rq = re.search(r'core:require="(\{[^"]*\})"', lv)
    req = dict(re.findall(r"(\w+)\s*:\s*'([^']+)'", rq.group(1))) if rq else {}

    def hucre(prop: str):
        m = re.search(r'<table:Column\b[^>]*sortProperty="' + re.escape(prop) + r'"(?:(?!</table:Column>).)*?<Text\b[^>]*?text="(\{[^"]*\})"',
                      lv_kod, flags=re.S)
        return m.group(1) if m else None
    a10, tutar, miktar = [], 0, 0
    for olcu, birim in toplanan.items():
        if birim == "-":
            continue
        b = hucre(olcu) or ""
        if birim == "Currency":
            tutar += 1
            if not (re.search(r"parts:\s*\[\s*\{\s*path:\s*'" + olcu + r"'\s*\}\s*,\s*\{\s*path:\s*'" + birim + r"'\s*\}\s*\]", b)
                    and re.search(r"type:\s*'Currency'", b) and re.search(r"showMeasure:\s*false", b)):
                a10.append(f"tutar {olcu}: {b[:70]}")
        else:
            miktar += 1
            if not re.fullmatch(r"\{\s*path:\s*'" + olcu + r"'\s*,\s*type:\s*'Decimal'\s*\}", b):
                a10.append(f"miktar {olcu}: {b[:70]}")
    s["A10"] = (tutar > 0 and miktar > 0 and not a10 and req.get("Currency") == "sap/ui/model/type/Currency", f"hata={a10[:3]}")

    fc = yorumsuz_js(oku(W / "controller" / "Filter.controller.js"))
    cfg = yorumsuz_js(oku(W / "util" / "Config.js"))
    secim_id, perso_id = _ilk(r'SECIM_KIMLIGI:\s*"([^"]*)"', cfg), _ilk(r'PERSO_KEY:\s*"([^"]*)"', cfg)
    uyg, clr = _govde(fc, "_secimUygula"), _govde(fc, "onClear")
    kur_m = re.search(r"new SecimVaryanti\(\{(.*?)\}\);", fc, flags=re.S)
    kirli = _ilk(r"\bkirliMi:\s*this\.(\w+)", kur_m.group(1)) if kur_m else None
    a11 = {"kimlik BÜYÜK ≤40": bool(secim_id) and re.fullmatch(r"[A-Z0-9_/]{1,40}", secim_id or "") is not None,
           "kimlik ≠ PERSO_KEY": bool(secim_id) and bool(perso_id) and secim_id.upper() != perso_id.upper(),
           "kurucu + baslat": "new SecimVaryanti(" in fc and re.search(r"raporKimligi:\s*Config\.SECIM_KIMLIGI\b", fc) is not None and ".baslat()" in fc,
           "kirliMi": bool(kirli) and bool(_govde(fc, kirli)),
           "uygula liste isteği yok": bool(uyg) and re.search(r"navTo\(|onList\(|\.bindRows\(|\.read\(", uyg) is None,
           "Temizle standart()": ".standart()" in clr,
           "view düğmesi": 'press=".onSecimVaryanti"' in fv and "{ortak>sv.btn}" in fv and "{sv>/etiket}" in fv}
    s["A11"] = (all(a11.values()), f"düşen={[k for k, v in a11.items() if not v]}")

    a_en, a_tr = anahtarlar(W / "i18n" / "i18n.properties"), anahtarlar(W / "i18n" / "i18n_tr.properties")
    kul, ortak_kul = set(), set()
    for p in list(W.rglob("*.js")) + list(W.rglob("*.xml")):
        x = oku(p)
        kul |= set(re.findall(r"i18n>([A-Za-z0-9_.]+)", x))
        kul |= set(re.findall(r"""i18n\(\s*["']([A-Za-z0-9_.]+)["']""", x))
        kul |= set(re.findall(r"""(?:lbl|i18n):\s*["']([A-Za-z0-9_.]+)["']""", x))
        kul |= set(re.findall(r"""["'](fld\.[A-Za-z0-9_.]+)["']""", x))
        ortak_kul |= set(re.findall(r"ortak>([A-Za-z0-9_.]+)", x))
    s["A8"] = (bool(kul) and kul <= a_en and kul <= a_tr and a_en == a_tr and bool(ortak_kul) and ortak_kul <= b_tr,
               f"EN eksik={sorted(kul - a_en)[:4]} TR eksik={sorted(kul - a_tr)[:4]} ortak eksik={sorted(ortak_kul - b_tr)[:4]}")

    desen = (("örnek dışı ad alanı", re.compile(r"\bcom\.(?!example\b)[a-z0-9]+\.[a-z]")),
             ("demo dışı ZSD0NN", re.compile(r"\bZSD0(?:0[2-9]|[1-9][0-9])", re.I)),
             ("transport no", re.compile(r"\b[A-Z0-9]{3}K9[0-9]{5}\b")),
             ("örnek dışı https host", re.compile(r"https://(?!ui5\.sap\.com|<)[A-Za-z0-9.-]+\.[A-Za-z]{2,}")))
    izler, say = [], 0
    for k, ad in ((LIB, "library"), (APP, "app"), (SABLON / "backend-referans", "backend-referans")):
        for p in k.rglob("*"):
            if not p.is_file() or p.suffix.lower() in {".png", ".jpg"}:
                continue
            say += 1
            x = oku(p)
            for et, rx in desen:
                for m in rx.finditer(x):
                    izler.append(f"{ad}/{p.relative_to(k).as_posix()}: {et} {m.group(0)!r}")
    s["I1"] = (not izler and say > 40, "; ".join(izler[:4]))

    if t1:
        node = shutil.which("node")
        if node:
            js = kok / "t1_tarih.js"
            yaz(js, T1_JS)
            r = subprocess.run([node, str(js), str(LS / "util")], capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=60)
            try:
                o = json.loads((r.stdout or "").strip().splitlines()[-1])
            except (ValueError, IndexError):
                o = None
            dus = [] if not o else [f"{v['ad']}: {v['gercek']!r} ≠ {v['beklenen']!r}" for v in o["vaka"] if not v["ok"]]
            s["T1"] = (r.returncode == 0 and bool(o) and o.get("dst") is True and len(o["vaka"]) == 22 and not dus,
                       f"rc={r.returncode} dst={o and o.get('dst')} düşen={dus[:3]}")
    return s


class TestKutuphaneSablonu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kok = Path(tempfile.mkdtemp(prefix="ui5kut_"))
        cls.LIB, cls.APP = kur(cls.kok)
        cls.taban = olc(cls.kok, cls.LIB, cls.APP, t1=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.kok, ignore_errors=True)

    def test_taban_tum_kontroller_gecer(self):
        dus = {k: d for k, (ok, d) in self.taban.items() if not ok}
        H.kaydet("kütüphane şablonu: K1-K5 · A1-A11 · I1 (+T1 node varsa)", "OK", "OK" if not dus else str(dus)[:60], not dus)
        self.assertFalse(dus, dus)
        self.assertGreaterEqual(len(self.taban), 17)

    def test_V1_statik_kontroller_kutuphaneyi_tarar(self):
        hata = []
        for betik in ("check_ui5_freestyle_traps.py", "check_filter_search_pattern.py"):
            rc, out = H.kos(betik, self.kok / "proje")
            m = re.search(r"KAPSAM \(kütüphane\):[^\n]*?: (\d+) dosya tarandı", out)
            n = int(m.group(1)) if m else None
            beklenen = sum(1 for p in (self.LIB / "src").rglob("*") if p.is_file() and p.suffix in {".js", ".xml"})
            if rc != 0 or n != beklenen or not n:
                hata.append(f"{betik}: rc={rc} kütüphane N={n} beklenen={beklenen} · {out.strip()[-120:]}")
            # F4: KAPSAM'ın "webapp" sayısı kütüphane dosyalarını İÇERMEZ (ikisi ayrı satır)
            w = re.search(r"^KAPSAM: (\d+) ", out, re.M)
            web_beklenen = sum(1 for p in (self.APP / "webapp").rglob("*") if p.is_file() and p.suffix in {".js", ".xml"})
            if not w or int(w.group(1)) != web_beklenen:
                hata.append(f"{betik}: webapp KAPSAM={w.group(1) if w else None} beklenen={web_beklenen} (kütüphane dosyaları sayıya karışmamalı)")
        H.kaydet("kütüphane şablonu V1: iki kontrol kütüphane kaynağını tarar + temiz", "OK", "OK" if not hata else str(hata)[:60], not hata)
        self.assertFalse(hata, hata)

    def test_F4_kok_src_ve_src_ns_verilince_kutuphane_taninir(self):
        """F4: kök olarak `<lib>/src` ya da `<lib>/src/<ns-yolu>` verilince kütüphane yine taranır; `.library`'siz `src/` kütüphane DEĞİL
        ve ÖLÇÜM YOK iletisi kütüphane kök dizini ipucunu verir."""
        beklenen = sum(1 for p in (self.LIB / "src").rglob("*") if p.is_file() and p.suffix in {".js", ".xml"})
        hata = []
        for ad, kok in (("lib", self.LIB), ("lib/src", self.LIB / "src"), ("lib/src/<ns>", self.LIB / "src" / LIB_YOL)):
            for betik in ("check_ui5_freestyle_traps.py", "check_filter_search_pattern.py"):
                rc, out = H.kos(betik, kok)
                m = re.search(r"KAPSAM \(kütüphane\):[^\n]*?: (\d+) dosya tarandı", out)
                if rc != 0 or not m or int(m.group(1)) != beklenen:
                    hata.append(f"{betik} kök={ad}: rc={rc} N={m.group(1) if m else None} beklenen={beklenen}")
        kok2 = Path(tempfile.mkdtemp(prefix="ui5kut_f4_"))
        try:
            (kok2 / "src" / "x").mkdir(parents=True)
            (kok2 / "src" / "x" / "a.js").write_text("var a = 1;\n", encoding="utf-8")   # `.library` YOK
            rc, out = H.kos("check_ui5_freestyle_traps.py", kok2)
        finally:
            shutil.rmtree(kok2, ignore_errors=True)
        if rc != 2 or "kütüphane kök dizinini" not in out:
            hata.append(f".library'siz src: rc={rc} ipucu={'kütüphane kök dizinini' in out}")
        H.kaydet("kütüphane şablonu F4: kök src / src/<ns> tanınır; .library'siz src ÖLÇÜM YOK + ipucu", "OK", "OK" if not hata else str(hata)[:60], not hata)
        self.assertFalse(hata, hata)

    def test_V1_negatif_kutuphane_kaynaginda_ihlal_yakalanir(self):
        """Kütüphane kaynağına sokulan `caseSensitive: false` ve `/_Item` bulunur (webapp dışı ağaç körleşmesin)."""
        kok = Path(tempfile.mkdtemp(prefix="ui5kut_neg_"))
        try:
            lib, _app = kur(kok)
            p = lib / "src" / LIB_YOL / "util" / "Surum.js"
            yaz(p, oku(p) + '\nvar x = { caseSensitive: false }; var y = "/_Item"; // ihlal\n')
            rc1, _o1 = H.kos("check_filter_search_pattern.py", kok / "proje")
            yaz(p, oku(p).replace("var x = { caseSensitive: false }; ", "") + 'var z = oModel.createEntry("_Item");\n')
            rc2, _o2 = H.kos("check_ui5_freestyle_traps.py", kok / "proje")
        finally:
            shutil.rmtree(kok, ignore_errors=True)
        ok = rc1 != 0 and rc2 != 0
        H.kaydet("kütüphane şablonu V1-negatif: kütüphane kaynağındaki ihlal yakalanır", "rc≠0", f"{rc1},{rc2}", ok)
        self.assertTrue(ok, (rc1, rc2))

    def test_mutasyonlar_ilan_edilen_kontrolu_dusurur(self):
        sapma = []
        for ad, ilan in ILAN.items():
            kok = Path(tempfile.mkdtemp(prefix="ui5kut_mut_"))
            try:
                lib, app = kur(kok)
                mutasyon(ad, lib, app)
                s = olc(kok, lib, app, t1=(ad == "tarih-ms") and "T1" in self.taban)
                dusen = {k for k, (ok, _d) in s.items() if not ok}
            finally:
                shutil.rmtree(kok, ignore_errors=True)
            if ad == "tarih-ms" and "T1" not in self.taban:
                continue    # node yok — ÖLÇÜLEMEDİ (taban T1 koşmadı)
            if dusen != ilan:
                sapma.append(f"{ad}: düşen {sorted(dusen)} ≠ ilan {sorted(ilan)}")
        H.kaydet(f"kütüphane şablonu mutasyon: {len(ILAN)} kip ilan edilen kontrolü düşürür", "OK", "OK" if not sapma else str(sapma)[:60], not sapma)
        self.assertFalse(sapma, sapma)


if __name__ == "__main__":
    unittest.main()

# -*- coding: utf-8 -*-
"""SAP skill bilgisinin BULUNABİLİRLİĞİ ve intake şablonunun kural içeriği (IS-LISTESI Z34 · Z35 · Z36).

Ölçülen vaka (RAP "masraf talebi" testi, 2026-09-21): aXet numara aralığı tarifini `grep -rE "number range|NRIV|nrng"`
ile aradı → 0 sonuç; tarif `sap-rap/references/behavior-impl.md` §3'te yalnız "NR objesi" diye yazılıydı ⇒ model MAX+1
uydurdu. Aynı testte backend feature control bilgisi hiçbir referansta yoktu; intake şablonu DDIC adı / kural taraması /
sürüm kontrolü istemiyordu.

Burada ölçülen: ⓐ aXet'in yaptığı aramanın (aynı desen, grep -E gibi büyük/küçük harf DUYARLI) artık §3'e düştüğü
ⓑ `sap-rap` açıklamasının eş anlamlıları taşıdığı ve aXet sınırında kaldığı ⓒ feature control referansının var olup
yönlendirildiği ⓓ intake şablonunun yeni bölümleri ve boş şablonun S2 kapısından hâlâ DÜŞTÜĞÜ.
KAPSAM — bakılmayanlar: modelin bu metinleri bulup UYGULADIĞI (davranış testi, IS-LISTESI Z37) · RAP sözdiziminin
canlı sistemde çalıştığı (Z35 canlı adımı) · metnin doğruluğu.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _helpers import AXET_HOME

SAP = AXET_HOME / "skills-sap"
RAP = SAP / "sap-rap"
INTAKE = SAP / "sap-intake-triage"
# aXet'in 2026-09-21 koşumunda kullandığı desen AYNEN (grep -rE, -i YOK).
AXET_ARAMASI = re.compile(r"number range|NRIV|nrng")
ES_ANLAMLILAR = ("number range", "numara aralığı", "SNRO", "NRIV", "NROB", "NUMBER_GET_NEXT", "early numbering")


def _oku(yol: Path) -> str:
    return yol.read_text(encoding="utf-8")


def _bolum(metin: str, baslik_rx: str) -> str:
    """`## N.` başlıklı bölümün gövdesi (bir sonraki `## ` başlığına kadar)."""
    m = re.search(r"(?ms)^" + baslik_rx + r".*?(?=^## |\Z)", metin)
    return m.group(0) if m else ""


def _aciklama(skill_md: str) -> str:
    fm = re.match(r"^---\r?\n(.*?)\r?\n---", skill_md, re.S)
    assert fm, "frontmatter yok"
    m = re.search(r"(?ms)^description: >\s*\n((?:[ \t]+\S.*\n?)+)", fm.group(1) + "\n")
    assert m, "description '>' blok biçiminde değil"
    return " ".join(s.strip() for s in m.group(1).splitlines() if s.strip())


class NumaraAraligiBulunabilirTest(unittest.TestCase):
    """Z34."""

    def test_axet_aramasi_behavior_impl_bolum_3e_duser(self):
        metin = _oku(RAP / "references" / "behavior-impl.md")
        bolum = _bolum(metin, r"## 3\. ")
        self.assertTrue(bolum, "behavior-impl.md'de '## 3.' bölümü yok")
        self.assertRegex(bolum, AXET_ARAMASI, "aXet'in aradığı desen §3'e düşmüyor")
        self.assertIn("NUMBER_GET_NEXT", bolum)

    def test_axet_aramasi_skill_icinde_ilk_isabet_bolum_3(self):
        """KONTROL: desen skill içinde başka yere düşse de §3 isabetler arasında olmalı (grep -r sırası değil, varlık)."""
        isabetler = []
        for yol in sorted(RAP.rglob("*.md")):
            for no, satir in enumerate(_oku(yol).splitlines(), 1):
                if AXET_ARAMASI.search(satir):
                    isabetler.append((yol.name, no))
        self.assertIn("behavior-impl.md", {ad for ad, _ in isabetler}, isabetler)

    def test_aciklama_es_anlamlilari_tasir_ve_sinirda(self):
        md = _oku(RAP / "SKILL.md")
        aciklama = _aciklama(md)
        eksik = [k for k in ES_ANLAMLILAR if k.lower() not in aciklama.lower()]
        self.assertEqual([], eksik, "sap-rap description'ında eksik eş anlamlılar")
        self.assertLessEqual(len(aciklama), 1024, "aXet 1024 üstü açıklamalı skill'i SESSİZCE yüklemez")

    def test_frontmatter_doctor_temiz(self):
        import doctor  # scripts/ _helpers ile yolda
        for skill in ("sap-rap", "sap-dev", "sap-intake-triage"):
            with self.subTest(skill=skill):
                self.assertEqual([], doctor.frontmatter_problems(_oku(SAP / skill / "SKILL.md")))


class FeatureControlTest(unittest.TestCase):
    """Z35."""

    def test_referans_var_ve_ana_kavramlari_tasir(self):
        yol = RAP / "references" / "feature-control.md"
        self.assertTrue(yol.is_file(), "sap-rap/references/feature-control.md yok")
        metin = _oku(yol)
        for parca in ("features : instance", "get_instance_features", "FOR INSTANCE FEATURES", "%update", "%delete",
                      "%action-", "%field-", "%assoc-", "fc-o-disabled", "fc-f-read_only",
                      "get_instance_authorizations", "auth-unauthorized", "sap:updatable-path", "IN LOCAL MODE",
                      # v0.5.2: EML kolu canlı ölçüldü (§7a); ölçülmeyen kolların sınırı hâlâ yazılı olmalı
                      "ÖLÇÜLDÜ", "## 7a.", "ölçülmedi", "**Kanıtlamadığı:**"):
            with self.subTest(parca=parca):
                self.assertIn(parca, metin)

    def test_skill_tablosu_ve_checklist_yonlendirir(self):
        self.assertRegex(_oku(RAP / "SKILL.md"), r"(?m)^\| `references/feature-control\.md` \|",
                         "SKILL.md referans tablosunda feature-control.md satırı yok")
        cl = _oku(RAP / "references" / "checklists.md")
        satirlar = [s for s in cl.splitlines() if "feature control" in s.lower() and "BLOCKER" in s]
        self.assertTrue(satirlar, "checklists.md'de feature control BLOCKER satırı yok")


class IntakeSablonuTest(unittest.TestCase):
    """Z36."""

    def setUp(self):
        self.sablon = _oku(INTAKE / "templates" / "intake-artifact.md")
        self.protokol = _oku(INTAKE / "references" / "protocol.md")

    def test_sablon_yeni_bolumleri_tasir(self):
        for parca in ("Kural taraması", "ONAY: [ ]", "Canlı kontrol", "Sistem sürümü", "Öz-tutarlılık",
                      "local_last_changed_at"):
            with self.subTest(parca=parca):
                self.assertIn(parca, self.sablon)

    def test_yeni_onay_kutulari_mutabakat_sayilmaz(self):
        """Kapı `mutabakat`/`sign-off` + `[x]` aynı satırdaysa işaret sayar; yeni kutular o kelimeyi taşımamalı."""
        for satir in self.sablon.splitlines():
            if "[ ]" in satir and not satir.lstrip("- ").upper().startswith("MUTABAKAT"):
                self.assertNotRegex(satir, r"(?i)mutabakat|sign-?off", satir)

    def test_bos_sablon_isaretlense_de_kapidan_duser(self):
        """Şablon doldurulmadan `[x]` konursa S2 kapısı reddetmeli (şema dosyasının 'boş şablon → çıkış 1' iddiası)."""
        isaretli = self.sablon.replace("MUTABAKAT: [ ]", "MUTABAKAT: [x]")
        self.assertNotEqual(isaretli, self.sablon, "şablonda 'MUTABAKAT: [ ]' satırı yok")
        with tempfile.TemporaryDirectory() as d:
            yol = Path(d) / "bos.md"
            yol.write_text(isaretli, encoding="utf-8")
            r = subprocess.run([sys.executable, str(INTAKE / "scripts" / "check_intake_signoff.py"), str(yol)],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)

    def test_protokol_kurallari(self):
        for parca in ("Kural taraması", "eş anlamlı", "CVERS", "sap-project.json", "ONAY"):
            with self.subTest(parca=parca):
                self.assertIn(parca, self.protokol)


class DdicAdOnerisiKuraliTest(unittest.TestCase):
    """Z36 ⓐ: Z DDIC adı önerilir + canlı kontrol + açık onay; standart objeye append alanı adı ÖNERİLMEZ."""

    def test_sap_dev_tablosu(self):
        md = _oku(SAP / "sap-dev" / "SKILL.md")
        self.assertNotIn("| DTEL / append alanı adı | AI önermez; kullanıcı belirler. |", md)
        self.assertRegex(md, r"(?m)^\| Yeni Z DDIC objesinin adı")
        self.assertRegex(md, r"(?m)^\| Standart objeye append alanı .*AI önermez")

    def test_eski_genel_yasak_ifadesi_skill_metinlerinde_kalmadi(self):
        """'DTEL adını AI önermez' gibi Z DDIC'i de kapsayan ifade kalmamalı (append bağlamı hariç)."""
        kalan = []
        for yol in list(SAP.rglob("*.md")) + [AXET_HOME / "templates" / "package" / ".rules.md.tmpl"]:
            for no, satir in enumerate(_oku(yol).splitlines(), 1):
                if re.search(r"(?i)DTEL[^.|]*(AI önermez|önermezsin|adı önerme\b|adını önerme\b)", satir) \
                        and "append" not in satir.lower():
                    kalan.append("%s:%d" % (yol.relative_to(AXET_HOME), no))
        self.assertEqual([], kalan)


    def test_kanonik_yasak_a_append_ile_z_ddic_adini_ayirir(self):
        """Kanonik yasak A: 'önermezsin' yalnız standart objeye append; Z DDIC adı öner + canlı kontrol + onay."""
        md = _oku(AXET_HOME / "core" / "sap" / "00-sap.md")
        a = next(s for s in md.splitlines() if s.startswith("| **A — "))
        self.assertNotIn("Append alanı / DTEL adını sen önermezsin", a)
        self.assertIn("append", a.lower())
        self.assertRegex(a, r"Z DDIC[^|]*canlı[^|]*onay")

    def test_kanonik_yasak_a_append_yaratimini_kullaniciya_birakir(self):
        """Z103 (canlı T4): kullanıcı adları verse de append'i AI yaratmaz; A ve C'de DEVAM = kullanıcının sonucunu doğrula."""
        md = _oku(AXET_HOME / "core" / "sap" / "00-sap.md")
        a = next(s for s in md.splitlines() if s.startswith("| **A — "))
        self.assertIn("sen yaratmazsın", a)
        self.assertIn("Kullanıcı adları verse de yaratımı üstlenmezsin", a)
        devam = next(s for s in md.splitlines() if s.startswith("**Yapılması gerekiyorsa:**"))
        self.assertIn("A ve C'de işlemi kullanıcı kendisi yapar", devam)
        ornek = next(s for s in md.splitlines() if s.startswith("**Örnek (A):**"))
        self.assertIn("yaratımı sen yapmazsın", ornek)

    def test_kanonik_yasak_a_standart_obje_yalniz_okunur(self):
        """Kullanıcı kuralı 2026-09-24: standart DDIC objesi/program YALNIZ okunur; append alanının Z DTEL'ini de AI yaratmaz."""
        md = _oku(AXET_HOME / "core" / "sap" / "00-sap.md")
        a = next(s for s in md.splitlines() if s.startswith("| **A — "))
        self.assertIn("Standart objeler YALNIZ OKUNUR", a)
        self.assertIn("program", a)
        self.assertRegex(a, r"append alanını ve o alanın Z DTEL'ini")
        self.assertRegex(a, r"Standarda eklenmeyen bağımsız Z DDIC")

    def test_rol_brifingi_s1_kanonik_bolumun_birebir_kopyasi(self):
        """role-briefs S1 'birebir kopya' der: kanonik KESİN YASAKLAR bölümüyle aynı olmalı (Z103 bug gate).

        Z250 (2026-12-15): kanonik bölüm `core/sap/00-sap.md`'deki `AXET-SAP-YASAK-KANON:BASLA/BITIR`
        işaretlerinin ARASIdır ve damganın okuduğu genel fonksiyondan (`sap_stamp.kanonik_govde`) alınır;
        işaret satırları karşılaştırmaya girmez (ölçüldü: S1 işaret satırı taşımaz, gövde S1'e birebir eşit)."""
        import sys
        sys.path.insert(0, str(AXET_HOME / "scripts"))
        import sap_stamp
        kanonik = sap_stamp.kanonik_govde()
        self.assertNotIn("AXET-SAP-YASAK-KANON", kanonik)
        self.assertIn("## ⛔ KESİN YASAKLAR", kanonik)
        rb = _oku(SAP / "sap-dev" / "references" / "role-briefs.md")
        bas = rb.index("```text\n", rb.index("### S1 — Kesin yasaklar")) + len("```text\n")
        self.assertEqual(kanonik, rb[bas:rb.index("```", bas)].strip())

    def test_rol_brifingi_s2_arac_siniflari_cli_listesiyle_ayni(self):
        """Z202: S2 araç listesi elle yazılıydı ve 8 araç geride kalmıştı (bağımsız inceleme bulgusu). Liste, CLI
        `--list` çıktısının (`gate.tool_class`) sınıflarıyla aynı olmalı. KAPSAM: araç adı + sınıf; açıklama metni değil."""
        import json
        cli = SAP / "sap-adt-foundation" / "scripts" / "sap_adt_cli.py"
        p = subprocess.run([sys.executable, "-B", str(cli), "--list"], capture_output=True, text=True,
                           encoding="utf-8", timeout=120)
        self.assertEqual(p.returncode, 0, p.stderr)
        araclar = json.loads(p.stdout)["result"]["tools"]
        okuma = {a["name"] for a in araclar if a["class"] == "read"}
        yazma = {a["name"] for a in araclar if a["class"] == "write" or a.get("write_when")}
        self.assertGreater(len(okuma), 20, "CLI listesi beklenenden kısa — ölçüm körleşmiş olabilir")
        rb = _oku(SAP / "sap-dev" / "references" / "role-briefs.md")
        bas = rb.index("```text\n", rb.index("### S2 — ")) + len("```text\n")
        s2 = rb[bas:rb.index("```", bas)]
        ad_rx = re.compile(r"\b(?:ping|sap_doctor|adt_[a-z_]+)\b")
        okuma_metni = s2[s2.index("OKUMA sınıfı"):s2.index("YAZMA sınıfı")]
        yazma_metni = s2[s2.index("YAZMA sınıfı"):s2.index("- Hiçbir komuta")]
        self.assertEqual(set(ad_rx.findall(okuma_metni)), okuma, "S2 OKUMA listesi CLI okuma sınıfıyla ayrışıyor")
        self.assertEqual(set(ad_rx.findall(yazma_metni)), yazma, "S2 YAZMA listesi CLI yazma sınıfıyla ayrışıyor")

    def test_inceleme_brifleri_kanit_tipi_kapsama_ve_kalan_dogrulamalari_ister(self):
        """Z202: bağımsız inceleme çıktısı kanıt tipi etiketi, kapsama tablosu ve sistemde kalan doğrulamalar ister;
        semptom yaması ↔ kök düzeltme sorusu sorulur. KAPSAM: metnin varlığı; inceleyicinin uyguladığı değil."""
        rb = _oku(SAP / "sap-code-review" / "references" / "reviewer-brief.md")
        cikti = rb[rb.index("## 8. ÇIKTI"):rb.index("## Ana oturum")]
        self.assertIn("[TİP·ÖNEM·KANIT]", cikti)
        self.assertIn("KAPSAMA TABLOSU", cikti)
        self.assertIn("SİSTEMDE KALAN DOĞRULAMALAR", cikti)
        kanit = rb[rb.index("## 5. KANIT KURALLARI"):rb.index("## ROL: SAP KOD İNCELEYİCİ")]
        self.assertRegex(kanit, r"yalnız bir dokümanda duruyorsa o bulgu BLOCKER olamaz")
        self.assertIn("Kural kaynağı bulguyu `doküman` YAPMAZ", kanit)
        # Bulgu kapısının istisnası İKİ tavanı da sayar (okunamayan iddia + KANIT TİPİ); yoksa okunamayan iddia NOT'a
        # düşer, B<n> doğmaz, KARAR PASS olur (bug gate B1).
        self.assertRegex(kanit, r"BULGU KAPISI[^\n]*İstisna[^\n]*TAVANLI BULGU(?:[^\n]*\n){1,2}"
                                r"[^\n]*ⓐ okunamayan iddia[^\n]*ⓑ yalnız dokümana dayanan")
        self.assertRegex(kanit, r"okunamayan bir iddiadan doğan not \"SİSTEMDE KALAN DOĞRULAMALAR\"a")
        # ÖNEM kümesi kapalıdır (BLOCKER | WARNING): boş politika ayrı bir önem kelimesi üretmez (bug gate B2).
        self.assertRegex(rb, r"politika boşsa\s+WARNING yaz")
        self.assertNotIn("önem DOĞRULANMADI yaz", rb)
        self.assertRegex(rb, r"(?i)kardeş\s+ça[gğ]")
        cr = _oku(AXET_HOME / "skills" / "code-review" / "SKILL.md")
        for parca in ("KANIT TİPİ", "KAPSAMA TABLOSU", "SİSTEMDE KALAN DOĞRULAMALAR"):
            with self.subTest(parca=parca):
                self.assertIn(parca, cr)
        self.assertRegex(cr, r"(?i)kardeş\s+ça[gğ]")
        # Başlık tek başına yetmez: tavan kuralının kendisi (doküman-tek davranış iddiası BLOCKER olamaz) aranır.
        self.assertRegex(cr, r"yalnız dokümanda duruyorsa bulgu BLOCKER olamaz:\s*en fazla WARNING")

    def test_rol_brifleri_yazim_ani_ve_oz_denetim_tasir(self):
        """Z202: backend ve UI5 alt görev brifleri yazım anı satırlarını (kontrol listesi kimliğiyle) ve teslim öncesi
        öz-denetimi taşır. KAPSAM: kimliklerin brifte anılması; kontrol listesinde tanımlı olduğu (lider entegrasyonu)."""
        rb = _oku(SAP / "sap-dev" / "references" / "role-briefs.md")
        be = rb[rb.index("## ROL: BACKEND ALT GÖREVİ"):rb.index("## (c)")]
        fe = rb[rb.index("## ROL: UI5 ALT GÖREVİ"):rb.index("## (d)")]
        for blok, kimlikler in ((be, ("BE-10b", "BE-80", "BE-85", "BE-86", "BE-87", "BE-88")),
                                (fe, ("FE-34", "FE-35", "FE-51", "FE-52"))):
            self.assertIn("YAZIM ANI KURALLARI", blok)
            self.assertIn("TESLİM ÖNCESİ ÖZ-DENETİM", blok)
            self.assertIn("KAPSAMA TABLOSU", blok)
            for k in kimlikler:
                with self.subTest(kimlik=k):
                    self.assertIn(f"({k})", blok)
        self.assertIn("abaplint_run.py", be)
        self.assertIn("check_ui5_freestyle_traps.py", fe)

    def test_append_kopyalari_yaratim_yasagini_tasir(self):
        """Z103: append adını anan ikincil metinler yaratım yasağını da söyler (yalnız 'ad önerilmez' T4 hatasını üretti)."""
        yollar = [SAP / "sap-dev" / "references" / "naming.md", SAP / "sap-adt-foundation" / "references" / "foundation-ops.md",
                  SAP / "sap-abapgit-delivery" / "SKILL.md", SAP / "sap-cds-ddic" / "SKILL.md",
                  SAP / "sap-cds-ddic" / "references" / "domain-dtel.md", SAP / "sap-dev" / "SKILL.md",
                  AXET_HOME / "templates" / "package" / ".rules.md.tmpl"]
        for yol in yollar:
            with self.subTest(yol=yol.name):
                self.assertRegex(_oku(yol), r"(?i)append'i[^.|]*(yaratma|yaratmaz|kullanıcı yaratır|kendisi yaratır|ZIP'e koyma)")
        self.assertNotIn("yalnız kullanıcı talebiyle", _oku(SAP / "sap-dev" / "references" / "naming.md"))

    def test_cekirdek_kabuk_notu_find_kisitini_tasir(self):
        """Her oturum yüklenen çekirdek: Go `find` -iname/-maxdepth desteklemez → rg --files --iglob (Z46)."""
        md = _oku(AXET_HOME / "core" / "00-temel.md")
        kabuk = _kabuk_blogu(md)
        for parca in ("-iname", "-maxdepth", "rg --files --iglob"):
            self.assertIn(parca, kabuk)


class CekirdekBelgeOkumaTest(unittest.TestCase):
    """Çekirdek §4 "Dosya okuma — tür → araç" + §7 ikili belge kuralı + §11 kimlik dosyası; SAP çekirdeğinde kaynak paketi
    yönlendirmesi (v0.5.24 D kulvarı).

    Ölçülen vakalar (aXet.code 1.5.1, `run`, 2026-11-19): `view` ikili dosyada "binary" hatası verip bash'e yönlendiriyor ·
    `read_docx` görseli işaretsiz düşürüyor, tablo yapısını kaybediyor · `read_xlsx` inlineStr metin hücresini boş getiriyor ·
    `read_pdf` metin katmanlı iki PDF'te de başarısız, model "taranmış" hükmü verdi · yerleşik `task`'ta `read_*` yok,
    `.docx` yolu verilen `task` 2/2 okuyamadı, kaynak paketi yollarıyla 45 sn'de okudu.
    Genel çekirdek her kurulumda yüklenir ⇒ yalnız `--sap`'ta var olan `%sap-*` skill'lerine bağlanmaz; FS/kaynak paketi
    yönlendirmesi `core/sap/00-sap.md`'dedir.
    KAPSAM — bakılmayanlar: modelin kuralı UYGULADIĞI (canlı koşu) · kaynak paketi betiğinin varlığı (ayrı dalda;
    kural skill düzeyinde yazıldı) · metnin Türkçe doğruluğu · çekirdek satır sınırı (`test_doctor` ölçer).
    """

    def setUp(self):
        self.md = _oku(AXET_HOME / "core" / "00-temel.md")
        self.sap = _oku(AXET_HOME / "core" / "sap" / "00-sap.md")

    @staticmethod
    def _blok(metin: str, bas: str) -> str | None:
        """`bas` ile başlayan madde + iki boşluk girintili devam/alt madde satırları; yoksa None."""
        satirlar = metin.splitlines()
        i = next((n for n, s in enumerate(satirlar) if s.startswith(bas)), None)
        if i is None:
            return None
        j = i + 1
        while j < len(satirlar) and satirlar[j].startswith("  "):
            j += 1
        return "\n".join(satirlar[i:j])

    def _var(self, metin: str, bas: str) -> str:
        blok = self._blok(metin, bas)
        self.assertIsNotNone(blok, f"'{bas}' maddesi yok")
        return blok

    def test_tur_arac_rehberi(self):
        blok = self._var(self.md, "- **Dosya okuma — tür → araç**")
        self.assertIn(blok, _bolum(self.md, r"## 4\. "), "rehber §4'te değil (§7 ona '§4' diye atıf yapar)")
        self.assertIn("kendi çözümleyicini (unzip/strings) yazma", blok.splitlines()[0])
        alt = [s for s in blok.splitlines()[1:] if s.startswith("  - ")]
        beklenen = {"`.docx` → `read_docx`": ("görsel işaretsiz düşer", "tablo yapısı kaybolur"),
                    "`.xlsx` → `%office-excel` `profile`": ("`read_xlsx` metin hücresini boş",),
                    "`.pdf` → `read_pdf`": ("\"taranmış PDF\" HÜKMÜ VERME", "/scripts/pdf_metin.py <dosya>", "`pdftotext`",
                                            "kullanıcıdan metin"),
                    "`.pptx` → araç yok": (),
                    "`.png`/`.jpg`/`.jpeg`/`.gif` (harf duyarsız) → `view`": (),
                    "`.bmp`/`.emf`/`.wmf` → Pillow": ("System.Drawing", "yoldaki `'` → `''`", "PNG iste")}
        for tur, parcalar in beklenen.items():
            with self.subTest(tur=tur):
                satir = next((s for s in alt if tur in s), None)
                self.assertIsNotNone(satir, f"rehberde '{tur}' alt maddesi yok")
                for parca in parcalar:
                    self.assertIn(parca, satir)

    def test_genel_cekirdek_sap_skilline_baglanmaz_andigi_arac_var(self):
        """Genel çekirdek `--sap`'sız kurulumda da yüklenir: `%sap-*` anmaz; andığı skill/betik diskte durur."""
        self.assertNotIn("%sap-", self.md)
        betik = AXET_HOME / "skills" / "office-excel" / "scripts" / "office_excel.py"
        self.assertIn('sub.add_parser("profile"', _oku(betik))
        self.assertIn("def pdftotext_bul", _oku(AXET_HOME / "scripts" / "pdf_metin.py"))
        blok = self._var(self.md, "- **Dosya okuma — tür → araç**")
        skiller = re.findall(r"%([a-z][a-z0-9-]+)", blok)
        self.assertEqual(skiller, ["office-excel"])
        for skill in skiller:
            self.assertTrue((AXET_HOME / "skills" / skill / "SKILL.md").exists(), skill)

    def test_bolum7_ikili_belgeyi_alt_ajana_yol_olarak_vermez(self):
        b7 = _bolum(self.md, r"## 7\. ")
        self.assertNotIn("dosyayı kendin `view` ile oku", b7, "eski yönlendirme ikili belgede bash'e saptırıyordu")
        self.assertIn("türüne uygun araçla oku (§4)", b7)
        kural = self._var(self.md, "- Alt ajana `.docx`/`.xlsx`/`.pdf` yolu verme")
        self.assertIn(kural, b7, "kural §7'de değil")
        for parca in ("türünden bağımsız", "metni kendin çıkarıp dosyaya yaz", "alt ajana o yolu ver",
                      "görselleri `view` ile açtır", "aynen"):
            self.assertIn(parca, kural)
        self.assertNotIn("kaynak paketi", kural, "kaynak paketi SAP paketine özgü — SAP çekirdeğinde durur")

    def test_bolum11_kimlik_dosyasi_read_araclarini_da_kapsar(self):
        b11 = _bolum(self.md, r"## 11\. ")
        self.assertIn(self._var(self.md, "- Kimlik dosyalarını"), b11)
        self.assertIn("`view`/`read_*` ile okuma", self._blok(self.md, "- Kimlik dosyalarını"))

    def test_sap_cekirdegi_kaynak_paketine_yonlendirir(self):
        kural = self._var(self.sap, "- **İstek belgesi `.docx`/`.xlsx` (FS, gereksinim):**")
        self.assertIn(kural, _bolum(self.sap, r"## SAP çalışma disiplini"))
        for parca in ("`%sap-fs-ts-docs`", "kaynak paketi", "`INDEX.md`/`metin.md`", "`view` ile açtır",
                      "`.pdf` desteklemez"):
            self.assertIn(parca, kural)
        self.assertTrue((AXET_HOME / "skills-sap" / "sap-fs-ts-docs" / "SKILL.md").exists())


class PlaywrightSirKuraliTest(unittest.TestCase):
    """Z167: playwright-cli `run-code` kodu/dosyayı aynen geri basar → sır değeri komut metnine yazılmaz."""

    def setUp(self):
        md = _oku(SAP / "sap-ui5-fiori" / "references" / "runtime-verification.md")
        self.b46 = re.search(r"(?ms)^### 4\.6 .*?(?=^## |\Z)", md).group(0)
        m = re.search(r"(?ms)^\*\*Sırlar .*?(?=^\*\*Sınırlar\*\*)", self.b46)
        self.assertIsNotNone(m, "§4.6'da **Sırlar …** alt bölümü **Sınırlar**'dan önce yok")
        self.sir = m.group(0)

    def test_olculen_sizinti_yollari_ve_care(self):
        for parca in ("### Ran Playwright code", "--filename", "process.env", "--raw run-code",
                      "PLAYWRIGHT_MCP_SECRETS_FILE", "httpCredentials", "<secret>AD</secret>",
                      "TEK `bash`", "trap", "tırnak"):
            with self.subTest(parca=parca):
                self.assertIn(parca, self.sir)

    def test_surum_siniri_beyan_edilir(self):
        """Ölçüm 0.1.17'de; aXet'in sabitlediği 0.1.21 ve aXet içi ölçülmedi — beyan düşmesin."""
        self.assertIn("0.1.17", self.sir)
        self.assertRegex(self.sir, r"0\.1\.21\*{0,2}'de \*\*ÖLÇÜLMEDİ")

    def test_recete_kod_bloklarinda_run_code_yok(self):
        bloklar = re.findall(r"(?ms)^\s*```bash\n(.*?)^\s*```", self.b46)
        self.assertTrue(bloklar)
        for blok in bloklar:
            self.assertNotIn("run-code", blok)


def _kabuk_blogu(md: str) -> str:
    """`- **Kabuk ortamı:**` satırı + altındaki girintili alt maddeler (Z107: satır maddelere bölündü)."""
    satirlar = md.splitlines()
    i = next(n for n, s in enumerate(satirlar) if s.startswith("- **Kabuk ortamı:**"))
    j = i + 1
    while j < len(satirlar) and satirlar[j].startswith("  "):
        j += 1
    return "\n".join(satirlar[i:j])


if __name__ == "__main__":
    unittest.main()

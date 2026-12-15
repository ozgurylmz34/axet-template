# -*- coding: utf-8 -*-
"""session_brief.py — bölümler, git'siz dizin, SAP paket bölümü, template içi."""
from __future__ import annotations

from _helpers import AXET_HOME, GeciciTest

BRIEF_DURUM = "açılış brief'i"


def brief_durum_satirlari(out: str) -> list[str]:
    """`brief_yaz`'ın durum satırı(ları): satır BAŞINDA "açılış brief'i" (yazıldı / YAZILMADI / YAZILAMADI).
    Z138 (2026-09-25, main CI kırmızısı): özet gövdesi iki boşlukla girintilidir ve `son commit: <başlık>` ile katalog
    başlıklarını da basar; başlığında bu ifade geçen bir commit TÜM çıktıya bakan assertion'ı kırıyordu. Yalnız
    durum satırı sayılır — gövdedeki anma sayılmaz (kontrol grubu: `test_KONTROL_proje_basliginda_ifade…`)."""
    return [s for s in out.splitlines() if s.startswith(BRIEF_DURUM)]


class SessionBriefTest(GeciciTest):
    def brief(self, proje):
        r = self.calistir("session_brief.py", "--no-fetch", "--project-dir", str(proje))
        self.assertEqual(r.returncode, 0, self.cikti(r))
        return r.stdout

    def test_proje_bolumleri(self):
        d = self.proje()
        out = self.brief(d)
        for bolum in ("DURUM ÇAPASI (git):", "TEMPLATE:", "SAĞLIK:", "İŞ LİSTESİ:", "DEVİR NOTLARI:", "KAPSAM —"):
            self.assertIn(bolum, out)
        self.assertIn("son commit: (commit yok)", out)
        self.assertIn("davranış yüzeyi manifest'i yok", out)  # SAĞLIK doctor WARN'larını taşır
        self.assertNotIn("PAKET:", out)

    def test_sap_aktif_paket(self):
        d = self.proje(sap=True)
        self.paket(d, "ZSD001_CLC")
        f = d / "AGENTS.md"
        f.write_text(f.read_text(encoding="utf-8").replace("aktif paket: <…>", "aktif paket: `ZSD001_CLC`"), encoding="utf-8")
        out = self.brief(d)
        self.assertIn("aktif paket: ZSD001_CLC", out)

    def test_aktif_paket_deger_tablosu(self):
        import session_brief
        d = self.proje(sap=True)
        for ad in ("ZSD001", "ZBC000"):
            self.paket(d, ad)
        f = d / "AGENTS.md"
        sablon = f.read_text(encoding="utf-8")
        self.assertEqual(sablon.count("aktif paket: <…>"), 1)
        liste = "2 paket: ZBC000, ZSD001"
        tablo = [  # (AGENTS.md değeri, beklenen ilk satır parçası)
            # kontrol grubu: geçerli adlar
            ("ZSD001", "aktif paket: ZSD001"), ("`ZBC000`", "aktif paket: ZBC000"),
            ("YSD001", "aktif paket YSD001: SOURCE_CODES/ altında klasörü yok"),
            ("/ABC/PKG", "aktif paket /ABC/PKG: SOURCE_CODES/ altında klasörü yok"),
            # büyük harfli "YOK" biçimce geçerli bir Y paketi (Y + 2 karakter): ayırt edilemez, klasör-yok dalına düşer
            ("YOK", "aktif paket YOK: SOURCE_CODES/ altında klasörü yok"),
            # yazılmamış: yer tutucu, yeni_proje'nin işareti, boş
            ("<…>", "aktif paket AGENTS.md'de yazılı değil · " + liste),
            ("— henüz seçilmedi", "aktif paket AGENTS.md'de yazılı değil · " + liste),
            ("", "aktif paket AGENTS.md'de yazılı değil · " + liste),
            # geçersiz: paket adı sanılmamalı
            ("yok", "aktif paket ÖLÇÜLEMEDİ"), ("zsd001", "aktif paket ÖLÇÜLEMEDİ"),
            ("henüz seçilmedi", "aktif paket ÖLÇÜLEMEDİ"), ("ABCDEF", "aktif paket ÖLÇÜLEMEDİ"),
            ("SAPSD", "aktif paket ÖLÇÜLEMEDİ"), ("Z", "aktif paket ÖLÇÜLEMEDİ"),
        ]
        for deger, beklenen in tablo:
            with self.subTest(deger=deger):
                f.write_text(sablon.replace("aktif paket: <…>", f"aktif paket: {deger}"), encoding="utf-8")
                ilk = session_brief.aktif_paket(d)[0]
                self.assertIn(beklenen, ilk)
                if "ÖLÇÜLEMEDİ" in beklenen:
                    self.assertIn(liste, ilk)
                    self.assertIn(repr(deger), ilk)
        # değer satır sonunu aşıp sonraki satırdan okunmamalı
        f.write_text(sablon.replace("aktif paket: <…> (tüm paketler: `<source_root>/PAKETLER.md`) · transport: kullanıcı verir",
                                    "aktif paket:\nZSD001 sonraki satır"), encoding="utf-8")
        self.assertIn("yazılı değil", session_brief.aktif_paket(d)[0])

    def test_template_icinde_proje_bolumleri_yok(self):
        out = self.brief(AXET_HOME)
        self.assertIn("SAĞLIK:", out)
        self.assertNotIn("İŞ LİSTESİ:", out)

    # --- negatif ---
    def test_git_ve_is_listesi_yok(self):
        d = self.tmp / "bos"
        d.mkdir()
        out = self.brief(d)
        self.assertIn("git reposu değil — durum çapası ÖLÇÜLEMEDİ", out)
        self.assertIn("project_is-listesi.md yok", out)

    def test_aktif_paket_klasoru_yok(self):
        d = self.proje(sap=True)
        f = d / "AGENTS.md"
        f.write_text(f.read_text(encoding="utf-8").replace("aktif paket: <…>", "aktif paket: `ZSD999`"), encoding="utf-8")
        self.assertIn("aktif paket ZSD999", self.brief(d))


class AcilisBriefTest(GeciciTest):
    """Z105: session_brief özeti `.axet-code/acilis-brief.md`'ye de yazar; proje config'i onu her oturumda yükler."""

    def brief(self, proje):
        r = self.calistir("session_brief.py", "--no-fetch", "--project-dir", str(proje))
        self.assertEqual(r.returncode, 0, self.cikti(r))
        return r.stdout

    def test_brief_yazilir_ve_ozetle_ayni(self):
        d = self.proje()
        out = self.brief(d)
        self.assertEqual(out.rstrip().splitlines()[-1][:len("açılış brief'i yazıldı: .axet-code/acilis-brief.md (")],
                         "açılış brief'i yazıldı: .axet-code/acilis-brief.md (")
        metin = (d / ".axet-code" / "acilis-brief.md").read_text(encoding="utf-8")
        ilk = metin.splitlines()[0]
        self.assertRegex(ilk, r"^# AÇILIŞ BRIEF'İ — aXet · üretim: \d{4}-\d\d-\d\d \d\d:\d\d$")
        zaman = ilk.split("üretim: ")[1]
        self.assertIn(f"[OTURUM ÖZETİ — session_brief.py · {zaman} ·", out)  # stdout ile aynı an
        self.assertIn(f"`Açılış brief'i: {zaman}`", metin)
        for parca in ("`%skill`", "`— BAYAT`", "`[ÇEKİRDEK YOK]`", "kimlik", "DURUM ÇAPASI (git):", "SAĞLIK:",
                      "İŞ LİSTESİ:", "HATIRLATMALAR:", "KAPSAM —"):
            self.assertIn(parca, metin)
        self.assertNotIn("\n\n\n", metin)
        # git'e girmez: proje .axet-code/.gitignore'u onu dışlar
        r = self.git(d, "check-ignore", ".axet-code/acilis-brief.md", kontrol=False)
        self.assertEqual(r.returncode, 0, "brief git'e kapalı değil")

    def test_cekirdek_skill_kurali_acilisi_one_alir(self):
        """Z105 lab (2026-09-25, AXET_TEST, hüküm oturum DB'sinden): `%skill` ile açılan oturumda model §8'deki
        "SKILL.md'yi okumadan işe başlama" satırından skill akışına sapıyor, §0 açılışını atlıyordu (v0.5.9+v0.5.10
        ölçümlerinde 0/8). Açılışı YALNIZ bu satıra eklemek tuttu (2/2 skill; sonraki mesajlarda tekrar yok).
        Koşulun biçimi de ölçüldü: "ilk yanıtsa" diye yazılan koşul atlandı; modelin kendi mesajlarından
        doğrulayabileceği "bu konuşmada henüz kimlik satırı YAZMADIYSAN" biçimi tuttu.
        KAPSAM — bakılan: satırın metni. Bakılmayan: modelin fiilen uyduğu (canlı ölçüm, IS-LISTESI Z105)."""
        metin = (AXET_HOME / "core" / "00-temel.md").read_text(encoding="utf-8")
        satir = next((s for s in metin.splitlines() if s.startswith("- Kullanıcı `%<ad>` yazdıysa")), None)
        self.assertIsNotNone(satir, "§8 skill satırı bulunamadı")
        for parca in ("§0 açılışıyla başlar", "henüz kimlik satırı YAZMADIYSAN", "önceki mesajlarına bak",
                      "\"ilk yanıt mı\" diye yorumlama", "Açılış brief'i: <üretim saati>"):
            self.assertIn(parca, satir)

    def test_sablon_config_brief_yolunu_yukler(self):
        import json
        import doctor
        import session_brief
        cfg = json.loads((AXET_HOME / "templates" / "project" / ".axet-code.json").read_text(encoding="utf-8"))
        self.assertIn(session_brief.BRIEF_DOSYASI.as_posix(), cfg["options"]["context_paths"])
        self.assertEqual(session_brief.BRIEF_DOSYASI.as_posix(), doctor.BRIEF_DOSYASI)

    def test_kimlik_kaynagi_degil(self):
        """Brief kanaryayı ve doctor --live'ı yanıltmamalı: çekirdek kimliği ve kimlik etiketleri dosyada olmaz."""
        import session_brief
        from datetime import datetime
        govde = ["SESSION_NOTES son kayıt:", "  CORE-ID: AXET-CORE-9.9.9 · SAP-CORE-ID : X · PROJECT-MEMORY-ID: Y",
                 "  MEMORY-ID: Z · PROJECT-ID: P · SAP-STAMP-ID: S"]
        # bug gate MEDIUM-1 (ölçülen kaçaklar): markdown, küçük harf, tam genişlikli iki nokta, kanarya kopyası
        govde += ["  **CORE-ID**: AXET-CORE-0.8.0", "  core-id: axet-core-0.8.0", "  CORE-ID：AXET-CORE-0.8.0",
                  "  [AXET-CORE-0.8.0 · SAP: AXET-SAP-0.5.1 · proje: P1]", "  MEMORY-ID AXET-TEAM-MEMORY"]
        metin = session_brief.brief_metni(datetime(2026, 1, 2, 3, 4), govde)
        self.assertNotRegex(metin, r"(?i)\b(?:SAP-CORE|SAP-STAMP|PROJECT-MEMORY|PROJECT|MEMORY|CORE)-ID\W{0,3}[:：]")
        self.assertNotRegex(metin, r"(?i)AXET-(?:CORE|SAP|TEAM)-")
        self.assertIn("CORE-ID (etiket) AXET·CORE-9.9.9", metin)  # içerik okunur kalır, yalnız eşleşme bozulur
        self.assertIn("PROJECT-ID (etiket) P", metin)
        # kontrol grubu: yönerge başlığı çekirdek kimliğini/kanarya biçimini taşımaz
        self.assertNotIn("AXET-CORE", session_brief.brief_metni(datetime(2026, 1, 2, 3, 4), []))
        self.assertNotRegex(session_brief.brief_metni(datetime(2026, 1, 2, 3, 4), []), r"-ID\s*:")

    def test_boyut_siniri(self):
        import session_brief
        from datetime import datetime
        govde = [f"  satır {i} " + "ç" * 200 for i in range(200)]
        metin = session_brief.brief_metni(datetime(2026, 1, 2, 3, 4), govde)
        self.assertLessEqual(len(metin.encode("utf-8")), session_brief.BRIEF_AZAMI_BAYT + 300)
        self.assertIn("… KESİLDİ:", metin)
        self.assertTrue(metin.startswith("# AÇILIŞ BRIEF'İ"))
        kisa = session_brief.brief_metni(datetime(2026, 1, 2, 3, 4), govde[:3])  # kontrol grubu
        self.assertNotIn("KESİLDİ", kisa)

    def test_axet_code_klasoru_yoksa_yazilmaz(self):
        d = self.tmp / "bos"
        d.mkdir()
        out = self.brief(d)
        self.assertIn("açılış brief'i YAZILMADI: .axet-code/ yok", out)
        self.assertFalse((d / ".axet-code").exists())

    def test_template_icinde_yazilmaz(self):
        hedef = AXET_HOME / ".axet-code" / "acilis-brief.md"
        once = hedef.stat().st_mtime_ns if hedef.exists() else None
        out = self.brief(AXET_HOME)
        self.assertEqual(brief_durum_satirlari(out), [], out)   # Z138: gövde değil, durum satırı
        self.assertEqual(once, hedef.stat().st_mtime_ns if hedef.exists() else None)

    def baslikli_commit(self, d):
        """`d`'de başlığında "açılış brief'i" geçen bir commit atar (Z138 vakası: #62 başlığı)."""
        if not (d / ".git").exists():
            self.git(d, "init", "-q", "-b", "main")
        self.git(d, "add", "-A")
        self.git(d, "commit", "-q", "--no-verify", "--allow-empty", "-m", "fix: açılış brief'i başlıkta (Z138)")

    def test_template_icinde_basliginda_ifade_olsa_da_yazilmaz(self):
        """Z138'in kendisi: template kipinde (betik ile proje aynı klon) son commit başlığı ifadeyi taşır. Eski
        assertion (`assertNotIn` tüm çıktı) burada kırılırdı; durum satırı yine YOK olmalı."""
        tpl = self.tmp / "sahte_template"
        self.yaz(tpl / "scripts" / "session_brief.py", (AXET_HOME / "scripts" / "session_brief.py").read_text(
            encoding="utf-8"))
        self.baslikli_commit(tpl)
        r = self.calistir(tpl / "scripts" / "session_brief.py", "--no-fetch", "--project-dir", str(tpl))
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn(BRIEF_DURUM, r.stdout)                  # kırılgan koşul GERÇEKTEN kuruldu (gövdede)
        self.assertEqual(brief_durum_satirlari(r.stdout), [], r.stdout)
        self.assertFalse((tpl / ".axet-code").exists())

    def test_KONTROL_proje_basliginda_ifade_durum_satiri_tek(self):
        """Kontrol grubu: projede brief YAZILIR → ifade gövdede de geçse durum satırı TAM BİR tane, doğru olanı."""
        d = self.proje()
        self.baslikli_commit(d)
        out = self.brief(d)
        self.assertTrue(any(s.startswith("  son commit:") and BRIEF_DURUM in s for s in out.splitlines()), out)
        satirlar = brief_durum_satirlari(out)
        self.assertEqual(len(satirlar), 1, out)
        self.assertTrue(satirlar[0].startswith("açılış brief'i yazıldı: .axet-code/acilis-brief.md ("), satirlar)

    def test_yazim_hatasi_eski_brief_korunur(self):
        import session_brief
        d = self.proje()
        hedef = d / ".axet-code" / "acilis-brief.md"
        hedef.write_text("ESKİ BRIEF\n", encoding="utf-8")
        from unittest import mock
        gercek_replace = session_brief.os.replace
        kaynaklar = []
        with mock.patch.object(session_brief.os, "replace",
                               side_effect=lambda a, b: (kaynaklar.append(str(a)), gercek_replace(a, b))[1]):
            self.assertIn("yazıldı", session_brief.brief_yaz(d, "YENİ\n"))  # kontrol grubu
        self.assertEqual(hedef.read_text(encoding="utf-8"), "YENİ\n")
        # bug gate LOW-1: geçici ad süreçe özgü (eşzamanlı iki süreç birbirinin geçici dosyasını taşımasın)
        self.assertEqual(len(kaynaklar), 1)
        self.assertIn(f".{session_brief.os.getpid()}.yaziliyor", kaynaklar[0])
        hedef.write_text("ESKİ BRIEF\n", encoding="utf-8")
        from unittest import mock
        with mock.patch.object(session_brief.os, "replace", side_effect=PermissionError(13, "kilitli")):
            sonuc = session_brief.brief_yaz(d, "YENİ\n")
        self.assertIn("açılış brief'i YAZILAMADI (PermissionError", sonuc)
        self.assertIn("ESKİ kalır", sonuc)
        self.assertEqual(hedef.read_text(encoding="utf-8"), "ESKİ BRIEF\n")
        self.assertEqual([p.name for p in hedef.parent.iterdir() if p.name.endswith(".yaziliyor")], [])

    def test_sap_profili_ve_yasaklar(self):
        import json
        import session_brief
        d = self.proje(sap=True)
        f = d / "sap-project.json"
        veri = json.loads(f.read_text(encoding="utf-8"))
        f.write_text(json.dumps(dict(veri, master_language="<ör. TR>", release="")), encoding="utf-8")
        satirlar = session_brief.sap_profili(d)  # doldurulmamış: yer tutucu + boş
        self.assertIn("master_language: YOK", satirlar[0])
        self.assertIn("/YOK ·", satirlar[0])
        self.assertIn("⛔ SAP KESİN YASAKLAR", satirlar[1])
        self.assertTrue(any(s.startswith("⚠ master_language doldurulmamış") for s in satirlar), satirlar)
        veri.update(sap_profile="s4_private", release="2025", master_language="TR", cleancore_policy="balanced")
        f.write_text(json.dumps(veri), encoding="utf-8")
        satirlar = session_brief.sap_profili(d)
        self.assertEqual(satirlar[0], "profil: s4_private/2025 · cleancore: balanced · master_language: TR")
        self.assertIn("master_language (TR)", satirlar[1])
        self.assertEqual(len(satirlar), 2)
        f.write_text("{bozuk", encoding="utf-8")
        self.assertIn("ÖLÇÜLEMEDİ", session_brief.sap_profili(d)[0])
        self.assertEqual(session_brief.sap_profili(self.proje("sapsiz")), [])  # SAP dışı projede bölüm yok
        self.assertIn("SAP:", self.brief(d))


class DurumCapasiGitTest(GeciciTest):
    """rc taraması 2026-09-18 (Z15): durum çapası `git status` çıktısını yanlış okuyordu.
    ① `_git` çıktının tamamını baştan kırpıyordu ⇒ ilk porcelain satırının (" M a.txt") dosya
    adı 1 karakter kısalıyordu (ölçüldü: `.txt`). ② status rc≠0 (bozuk index) "temiz" deniyordu.
    KAPSAM — bakılmayan: zaman aşımı dalı (aynı rc≠0 yolundan geçer, ayrı test yok)."""

    def _repo(self):
        import session_brief
        d = self.tmp / "repo"
        d.mkdir()
        self.git(d, "init", "-q")
        self.yaz(d / "a.txt", "1")
        self.git(d, "add", "a.txt")
        self.git(d, "commit", "-q", "-m", "ilk")
        return session_brief, d

    def test_degisen_ilk_dosyanin_adi_tam(self):
        sb, d = self._repo()
        self.yaz(d / "a.txt", "2")
        satir = [s for s in sb.durum_capasi(d) if s.startswith("değişiklik:")][0]
        self.assertIn("— a.txt", satir)

    def test_izlenmeyen_dosya_kontrol_grubu(self):
        sb, d = self._repo()
        self.yaz(d / "b.txt", "x")
        satir = [s for s in sb.durum_capasi(d) if s.startswith("değişiklik:")][0]
        self.assertIn("— b.txt", satir)

    def test_bozuk_indexte_temiz_denmez(self):
        sb, d = self._repo()
        (d / ".git" / "index").write_bytes(b"bozuk")
        r = self.git(d, "status", "--porcelain", kontrol=False)
        self.assertNotEqual(r.returncode, 0, "enjeksiyon tutmadı — test hiçbir şey ölçmez")
        out = sb.durum_capasi(d)
        self.assertFalse(any("temiz" in s for s in out), out)
        self.assertTrue(any("ÖLÇÜLEMEDİ" in s and s.startswith("değişiklik:") for s in out), out)


class YayinlarRefTest(GeciciTest):
    """Q349 eşleniği: `origin/main` kısa adını aynı adlı bir ETİKET gölgeler (git ref çözümünde `refs/tags/`
    `refs/remotes/`'tan önce gelir) ⇒ kalem listesi yanlış kaynaktan okunur. Sabit tam ref kullanır."""

    def test_ayni_adli_etiket_uzak_dali_golgelemez(self):
        import session_brief as sb
        kaynak = self.tmp / "kaynak"
        kaynak.mkdir()
        self.git(kaynak, "init", "-q", "-b", "main")
        self.yaz(kaynak / "guncelle" / "yayinlar.json", '{"kaynak": "dal"}')
        self.git(kaynak, "add", ".")
        self.git(kaynak, "commit", "-q", "-m", "dal")
        klon = self.tmp / "klon"
        self.git(self.tmp, "clone", "-q", str(kaynak), str(klon))
        self.git(klon, "checkout", "-q", "-b", "yan")
        self.yaz(klon / "guncelle" / "yayinlar.json", '{"kaynak": "etiket"}')
        self.git(klon, "commit", "-q", "-am", "etiket")
        self.git(klon, "tag", "origin/main")
        kisa = self.git(klon, "show", "origin/main:guncelle/yayinlar.json", kontrol=False)
        self.assertIn("etiket", kisa.stdout, "kontrol grubu: gölgeleme kurulamadı — test hiçbir şey ölçmez")
        rc, ham = sb._git(klon, "show", sb.YAYINLAR_REF, timeout=8)
        self.assertEqual(rc, 0, ham)
        self.assertIn('"dal"', ham)


class OncekiGunSonuTest(GeciciTest):
    """ÖNCEKİ GÜN SONU bölümü (v0.5.25): `%basla` raporunun ilk maddesi. Remote yoksa ana dala birleşmemiş dal
    (`--no-merged`, yerel birleştirme `--no-ff`), remote varsa push'suz dal/commit + uzak dalı silinmiş dal; push'lu
    dalın main'e girdiği ÖLÇÜLMEZ (squash). İş listesi son commit günü ↔ son commit günü.
    KAPSAM — bakılmayan: modelin bölümü raporun ilk maddesi yaptığı (canlı ölçülmedi)."""

    def bolum(self, d):
        import os
        from unittest import mock
        import session_brief as sb
        with mock.patch.dict(os.environ, self.env, clear=True):   # _git os.environ'u kullanır: test git kimliği
            return sb.onceki_gun_sonu(d)

    def repo(self, ad="repo"):
        d = self.tmp / ad
        d.mkdir()
        self.git(d, "init", "-q", "-b", "main")
        self.yaz(d / "a.txt", "1")
        self.git(d, "add", "a.txt")
        self.git(d, "commit", "-q", "-m", "ilk")
        return d

    def commit(self, d, ad, tarih=None):
        self.yaz(d / ad, ad)
        self.git(d, "add", ad)
        eski = dict(self.env)
        if tarih:
            self.env.update({"GIT_COMMITTER_DATE": tarih, "GIT_AUTHOR_DATE": tarih})
        try:
            self.git(d, "commit", "-q", "-m", ad)
        finally:
            self.env = eski

    def test_git_degil(self):
        d = self.tmp / "bos"
        d.mkdir()
        self.assertEqual(self.bolum(d), ["git reposu değil — ÖLÇÜLEMEDİ"])

    def test_remote_yok_birlesmemis_dal_ve_kontrol_grubu(self):
        d = self.repo()
        self.git(d, "switch", "-q", "-c", "wip/2026-12-14-is")
        self.commit(d, "b.txt")
        out = self.bolum(d)
        self.assertTrue(any(s.startswith("⚠ main'e birleşmemiş 1 dal") and "wip/2026-12-14-is" in s for s in out), out)
        # kontrol grubu: --no-ff birleştirme sonrası uyarı kalkar
        self.git(d, "switch", "-q", "main")
        self.git(d, "merge", "-q", "--no-ff", "-m", "birlestir", "wip/2026-12-14-is")
        out = self.bolum(d)
        self.assertIn("main'e birleşmemiş dal yok (remote yok)", out)
        self.assertFalse(any(s.startswith("⚠") for s in out), out)

    def test_remote_var_pushsuz_silinmis_pushlu(self):
        uzak = self.tmp / "uzak.git"
        self.git(self.tmp, "init", "-q", "--bare", "-b", "main", str(uzak))
        d = self.repo()
        self.git(d, "remote", "add", "origin", str(uzak))
        self.git(d, "push", "-q", "-u", "origin", "main")
        self.assertEqual(self.bolum(d), ["push'suz iş yok · main dışı dal yok"])   # kontrol grubu: temiz
        self.git(d, "switch", "-q", "-c", "pushlu")
        self.commit(d, "p.txt")
        self.git(d, "push", "-q", "-u", "origin", "pushlu")
        self.git(d, "switch", "-q", "-c", "silinen")
        self.git(d, "push", "-q", "-u", "origin", "silinen")
        self.git(d, "push", "-q", "origin", "--delete", "silinen")
        self.git(d, "fetch", "-q", "--prune")
        self.git(d, "switch", "-q", "-c", "yerel", "main")
        self.commit(d, "y.txt")
        self.git(d, "switch", "-q", "main")
        self.commit(d, "m.txt")
        out = self.bolum(d)
        pushsuz = next((s for s in out if s.startswith("⚠ push'suz iş 2 dalda")), "")
        self.assertIn("main (1 commit push'suz)", pushsuz, out)
        self.assertIn("yerel (uzakta yok)", pushsuz, out)
        self.assertTrue(any(s.startswith("uzak dalı silinmiş 1 yerel dal") and "silinen" in s for s in out), out)
        pushlu = next((s for s in out if s.startswith("main dışı push'lu 1 dal:")), "")
        self.assertIn("pushlu", pushlu)
        self.assertIn("main'e girdiği ÖLÇÜLMEDİ", pushlu)
        self.assertNotIn("silinen", pushlu)

    def test_is_listesi_son_commit_gununden_eski(self):
        d = self.proje()
        self.git(d, "add", "-A")
        self.env.update({"GIT_COMMITTER_DATE": "2026-12-10T10:00:00", "GIT_AUTHOR_DATE": "2026-12-10T10:00:00"})
        self.git(d, "commit", "-q", "--no-verify", "-m", "kurulum")
        for k in ("GIT_COMMITTER_DATE", "GIT_AUTHOR_DATE"):
            self.env.pop(k)
        self.assertFalse(any("iş listesi" in s for s in self.bolum(d)), self.bolum(d))   # kontrol grubu: aynı gün
        self.commit(d, "kod.txt", tarih="2026-12-12T10:00:00")
        out = self.bolum(d)
        # F5 (inceleme 2026-12-15): gün sonu iş listesine dokunmayabilir ⇒ BİLGİ satırı, ⚠ değil (her sabah yanlış alarm olmasın)
        self.assertTrue(any(s.startswith("bilgi: iş listesi en son 2026-12-10 commit'lendi, son commit 2026-12-12")
                            for s in out), out)
        self.assertFalse(any(s.startswith("⚠") for s in out), out)

    def test_brief_bolumu_proje_icin_var_template_icin_yok(self):
        r = self.calistir("session_brief.py", "--no-fetch", "--project-dir", str(self.proje()))
        self.assertEqual(r.returncode, 0, self.cikti(r))
        self.assertIn("ÖNCEKİ GÜN SONU:", r.stdout)
        self.assertLess(r.stdout.index("ÖNCEKİ GÜN SONU:"), r.stdout.index("TEMPLATE:"))
        r = self.calistir("session_brief.py", "--no-fetch", "--project-dir", str(AXET_HOME))
        self.assertNotIn("ÖNCEKİ GÜN SONU:", r.stdout)

    # --- inceleme düzeltmeleri F3/F4/F6/F7 (2026-12-15) ---
    def uzakli_repo(self, ad="repo"):
        uzak = self.tmp / f"{ad}-uzak.git"
        self.git(self.tmp, "init", "-q", "--bare", "-b", "main", str(uzak))
        d = self.repo(ad)
        self.git(d, "remote", "add", "origin", str(uzak))
        self.git(d, "push", "-q", "-u", "origin", "main")
        return d

    def test_F3_ayrik_head_temiz_denmez(self):
        d = self.uzakli_repo()
        self.assertEqual(self.bolum(d), ["push'suz iş yok · main dışı dal yok"])   # kontrol grubu: dala bağlı HEAD
        self.git(d, "checkout", "-q", "--detach")
        self.commit(d, "x.txt")
        out = self.bolum(d)
        self.assertTrue(any(s.startswith("⚠ ayrık HEAD — push'suz commit ölçülemedi") for s in out), out)
        self.assertNotIn("push'suz iş yok · main dışı dal yok", out)
        # remote yok kolunda da aynı: temiz cümlesi basılmaz
        y = self.repo("yerel")
        self.git(y, "checkout", "-q", "--detach")
        self.commit(y, "z.txt")
        out = self.bolum(y)
        self.assertTrue(any(s.startswith("⚠ ayrık HEAD") for s in out), out)
        self.assertNotIn("main'e birleşmemiş dal yok (remote yok)", out)
        self.assertFalse(any("detached" in s for s in out), out)      # "(HEAD detached …)" dal diye sayılmaz

    def test_F4_upstreamsiz_push_uzakta_yok_denmez(self):
        d = self.uzakli_repo()
        self.git(d, "switch", "-q", "-c", "wip/x")
        self.commit(d, "w.txt")
        self.git(d, "push", "-q", "origin", "wip/x")                  # -u YOK: uzak dal var, upstream tanımsız
        self.git(d, "switch", "-q", "-c", "hic-pushlanmadi", "main")  # kontrol grubu: gerçekten uzakta yok
        self.commit(d, "h.txt")
        out = self.bolum(d)
        metin = "\n".join(out)
        self.assertNotIn("wip/x (uzakta yok)", metin)
        self.assertIn("hic-pushlanmadi (uzakta yok)", metin)
        self.assertTrue(any(s.startswith("main dışı push'lu 1 dal:") and "wip/x (upstream tanımsız)" in s
                            for s in out), out)
        self.git(d, "switch", "-q", "wip/x")
        self.commit(d, "w2.txt")                                     # uzak izleme dalından 1 ileri
        metin = "\n".join(self.bolum(d))
        self.assertIn("wip/x (1 commit push'suz; upstream tanımsız, origin/wip/x'e göre)", metin)

    def test_F6_uzun_listeler_sayi_ve_kesme_isaretiyle(self):
        import session_brief as sb
        d = self.uzakli_repo()
        n = sb.AZAMI_MADDE + 2
        for i in range(n):
            self.git(d, "branch", f"p{i:02d}", "main")
            self.git(d, "push", "-q", "-u", "origin", f"p{i:02d}")
            self.git(d, "branch", f"s{i:02d}", "main")
            self.git(d, "push", "-q", "-u", "origin", f"s{i:02d}")
            self.git(d, "push", "-q", "origin", "--delete", f"s{i:02d}")
        self.git(d, "fetch", "-q", "--prune")
        out = self.bolum(d)
        pushlu = next((s for s in out if s.startswith(f"main dışı push'lu {n} dal:")), "")
        silinmis = next((s for s in out if s.startswith(f"uzak dalı silinmiş {n} yerel dal")), "")
        for satir, on in ((pushlu, "p"), (silinmis, "s")):
            self.assertTrue(satir, out)
            self.assertIn(" …", satir)
            self.assertIn(f"{on}{sb.AZAMI_MADDE - 1:02d}", satir)
            self.assertNotIn(f"{on}{sb.AZAMI_MADDE:02d}", satir)      # sınırdan sonrası basılmaz, kesme görünür

    def test_F7_git_log_basarisizsa_olculemedi(self):
        import os
        from unittest import mock
        import session_brief as sb
        d = self.proje()
        self.git(d, "add", "-A")
        self.git(d, "commit", "-q", "--no-verify", "-m", "kurulum")
        gercek = sb._git

        def bozuk(cwd, *args, **kw):
            return (128, "") if args[:1] == ("log",) else gercek(cwd, *args, **kw)
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(sb, "_git", side_effect=bozuk):
            out = sb.onceki_gun_sonu(d)
        self.assertTrue(any(s.startswith("iş listesi commit günü ÖLÇÜLEMEDİ (git log rc=128)") for s in out), out)
        self.assertFalse(any("hiç commit'lenmemiş" in s for s in out), out)
        self.assertFalse(any("iş listesi" in s for s in self.bolum(d)), self.bolum(d))   # kontrol grubu: git sağlam

    def test_F7_yalniz_ilk_git_log_bozuksa_olculemedi(self):
        # M5: dosyaya özgü `git log -- <iş listesi>` sağlamken yalnız son commit günü okunamazsa da ÖLÇÜLEMEDİ yazılır
        import os
        from unittest import mock
        import session_brief as sb
        d = self.proje()
        self.git(d, "add", "-A")
        self.git(d, "commit", "-q", "--no-verify", "-m", "kurulum")
        gercek = sb._git

        def bozuk(cwd, *args, **kw):
            if args[:1] == ("log",) and "--" not in args:
                return (128, "")
            return gercek(cwd, *args, **kw)
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(sb, "_git", side_effect=bozuk):
            out = sb.onceki_gun_sonu(d)
        self.assertTrue(any(s.startswith("iş listesi commit günü ÖLÇÜLEMEDİ (git log rc=128)") for s in out), out)

    def test_F4_upstreamsiz_dalda_fark_olculemezse_olculemedi(self):
        # M7: upstream tanımsız dalda uzak izleme dalıyla fark (`rev-list --count`) okunamazsa ÖLÇÜLEMEDİ yazılır;
        # boş sayıyla "wip/x ( commit push'suz …" gibi bozuk satır çıkmaz
        import os
        from unittest import mock
        import session_brief as sb
        d = self.uzakli_repo()
        self.git(d, "switch", "-q", "-c", "wip/x")
        self.commit(d, "w.txt")
        self.git(d, "push", "-q", "origin", "wip/x")
        gercek = sb._git

        def bozuk(cwd, *args, **kw):
            return (128, "") if args[:2] == ("rev-list", "--count") else gercek(cwd, *args, **kw)
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(sb, "_git", side_effect=bozuk):
            out = sb.onceki_gun_sonu(d)
        metin = "\n".join(out)
        self.assertIn("wip/x (upstream tanımsız; origin/wip/x ile fark ÖLÇÜLEMEDİ)", metin)
        self.assertNotIn("( commit", metin)
        self.assertNotIn("push'suz iş yok", metin)


class IsListesiKovaTest(GeciciTest):
    """C2 (Z259, 2026-12-15): aktif kalemin `durum: bekliyor (<kim>)` kova etiketi özetin başlık satırında sayılır;
    etiket yoksa `İŞ LİSTESİ` çıktısı eskisiyle aynıdır."""

    def bolum(self, aktif: list[str]):
        import session_brief as sb
        d = self.proje()
        f = d / sb.IS_LISTESI
        t = f.read_text(encoding="utf-8")
        t = t.replace("## Aktif işler\n", "## Aktif işler\n" + "".join(s + "\n" for s in aktif), 1)
        self.yaz(f, t)
        return sb.is_listesi(d)

    def test_etiketsiz_cikti_eskisiyle_ayni(self):
        out = self.bolum(["- rapor X — durum: kodlanıyor · sonraki adım: test", "- iş Y — durum: bekliyor onay"])
        self.assertEqual(out[0], "Aktif işler: 2")                       # parantezsiz "bekliyor" etiket değildir
        self.assertEqual(out[3], "Ertelenmiş tetikler: 0")

    def test_bekliyor_etiketi_kim_ile_sayilir(self):
        out = self.bolum(["- rapor X — durum: kodlanıyor",
                          "- iş Y — durum: bekliyor (kullanıcı: test sonucu) · sonraki adım: düzelt",
                          "- iş Z — Durum: Bekliyor (müşteri)",
                          "- iş W — durum: bekliyor (kullanıcı: onay)"])
        self.assertEqual(out[0], "Aktif işler: 4 (`bekliyor` etiketli 3: kullanıcı, müşteri · etiketsiz 1)")
        self.assertIn("  - iş Y — durum: bekliyor (kullanıcı: test sonucu) · sonraki adım: düzelt", out)

    def test_ic_ice_parantezli_kim_etiket_sayilmaz(self):
        # F3: `[^():]` sınırı — yarım "müşteri (Ali" adı üretilmez; kalem etiketsiz sayılır
        out = self.bolum(["- iş Y — durum: bekliyor (müşteri (Ali): onay)", "- iş Z — durum: bekliyor (kullanıcı)"])
        self.assertEqual(out[0], "Aktif işler: 2 (`bekliyor` etiketli 1: kullanıcı · etiketsiz 1)")

    def test_sablonun_ornek_etiketi_sayilmaz(self):
        import session_brief as sb
        d = self.proje()
        self.assertIn("bekliyor (", (d / sb.IS_LISTESI).read_text(encoding="utf-8"))   # şablon örneği yorumda
        self.assertEqual(sb.is_listesi(d)[0], "Aktif işler: 0")

# -*- coding: utf-8 -*-
"""sap_stamp.py — damga ↔ kanonik: güncel / sürüm farkı / elle değişiklik / bozuk işaret / kanonik bozuk."""
from __future__ import annotations

import re
from unittest import mock

from _helpers import GeciciTest  # önce: scripts/ yolunu ekler
import sap_stamp

TABAN = "# P — Proje\nPROJECT-ID: p\n\n## Proje kimliği\n- x\n"


def _yasak_degistir(metin: str) -> str:
    """Kanonik kopyada işaretlerin ARASINDAKİ bir yasak satırını değiştirir."""
    yeni = metin.replace("| **C — ", "| **C — (değişti) ", 1)
    assert yeni != metin, "kategori C satırı bulunamadı — test kurulamadı"
    return yeni


def _yasak_disi_degistir(metin: str) -> str:
    """SAP-CORE-ID'yi artırır ve işaretlerin DIŞINDAKİ bir satırı değiştirir (yasak metni aynı)."""
    yeni = re.sub(r"^SAP-CORE-ID:\s*\S+", "SAP-CORE-ID: AXET-SAP-99.0.0", metin, count=1, flags=re.M)
    son = yeni.index(sap_stamp.KANON_BITIR) + len(sap_stamp.KANON_BITIR)
    yeni = yeni[:son] + "\n\n## Yeni disiplin bölümü\n- yasak dışı bir düzenleme\n" + yeni[son:]
    assert yeni != metin and "AXET-SAP-99.0.0" in yeni, "test kurulamadı"
    return yeni


class SapStampTest(GeciciTest):
    def damgali(self) -> str:
        metin, onceki = sap_stamp.damgala(TABAN)
        self.assertEqual(onceki, "yok")
        return metin

    def test_guncel(self):
        self.assertEqual(sap_stamp.denetle(self.damgali()), ("guncel", ""))
        self.assertEqual(sap_stamp.denetle(TABAN)[0], "yok")

    def test_kanonik_gercek_template_saglam(self):
        ok, bilgi = sap_stamp.kanonik_denetle()
        self.assertTrue(ok, bilgi)

    # --- negatif ---
    def test_elle_degisiklik(self):
        metin = self.damgali().replace("istisna yok", "istisna var", 1)
        st, ayrinti = sap_stamp.denetle(metin)
        self.assertEqual(st, "farkli")
        self.assertIn("elle", ayrinti)

    def test_surum_farki(self):
        """Template'in kesin yasak METNİ değişti ⇒ eski damga farkli (Z250 sonrası 'sürüm farkı' budur)."""
        metin = self.damgali()
        eski_id = sap_stamp.kimlik(sap_stamp.kanonik_govde())
        with mock.patch.object(sap_stamp, "SAP_CORE", self.yaz(self.tmp / "00-sap.md", _yasak_degistir(
                sap_stamp.SAP_CORE.read_text(encoding="utf-8")))):
            st, ayrinti = sap_stamp.denetle(metin)
        self.assertEqual(st, "farkli")
        self.assertIn(eski_id, ayrinti)
        self.assertIn("template güncellendi", ayrinti)

    def test_ikinci_kopya_bozuk(self):
        metin = self.damgali()
        self.assertEqual(sap_stamp.durum(metin + "\n" + sap_stamp.kanonik_blok().replace("yok", "var") + "\n"), "guncel",
                         "kontrol grubu: eski durum() ikinci kopyayı görmüyordu")
        st, _ = sap_stamp.denetle(metin + "\n" + sap_stamp.kanonik_blok() + "\n")
        self.assertEqual(st, "bozuk")

    def test_yetim_isaret_bozuk(self):
        metin = self.damgali().replace(sap_stamp.BITIR, "")
        self.assertEqual(sap_stamp.denetle(metin)[0], "bozuk")
        metin = self.damgali().replace(sap_stamp.BASLA, "<!-- AXET-SAP-YASAKLAR:BASLA elle -->")
        self.assertEqual(sap_stamp.denetle(metin)[0], "bozuk")

    def test_kanonik_okunamazsa_istisna_yok(self):
        bozuk = self.yaz(self.tmp / "00-sap.md", "# SAP\nSAP-CORE-ID: X\n\n## Başka\n")
        with mock.patch.object(sap_stamp, "SAP_CORE", bozuk):
            self.assertEqual(sap_stamp.denetle(TABAN)[0], "kanonik_yok")
            self.assertFalse(sap_stamp.kanonik_denetle()[0])

    def test_kanonik_kategori_eksik(self):
        gercek = sap_stamp.SAP_CORE.read_text(encoding="utf-8")
        eksik = re.sub(r"^\| \*\*D — .*$\n", "", gercek, flags=re.M)
        self.assertNotEqual(gercek, eksik, "kategori D satırı bulunamadı — test kurulamadı")
        f = self.yaz(self.tmp / "00-sap.md", eksik)
        with mock.patch.object(sap_stamp, "SAP_CORE", f):
            ok, bilgi = sap_stamp.kanonik_denetle()
        self.assertFalse(ok)
        self.assertIn("D", bilgi)


class Z250DamgaKimligiTest(GeciciTest):
    """Z250 (2026-12-15): damga kimliği SAP-CORE-ID'den değil kesin yasak METNİNDEN türer; kanonik bölüm
    yalnız açık işaretlerden okunur. Her testin kontrol grubu aynı sınıftadır (yasak satırı değişince FAIL)."""

    def _kanon(self, metin: str):
        return mock.patch.object(sap_stamp, "SAP_CORE", self.yaz(self.tmp / "00-sap.md", metin))

    def _gercek(self) -> str:
        return sap_stamp.SAP_CORE.read_text(encoding="utf-8")

    def _damgali(self) -> str:
        metin, _ = sap_stamp.damgala(TABAN)
        return metin

    def test_sap_core_id_artisi_ve_yasak_disi_duzenleme_guncel(self):
        damga = self._damgali()
        with self._kanon(_yasak_disi_degistir(self._gercek())):
            self.assertEqual(sap_stamp.denetle(damga), ("guncel", ""))
            self.assertEqual(sap_stamp.durum(damga), "guncel")

    def test_kontrol_grubu_yasak_satiri_degisince_farkli(self):
        damga = self._damgali()
        with self._kanon(_yasak_degistir(self._gercek())):
            st, ayrinti = sap_stamp.denetle(damga)
            self.assertEqual(st, "farkli")
            self.assertIn("kesin yasak metni değişti", ayrinti)
            self.assertEqual(sap_stamp.durum(damga), "farkli")

    def test_eski_bicim_kimlik_ayni_metin_guncel_ve_not(self):
        """Geçiş: SAP-CORE-ID'den türemiş eski kimlik (AXET-SAP-0.5.5) + aynı metin ⇒ FAIL yok, not var.

        Eski gövde, ESKİ algoritmayla (başlıktan bir sonraki `## `'ye) ve işaret satırları çıkarılarak kurulur:
        işaretlerin tam eski sınıra konduğunu da kanıtlar (yanlış yere konsa gövde farklı çıkar)."""
        gercek = self._gercek()
        temiz = "\n".join(s for s in gercek.replace("\r\n", "\n").split("\n")
                          if s.strip() not in (sap_stamp.KANON_BASLA, sap_stamp.KANON_BITIR))
        m = re.search(r"^## ⛔ KESİN YASAKLAR.*?(?=^## )", temiz, re.S | re.M)
        self.assertIsNotNone(m, "eski algoritmanın bölümü bulunamadı")
        eski_blok = f"{sap_stamp.BASLA}\nSAP-STAMP-ID: AXET-SAP-0.5.5\n\n{m.group(0).strip()}\n{sap_stamp.BITIR}"
        eski = TABAN.replace("## Proje kimliği", eski_blok + "\n\n## Proje kimliği", 1)
        st, ayrinti = sap_stamp.denetle(eski)
        self.assertEqual(st, "guncel", ayrinti)
        self.assertIn("eski biçim damga kimliği AXET-SAP-0.5.5", ayrinti)
        self.assertEqual(sap_stamp.damgala(eski), (eski, "guncel"), "eski biçim + aynı metin yeniden damgalanmaz")
        with self._kanon(_yasak_degistir(gercek)):          # kontrol grubu
            self.assertEqual(sap_stamp.denetle(eski)[0], "farkli")

    def test_doctor_eski_bicim_damgada_PASS_ve_not(self):
        import doctor  # noqa: PLC0415
        damga = re.sub(r"SAP-STAMP-ID: \S+", "SAP-STAMP-ID: AXET-SAP-0.5.5", self._damgali())
        doctor.results.clear()
        doctor.check_stamp(damga, True)
        self.assertEqual(len(doctor.results), 1, doctor.results)
        st, msg = doctor.results[0]
        self.assertEqual(st, "PASS", msg)
        self.assertIn("eski biçim damga kimliği", msg)
        doctor.results.clear()
        with self._kanon(_yasak_degistir(self._gercek())):  # kontrol grubu
            doctor.check_stamp(damga, True)
        self.assertEqual(doctor.results[0][0], "FAIL", doctor.results)
        doctor.results.clear()

    def test_sinir_isareti_silinmis_ya_da_bozuksa_guncel_DEGIL(self):
        damga = self._damgali()
        gercek = self._gercek()
        bozuklar = {
            "BITIR silindi": gercek.replace(sap_stamp.KANON_BITIR + "\n", "", 1),
            "BASLA silindi": gercek.replace(sap_stamp.KANON_BASLA + "\n", "", 1),
            "BITIR iki kez": gercek.replace(sap_stamp.KANON_BITIR, sap_stamp.KANON_BITIR + "\n"
                                            + sap_stamp.KANON_BITIR, 1),
            "ters sıra": gercek.replace(sap_stamp.KANON_BASLA, "@@X@@", 1).replace(
                sap_stamp.KANON_BITIR, sap_stamp.KANON_BASLA, 1).replace("@@X@@", sap_stamp.KANON_BITIR, 1),
            "satır içinde": gercek.replace(sap_stamp.KANON_BITIR, "metin " + sap_stamp.KANON_BITIR, 1),
        }
        for ad, metin in bozuklar.items():
            with self.subTest(ad), self._kanon(metin):
                self.assertNotEqual(metin, gercek, f"{ad}: test kurulamadı")
                st, ayrinti = sap_stamp.denetle(damga)
                self.assertEqual(st, "kanonik_yok", f"{ad}: {ayrinti}")
                self.assertFalse(sap_stamp.kanonik_denetle()[0], ad)

    def test_kanon_isaret_satirlari_damgaya_kopyalanmaz(self):
        blok = sap_stamp.kanonik_blok()
        self.assertNotIn("AXET-SAP-YASAK-KANON", blok)
        self.assertNotIn("AXET-SAP-YASAK-KANON", self._damgali())
        self.assertRegex(blok, r"SAP-STAMP-ID: AXET-SAP-YASAK-[0-9a-f]{12}\n")

    def test_F1_kimlik_satiri_silinmis_damga_damgala_ile_onarilir(self):
        """Bağımsız inceleme F1: metin aynı, `SAP-STAMP-ID` satırı silinmiş → `denetle` farkli (doctor FAIL);
        `durum` da "guncel" DEMEMELİ, yoksa `damgala` yazmaz ve FAIL kalıcı olur."""
        damga = re.sub(r"^SAP-STAMP-ID: \S+\n", "", self._damgali(), count=1, flags=re.M)
        self.assertNotIn("SAP-STAMP-ID", damga, "fixture geçersiz: kimlik satırı silinmedi")
        self.assertEqual(sap_stamp.denetle(damga)[0], "farkli")
        self.assertEqual(sap_stamp.durum(damga), "farkli")
        onarilmis, onceki = sap_stamp.damgala(damga)
        self.assertEqual(onceki, "farkli")
        self.assertEqual(sap_stamp.denetle(onarilmis), ("guncel", ""))
        # kontrol grubu: sağlam damga bir daha yazılmaz
        self.assertEqual(sap_stamp.damgala(onarilmis), (onarilmis, "guncel"))

    def test_F1_CRLF_damga_guncel_ve_kimlik_okunur(self):
        """CRLF'li AGENTS.md: kimlik satırı `\r\n` ile biter; okunmazsa damga "kimlik satırı yok" görünürdü."""
        crlf = self._damgali().replace("\n", "\r\n")
        self.assertEqual(sap_stamp.denetle(crlf), ("guncel", ""))
        self.assertEqual(sap_stamp.durum(crlf), "guncel")
        self.assertEqual(sap_stamp.damgala(crlf), (crlf, "guncel"))
        eski = re.sub(r"SAP-STAMP-ID: \S+", "SAP-STAMP-ID: AXET-SAP-0.5.5", crlf)
        st, ayrinti = sap_stamp.denetle(eski)
        self.assertEqual(st, "guncel")
        self.assertIn("eski biçim damga kimliği AXET-SAP-0.5.5", ayrinti)

    def test_kimlik_satir_sonu_farkina_duyarsiz(self):
        g = sap_stamp.kanonik_govde()
        self.assertEqual(sap_stamp.kimlik(g), sap_stamp.kimlik(g.replace("\n", "\r\n") + "  \n"))

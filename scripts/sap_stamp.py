#!/usr/bin/env python3
"""Kesin yasak damgası: `core/sap/00-sap.md` içindeki KESİN YASAKLAR bölümünü SAP projesinin `AGENTS.md`'sine basar
ve denetler.

Neden: kesin yasaklar global kurulumdan (`install.py --sap`) yüklenir. O kurulum yapılmamış bir makinede SAP projesi
açılırsa yasaklar modele hiç gitmez. Proje kökündeki `AGENTS.md` ise aXet tarafından her oturum yüklenir (ölçüldü).
Damga, işaretler arasındaki bölümdür; `new_project.py --sap` basar/yeniler, `doctor.py` kanonik metinle karşılaştırır.

Z250 (2026-12-15) — damga kimliği YASAK METNİNDEN türer, `SAP-CORE-ID`'den DEĞİL. Eskiden `SAP-STAMP-ID` =
`SAP-CORE-ID` idi: kesin yasak metni değişmese de SAP çekirdeğindeki her düzenleme (ID artışı) tüm SAP projelerinde
`doctor` FAIL'i ve iki elle adım (`%guncelle-proje` + `KURULUMU-TAMAMLA`) üretiyordu (ölçüldü 0.5.4→0.5.5: değişen
tek satır `SAP-STAMP-ID`). Şimdi:
  · kanonik bölüm YALNIZ `core/sap/00-sap.md`'deki açık işaretlerin (`KANON_BASLA`/`KANON_BITIR`) arasıdır — başlık
    metnine bakan sezgisel sınır yok; işaret yoksa ya da tam 1'er değilse kanonik OKUNAMAZ (`kanonik_yok` → FAIL);
  · kimlik = `AXET-SAP-YASAK-<sha256(normalize gövde)[:12]>`;
  · karşılaştırma kimlik satırı HARİÇ gövde üzerinden: gövde aynıysa `guncel` — eski biçimli kimlik
    (`AXET-SAP-0.5.x`) taşıyan projeler de, geçişte FAIL vermez (ayrıntıda not).
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

AXET_HOME = Path(__file__).resolve().parents[1]
SAP_CORE = AXET_HOME / "core" / "sap" / "00-sap.md"
BASLA = "<!-- AXET-SAP-YASAKLAR:BASLA — new_project.py --sap basar; elle düzenleme, doctor.py denetler -->"
BITIR = "<!-- AXET-SAP-YASAKLAR:BITIR -->"
# Kanonik kaynaktaki açık sınır (Z250). Satırın TAMAMI bu metin olmalı; damgaya KOPYALANMAZ.
KANON_BASLA = "<!-- AXET-SAP-YASAK-KANON:BASLA -->"
KANON_BITIR = "<!-- AXET-SAP-YASAK-KANON:BITIR -->"
KIMLIK_ONEK = "AXET-SAP-YASAK-"
_KIMLIK = re.compile(r"^SAP-STAMP-ID:[ \t]*(\S+)[ \t]*$", re.M)


def _norm(s: str) -> str:
    return "\n".join(line.rstrip() for line in s.replace("\r\n", "\n").strip().splitlines())


def kanonik_govde() -> str:
    """`core/sap/00-sap.md`'deki iki açık işaretin ARASI (işaret satırları hariç, kırpılmış).

    ⛔ Sezgisel sınır YOK: işaret satırı tam 1'er değilse, sırası tersse ya da arası boşsa RuntimeError (çağıran
    `kanonik_yok` der). İşaretler satırın tamamı olmalıdır (baş/son boşluk hariç) — metin içinde geçen bir işaret
    adı sınır sayılmaz."""
    metin = SAP_CORE.read_text(encoding="utf-8").replace("\r\n", "\n")
    satirlar = metin.split("\n")
    bas = [i for i, s in enumerate(satirlar) if s.strip() == KANON_BASLA]
    son = [i for i, s in enumerate(satirlar) if s.strip() == KANON_BITIR]
    adet_b = metin.count("AXET-SAP-YASAK-KANON:BASLA")
    adet_t = metin.count("AXET-SAP-YASAK-KANON:BITIR")
    if len(bas) != 1 or len(son) != 1 or adet_b != 1 or adet_t != 1 or son[0] <= bas[0]:
        raise RuntimeError(f"{SAP_CORE}: kesin yasak sınır işaretleri bozuk ({KANON_BASLA} ×{adet_b}, "
                           f"{KANON_BITIR} ×{adet_t}; tam 1'er, ayrı satırda ve bu sırada olmalı)")
    govde = "\n".join(satirlar[bas[0] + 1:son[0]]).strip()
    if not govde:
        raise RuntimeError(f"{SAP_CORE}: kesin yasak sınır işaretlerinin arası boş")
    return govde


def kimlik(govde: str) -> str:
    """Damga kimliği: normalize gövdenin özeti (satır sonu ve satır sonu boşluğu farkı kimliği değiştirmez)."""
    return KIMLIK_ONEK + hashlib.sha256(_norm(govde).encode("utf-8")).hexdigest()[:12]


def kanonik_blok() -> str:
    govde = kanonik_govde()
    return f"{BASLA}\nSAP-STAMP-ID: {kimlik(govde)}\n\n{govde}\n{BITIR}"


def _damga_govdesi(blok: str) -> str:
    """Damga bloğundan (işaretler dahil) kimlik satırı ve işaret satırları çıkarılmış gövde."""
    ic = blok.replace("\r\n", "\n")
    ic = ic[len(BASLA):] if ic.startswith(BASLA) else ic
    ic = ic[:-len(BITIR)] if ic.endswith(BITIR) else ic
    return _KIMLIK.sub("", ic, count=1).strip()


def _kimlik_oku(blok: str) -> str | None:
    """Damga bloğundaki `SAP-STAMP-ID` değeri; satır yoksa None. CRLF'li dosyada da okunur (`$` `\r`'den önce
    eşleşmez — normalize edilmeden aranırsa CRLF'li damga "kimlik satırı yok" görünürdü)."""
    m = _KIMLIK.search(blok.replace("\r\n", "\n"))
    return m.group(1) if m else None


def _sinirlar(metin: str) -> tuple[int, int] | None:
    i, j = metin.find(BASLA), metin.find(BITIR)
    return (i, j + len(BITIR)) if i >= 0 and j > i else None


def govde(agents_metni: str) -> str:
    """Damga bloğu ÇIKARILMIŞ gövde (TASARIM §2b).

    `%guncelle-proje` üç sürümü (taban/yerel/yeni) bu gövde üzerinden karşılaştırır ve birleştirir;
    damgayı sonra `damgala()` yeniden basar. Blok çıkarılmazsa template'te damga olmadığı için her
    SAP projesinin `AGENTS.md`'si sonsuza dek "yerelde değişmiş" görünürdü.

    ⚠ `damgala()`nın TAM TERSİ olmalı, yoksa tek bir boş satır farkı bile dosyayı "değişmiş"
    gösterir (ölçüldü 2026-09-17: ilk sürüm `ust`u `rstrip`liyordu → her SAP AGENTS.md'si V4c
    çıktı). `damgala` başlıklı dosyada `<ust> + blok + "\\n\\n" + <alt>` yazar ⇒ tersi
    `<ust> + <alt'ın baştaki boş satırları atılmış hâli>`; `ust`a DOKUNULMAZ.
    """
    s = _sinirlar(agents_metni)
    if not s:
        return agents_metni
    # `lstrip("\r\n")`: CRLF'li bir dosyada yalnız "\n" atılırsa geride `\r` kalır ve gövde
    # tabandan farklı görünür (ölçüldü 2026-09-17).
    ust, alt = agents_metni[:s[0]], agents_metni[s[1]:].lstrip("\r\n")
    # Başlıksız dosyada `damgala` gövdeyi `rstrip()`leyip sonuna eklemişti; orada da simetrik ol.
    return (ust + alt) if alt else (ust.rstrip() + "\n")


def durum(agents_metni: str) -> str:
    """'yok' | 'farkli' | 'guncel'"""
    s = _sinirlar(agents_metni)
    if not s:
        return "yok"
    # Z250: kimlik satırı HARİÇ gövde karşılaştırılır (eski biçimli kimlik + aynı metin = güncel). Kimlik satırı
    # YOKSA güncel DEĞİL: `denetle` onu "farkli" sayar; burada "guncel" denirse `damgala` onarmaz ve doctor FAIL'i
    # kalıcı olur (bağımsız inceleme F1, 2026-12-15).
    if _kimlik_oku(agents_metni[s[0]:s[1]]) is None:
        return "farkli"
    return "guncel" if _norm(_damga_govdesi(agents_metni[s[0]:s[1]])) == _norm(kanonik_govde()) else "farkli"


_BASLA_ONEK = "AXET-SAP-YASAKLAR:BASLA"
_BITIR_ONEK = "AXET-SAP-YASAKLAR:BITIR"
KATEGORILER = ("A", "B", "C", "D")


def kanonik_denetle() -> tuple[bool, str]:
    """Template tarafı: kanonik bölüm okunuyor mu ve dört kategori satırını da taşıyor mu.

    Bölüm `AXET-SAP-YASAK-KANON:BASLA` / `BITIR` işaretlerinin arasıdır (Z250); işaret eksik, çift ya da ters sıradaysa
    `kanonik_blok` hata verir → (False, neden). İşaretler yanlış yere taşınıp bölüm kısalırsa kategori sayımı bunu
    yakalar.
    """
    try:
        blok = kanonik_blok()
    except (OSError, RuntimeError) as exc:
        return False, str(exc)
    eksik = [k for k in KATEGORILER if not re.search(rf"^\|\s*\*\*{k} — ", blok, re.M)]
    if eksik:
        return False, f"{SAP_CORE}: KESİN YASAKLAR bölümünde kategori satırı eksik: {', '.join(eksik)}"
    m = re.search(r"^SAP-STAMP-ID:\s*(\S+)", blok, re.M)
    return True, m.group(1) if m else "?"


def denetle(agents_metni: str) -> tuple[str, str]:
    """(durum, ayrıntı). durum: guncel | farkli | yok | bozuk | kanonik_yok.

    `durum()`'dan farkı: kanonik metin okunamazsa istisna yerine `kanonik_yok`; işaretler birden fazla ya da eksikse
    `bozuk` (ilk blok doğru, ikinci kopya değiştirilmişse `durum()` bunu görmez); `farkli` ayrıntısı sürüm farkı mı
    elle değişiklik mi ayırır.
    """
    try:
        kanon_govde = kanonik_govde()
    except (OSError, RuntimeError) as exc:
        return "kanonik_yok", str(exc)
    yeni = kimlik(kanon_govde)
    nb, nt = agents_metni.count(_BASLA_ONEK), agents_metni.count(_BITIR_ONEK)
    if nb == 0 and nt == 0:
        return "yok", ""
    s = _sinirlar(agents_metni)
    if nb != 1 or nt != 1 or not s or agents_metni.count(BASLA) != 1:
        return "bozuk", f"işaret sayısı BASLA×{nb} BITIR×{nt} (tam 1'er ve değiştirilmemiş olmalı)"
    blok = agents_metni[s[0]:s[1]]
    eski = _kimlik_oku(blok)
    govde = _damga_govdesi(blok)
    if eski is None:
        return "farkli", "damgada SAP-STAMP-ID satırı yok (elle değiştirilmiş)"
    if _norm(govde) == _norm(kanon_govde):
        if eski == yeni:
            return "guncel", ""
        # Geçiş (Z250): eski biçim kimlik (`SAP-CORE-ID`'den türemiş) ama yasak metni aynı ⇒ FAIL DEĞİL.
        return "guncel", (f"eski biçim damga kimliği {eski} (yasak metni kanonikle aynı; yenilemeye gerek yok, "
                          f"bir sonraki damgalamada {yeni} olur)")
    if eski == kimlik(govde):
        return "farkli", f"damga {eski} ≠ kanonik {yeni} — kesin yasak metni değişti (template güncellendi)"
    if eski.startswith(KIMLIK_ONEK):
        return "farkli", f"damga kimliği ({eski}) kendi metnini tutmuyor — metin elle değiştirilmiş"
    return "farkli", (f"eski biçim damga kimliği {eski} ve yasak metni kanonikten farklı (template güncellendi "
                      f"ya da elle değiştirilmiş) → kanonik {yeni}")


def damgala(agents_metni: str) -> tuple[str, str]:
    """(yeni metin, önceki durum). Blok varsa yalnız işaretler arası yenilenir; yoksa ilk '## ' başlığından önce eklenir."""
    onceki = durum(agents_metni)
    if onceki == "guncel":
        return agents_metni, onceki
    blok = kanonik_blok()
    s = _sinirlar(agents_metni)
    if s:
        return agents_metni[:s[0]] + blok + agents_metni[s[1]:], onceki
    m = re.search(r"^## ", agents_metni, re.M)
    if m:
        return agents_metni[:m.start()] + blok + "\n\n" + agents_metni[m.start():], onceki
    return agents_metni.rstrip() + "\n\n" + blok + "\n", onceki

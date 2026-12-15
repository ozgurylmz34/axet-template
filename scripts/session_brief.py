#!/usr/bin/env python3
"""Oturum açılış özeti — aXet'te SessionStart hook'u olmadığı için çekirdek §0 bunu ilk yanıttan önce bir kez çalıştırtır.

Basar: git durum çapası (dal, son commit, değişen dosyalar, upstream ileri/geri) · önceki gün sonunun izi (push'suz ya
da birleşmemiş dal, iş listesinin son commit günü) · template klonu güncel mi ·
hızlı sağlık (doctor statik kontrollerinin FAIL/WARN satırları) · aktif paket ve SESSION_NOTES son kaydı ·
proje iş listesi (aktif işler + ertelenmiş tetikler) · devir notları · AGENTS.md "Açık işler" · SAP profili ve
kesin yasaklar özeti · hatırlatmalar.
Aynı özeti AÇILIŞ BRIEF'İ olarak `.axet-code/acilis-brief.md`'ye de yazar (Z105): proje `.axet-code.json`
`context_paths` bu dosyayı her oturumda bağlama koyar ⇒ model özeti çalıştırmasa da (ör. oturum `%skill` ile açıldı)
son özet üretim saatiyle bağlamdadır. Ölçüldü (aXet 1.3.0): bağlamdaki brief ilk mesajdan bağımsız aktarıldı (3/3,
kontrol 0/3); dosya yoksa aXet girdiyi atlar, oturum açılır. Dosya git'e girmez (`.axet-code/.gitignore` `*`).
Başka proje dosyasına yazmaz; model çağrısı yapmaz. Template için saatte en fazla bir `git fetch` yapar
(önbellek: ~/.axet-template-cache/last_fetch) — `--no-fetch` ile kapatılır.

Kullanım:
  python <TEMPLATE>/scripts/session_brief.py [--project-dir DİZİN] [--no-fetch]
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

AXET_HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

FETCH_CACHE = Path.home() / ".axet-template-cache" / "last_fetch"
FETCH_EVERY_SEC = 3600
IS_LISTESI = Path(".axet-code") / "memory" / "project_is-listesi.md"
AZAMI_MADDE = 8
# Açılış brief'i (Z105). Ad `templates/project/.axet-code.json` context_paths'iyle ve doctor.py BRIEF_DOSYASI ile AYNI.
BRIEF_DOSYASI = Path(".axet-code") / "acilis-brief.md"
# Brief her oturumun bağlam bütçesinden yer: bu sınır aşılırsa dosya kesilir ve kesildiği yazılır.
BRIEF_AZAMI_BAYT = 16 * 1024
# Kimlik satırı etiketleri (doctor.py check_live'ın aradığı adlar) ve template kimlik DEĞERLERİ. Brief kimlik kaynağı
# DEĞİLDİR: özetin içinden (ör. SESSION_NOTES) gelen bir `CORE-ID: AXET-CORE-…` satırı ya da kanarya kopyası, çekirdek
# yüklenmemişken kanaryayı ve `doctor --live`'ı (alt-dize karşılaştırır) yanıltmasın diye ikisi de bozulur.
# Bug gate MEDIUM-1 (ölçüldü): büyük/küçük harf, markdown (`**CORE-ID**:`), tam genişlikli `：` ve kanarya biçimi
# ilk sürümden geçiyordu. KAPSAM: proje kimliklerinin DEĞERİ proje adıdır, özette meşru geçer — bozulmaz.
_KIMLIK_ETIKETI = re.compile(r"\b((?:SAP-CORE|SAP-STAMP|PROJECT-MEMORY|PROJECT|MEMORY|CORE)-ID)\W{0,3}?[:：]\s*", re.I)
_KIMLIK_DEGERI = re.compile(r"\bAXET-(CORE|SAP|TEAM)-", re.I)


def _git(cwd: Path, *args: str, timeout: int = 5) -> tuple[int, str]:
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, env=env)
        # ⚠ Yalnız SONDAN kırp: porcelain satırı boşlukla başlar (" M a.txt"); baştan kırpmak ilk
        # dosya adının ilk karakterini yutuyordu (rc taraması 2026-09-18, ölçüldü: `.txt`).
        return r.returncode, r.stdout.rstrip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, type(exc).__name__


def _yorumsuz(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def durum_capasi(proj: Path) -> list[str]:
    rc, _ = _git(proj, "rev-parse", "--is-inside-work-tree")
    if rc:
        return ["git reposu değil — durum çapası ÖLÇÜLEMEDİ"]
    _, dal = _git(proj, "rev-parse", "--abbrev-ref", "HEAD")
    _, son = _git(proj, "log", "-1", "--format=%h %s (%cr)")
    rc_st, st = _git(proj, "status", "--porcelain")
    degisen = [s for s in st.splitlines() if s.strip()] if rc_st == 0 else []
    out = [f"dal: {dal}", f"son commit: {son or '(commit yok)'}"]
    if rc_st != 0:
        # git status başarısızsa (bozuk index, zaman aşımı) "temiz" DENMEZ — ölçülemedi ≠ temiz.
        out.append(f"değişiklik: ÖLÇÜLEMEDİ (git status rc={rc_st})")
    elif degisen:
        ornek = ", ".join(s[3:] for s in degisen[:5]) + (" …" if len(degisen) > 5 else "")
        out.append(f"değişiklik: {len(degisen)} dosya — {ornek}")
        if dal in ("main", "master"):
            out.append("⚠ main üzerinde commit edilmemiş değişiklik var — çalışmaya devam etmeden dal aç")
    else:
        out.append("değişiklik: yok (çalışma ağacı temiz)")
    rc, ab = _git(proj, "rev-list", "--left-right", "--count", "@{u}...HEAD")
    if rc == 0 and len(ab.split()) == 2:
        geri, ileri = ab.split()
        out.append(f"upstream: {ileri} ileri · {geri} geri (son fetch'e göre)")
    else:
        out.append("upstream: tanımlı değil ya da ÖLÇÜLEMEDİ")
    return out


def _liste(adlar: list[str]) -> str:
    """En fazla AZAMI_MADDE ad; kesilirse ` …` (kesme sessiz kalmasın — sayı satırın başında ayrıca yazılır)."""
    return ", ".join(adlar[:AZAMI_MADDE]) + (" …" if len(adlar) > AZAMI_MADDE else "")


def onceki_gun_sonu(proj: Path) -> list[str]:
    """ÖNCEKİ GÜN SONU — önceki kapanışın bıraktığı iz (ölçüm; hüküm değil). `%basla` bu bölümün `⚠` satırlarını raporun
    ilk maddesi yapar.

    Bakılan: ① yerel dallar — remote varsa push'suz dal / push'suz commit (upstream tanımsız dalda aynı adlı uzak
    izleme dalına göre sayılır) / uzak dalı silinmiş yerel dal; remote yoksa ana dala birleşmemiş dal (`%commit-pr`
    yerel birleştirmesi `--no-ff` olduğundan `--no-merged` burada güvenilir) ② ayrık HEAD: hiçbir dala bağlı olmayan
    commit ölçülemez → temiz cümlesi basılmaz ③ iş listesinin son commit günü ↔ son commit günü (BİLGİ: gün sonu iş
    listesine dokunmayabilir, uyarı değildir). Remote varken push'lu dalın main'e girdiği ÖLÇÜLMEZ: PR squash ile
    birleşince dalın commit'leri main'de başka SHA olur, git ataları göremez (yanlış "girmedi" vermemek için)."""
    rc, _ = _git(proj, "rev-parse", "--is-inside-work-tree")
    if rc:
        return ["git reposu değil — ÖLÇÜLEMEDİ"]
    rc_r, uzaklar = _git(proj, "remote")
    rc_d, ham = _git(proj, "for-each-ref", "--format=%(refname:short)%09%(upstream:short)%09%(upstream:track)",
                     "refs/heads")
    if rc_r or rc_d:
        return [f"yerel dallar ÖLÇÜLEMEDİ (git remote rc={rc_r} · for-each-ref rc={rc_d})"]
    dallar = [(s.split("\t") + ["", ""])[:3] for s in ham.splitlines() if s.strip()]
    ana = next((ad for ad, _, _ in dallar if ad in ("main", "master")), None)
    out: list[str] = []
    rc_h, bas = _git(proj, "rev-parse", "--abbrev-ref", "HEAD")
    ayrik = bool(dallar) and (rc_h != 0 or bas.strip() == "HEAD")
    if ayrik:
        out.append("⚠ ayrık HEAD — push'suz commit ölçülemedi (ÖLÇÜLEMEDİ: hiçbir dala bağlı olmayan commit sayılmaz)"
                   if rc_h == 0 else f"⚠ HEAD okunamadı (git rev-parse rc={rc_h}) — push'suz commit ÖLÇÜLEMEDİ")
    if not dallar:
        out.append("yerel dal yok (commit yok)")
    elif not uzaklar.strip():
        if ana is None:
            out.append("remote yok · ana dal (main/master) yok — birleşme ÖLÇÜLEMEDİ")
        else:
            rc, nm = _git(proj, "branch", "--no-merged", ana, "--format=%(refname:short)")
            # ayrık HEAD'de `git branch` "(HEAD detached …)" satırı da basar — dal değildir, ayrık HEAD ayrıca yazıldı
            acik = [s.strip() for s in nm.splitlines() if s.strip() and not s.strip().startswith("(")]
            if rc:
                out.append(f"{ana}'e birleşmemiş dallar ÖLÇÜLEMEDİ (git branch rc={rc})")
            elif acik:
                out.append(f"⚠ {ana}'e birleşmemiş {len(acik)} dal (remote yok — iş yalnız bu makinede): {_liste(acik)}")
            elif not ayrik:
                out.append(f"{ana}'e birleşmemiş dal yok (remote yok)")
    else:
        rc_u, uzak_ham = _git(proj, "for-each-ref", "--format=%(refname:short)", "refs/remotes")
        uzak_refler = [s.strip() for s in uzak_ham.splitlines() if s.strip()] if rc_u == 0 else []
        pushsuz, silinmis, pushlu = [], [], []
        for ad, ust, iz in dallar:
            ileri = re.search(r"ahead (\d+)", iz)
            if not ust:
                # Upstream tanımsız ≠ uzakta yok: `git push origin <dal>` (-u'suz) uzak dalı yaratır ama upstream kurmaz.
                es = next((r for r in uzak_refler if r.split("/", 1)[-1] == ad and "/" in r), None)
                if rc_u:
                    pushsuz.append(f"{ad} (upstream tanımsız; uzak dallar ÖLÇÜLEMEDİ)")
                elif es is None:
                    pushsuz.append(f"{ad} (uzakta yok)")
                else:
                    rc_c, sayi = _git(proj, "rev-list", "--count", f"refs/remotes/{es}..refs/heads/{ad}")
                    if rc_c:
                        pushsuz.append(f"{ad} (upstream tanımsız; {es} ile fark ÖLÇÜLEMEDİ)")
                    elif sayi.strip() != "0":
                        pushsuz.append(f"{ad} ({sayi.strip()} commit push'suz; upstream tanımsız, {es}'e göre)")
                    elif ad != ana:
                        pushlu.append(f"{ad} (upstream tanımsız)")
            elif "gone" in iz:
                silinmis.append(ad)
            elif ileri:
                pushsuz.append(f"{ad} ({ileri.group(1)} commit push'suz)")
            elif ad != ana:
                pushlu.append(ad)
        if pushsuz:
            out.append(f"⚠ push'suz iş {len(pushsuz)} dalda: {_liste(pushsuz)}")
        if silinmis:
            out.append(f"uzak dalı silinmiş {len(silinmis)} yerel dal (birleşmiş olabilir; silmeden önce doğrula): "
                       f"{_liste(silinmis)}")
        if pushlu:
            out.append(f"main dışı push'lu {len(pushlu)} dal: {_liste(pushlu)} — main'e girdiği ÖLÇÜLMEDİ "
                       "(PR durumuna bak: `%commit-pr`)")
        if not out:
            out.append("push'suz iş yok · main dışı dal yok")
    if (proj / IS_LISTESI).is_file() and dallar:
        rc_s, son = _git(proj, "log", "-1", "--format=%cs")
        rc_i, il = _git(proj, "log", "-1", "--format=%cs", "--", IS_LISTESI.as_posix())
        if rc_s or rc_i or not son:
            out.append(f"iş listesi commit günü ÖLÇÜLEMEDİ (git log rc={rc_s or rc_i})")
        elif not il:
            out.append("⚠ iş listesi hiç commit'lenmemiş")
        elif il < son:
            out.append(f"bilgi: iş listesi en son {il} commit'lendi, son commit {son} (gün sonu iş listesine dokunmamış "
                       "olabilir; değişiklik gerekmediyse normal)")
    return out


def template_durumu(fetch: bool) -> list[str]:
    rc, _ = _git(AXET_HOME, "rev-parse", "--is-inside-work-tree")
    if rc:
        return [f"{AXET_HOME}: git reposu değil — güncellik ÖLÇÜLEMEDİ"]
    not_ = ""
    if fetch:
        try:
            yas = time.time() - FETCH_CACHE.stat().st_mtime if FETCH_CACHE.exists() else None
        except OSError:
            yas = None
        if yas is None or yas > FETCH_EVERY_SEC:
            rc, _ = _git(AXET_HOME, "fetch", "--quiet", timeout=8)
            if rc:
                not_ = " (fetch başarısız — son bilinen duruma göre)"
            else:
                with contextlib.suppress(OSError):
                    FETCH_CACHE.parent.mkdir(parents=True, exist_ok=True)
                    FETCH_CACHE.touch()
    rc, ab = _git(AXET_HOME, "rev-list", "--left-right", "--count", "@{u}...HEAD")
    if rc or len(ab.split()) != 2:
        return ["template: upstream tanımlı değil — güncellik ÖLÇÜLEMEDİ"]
    geri = ab.split()[0]
    if geri != "0":
        return [f"template {geri} commit geride{not_} → `git -C \"{AXET_HOME.as_posix()}\" pull` (sonra yeni oturum)"]
    return [f"template güncel{not_}"]


# --- P7 / TASARIM §11: günlük güncelleme kontrolü + kritik hatırlatma ------------------------------------
# Ayrı önbellek ve eşik (Q4): güncelleme kontrolü GÜNDE BİR yapılır, saatlik `FETCH_CACHE` değil.
# Kalem satırı, `template_durumu()`'nun "N commit geride" satırıyla YER DEĞİŞTİRİR — iki bildirim olmasın.
GUNCELLEME_CACHE = Path.home() / ".axet-template-cache" / "last_guncelle_check"
GUNCELLEME_EVERY_SEC = 86400
DURUM_DIZIN_ADI = ".axet-guncelleme"          # scripts/guncelle.py:46 ile AYNI ad
YAYINLAR_REF = "refs/remotes/origin/main:guncelle/yayinlar.json"  # tam ref: aynı adlı etiket kısa adı gölgeler


def _gunluk_fetch(fetch: bool) -> str:
    """Günde en fazla bir `git fetch`. Ağ hatası SESSİZ (bugünkü davranış) — yalnız not döner."""
    if not fetch:
        return ""
    try:
        yas = time.time() - GUNCELLEME_CACHE.stat().st_mtime if GUNCELLEME_CACHE.exists() else None
    except OSError:
        yas = None
    if yas is not None and yas <= GUNCELLEME_EVERY_SEC:
        return ""
    rc, _ = _git(AXET_HOME, "fetch", "--quiet", timeout=8)
    if rc:
        return " (fetch başarısız — son bilinen duruma göre)"
    with contextlib.suppress(OSError):
        GUNCELLEME_CACHE.parent.mkdir(parents=True, exist_ok=True)
        GUNCELLEME_CACHE.touch()
    return ""


def guncelleme_kalemleri() -> list[dict] | None:
    """`origin/main:guncelle/yayinlar.json` x `.axet-guncelleme/uygulanan.json` -> kalem durumları.

    Döner: her kalem için {id, baslik, kritik, durum} — `durum` None ise kalem hiç uygulanmamış
    (bekliyor); "icerildi" ise kalemin yayını klonda zaten var (`guncelle.yayin_durumu`). ÖLÇÜLEMEZSE None döner (dosya yok / bozuk / git okuyamadı): "0 kalem" ile
    "ölçemedim" karıştırılmasın diye ayrı değer. Hiçbir yere YAZMAZ.
    Alan adları `scripts/guncelle.py`'nin yazdığı/okuduğu adlardır (koddan doğrulandı: :529-539, :1312-1327).
    """
    import json  # yerel: bu dosyanın öteki bölümleri json'a bağımlı değil
    rc, ham = _git(AXET_HOME, "show", YAYINLAR_REF, timeout=8)
    if rc or not ham.strip():
        return None
    try:
        veri = json.loads(ham)
    except ValueError:
        return None
    if not isinstance(veri, dict) or not isinstance(veri.get("yayinlar"), list):
        return None
    kayit: dict = {}
    f = AXET_HOME / DURUM_DIZIN_ADI / "uygulanan.json"
    if f.is_file():
        try:
            u = json.loads(f.read_text(encoding="utf-8", errors="replace"))
            kayit = u.get("kalemler") if isinstance(u, dict) and isinstance(u.get("kalemler"), dict) else {}
        except ValueError:
            kayit = {}
    try:
        from guncelle import yayin_durumu  # K-F: motorla TEK KAYNAK (aynı klasör)
    except Exception:  # noqa: BLE001 — motor içe aktarılamıyorsa ata testi ÖLÇÜLEMEZ
        return None
    # Z136: `%guncelle` klona KENDİ commit'lerini yazar ⇒ yayın etiketi klonun atası olmaz ve `yayin_durumu`
    # "icerildi" diyemez. Klonun ağacı bir yayın etiketinin ağacıyla AYNIYSA (diff-tree boş) o yayın ve
    # öncekilerin içeriği fiilen klondadır ⇒ o kalemler "icerildi" sayılır. Ölçülemezse (etiket yok, git
    # hata) eski davranış sürer (fail-closed). Yalnız en yeni 5 yayına bakılır (açılış süresi).
    # `diff-tree` (porcelain `diff` değil): kullanıcının textconv sürücüsü farklı blob'ları eşit gösteremez.
    # `refs/tags/`: aynı adlı bir dal etiketin yerine geçemez.
    yayin_listesi = veri["yayinlar"]
    agac_esit = -1
    for i in range(len(yayin_listesi) - 1, max(-1, len(yayin_listesi) - 6), -1):
        y = yayin_listesi[i]
        etiket = str(y.get("etiket") or "") if isinstance(y, dict) else ""
        if etiket and _git(AXET_HOME, "diff-tree", "--quiet", f"refs/tags/{etiket}", "HEAD", "--",
                           timeout=8)[0] == 0:
            agac_esit = i
            break
    kalemler = []
    for sira, yayin in enumerate(yayin_listesi):
        if not isinstance(yayin, dict):
            continue
        # Yayın klonda zaten İÇERİLİYORSA (taze klon) motor onu plana hiç almaz ⇒ kalemi
        # "bekliyor" saymak kalıcı sahte bildirim üretir. Çözülemeyen etiket bekleyen sayılır
        # (motorla aynı: içerilip içerilmediği ölçülemez).
        icerildi = sira <= agac_esit or yayin_durumu(lambda *a: _git(AXET_HOME, *a, timeout=8)[0],
                                                     str(yayin.get("etiket") or "")) == "icerildi"
        for k in yayin.get("kalemler") or []:
            if not isinstance(k, dict) or not k.get("id"):
                continue
            kd = kayit.get(k["id"])
            kalemler.append({
                "id": k["id"], "baslik": k.get("baslik", ""),
                # tur=guvenlik ise kritik (scripts/guncelle.py:600 ile AYNI türetme)
                "kritik": bool(k.get("kritik") or k.get("tur") == "guvenlik"),
                "durum": ("icerildi" if icerildi else
                          kd.get("durum") if isinstance(kd, dict) else None),
                "neden": kd.get("neden") if isinstance(kd, dict) else None,
            })
    return kalemler


def template_bolumu(fetch: bool) -> list[str]:
    """TEMPLATE bölümü. Kalem satırı ölçülebiliyorsa commit sayısı satırının YERİNE geçer (Q4);
    ölçülemiyorsa ya da HİÇ kalem tanımlı değilse bugünkü satır AYNEN kalır.

    Üç durum bilinçli olarak AYRIDIR:
      None  ÖLÇÜLEMEDİ (yayinlar.json yok / bozuk / git okuyamadı) → bugünkü satır aynen.
      []    ölçüldü ama HİÇ yayın kalemi tanımlı değil → bugünkü satır aynen (aşağıdaki nota bak).
      [...] kalemler var → kalem satırı commit sayısı satırının YERİNE geçer (Q4).
    """
    not_ = _gunluk_fetch(fetch)
    satirlar = template_durumu(False)          # fetch'i yukarıda GÜNLÜK eşikle biz yaptık
    kalemler = guncelleme_kalemleri()
    if kalemler is None:
        return satirlar
    if not kalemler:
        # ÖLÇÜLDÜ ama hiç yayın kalemi YOK (`"yayinlar": []` — ilk gerçek yayına kadarki hâl).
        # Bu, "kalemler var, hepsi uygulanmış" ile AYNI ŞEY DEĞİLDİR: commit sayısı satırının
        # yerine geçecek bir bilgi yoktur, o yüzden o satır KORUNUR.
        # REGRESYON 2026-09-18 (ölçüldü): bu dal ayrılmadığında klon 5 commit geride olduğu hâlde
        # "template güncel" deniyordu — tek satırlık çıktı sessizce yanlıştı.
        # Kilit: tests/…::test_kalem_tanimli_degilse_commit_geride_satiri_korunur
        return satirlar
    bekleyen = [k for k in kalemler if k["durum"] is None]
    yeni = ([f"template: {len(bekleyen)} güncelleme kalemi bekliyor{not_} -> `%guncelle`"] if bekleyen
            else [f"template güncel{not_} (bekleyen güncelleme kalemi yok)"])
    # Q3: kritik kalemler ayrı liste tutulmaz, aynı kaynaktan türetilir; `atlandi` işaretlense de görünür kalır.
    for k in kalemler:
        if not k["kritik"] or k["durum"] in ("uygulandi", "icerildi"):
            continue
        if k["durum"] == "atlandi" and k.get("neden") == "is-yok":
            continue                           # Z136 = Z58 paritesi: yapılacak iş yoktu ⇒ sessizce karşılanmış
        durum = "atlandı (kritik)" if k["durum"] == "atlandi" else "bekliyor"
        yeni.append(f"WARN kritik güncelleme {durum}: {k['id']} {k['baslik']}".rstrip())
    # commit sayısı satırı düşer, ÖLÇÜLEMEDİ satırları korunur (bilgi kaybı olmasın)
    return yeni + [s for s in satirlar if "ÖLÇÜLEMEDİ" in s or "git reposu değil" in s]


def saglik(proj: Path) -> list[str]:
    import doctor  # aynı klasör
    doctor.results.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        _, sap = doctor.check_global()
        doctor.check_template()
        doctor.check_project(proj, sap)
        # Z101: SAP oturumu requests/dotenv eksikken ilk SAP çağrısında düşer — açılışta görünsün (yalnız WARN taşınır)
        doctor.check_paketler(sap or (proj / "sap-project.json").exists())
    kotu = [f"{s}: {m}" for s, m in doctor.results if s in ("FAIL", "WARN")]
    return kotu or ["doctor statik kontroller: FAIL/WARN yok"]


def sablon_surumu(proj: Path) -> list[str]:
    """PROJE ŞABLONU bölümü — TASARIM §9 tetiği: "proje şablonu eski → %guncelle-proje".

    Ölçüm `new_project.sablon_surumu_durumu`'ndadır; `doctor.py check_sablon_surumu` AYNI
    fonksiyonu çağırır (tek kaynak; iki ayrı ölçüm yazılırsa biri bayatlar). Bu fonksiyon
    yalnız sunum yapar, hiçbir şey YAZMAZ ve ağa ÇIKMAZ.
    """
    import new_project as nprj  # aynı klasör
    durum, mesaj = nprj.sablon_surumu_durumu(proj)
    satirlar = [("⚠ " if durum in ("eski", "kayitsiz", "cozulemedi") else "") + mesaj]
    if durum in ("eski", "kayitsiz", "cozulemedi"):
        satirlar.append("her proje AYRI onaylanır — toplu tarama yok (Q1)")
    return satirlar


def son_kayit(notes: Path) -> list[str]:
    if not notes.is_file():
        return ["SESSION_NOTES.md yok"]
    m = re.search(r"^### .+?(?=^### |\Z)", _yorumsuz(notes.read_text(encoding="utf-8", errors="replace")), re.S | re.M)
    if not m:
        return ["SESSION_NOTES: kayıt yok"]
    satirlar = [s.rstrip() for s in m.group(0).strip().splitlines() if s.strip()]
    return ["SESSION_NOTES son kayıt:"] + ["  " + s for s in satirlar[:AZAMI_MADDE]] + (["  …"] if len(satirlar) > AZAMI_MADDE else [])


# SAP paket adı: müşteri adı alanı Z/Y (new_package.AD ile aynı) ya da /ADALANI/AD; uzunluk ayrıca en fazla 30.
PAKET_ADI = re.compile(r"[ZY][A-Z0-9_]{1,29}|/[A-Z0-9_]+/[A-Z0-9_]+")


def aktif_paket(proj: Path) -> list[str]:
    if not (proj / "sap-project.json").is_file():
        return []
    import new_package as npk  # aynı klasör
    root, err = npk.source_root(proj)
    if err:
        return [f"paket: {err}"]
    paketler = npk.paketler(root)
    agents = proj / "AGENTS.md"
    ad = deger = None
    if agents.is_file():
        # Değer aynı satırdan, ilk " · " / " (" öncesine kadar okunur; ilk sözcüğü SAP paket adı biçimine uymalı.
        # Büyük harfe çevrilmez: "yok" → "YOK" (Y + 2 karakter, biçimce geçerli) olurdu; SAP paket adları büyük harftir.
        m = re.search(r"aktif paket:[ \t]*([^·(\r\n]*)", agents.read_text(encoding="utf-8", errors="replace"), re.I)
        if m and m.group(1).strip():
            deger = m.group(1).strip()
            aday = deger.split()[0].strip("`")
            if len(aday) <= 30 and PAKET_ADI.fullmatch(aday):
                ad = aday
    if not ad:
        adlar = ", ".join(p.name for _, p in paketler[:6]) + (" …" if len(paketler) > 6 else "")
        liste = f"{len(paketler)} paket" + (f": {adlar}" if paketler else "")
        if deger and not deger.startswith(("<", "—", "-")):  # yer tutucu / yeni_proje.AKTIF_PAKET_YOK = yazılmamış
            return [f"aktif paket ÖLÇÜLEMEDİ: AGENTS.md değeri {deger!r} geçerli bir SAP paket adı değil "
                    f"(Z/Y ile başlayan ya da /ADALANI/AD) → paket yok sayıldı · {liste}"]
        return [f"aktif paket AGENTS.md'de yazılı değil · {liste}"]
    bulunan = [p for _, p in paketler if p.name == ad]
    if not bulunan:
        return [f"aktif paket {ad}: {root.name}/ altında klasörü yok → new_package.py"]
    return [f"aktif paket: {ad}"] + son_kayit(bulunan[0] / "SESSION_NOTES.md")


def _maddeler(text: str, baslik: str) -> list[str]:
    m = re.search(rf"^## {re.escape(baslik)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return []
    return [s.strip() for s in m.group(1).splitlines()
            if s.strip().startswith(("- ", "* ")) and not re.search(r"^[-*]\s*<", s.strip())]


# Kova etiketi (şablon `project_is-listesi.md`): başkasını bekleyen aktif kalem `durum: bekliyor (<kim>)` taşır.
# Etiketsiz kalem için özet hüküm vermez (sınıflamayı `%basla` metni okuyarak yapar) — etiket yoksa çıktı eskisiyle aynı.
# `kim` parantez ve iki nokta içermez (`[^():]`): iç içe parantezli `bekliyor (müşteri (Ali): onay)` etiket SAYILMAZ
# (yarım `müşteri (Ali` adı üretmesin diye); şablon kim alanında parantezi yasaklar.
BEKLIYOR_RE = re.compile(r"durum:\s*bekliyor\s*\(\s*([^():]*?)\s*[:)]", re.I)


def is_listesi(proj: Path) -> list[str]:
    f = proj / IS_LISTESI
    if not f.is_file():
        return [f"{IS_LISTESI.as_posix()} yok → new_project.py (var olan dosyaları ezmez)"]
    t = _yorumsuz(f.read_text(encoding="utf-8", errors="replace"))
    out = []
    for baslik in ("Aktif işler", "Ertelenmiş tetikler"):
        maddeler = _maddeler(t, baslik)
        bas = f"{baslik}: {len(maddeler)}"
        if baslik == "Aktif işler":
            # `bekliyor (kullanıcı: test sonucu)` → kim = "kullanıcı" (iki noktadan sonrası ne beklendiği)
            kimler = [m.group(1) or "?" for m in (BEKLIYOR_RE.search(s) for s in maddeler) if m]
            if kimler:
                bas += (f" (`bekliyor` etiketli {len(kimler)}: " + _liste(sorted(set(kimler)))
                        + f" · etiketsiz {len(maddeler) - len(kimler)})")
        out.append(bas)
        out += ["  " + s for s in maddeler[:AZAMI_MADDE]] + (["  …"] if len(maddeler) > AZAMI_MADDE else [])
    return out


def devir_notlari(proj: Path) -> list[str]:
    notlar = sorted((proj / ".axet-code" / "memory").glob("project_devir-*.md"))
    out = []
    for n in notlar:
        m = re.search(r"^description:\s*(.+)$", n.read_text(encoding="utf-8", errors="replace"), re.M)
        out.append(f"{n.name} — {m.group(1).strip() if m else '(açıklama yok)'}")
    return out or ["yok"]


def agents_acik_isler(proj: Path) -> list[str]:
    f = proj / "AGENTS.md"
    if not f.is_file():
        return []
    return _maddeler(_yorumsuz(f.read_text(encoding="utf-8", errors="replace")), "Açık işler")


def _sap_degeri(veri: dict, anahtar: str) -> str:
    v = veri.get(anahtar)
    return v.strip() if isinstance(v, str) and v.strip() and not v.strip().startswith("<") else "YOK"


def sap_profili(proj: Path) -> list[str]:
    """SAP bölümü — Claude Code açılışındaki "yasaklar aktif + profil" satırlarının karşılığı (Z105 katman 3).
    Yasakların TAM metni burada DEĞİLDİR (tek kaynak: AGENTS.md damgası + global core/sap); bu yalnız hatırlatmadır."""
    f = proj / "sap-project.json"
    if not f.is_file():
        return []
    try:
        veri = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"sap-project.json okunamadı ({type(exc).__name__}) → profil ve master_language ÖLÇÜLEMEDİ"]
    if not isinstance(veri, dict):
        return [f"sap-project.json kökü nesne değil ({type(veri).__name__}) → profil ve master_language ÖLÇÜLEMEDİ"]
    ml = _sap_degeri(veri, "master_language")
    out = [f"profil: {_sap_degeri(veri, 'sap_profile')}/{_sap_degeri(veri, 'release')} · "
           f"cleancore: {_sap_degeri(veri, 'cleancore_policy')} · master_language: {ml}",
           "⛔ SAP KESİN YASAKLAR geçerli: A standart obje yaratma/değiştirme/silme yok (append/DTEL adını önermezsin) · "
           "B standart tablo verisine doğrudan yazma yok (released API/EML → BAPI → RFC → BDC → manuel) · C transport/paket yaratma, "
           f"release, kilit silme yok · D Z obje: dil = master_language ({ml}), 4 etiket tam, aktivasyon öncesi "
           "sistemden oku. Tam metin: AGENTS.md damgası."]
    if ml == "YOK":
        out.append("⚠ master_language doldurulmamış → Z obje yazma (yasak D); sap-project.json'ı kullanıcıyla doldur")
    return out


def hatirlatmalar() -> list[str]:
    """Claude Code açılışındaki kalıcı hatırlatmaların aXet karşılığı (Z105 katman 3). Kurallar çekirdektedir;
    bunlar yalnız işaret eder (çekirdek yüklenmemişse bile görünsün diye)."""
    return ["alt ajan (`agent`) bu dosyayı, çekirdeği ve AGENTS.md'yi GÖRMEZ → brifing tek başına yetmeli (çekirdek §7)",
            "geri alınamaz ya da dışa dönük iş (silme, push, merge, SAP yazma) → önce açık onay (çekirdek §3)",
            "çok adımlı işe başlarken `%recall` · kalıcı ders `%remember` · gün sonu `%gun-sonu` (bu brief'i de yeniler)"]


def brief_metni(zaman: datetime, govde: list[str]) -> str:
    """`.axet-code/acilis-brief.md` içeriği: yönerge başlığı + özet gövdesi (Z105).

    Kanarya biçimi (ve içindeki çekirdek kimliği) BİLEREK yazılmaz: kimlik bu dosyadan okunursa kanarya çekirdeğin
    yüklenmediğini artık gösteremez. Gövdedeki kimlik etiketleri ve template kimlik değerleri de bozulur
    (`_KIMLIK_ETIKETI`, `_KIMLIK_DEGERI`)."""
    damga = f"{zaman:%Y-%m-%d %H:%M}"
    ust = [
        f"# AÇILIŞ BRIEF'İ — aXet · üretim: {damga}",
        "",
        "> `session_brief.py` üretti; proje `.axet-code.json` bu dosyayı HER oturumda bağlama koyar (git'e girmez).",
        "> Kullanıcının ilk mesajı ne olursa olsun (soru, emir, dosya yolu ya da `%skill`) İLK yanıtın şöyle başlar:",
        "> 1. Çekirdek §0'daki kanarya satırı. Kimlikleri yalnız bağlamındaki kimlik satırlarından doldur; bu dosya kimlik",
        ">    kaynağı DEĞİLDİR. Çekirdeği bağlamında göremiyorsan `[ÇEKİRDEK YOK]` yaz.",
        f"> 2. `Açılış brief'i: {damga}` ve özetten en fazla 5 satır (önce ⚠/FAIL/WARN, sonra aktif iş). Bu oturumda",
        ">    `session_brief.py`'yi çalıştırdıysan bu 5 satırı onun taze çıktısından al (bu dosya da yenilenir); ayrıca",
        ">    aşağıdakini tekrar aktarma. Çalıştırmadıysan aşağıdan al; üretim tarihi bugünün tarihi değilse satırın",
        ">    sonuna `— BAYAT` ekle ve yenilemeyi öner.",
        "> Sonra kullanıcının isteğine geç (`%skill` ise o skill'e).",
        "",
    ]
    govde = [_KIMLIK_DEGERI.sub(r"AXET·\1-", _KIMLIK_ETIKETI.sub(r"\1 (etiket) ", s)) for s in govde]
    while govde and not govde[0].strip():
        govde = govde[1:]
    metin = "\n".join(ust + govde) + "\n"
    ham = metin.encode("utf-8")
    if len(ham) > BRIEF_AZAMI_BAYT:
        kesik = ham[:BRIEF_AZAMI_BAYT].decode("utf-8", errors="ignore").rsplit("\n", 1)[0]
        metin = (kesik + f"\n\n… KESİLDİ: brief {len(ham)} bayt > {BRIEF_AZAMI_BAYT} bayt sınırı — tamamı için "
                 "`session_brief.py`'yi çalıştır.\n")
    return metin


def brief_yaz(proj: Path, metin: str) -> str:
    """Brief'i atomik yazar (geçici dosya + replace: yarıda kalan yazım eski brief'i bozmaz). Sonucu tek satırla döner.
    `.axet-code/` yoksa YAZMAZ: klasörü kurmak new_project'in işidir (rastgele dizinde iz bırakılmasın)."""
    hedef = proj / BRIEF_DOSYASI
    if not hedef.parent.is_dir():
        return f"açılış brief'i YAZILMADI: {BRIEF_DOSYASI.parent.as_posix()}/ yok (proje new_project.py ile kurulmamış)"
    # Geçici ad SÜREÇE ÖZGÜ (bug gate LOW-1, ölçüldü: sabit adla iki eşzamanlı süreç birbirinin geçici dosyasını
    # taşıyıp "yazıldı" dediği hâlde brief'i yok edebiliyordu). Aynı dizinde kalır ki replace atomik olsun.
    gecici = hedef.with_name(f"{hedef.name}.{os.getpid()}.yaziliyor")
    try:
        gecici.write_text(metin, encoding="utf-8", newline="\n")
        os.replace(gecici, hedef)
    except OSError as exc:
        with contextlib.suppress(OSError):
            gecici.unlink()
        return (f"açılış brief'i YAZILAMADI ({type(exc).__name__}: {exc}) → bağlamdaki brief ESKİ kalır; "
                "üretim saatine bak")
    return f"açılış brief'i yazıldı: {BRIEF_DOSYASI.as_posix()} ({len(metin.encode('utf-8'))} bayt)"


KAPSAM = ("KAPSAM — bakılmayanlar: SAP bağlantısı · bağlamın fiilen yüklendiği (doctor.py --live) · "
          "uzak depodaki değişiklikler (fetch yapılmadıysa) · iş listesi maddelerinin güncelliği · "
          "remote varken push'lu dalın main'e girdiği (squash birleştirmede git göremez) · "
          "brief dosyasının bu oturumun bağlamına girdiği (yalnız bir SONRAKİ oturumda bağlamdadır; "
          "config'te olup olmadığını doctor.py ölçer)")


def main() -> int:
    ap = argparse.ArgumentParser(description="aXet oturum açılış özeti (yalnız .axet-code/acilis-brief.md yazar)")
    ap.add_argument("--project-dir", default=".", help="proje kökü (varsayılan: bulunulan dizin)")
    ap.add_argument("--no-fetch", action="store_true", help="template için git fetch yapma")
    args = ap.parse_args()
    proj = Path(args.project_dir).resolve()
    template_ici = proj == AXET_HOME or AXET_HOME in proj.parents

    bolumler = [("DURUM ÇAPASI (git)", lambda: durum_capasi(proj)),
                ("TEMPLATE", lambda: template_bolumu(not args.no_fetch)),
                ("SAĞLIK", lambda: saglik(proj))]
    if not template_ici:
        bolumler.insert(1, ("ÖNCEKİ GÜN SONU", lambda: onceki_gun_sonu(proj)))
        bolumler += [("SAP", lambda: sap_profili(proj)),
                     ("PAKET", lambda: aktif_paket(proj)),
                     ("İŞ LİSTESİ", lambda: is_listesi(proj)),
                     ("DEVİR NOTLARI", lambda: devir_notlari(proj)),
                     ("AGENTS.md AÇIK İŞLER", lambda: agents_acik_isler(proj))]
        # P5 tetiği (TASARIM §9) — ayrı bölüm, ayrı fonksiyon (paylaşılan dosya: satır serpiştirme yok)
        bolumler.append(("PROJE ŞABLONU", lambda: sablon_surumu(proj)))
        bolumler.append(("HATIRLATMALAR", hatirlatmalar))

    zaman = datetime.now()
    govde: list[str] = []
    for ad, fn in bolumler:
        try:
            satirlar = fn()
        except Exception as exc:  # noqa: BLE001 — bir bölüm düşerse diğerleri yine basılır
            satirlar = [f"ÖLÇÜLEMEDİ ({type(exc).__name__}: {exc})"]
        if satirlar:
            govde += ["", f"{ad}:"] + [f"  {s}" for s in satirlar]
    govde += ["", KAPSAM]

    print(f"[OTURUM ÖZETİ — session_brief.py · {zaman:%Y-%m-%d %H:%M} · {proj}]")
    for s in govde:
        print(s)
    if not template_ici:
        print("\n" + brief_yaz(proj, brief_metni(zaman, govde)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

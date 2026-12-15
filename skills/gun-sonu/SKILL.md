---
name: gun-sonu
description: >
  Use at the end of a working day, or when stopping mid-task, so the next session can resume from
  files instead of memory: writes a checkpoint, updates the package SESSION_NOTES, the project work
  list and the handoff note, commits the work in progress on a branch and pushes it (no push when the
  repo has no remote), and ends with a closing table. Triggers:
  "gün sonu", "gün sonu yap", "günü kapat", "iş listelerini güncelle", "bugünlük bu kadar",
  "yarın devam ederiz", "çıkıyorum", "end of day".
  Do not use for a topic switch inside a running session (use handoff) or for publishing a finished
  change with a pull request (use commit-pr).
---

# Gün sonu — kaldığın yeri dosyaya yaz, commit et, push et

> Süreklilik modelin belleğinde değil dosyalardadır. Yarın yeni oturum `session_brief.py` ile bu dosyaları okur;
> buraya yazılmayan şey kaybolur.
> **Bu bir prosedürdür:** "gün sonu yap" kadar kısa bir istemde de adımlar bu sırayla ve eksiksiz yürür; ek talimat
> bekleme. Gereksiz bir adım atlanmaz, kapanış tablosuna `gerekmedi — <neden>` diye yazılır. Her adım kanıt bırakır
> (komut + sonuç satırı ya da dosya + başlık); "yaptım" cümlesi kanıt değildir. Yarınki `%basla` bu kapanışın
> izini ölçer (push'suz dal, birleşmemiş dal, iş listesinin son commit günü).

## When to use this skill
- Kullanıcı gün sonu / ara verme / "yarın devam" dedi.
- Uzun bir iş yarım bırakılacak (bağlam dolmak üzere, oturum kapanacak).
- **Kullanma:** oturum içinde konu değişimi → `%handoff`; bitmiş işi PR ile yayınlama → `%commit-pr`.

## How to use this skill
1. **Durumu gör:** proje kökünde, `AGENTS.md` "Oturum" bölümündeki komutun sonuna yalnız ` --no-fetch` ekleyerek:
   `python "<AXET_HOME>/scripts/session_brief.py" --no-fetch`. Başka ek, zincir (`&&`, `;`) ya da önüne `cd` koyma —
   bu birebir biçim izinlidir, başkası onay sorar. Ardından ayrı komutlarla `git status` ve `git diff --stat`.
2. **Checkpoint:** biten (dosya yolları + doğrulama komutu ve sonucu) · yarım kalan (dosya/adım, neden durdu) ·
   yarın ilk somut adım · açık sorular. Doğrulanmamışı `DOĞRULANMADI` yaz. Sonucu beklenen bir alt görev varsa
   sonucunu al ya da "yarım" yaz.
   Bugün bir kural, denetim, regex, `.rules.md` ya da izin değiştiyse checkpoint'e NE OLDUĞUYLA yaz:
   "kural değişikliği: <dosya> <eski → yeni> · kullanıcı onayı: var/yok". "Hata düzeltildi" diye nötrleştirme.
3. **Paket `SESSION_NOTES.md`** (SAP projesinde bir pakette çalışıldıysa): `## Kayıtlar` altına **en üste** yeni kayıt —
   Yapıldı (SAP objesi: push / aktivasyon / sistemden okuma doğrulaması) · Sıradaki · Bloklayanlar · Yeni ders.
4. **İş listesi** `.axet-code/memory/project_is-listesi.md`:
   - Aktif maddeyi güncelle: `- <iş> — durum: <…> · sonraki adım: <…> · ayrıntı: <dosya>`. Kalem başkasının dönüşünü
     bekliyorsa durumu `bekliyor (<kim>: <ne>)` yaz (ör. `bekliyor (kullanıcı: test sonucu)`); `%basla` onu "Bekleyen"
     kovasına koyar. Dönüş gelince etiketi kaldır.
   - Bugün kapanan maddeyi `## Arşiv`e tarihle taşı; `## Aktif işler`de bırakma.
   - Tetiğe bağlı ertelenen işi `## Ertelenmiş tetikler`e yaz: `- <tetik> → <iş> (kaynak, tarih)`.
   - **Ertelenmiş tetikleri süpür:** bugün dokunulan paket/konunun `## Ertelenmiş tetikler` kalemlerini tara; bugün
     kapanan, iptal kararı verilen ya da başka bir işe katılan kalemi kaynağıyla (commit/PR · karar cümlesi · katıldığı
     iş) `## Arşiv`e taşı. Canlı bölümde yalnız açık kalem kalır; kapananı gövdesiyle bırakırsan liste şişer, taranamaz olur.
   - Aynı madde başka yerde açık kalmasın: `AGENTS.md` "Açık işler" yalnız bu dosyaya işaret eder.
   - **Kalem başına karar** (bugün dokunulan, konuşmada geçen ya da bugünkü commit'lerde adı geçen her kalem):
     `KAPANDI` (kaynak: ölçüm satırı — komut + sonuç; commit/PR numarası tek başına kanıt değildir) · `İPTAL` (kim, ne
     dedi) · `KATILDI` (katıldığı iş) · `AÇIK — güncellendi` (yeni durum) · `dokunulmadı`.
   - **Çıktı — önce → sonra tablosu** (kapanış raporuna girer): `| Kalem | Önce | Sonra | Kanıt |`. Değişiklik
     yoksa: `değişiklik yok — <N> kalem incelendi`.
5. **Devir notu:** iş birden çok oturum sürecekse `%handoff` (aynı konuda not varsa güncelle). İş bittiyse notunu sil.
6. **Ders:** gün içinde kalıcı bir ders, karar ya da kullanıcı düzeltmesi çıktıysa `%remember`.
7. **WIP commit:**
   - `git diff` oku: kimlik bilgisi, `.conn*`, `.env`, geçici dosya, alakasız değişiklik girmeyecek.
   - **Geçici dosyalar:** `git status`'ta geçici dosya (ekran görüntüsü, deneme çıktısı, `*.log`) görünüyorsa commit'e
     alma; gitignore'lu `.tmp/`'ye taşınmasını öner (ekip dersi "geçici dosyalar .tmp/'ye").
   - **`.tmp/` temizliği** (proje kökünde): `python "<AXET_HOME>/scripts/gecici_temizlik.py"` — salt okur listeler
     (yalnız `.tmp/`'nin doğrudan alt girdileri; 7 günden eski, araç durumu olmayan, iş listesinde ya da devir notunda
     anılmayan) ve plan yazar. `ADAY: 0` ise geç. Aday varsa kullanıcıya şunları göster: silme alanı satırı · aday
     sayısı · toplam boyut · aday satırları · korunanlar ve nedeni · kırılacak referanslar. Sonra sor — `ask_user`:
     `Sil` · `Bırak`; "kırılacak referans" satırı yoksa önerin `Sil`, varsa `Bırak`. **Yalnız cevap `Sil` ise** aynı
     turda `python "<AXET_HOME>/scripts/gecici_temizlik.py" --sil` — komut TAM bu biçimde: `--sil` tırnaksız,
     betikten sonra TEK boşlukla, ilk argüman (araç başka konumu reddeder; tırnaklı `--sil`, çift boşluk ya da sekme
     onay kuralına uymaz ama araç bunu göremez). Cevap `Bırak` ya da cevap yoksa silme yok. Elle `rm`/`Remove-Item`
     yok; silme komutunu kullanıcıya hazır komut olarak da verme. Araç `[RED]` derse çıktıyı aynen bildir, dolanma.
   - Bozuk/yarım yazılmış dosyayı commit etme; checkpoint'e "commit edilmedi: <dosya>, <neden>" yaz.
   - `main` ya da `master` üzerindeysen önce `git switch -c wip/<YYYY-AA-GG>-<kisa-konu>` (değişiklikler yeni dalda kalır).
   - **Başka günün `wip/` dalındaysan** (dal adındaki tarih bugün değil): iş listesinde bugünkü işin maddesi `dal: <bu dal>`
     diyorsa aynı dalda devam et. Demiyorsa sessizce commit etme; dal adını ve `main`'e göre ileri/geri sayısını göster
     (`%commit-pr` adım 4) ve sor — `ask_user`: `Yeni dal aç (önerilen)` · `Bu dala commit et` · `İptal`. Yeni dal:
     `git fetch origin` → `git switch -c wip/<YYYY-AA-GG>-<kisa-konu> origin/main` (yerel repo: `main`); commit'lenmemiş değişiklikler taşınır,
     `switch` çakışma derse DUR. Cevap gelmezse commit yok: checkpoint'e "commit edilmedi: dal kararı bekliyor (<dal>)" yaz.
   - Dosyaları adıyla ekle (`git add <dosyalar>`; listeyi kullanıcıya göster) →
     `git commit -m "wip: <konu> — gün sonu <YYYY-AA-GG>"`.
8. **Push:** kullanıcının "gün sonu" demesi **bu projenin bu dalını** push etme talebidir:
   `git push -u origin <dal>`. `--force` yok. Push reddedilirse DUR, çıktıyı aynen bildir.
   Kullanıcı "gün sonu" demeden bu skill'e girdiysen push'u sor (`ask_user`: `Push et` · `İptal`).
   - **Remote yoksa** (`git remote` çıktısı boş = yerel repo): push adımı YOKTUR; bu hata değildir, DURMA. Kendiliğinden remote tanımlama.
     Raporda yaz: "push yok (remote yok) — iş yalnız bu makinede, yedeği yok". Dal açık kalır: iş listesindeki aktif
     maddeye `dal: <dal> (main'e birleşmedi)` ekle. Dalı `main`'e birleştirme gün sonunun parçası DEĞİLDİR ("gün sonu"
     birleştirme onayı sayılmaz); kullanıcı isterse `%commit-pr` adım 9 (yerel birleştirme), ayrı açık onayla.
   - **Push ≠ main'e girdi.** Remote varken de dal push'lanınca iş `main`'de değildir: PR açılıp birleşmedikçe yarınki
     güncelleme ve açılış "dal main değil" görür. İş listesindeki aktif maddeye `dal: <dal> (main'e girmedi — PR yok |
     PR #<n> açık)` yaz ve raporda söyle. Bitmiş iş için `%commit-pr` öner (ayrı onay). İncelemesi koşmamış ya da
     BLOCKER'ı açık iş PR'a/main'e alınmaz — gün kapansın diye kapı atlanmaz; dal açık kalır, durumu iş listesine yazılır.
   - Template reposunda (ekip `memory/` dersleri) değişiklik varsa o **ayrı depodur**: onayı oraya taşıma, ayrıca sor.
9. **Doğrula:** `git status` (temiz ya da bilinçli bırakılanlar listeli) · `git log -1 --oneline` · push çıktısı (remote yoksa "push yok") ·
   adım 1'deki `session_brief.py" --no-fetch` komutu (aynı biçimle) son hâli. Bu koşu açılış brief'ini (`.axet-code/acilis-brief.md`) de yeniler: yarınki oturum
   özeti çalıştırmasa bile bugünün son hâlini bağlamında görür. Çıktının son satırı "açılış brief'i yazıldı" değilse raporda yaz.
10. **Rapor + kapanış tablosu:** commit ve dal · push sonucu · güncellenen dosyalar · iş listesi önce → sonra tablosu
    (adım 4) · yarın ilk adım. Son bölüm kapanış tablosudur:

    | # | Adım | Durum | Kanıt |
    |---|---|---|---|
    | 1 | Durum | ✓ | `session_brief.py --no-fetch` + `git status` |
    | 2 | Checkpoint | ✓ | … |
    | 3 | SESSION_NOTES | ✓ / gerekmedi — <neden> | `<paket>/SESSION_NOTES.md` — `### <başlık>` |
    | 4 | İş listesi | ✓ | N kapandı · M yeni · K güncellendi |
    | 5 | Devir notu | ✓ / gerekmedi — <neden> | … |
    | 6 | Ders | ✓ / gerekmedi — <neden> | … |
    | 7a | Geçici `.tmp/` | ✓ N silindi / gerekmedi — aday yok / bırakıldı | `gecici_temizlik.py` `ADAY:` / `SİLİNEN:` satırı |
    | 7 | WIP commit | ✓ / ✗ | `git log -1 --oneline` |
    | 8 | Push | ✓ / push yok (remote yok) / ✗ | push çıktısı |
    | 9 | Doğrula | ✓ | `git status` · brief satırı |

    Durum yalnız `✓` · `✗` · `gerekmedi — <neden>` · `ÖLÇÜLEMEDİ` olur. `✗` olan her satırın nedeni yazılır; `✗`
    varken "gün kapandı" deme. Altına **açık kalanlar** (dal, inceleme bekleyen iş, kullanıcı kararı) ve **yarın ilk
    iş** (tek satır). "Yeni oturumda `%basla` bunları gösterecek; 'devam' demen yeter." de.

## Rules
- Push onayı yalnız bu projenin çalışma dalı içindir; merge, PR, template reposu push'u ayrı onaydır.
- Kimlik bilgisi commit edilmez; şüphede dur ve sor.
- Checkpoint'te sayıları birimi ve kaynağıyla yaz; kullanıcının cevaplarını özetleme, aynen aktar.
- Açık madde tek yerde yaşar (iş listesi); kapanan madde aynı turda arşive taşınır.

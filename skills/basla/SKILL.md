---
name: basla
description: >
  aXet oturumunu açar: oturum özetini (session_brief.py) taze çalıştırır, kimlik satırını yazar, önceki gün sonunun
  bıraktığı eksikleri, aktif paketin son durumunu ve açık işleri üç kovada (bizde · bekleyen · tetik) raporlar,
  bir sonraki adımı önerir ve kullanıcı seçene kadar durur. Her yeni aXet oturumunun ilk mesajı olarak kullanıcı
  %basla yazar. Kullanıcı "başla", "oturumu aç", "açılış özeti", "neredeyiz", "nerede kaldık" ya da "en son ne
  yaptık" derse de çalıştır (oturumun ortasında da); bir öneriyi onaylayan "tamam, başla" bu skill'i ÇAĞIRMAZ.
---

# basla — oturum açılışı: "nerede kaldık"

> Oturum açılışı otomatik tetiklenmez (aXet'te hook yok; model ilk mesajın türüne göre açılışı atlayabiliyor —
> ölçüldü). Açılışın tek güvenilir yolu kullanıcının her yeni oturumu `%basla` ile açmasıdır.
> **Bu bir prosedürdür:** adımlar istemin kısalığına göre atlanmaz. Gereksiz bir adımı kapanış tablosuna
> `gerekmedi — <neden>` diye yazarsın; sessizce geçmezsin.
> Açılış **salt okur:** hiçbir işi başlatmaz, hiçbir dosyayı değiştirmez (özetin kendi brief dosyası hariç).

## How to use this skill
1. **Özeti çalıştır:** proje `AGENTS.md` "Oturum" bölümündeki `session_brief.py` komutu. Bölüm yoksa
   `<AXET_HOME>/scripts/session_brief.py`; `<AXET_HOME>` = bu skill klasörünün iki üstü
   (`<AXET_HOME>/skills/basla/SKILL.md`) — yolu buradan türet, varsayma.
   Komutu AYNEN çalıştır: ek argüman ya da zincir (`&&`, `;`) ekleme — birebir biçim izinlidir, başkası onay sorar.
   Bulunulan dizin proje kökü değilse komuta `--project-dir "<proje kökü>"` ekle; bu biçim onay sorar (yol
   değişken olduğu için birebir izin kuralına yazılamaz). Komut özeti `.axet-code/acilis-brief.md`'ye de yazar.
   Çalışmazsa hatayı aynen göster; özeti tahminle üretme. O durumda bağlamdaki "AÇILIŞ BRIEF'İ" bloğunu üretim
   saatiyle aktar; tarihi bugün değilse `— BAYAT` yaz.
2. **Önceki gün sonu tamam mı:** özetin `ÖNCEKİ GÜN SONU` bölümündeki `⚠` satırları (push'suz dal/commit, ana dala
   birleşmemiş dal, ayrık HEAD, hiç commit'lenmemiş iş listesi) ve `SAĞLIK` bölümündeki FAIL'ler raporun İLK
   maddesidir; iş seçiminden önce kapatılmasını öner. `bilgi:` ile başlayan satır (ör. iş listesinin son
   commit günü) ilk madde değildir; gerekiyorsa "Nerede kaldık" içinde an. "main dışı push'lu dal" satırı hüküm
   değildir (main'e girdiği ölçülmedi): PR durumunu sormadan "birleşmedi" deme.
3. **Aktif paket ve son durum:** özetin `PAKET` bölümü (paketin `SESSION_NOTES.md` son kaydı) ve varsa devir notu
   (`DEVİR NOTLARI`). Devir notunun ayrıntısı gerekiyorsa dosyayı `view` ile oku.
4. **Açık işleri üç kovaya ayır** — kaynak: `İŞ LİSTESİ` ve `AGENTS.md AÇIK İŞLER` bölümleri + devir notları.
   Önce etikete bak: `durum: bekliyor (<kim>…)` taşıyan aktif kalem **Bekleyen** (Durum sütununa `<kim>` yaz),
   `Ertelenmiş tetikler` kalemi **Tetik**. Etiketsiz aktif kalemi durum metnini okuyup sen sınıflarsın; emin
   olmadığını "Bizde" bırak ve öyle yaz. Özet `bekliyor` etiketli sayıyı verip 8 maddeden sonra kesiyorsa
   (`…`) kovaları iş listesi dosyasının tamamından kur.
   | Kova | Anlamı |
   |---|---|
   | Bizde | sırası gelmiş, bizim yapacağımız iş |
   | Bekleyen | kullanıcı/müşteri dönüşü bekleyen: test sonucu, onay, bilgi |
   | Tetik | bir olay olmadan başlanamayan (`Ertelenmiş tetikler`: sürüm, başka iş, tarih) |
5. **Raporu yaz — bu adım koşulsuzdur;** rapordan önce ne yazılacağı çekirdek §0/§8'in koşuluna bağlıdır.
   Bu konuşmada henüz kimlik satırı yazmadıysan (önceki mesajlarına bak; "ilk yanıt mı" diye yorumlama) bu yanıt
   §0/§8 açılışının KENDİSİDİR: ilk satır kimlik satırı (değerleri yalnız bağlamında gördüğün kimliklerden doldur,
   göremediğine `YOK` yaz), ardından adım 1'in taze özetinden en fazla 5 satır, sonra bu rapor; bağlamdaki eski
   brief'i ayrıca aktarma. Kimlik satırını bu konuşmada daha önce yazdıysan (oturum ortasında çağrı) brief taze
   koşulur, rapor ondan kurulur, kimlik satırı ve brief özeti yazılmaz. Biçim:

   ```
   Açılış brief'i: <üretim saati>
   ⚠ Önce kapatılması gereken: <2. adımın bulguları; yoksa bu satır yok>
   Nerede kaldık: <2-3 satır: son yapılan iş + durumu (kaynak: SESSION_NOTES son kayıt / devir notu)>

   | Kova | Kalem | Durum | Kaynak |
   |---|---|---|---|
   | Bizde | … | … | iş listesi / devir notu |
   | Bekleyen | … | … | … |
   | Tetik | … | … | … |

   Template: <güncel | N kalem bekliyor → %guncelle> · proje şablonu: <güncel | eski → %guncelle-proje>
   Önerim: <tek adım + neden>. Hangisiyle başlayalım?
   ```
   Kova boşsa satırına `yok` yaz; hiç açık iş yoksa tablo yerine tek satır: `Açık iş yok`.
6. **Kapanış tablosu (kısa)** — raporun altına: adım 1–4 her biri `✓` / `✗` / `ÖLÇÜLEMEDİ` / `gerekmedi — <neden>` +
   kanıt (özetin bölüm adı ya da okunan dosya). Sonra **dur**: kullanıcı seçmeden işe başlama. Önerin öneridir, onay değildir.

## Kurallar
- Kimlik satırı ve brief özeti konuşmada bir kez yazılır (adım 5); sonraki mesajlarda — skill yeniden çağrılsa
  da — tekrar yazılmaz. Yeniden çağrıda değişen tek şey özetin taze koşup raporun ondan kurulmasıdır.
- Özet FAIL gösteriyorsa (ör. doctor) onu ilk satırlarda söyle; iş seçiminden önce çözülmesini öner.
- Özet "template eski" diyorsa `%guncelle`, "proje şablonu eski" diyorsa `%guncelle-proje` öner; kendiliğinden çalıştırma.
- Özetin göstermediği kalem (8 maddeden sonra `…`) gerekiyorsa iş listesi dosyasını oku; görmediğin kalemi tahminle doldurma.
- Aktif paketi değiştirmek bu skill'in işi değildir: `AGENTS.md` davranış yüzeyidir, kullanıcı ayrıca ister.

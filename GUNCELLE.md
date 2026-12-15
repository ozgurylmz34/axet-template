# GUNCELLE.md — `%guncelle` akışı (aXet ajanı bunu izler)

> Bu belge **talimattır**: `%guncelle` çalışırken ajan bu dosyayı template klonunun doğrulanmış
> `origin`'inden okur ve adımları sırayla uygular. Çekirdek kuralları, kesin yasakları ve izin
> kurallarını **gevşetemez**; çelişki görürsen DUR ve kullanıcıya bildir.

**Ne yapar:** merkezi klonu (`%USERPROFILE%\axet`) yeni template yayınına **seçmeli** olarak
günceller. Senin değiştirdiğin dosyalar izinsiz ezilmez, her adım ölçülür, her şey geri alınabilir.
**Ne yapmaz:** projelerini güncellemez (o `%guncelle-proje`), SAP'ye dokunmaz, hiçbir şeyi push
etmez, hiçbir şeyi zorla (`--force`) yapmaz.
**Yeri:** kurulum 3 adımdır — ① `aXet-Kur.cmd` (ilk kurulum, çift tık) ② `%guncelle` (bu akış; güncellemenin
TEK yolu) ③ `%yeni-proje` / `%guncelle-proje` → proje klasöründeki `KURULUMU-TAMAMLA`'ya çift tık. `kur.cmd`
yalnız sorun gidermededir (`docs/onboarding.md` §5): kullanıcıya güncelleme yolu olarak onu önerme. Her güncelleme
SAP Python paketlerini de denetler (17. adım; klon güncel olsa da).
**Klonda İKİ commit atar** (yerel kalır, push edilmez): ① `hazirla` adımı, güncelleme öncesi
izlenen değişikliklerini `guncelle: yerel anlık <tarih>` commit'ine alır — geri dönüş noktan budur;
② `kapanis` adımı uygulanan kalemleri `guncelle: <yayın> kalemler <id…>` commit'ine yazar.
Kullanıcıya bunu BAŞTAN söyle: klonun git geçmişinde bu iki commit görünecek.
**Yapılacak iş yoksa** (klon güncel: bekleyen yayın kalemi yok ya da bekleyen kalemlerin hiçbiri dosya
değişikliği gerektirmiyor) hiçbir commit ve etiket atılmaz: `onkontrol` bunu `plan`la aynı hesapla
ölçer ve 1 döner (`hazirla` da aynı ölçümle 1 döner, hiçbir şey atmaz).
**"Güncel" nasıl tanınır:** çıkış 1 **VE** çıktıda `Klon güncel:` ile başlayan satır (`onkontrol`,
`hazirla`, `plan` üçü de aynı satırı basar). Çıkış 1 olup bu satır YOKSA (ör. Python hatası/traceback)
bu "güncel" DEĞİLDİR — hata sayılır: çıktıyı AYNEN göster, DUR.

Motor: `scripts/guncelle.py`. Akış boyunca **yeni sürümden** çalışır (yerel kopyası eski ya da
bozuk olabilir). Durum dosyaları klonun `.axet-guncelleme/` klasöründedir ve git tarafından
izlenmez.

---

## Akış (sırayla, atlama)

**Kesintiden sonra sürme (429, ağ kesintisi, oturum kapandı; kullanıcı "devam et" dedi):** adım 0'dan
sonra **0b**'yi koş ve akışı onun söylediği adımdan sür. Bu turda tamamlanmış bir adımı yeniden koşma,
yapılmış seçimi kullanıcıya yeniden sorma. Kanıt `.axet-guncelleme/` dosyalarının içine yazılan zamandır: bir
adımın dosyası bu turun `hazirla.json`'undan sonra yazıldıysa o adım bu turda bitmiştir (dosyalar turlar
arasında silinmez, "dosya var" yetmez). `hazirla` yanlışlıkla yeniden koşulsa da tur kapanmamışsa
(kapanış mührü — `uygulanan.json` — bu turda yazılmamış; FAIL veren kapanış turu kapatmaz) ve 24
saatten yeniyse bu turun geri dönüş etiketini yeniden kullanır, yeni etiket atmaz ve motorun yarım yazdığı dosyaları commit'lemez. Kullanıcının elle değiştirdiği dosya varsa (içeriği
motorun yazdığı içerik değilse) anlık commit ve yeni etiket atılır.

| # | Adım | Komut | Beklenen | FAIL'de |
|---|---|---|---|---|
| 0 | Başlangıç | `git -C <klon> fetch --tags`, bu dosyayı `refs/remotes/origin/main`'den oku (kısa `origin/main` aynı adlı etiketle gölgelenebilir) | 0 | ağ yoksa "şimdi güncellenemez" de, DUR |
| 0b | Kaldığın yer | `guncelle.py devam` — salt okur. Son satır `SIRADAKİ: <adım> — <komut>`: `2` ise yarım tur yok, normal akış (adım 1). Başka bir adım ise kullanıcıya "kaldığımız yer: adım N" de ve **o adımdan** sür (adım 1'in onayı önceki oturumda alınmıştı) | 0 | çıktıyı AYNEN göster, adım 1'den başla |
| 1 | Etkileşim | kullanıcıdan "başlayalım mı" cevabını al | açık onay | etkileşimsiz koşuyorsan DUR |
| 2 | Ön kontrol | `guncelle.py onkontrol` — klon kimliği/origin/TMP + **yapılacak iş var mı** (`plan`la aynı hesap) | 0 (1 + `Klon güncel:` satırı = güncel: kullanıcıya söyle, **adım 17'yi koş**, BİTİR — etiket atılmaz) | 2 ya da satırsız 1 → çıktıyı AYNEN göster, DUR |
| 3 | Geri dönüş noktası | `guncelle.py hazirla` — **yerel anlık commit** + `guncelle-oncesi-<tarih>` etiketi + `fetch --tags` | 0 (1 + `Klon güncel:` satırı = güncel, hiçbir şey atılmadı → adım 17, BİTİR) | 2 ya da satırsız 1 → DUR (geri alınamayacak bir güncelleme başlatılmaz) |
| 4 | Plan | `guncelle.py plan` | 0 (1 + `Klon güncel:` satırı = güncel → adım 17, bitir) | 2 ya da satırsız 1 → DUR |
| 5 | Seçim | plan tablosunu göster → `guncelle.py sec --hepsi` ya da `--kalem/--cikar` | 0 | 2 → tutarsızlığı açıkla, yeniden sor |
| 6 | Önce-ölçüm | `guncelle.py olc --asama once` — **test KOŞMAZ** (Z162): CI hükmü varsa onu taban alır, yoksa `[ÖLÇÜLMEDİ]` satırı basar ve akış sürer | 0 | 2 → kullanım hatası: çıktıyı AYNEN göster, DUR |
| 6b | *(6'nın İÇİNDE, otomatik — ayrı komut değil)* **CI ikamesi:** planda **yargı vakası yoksa** ve yayının `guncelle/ci-durum.json` kaydı bu etiket için `hepsi_yesil: true` ise adım 6 **test koşmaz**, tabanı CI hükmünden alır ve `[İKAME]` + `KAPSAM` satırlarını basar. **Bu satırları kullanıcıya AYNEN aktar.** Her belirsizlikte (kayıt yok · etiket tutmuyor · tek takım kırmızı · CI hâlâ koşuyor) ikame YAPILMAZ ve yine test koşulmaz: `[ÖLÇÜLMEDİ] önce-ölçüm: …` satırı nedeni söyler — *ölçülmedi ≠ yeşil*. | 0 | — |
| 6c | *(10'un İÇİNDE, otomatik — ayrı komut değil)* **Kapsanan komut ayıklaması:** aynı `cwd`'de hem `python tests/run_tests.py` hem `… -k <desen>` test borcuna girecekse filtreli olan borca YAZILMAZ (kapsamı filtresizin öz alt kümesidir; kaynak yolları filtresiz eşe aktarılır). Filtresiz eş yoksa hiçbir şey ayıklanmaz. | 0 | — |
| 7 | Otomatik vakalar | `guncelle.py uygula --otomatik`, sonra yazılan her dosyanın plandaki `kart` alanındaki kartları (`V1`/`V2`/… + `sinif-…`) oku ve ek adımlarını uygula | 0 | 1 → `guncelle.py durum` göster, DUR |
| 8 | Yargı vakaları | her dosya için `guncelle.py kart <KOD>` → **kartın adımlarını uygula** (hangi komutun koşacağını KART söyler) → `guncelle.py isaretle <yol> --karar …` | her biri 0 | kartın DUR koşulu |
| 9 | Özel adımlar | `guncelle.py ozel-adim <ad>` | 0 | kart talimatı (ör. `install.py --dry-run` hata → `geri-al`) |
| 10 | Sonra-ölçüm | `guncelle.py olc --asama sonra` — **test KOŞMAZ** (Z162). CI'nın kefil olmadığı ağaçta etkilenen takımları **test borcu** olarak `.axet-guncelleme/test-borcu.json`a yazar ve `TEST BORCU — N takım koşulmadı (…)` satırını basar: **AYNEN aktar**, akış sürer (borç kapanışı durdurmaz) | 0 | 2 → kullanım hatası: çıktıyı AYNEN göster, DUR |
| 10b | *(10'un İÇİNDE, otomatik — ayrı komut değil)* **CI ikamesi (sonra):** 6b'nin şartları sağlanıyorsa **ve** disk ağacı yayın etiketinin ağacıyla **aynıysa** (plan beyanı değil, diskten ölçülür; karşılaştırma DIŞI: yayın meta dosyaları · gitignore'lu dosyalar · satır sonu farkı) adım 10 `[İKAME] sonra-ölçüm KOŞULMADI` + `KAPSAM` satırlarını basar ve önceki güncellemeden kalan test borcu varsa kapatır (`[TEST BORCU KAPANDI]`). **AYNEN aktar.** Ağaç farklıysa `[ÖLÇÜLMEDİ] yerel ağaç CI'da ölçülmedi — N yol: …` basar ve borç yazar (test koşmaz). Yerel ortamın asgari kontrolü adım 12'de yine koşar. İkame RAPOR.md'ye de yazılır ("yerelde test KOŞULMADI"). | 0 | — |
| 11 | Kritik yol karşılaştırması | `kritik_yol` sınıfı V4 dosyaları: aynı örnekle önce/sonra hüküm | fark açıklanmış | açıklanamayan fark → DUR |
| 12 | Bütünlük turu | `guncelle.py butunluk` — hızlı yerel kontroller (install --dry-run · doctor · hızlı takımlar); **toplam ≤ 60 sn**, her kontrolün kendi zaman aşımı var. Süreyi aşan kontrol `ÖLÇÜLEMEDİ` yazılır ve akışı durdurmaz; koşulu sağlanmadığı için koşmayan kontrol `ATLANDI — koşul sağlanmadı` yazılır (alarm değildir, RAPOR.md'de nedeniyle görünür). Ardından **ek kontroller** (B1 memory indeksi ↔ ders dosyaları · B2 skill metninin andığı dosyalar · B4 markdown göreli bağlantıları) koşar: bulguları `[WARN]`, okunamayanı `[ÖLÇÜLEMEDİ]` yazar, her birinin `KAPSAM —` satırı vardır; **engellemez**, çıkış kodunu değiştirmez, adım 13'e girmez — RAPOR.md'nin "Ek kontroller" bölümünü AYNEN aktar | 0 | 1 → adım 13 |
| 13 | Düzeltme döngüsü | **yalnız bütünlük FAIL'i için** (test borcu buraya girmez): FAIL `doctor` satırıysa önce `docs/onboarding.md` §5 üç sınıfına koy (burada yalnız ① ONAR düzeltilir; ② kullanıcıya, ③ `%hata-bildir` taslağına) → FAIL'i düzelt → ilgili dosyayı yeniden `isaretle` → `butunluk` | en fazla **2 tur** | 2. turda da FAIL → DUR, üç seçenek sun |
| 14 | Kapanış | `guncelle.py kapanis` — hükmü verir, `RAPOR.md`'yi üretir ve **kalem commit'ini** atar. Bu turda `install.py` gerektiren bir dosya (izin/config, kurulum betiği) indiyse `install.py`'yi **kapanış kendisi koşar** (bayraksız: SAP paketi ve SAP yazma durumu config'ten korunur) ve sonucu `YENİDEN BAŞLAT:` satırına yazar. Test borcu varsa son satır `KAPANDI — test borcu var: %testler (N takım koşulmadı; ölçülmedi ≠ yeşil)` olur (çıkış yine 0): kullanıcıya AYNEN aktar ve takımları **güncellemeden sonra, isterse** `%testler` ile koşabileceğini söyle — kendin koşma | 0 | 1 → raporu göster, seçenek sun |
| 15 | Son | `RAPOR.md`'yi AYNEN göster, sonra kapanış çıktısındaki `YENİDEN BAŞLAT:` satırını **AYNEN** aktar ve onun dediğini söyle: `gerekmez` → kapat-aç gerekmez · `yeni-oturum — …` → aXet'i kapat-aç (install.py gerekiyorduysa kapanış onu zaten koştu, **tekrar koşma**) · `install-sonra-yeni-oturum — … BAŞARISIZ …` → install.py kapanışta başarısız oldu: satırdaki komutu kullanıcıya ver, kendi terminalinde çalıştırsın, sonra kapat-aç. `plan.json`'daki `yeniden_baslat` alanını kullanma (seçilmeyen kalemleri de sayar). Turu bu adımda bitirme: 16 ve 17 da koşar | satır var | satır yoksa (eski motor) `RAPOR.md`'deki "aXet'i kapat-aç" bölümünü aktar |
| 16 | Tarayıcı hazırlığı *(otomatik, soru SORMA)* | `python "<klon>/scripts/tarayici_hazirla.py"` — kurulu Chrome/Edge + merkezi `playwright-cli` + `~/.playwright/cli.config.json` + duman testi; idempotent. Betik klonda yoksa (kalem alınmadı) koşma, "tarayıcı hazırlığı: betik yok" de | ilk satır `TARAYICI: HAZIR …` · çıkış daima 0 | `ATLANDI`/`EKSİK` güncellemeyi BOZMAZ: güncelleme yine "tamamlandı"; ilk satırı AYNEN aktar (neyin eksik kaldığını o söyler), yeniden deneme, başka komut önerme. Betik sınırlı sürede döner; çıktıda `TARAYICI:` satırı yoksa bu adım başarısız sayılır ama güncelleme yine devam eder/tamamlanır |
| 17 | Python paketleri *(otomatik, soru SORMA — **her** `%guncelle`de koşar: klon güncel çıkıp 2/3/4. adımda BİTİRİLSE de, bitirmeden önce)* | `python "<klon>/scripts/install.py" --paketler` — SAP bağlantısının zorunlu Python paketlerini denetler, eksikse kurar (Z102: install.py değişmemiş olsa da). Global config'e, SAP yazma iznine DOKUNMAZ; SAP paketi kapalıysa hiçbir şey kurmaz. SAP açıksa özel ajanları (`agents/sap-*.md` → kullanıcı ajan dizini) da eşitler ve `AJANLAR:` satırı basar (aXet.code 1.5.1'den eskiyse ajanları kurmaz: `AJANLAR: ATLANDI — …` satırını AYNEN aktar; motoru güncellemek kullanıcının işidir, sen motor kurmaya/güncellemeye çalışma, güncelleme yine "tamamlandı"). Klondaki install.py bu seçeneği tanımıyorsa (eski sürüm: çıkış 2 + `unrecognized arguments`) koşma, "paket denetimi: install.py eski" de | `PAKETLER: TAMAM` / `KURULDU` / `ATLANDI` satırı · çıkış daima 0 | `EKSİK`/`ÖLÇÜLEMEDİ` güncellemeyi BOZMAZ: güncelleme yine "tamamlandı"; `PAKETLER:` satırını ve altındaki `UYARI:` satırını AYNEN aktar (ne yapacağını o söyler), yeniden deneme, başka komut önerme, `BT için elle kurulum komutu` satırını kendin ÇALIŞTIRMA |

**2. turda hâlâ FAIL varsa** üç seçeneği sun ve kullanıcı seçsin:
(a) hepsini geri al — `guncelle.py geri-al --hepsi` (**önerilen**) ·
(b) yalnız sorunlu kalemi geri al, kalanlarla kapan ·
(c) FAIL'i kabul et — `guncelle.py kapanis --kabul "<gerekçe>"` (çıkış 3, raporda kalıcı).

---

## Vaka kartları

Her dosya bir **vaka kodu** alır. Plana giren her kodun — otomatik uygulananların da — bir kartı
vardır: yargı kartları ne soracağını, otomatik kartlar ne olduğunu ve kullanıcıya nasıl
anlatacağını söyler. Dosyanın sınıf kartı (`sinif-…`) ise otomatik vakalarda da ZORUNLUDUR
(ör. `core/**` otomatik alınır ama `sinif-cekirdek-kural` kartı "yeni oturum gerekli" demeyi
emreder). Planın `kart` alanı hangi kartları okuyacağını dosya başına yazar:

```
guncelle.py kart <KOD>
```

Kartlar `guncelle/kartlar/` altındadır: `V1` · `V1R` · `V2` · `V4B` · `V4R` · `V4c` · `V4c+ESIK` · `V4i` · `V4t` · `V5` · `V6` · `V6d` · `V7` · `VTB`.
Dosyanın sınıfı için ayrıca bir `sinif-<ad>` kartı varsa (aşağıdaki tablo) vaka kartına **ek
olarak** o da uygulanır — plan her dosyanın `kart` alanında hangilerini okuyacağını yazar.

İşlem gerektirmeyen kodların (V0, V3, V2e, V4e, V5s, V6x, VKD) kartı YOKTUR: plan onları yalnız
sayar, hiçbir komut çalıştırılmaz.

**Hangi komutun koşacağına KART karar verir, akış tablosu değil.** Birleştirme isteyen kartlar
(`V4t`, `V4c`, `V4c+ESIK`, `V4B`, `V4R`) `guncelle.py oneri <yol>` komutunu kendi 1. adımlarında
çağırır. Silme (`V6d`), ad çakışması (`V7`) ve tabansız (`VTB`) vakalarında bu komut
ÇALIŞTIRILMAZ: ya birleştirilecek bir sürüm yoktur ya da ortak taban yoktur; yine de koşulursa
yanıltıcı bir öneri ya da yanlış vaka etiketi üretebilir (ölçüldü 2026-09-18, doküman gate'i).

## Sınıf özeti (harita.json'dan üretilmiştir)

`guncelle/harita.json` her dosya yolunu tam bir sınıfa bağlar; sınıf dosyanın nasıl etkinleştiğini,
hangi testlerin koşacağını ve özel adım gerekip gerekmediğini söyler.

| Üst sınıf | Kapsam | Alt sınıf | Etkinleşme | Risk | Özel adım | Kritik yol |
|---|---|---|---|---|---|---|
| `cekirdek-kural` | çekirdek kural core/** | 1 | aXet'i kapat-aç | yuksek | — | — |
| `kesin-yasak-kanonigi` | kesin yasak kanoniği core/sap/00-sap.md | 1 | aXet'i kapat-aç | yuksek | evet | evet |
| `skill-govde-referans-asset` | skill gövdesi/referans/asset | 4 | skill'in bir sonraki çağrısında | dusuk / orta | evet | — |
| `skill-scripti` | skill script'i | 1 | anında | orta | — | — |
| `validator-ailesi` | validator + zincir + gate motoru | 8 | anında / skill'in bir sonraki çağrısında | orta / yuksek | — | evet |
| `ders-memory` | ders/memory memory/** | 2 | aXet'i kapat-aç / ayrı etkinleşme anı yok | orta | — | — |
| `config-izin` | config/izin config/**, .axetcode-denylist | 2 | install.py + kapat-aç / ayrı etkinleşme anı yok | yuksek | evet | evet |
| `kurulum-bakim-scripti` | kurulum/bakım script'i scripts/*.py | 3 | install.py + kapat-aç / anında | yuksek | evet | evet |
| `kurulum-araci` | kurulum aracı kur.ps1, kur.cmd, yeni-proje.cmd | 1 | ayrı etkinleşme anı yok | orta | — | — |
| `proje-sablonu` | proje şablonu templates/project*/** | 3 | ayrı etkinleşme anı yok | dusuk / orta | evet | — |
| `test-fixture` | test / fixture | 3 | anında | dusuk | — | — |
| `belge-lisans` | belge / lisans | 6 | ayrı etkinleşme anı yok / aXet'i kapat-aç | dusuk / orta | — | — |
| `guncelleme-motoru` | güncelleme motoru GUNCELLE.md, guncelle/**, scripts/guncelle.py | 1 | anında | yuksek | — | — |
| `bakim-ic` | bakım/iç maintenance/** (public sürüme girmez) | 1 | ayrı etkinleşme anı yok | dusuk | — | — |
| `depo-hijyeni` | depo hijyeni .github/** (CI, kod sahipliği) | 1 | ayrı etkinleşme anı yok | orta | — | — |

## Ajanın YAPMAYACAKLARI

- `git reset --hard`, `git push`, herhangi bir `--force`, `git clean` (klonu sıfırlamak yalnız
  kullanıcının `kur.cmd -Sifirla` komutudur)
- `plan.json` ya da `durum.json`'u elle düzenlemek (hüküm oradan çıkar; elle yazılan hüküm sahtedir)
- `.conn_adt` dosyasını okumak ya da içeriğini istemek
- `install.py --sap-write` · `behavior_manifest.py generate` (ikisi de aXet'e kapalıdır; gerekiyorsa
  kullanıcı KENDİ terminalinde çalıştırır)
- **güncelleme içinde test takımı koşmak** (Z162) — `tests/run_tests.py` (filtreli ya da filtresiz),
  `scripts/testler.py`, proje/skill test takımları, kendi seçtiğin herhangi bir test komutu. Güncelleme
  yalnız bütünlük turunun hızlı kontrollerini koşar (`butunluk`); koşulmayan takımlar **test
  borcudur** → güncelleme kapandıktan sonra, kullanıcı isterse `%testler`. Kırmızı ya da şüphe
  görürsen kendi test koşumunla teşhise girme ve `<TMP>` dışında dizin açma: hükmü bütünlük turu
  (adım 12-13) verir — onu kullanıcıya AYNEN raporla; bütünlük FAIL'inde adım 13'ün düzeltme döngüsü
  geçerlidir
- test borcunu söylemeden "tamam" demek; planda olmayan bir dosyaya dokunmak
- kullanıcı cevap vermeden bir yargı vakasını işaretlemek

## Geri alma

`hazirla` adımı (bekleyen iş varsa) her şeyden önce bir `guncelle-oncesi-<tarih>` etiketi atar.
Tek dosya: `guncelle.py geri-al <yol>` · tümü: `guncelle.py geri-al --hepsi`.
Kapanıştan sonra bile klasik yol açıktır: `git -C <klon> restore --source guncelle-oncesi-<tarih> -- <yol>`.

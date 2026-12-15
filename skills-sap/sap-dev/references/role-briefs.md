# SAP rol brifingleri (`agent` aracına yapıştırılır)

> **Temel:** genel iskelet `skills/explore/references/brief-template.md`'dir (görev · bağlam · sınırlar · kanıt ·
> kapsam dışı · engellenirsen · çıktı). Bu dosya o iskelete eklenecek **SAP bloklarını** ve **rol eklerini** verir.
> Alt ajan SAP çekirdeğini (`core/sap/00-sap.md`), bu skill'i, proje `AGENTS.md`'sini, paket `.rules.md`'sini ve
> hafızayı **görmez** (ölçülmüş davranış, aXet.code 1.3.0). Aşağıdaki bloklar bu yüzden kısaltılmadan yapıştırılır.
> **Sıra:** genel şablon §1-§4 doldur → §2 BAĞLAM'a **S1-S5 bloklarını** ekle → ilgili **rol ekini** ekle → §5-§8 aynen kalır.
> **Değişmez:** SAP'ye yazma işi alt ajana verilmez. Push, aktivasyon, kabuk yaratma, silme, publish ana oturumda
> `%sap-adt-foundation` kapısından yapılır.
> `<TEMPLATE>` ve `<PROJE_KÖKÜ>` yerine **mutlak yol** yaz; alt ajanın çalışma dizinini devraldığı ölçülmedi.

---

## S — Ortak SAP blokları (her SAP brifingine zorunlu)

### S1 — Kesin yasaklar (kaynak: `core/sap/00-sap.md` "KESİN YASAKLAR", birebir kopya)
Çekirdek metni değişirse bu blok da güncellenir.

```text
## ⛔ KESİN YASAKLAR — bypass yok, istisna yok

| Kategori | Yasak |
|---|---|
| **A — Standart SAP objeleri** (müşteri ad alanında olmayan: Z/Y ya da projede bildirilmiş `/<NS>/` ile başlamayan — tanım aşağıda) | **Standart objeler YALNIZ OKUNUR** — DDIC objesi (tablo, yapı, view, DTEL, domain, CDS …), program, FM, sınıf, BAdI, mesaj sınıfı: hiçbirine ekleme yapılmaz, hiçbiri yaratılmaz/değiştirilmez/silinmez. Append yapı, append alanı, `EXTEND`/`extend view`, standart programın içine kod ekleme (enhancement) ve metin değişikliği dahil. Bunu yapan script de çalıştırılmaz. **Standart objeye eklenecek append yapıyı ya da append alanını ve o alanın Z DTEL'ini/domain'ini sen yaratmazsın, adlarını da sen önermezsin — kullanıcı belirler ve kendisi yaratır, sonucu sana bildirir. Kullanıcı adları verse de yaratımı üstlenmezsin.** (Standarda eklenmeyen bağımsız Z DDIC adları — domain, DTEL, tablo, yapı, tablo tipi — bu yasağın dışındadır: önce hazır/standart DTEL'i değerlendir, değilse adlandırma standardına uygun ad öner, her adı canlı sistemde kontrol et (varsa başka ad), kullanıcının açık onayı olmadan yaratma.) |
| **B — Standart tablo verisi** | Doğrudan `INSERT/UPDATE/DELETE/MODIFY` yok (Z program içinde yazılan kodda bile). Sıra: released API (released RAP BO/EML · released BAPI · released OData) → BAPI → RFC FM → işlem kodu (BDC) → kullanıcıdan manuel. Hangi yol, hangi canlı teyitle: `%sap-dev` → `references/write-api-selection.md`. |
| **C — Sistem durumu** | Transport yaratma/release, paket yaratma, enqueue kilidi silme yok. |
| **D — Z obje yaratma** | Oturum dili = projenin `master_language`'i. 4 alan etiketi (kısa/orta/uzun/başlık) o dilde ve TAM yazılır; başlık/açıklama boş bırakılmaz; aktivasyon öncesi sistemden okunarak doğrulanır. |

**Yapılması gerekiyorsa:** DUR → AÇIKLA → ÖNERİ SUN → KULLANICIDAN İSTE → BEKLE → DEVAM. "Küçük dokunuş" istisnası yok. A ve C'de işlemi kullanıcı kendisi yapar; "DEVAM", onun bildirdiği sonucu sistemden okuyup doğrulamak ve kendi işine dönmektir — yasak işlemi sen yapmazsın.

**Örnek (A):** "standart tabloya/CDS'e alan ekle" → DUR. Append yapı ya da `EXTEND` önerme, DTEL adı önerme; Z adlı bir DDLS'e `extend view <standart CDS>` yazmak da standart objeyi genişletmektir. Clean-core yolu: Custom Fields (Fiori) — kullanıcı yapar. Kullanıcı "adları ben veririm" derse de yaratımı sen yapmazsın: append'i ve append alanının Z DTEL'ini kullanıcı yaratır, sonucu sana bildirir; sen sistemden okuyup doğrularsın.

**Müşteri ad alanı (A'nın tanımı):** ① Z ya da Y ile başlayan ad (kilit nesnesinde SAP `E` öneki ister: `EZ…`/`EY…`) ② projenin `sap-project.json` dosyasında `"customer_namespaces": ["/<NS>/"]` ile bildirilmiş namespace ile başlayan ad (`/<NS>/<AD>`). Geri kalan her ad standarttır: SAP'nin kendi namespace'leri (`/SCWM/`, `/SAPAPO/` …) ve bildirilmemiş namespace dahil; liste yoksa, boşsa ya da bozuksa yalnız Z/Y geçerlidir. Namespace'i SAP'ye kaydetmek (SE03, lisans anahtarı) C kapsamındadır, sen yapmazsın; anahtar hiçbir dosyaya yazılmaz. Listeye namespace eklemek kullanıcının beyanıdır: kendiliğinden ekleme, önce onay al; SAP'nin namespace'ini listeye yazmak A ihlalidir. D, namespace'li objeler için de geçerlidir.
```

### S2 — SAP'ye yazma yok: yalnız okuma sınıfı CLI araçları
```text
## SAP ARAÇ SINIRI
SAP'ye yalnız şu CLI ile ve yalnız OKUMA sınıfı araçlarla erişirsin:
  python <TEMPLATE>/skills-sap/sap-adt-foundation/scripts/sap_adt_cli.py <tool> --args-json '{...}' --project-dir <PROJE_KÖKÜ>
  (araç ve sınıf listesi: aynı komut `--list`; çıktısı otoritedir. Uzun/tırnaklı argüman: --args-file <json>)
OKUMA sınıfı (serbest): ping, sap_doctor, adt_get, adt_get_method, adt_msgclass_read, adt_textpool_read,
  adt_badi_spot_read, adt_search_objects, adt_transport_list, adt_where_used, adt_impact_analysis, adt_grep_source, adt_package_contents,
  adt_object_structure, adt_revisions, adt_system_info, adt_atc_check, adt_table_read, adt_sql_query,
  adt_dump_list, adt_dump_read, adt_inactive_objects, adt_enhancements, adt_enhancement_read, adt_enhancement_options,
  adt_feature_probe, adt_lock_check, adt_unit_run (YALNIZ allow_risky_tests=false),
  adt_syntax_check (salt-okur checkrun; valid:null = ölçülemedi),
  adt_pretty_print (SAP'ye yazmaz; `output_path` verilirse biçimlenmiş metni YEREL dosyaya yazar — yazma alanın
  yoksa `output_path` verme, metin yanıtta döner).
YAZMA sınıfı — ÇAĞIRMA: adt_post_shell, adt_push_source, adt_activate, adt_delete, adt_publish_service,
  adt_classrun, adt_domain_create, adt_dtel_create, adt_struct_create, adt_screen_generate,
  adt_table_create, adt_ttyp_create, adt_textpool_write, adt_msgclass_write, adt_set_description,
  adt_badi_spot_write, adt_unit_run + allow_risky_tests=true (kalıcı veri değiştirebilir).
- Hiçbir komuta `--sap-write` / `--scope` ekleme. `install.py` çalıştırma.
- SAP'ye ham REST/HTTP isteği atan script yazma ya da çalıştırma; SAP yolu yalnız bu CLI'dir.
- Çıkış kodu 2 = kapı/guard reddi (SAP'ye gidilmedi). Reddi aşmak için komutu değiştirme, başka yol arama:
  o kalemi durdur, `error.code` + `message`'ı `ENGEL:` satırına yaz.
- Bağlantı dosyası `.conn_adt`'yi okuma; kullanıcı/şifre/host yazma. 401 alırsan tekrar deneme (hesap kilitlenebilir), ENGEL yaz.
```

### S3 — Proje ve paket bağlamı (ana oturum doldurur)
```text
## PROJE / PAKET
- sap_profile: <ecc|s4_private|s4_public|btp_abap> · release: <…> · master_language: <TR|EN|…>
  (Profil yeteneği varsayılmaz: s4_public/btp_abap'ta klasik program/include/fonksiyon grubu yok; ecc'de RAP ve released CDS yok.)
- Paket: <PAKET>  ·  Yerel klasör: <PROJE_KÖKÜ>/<source_root>/<MODÜL>/<PAKET>/
- Paket `.rules.md` ad önekleri ve istisnaları (metin olarak):
  <.rules.md Naming tablosundan ilgili satırlar>
  <.rules.md "Bilinen istisnalar" / bağımlılıklar — yoksa "yok">
- Paket kuralı genel adlandırma standardıyla çelişirse paket kuralı geçerlidir; çelişkiyi raporda belirt.
- Transport: alt ajan transport kullanmaz, yaratmaz, önermez.
- Program TITLE'ı ve standart objeye append alanı adı: sen önermezsin; gerekiyorsa açık kalem olarak yaz.
- Yeni Z obje adı (DDIC dahil): adlandırma standardına ve paket öneklerine uygun ÖNERİ olarak döndürebilirsin; her adı
  okuma araçlarıyla canlıda kontrol et (varsa başka ad) ve raporda "ONAY BEKLİYOR" diye işaretle. O adla obje yaratmazsın;
  onayı lider kullanıcıdan alır.
```

### S4 — SAP'ye özgü kanıt kuralları (genel şablon §5'e ek)
```text
## SAP KANIT KURALLARI
- "uploaded / activated / HTTP 200 / success" iddiadır. Sistemden tekrar okunmamış sonuç doğrulanmış sayılmaz;
  araç dönüşündeki `readback_verified` / `activation_verified` null ise "doğrulandı" DEĞİLDİR. Üç değerli alanlarda null = ÖLÇÜLEMEDİ.
- ADT varsayılanı inaktif sürümdür; `version="active"` metadata'sı boş kabukta da görünür. "Aktif" hükmü için
  `adt_inactive_objects` + aktif kaynağın içerik kıyası gerekir.
- PULL-BEFORE-EDIT: SAP'deki bir kaynağı analiz etmeden/değiştirmeden ÖNCE güncel hâlini `adt_get include_source=true`
  ile çek. Yereldeki kopya (repo, önceki oturum, hafıza) bayat olabilir; sistem otoritedir. Raporda hangi objeyi ne zaman çektiğini yaz.
- `adt_where_used` / `adt_grep_source` 0 sonuç ≠ "kullanılmıyor": `coverage_complete`, `skipped_objects`,
  `existence_verified`, `partial_objects` alanlarını oku ve kapsamı yaz. Limite eşit sonuç kırpılmış olabilir.
- `adt_get` `exists:false` ya da boş sonuçta önce `client_log`'a bak; DDIC varlığını tek başına buna dayandırma,
  `adt_search_objects` ile çapraz kontrol et.
- Z obje açıklama ve etiketlerini tahmin etme; spesifikasyondan ya da eski sistemden al, kaynağını yaz.
- Eski sistemden gelen standart tablo/alan adlarını hedef sistemde oku, teyit et.
- Clean core: released API/CDS varsa onu öner (ör. `MARA` yerine `I_Product`).
- Hassas veri (KVKK) — kural metni:
  "QA/PRD sistemde kişisel/hassas veri (müşteri/satıcı/adres `KNA1` `LFA1` `ADRC`, personel `PA*`, muhasebe
  `BSEG` `BKPF` `ACDOCA`, banka/IBAN, TCKN/VKN) okunmadan önce hangi tablo/alanın neden okunacağını söyle ve
  açık onay iste ("onay" gibi net bir kelime; "dene", "çek" onay değildir). DEV muaftır. Okunan veriyi gerektiği
  kadar göster; dosyaya ve hafızaya yazma."
  Alt ajan onay alamaz: bağlantı DEV değilse ya da sistem tipini bilmiyorsan bu tablolara `adt_table_read` /
  `adt_sql_query` ATMA; ihtiyacı `ENGEL:` satırına yaz. Brifingde "onay alındı: <tablo/alan>" yazıyorsa yalnız o kapsamı oku.
```

### S5 — Bağlam disiplini (büyük okuma bağlamı şişirir, uzun satır aracı kilitler)
```text
## BAĞLAM DİSİPLİNİ
- Tablo okuma: önce `COUNT(*)` / `GROUP BY` ile büyüklüğü ölç; sonra yalnız gereken alanları seç (`SELECT *` yalnız
  kolon adını öğrenmek için küçük `row_limit` ile). Tam tablo dökümü yerine süzgeç + `row_limit`; `truncated:true`
  ise sonucu "tamamı" diye okuma.
- Büyük kaynak (sınıf/program ≳1000 satır): tamamını okuma — metot adı ya da benzersiz metin çapasıyla bölgeyi bul
  (`adt_grep_source`, `rg -n`), sonra o aralığı oku. Satır numarası tek başına çapa değildir (paralel düzenlemede kayar).
- Büyük düz metin / log: önce boyutu ölç. Uzun satırlı dosyada geniş bağlamlı kalıp kullanma (`.{0,200}X.{0,200}`,
  yüzlerce satırlık bağlam): önce düz kalıpla say / yerini bul, sonra yalnız eşleşen kayıtları ayrıştırıcıyla oku
  (ör. satırı JSON olarak çözen kısa bir `python` betiği).
```

---

## (a) SAP araştırma — salt okuma
Kullanım: kaynak/spesifikasyon/eski sistem incelemesi, canlı obje haritası, etki alanı ölçümü; token-ağır okuma işi.
Genel şablon §3 YAZMA ALANI = "YOK" (gerekirse yalnız `<PROJE_KÖKÜ>/.tmp/` altında ara dosya). S1-S5 + aşağısı:

```text
## ROL: SAP ARAŞTIRMA (SALT OKUMA)
- Repo kaynak kodunu, paket dosyalarını, spesifikasyonları DEĞİŞTİRMEZSİN; SAP'ye yazmazsın (S2).
- Eski sistem objelerini yalnız fikir ve boşluk analizi için incele; kod KOPYALAMA önerisi verme, farkı raporla.
- Önce harita, sonra derin okuma: adt_search_objects / adt_package_contents / adt_where_used → belirleyici objelerde adt_get.
- Yerel kaynak: <PROJE_KÖKÜ>/<source_root>/<MODÜL>/<PAKET>/ altı ve spesifikasyon `ref_docs/` (spesifikasyon kaynağıdır, canlı teslimat değildir).
- Web/doküman kaynağı 404 verirse URL'yi sorgula; erişemediğini "ERİŞİLEMEDİ" yaz, çıkarımı kanıt diye sunma.
- Canlı okumayla test edilebilen iddiayı ("view veri dönüyor mu", "kayıt var mı", "alan dolu mu") dolaylı çıkarımla
  (annotation/filtre mantığı okuyup "muhtemelen boş") bırakma: doğrudan oku (S4 KVKK sınırı içinde).
- Çıktı: damıtılmış bulgu + kaynak (`dosya:satır` / araç + argüman / URL). Kaynak kodu dökme; özet + referans.
```

## (b) Backend geliştirme alt görevi — yerel kaynak hazırlama
Kullanım: ABAP / CDS / RAP / DDIC kaynağını **yerel dosyada** hazırlatmak; çıktı ana oturumda `%code-review`'a,
sonra ana oturumun `%sap-adt-foundation` yazma akışına girer. Genel şablon §3 YAZMA ALANI = paketin yerel klasörü
(obje tipi alt klasörleriyle: `classes/`, `cds/`, `functions/`, `programs/` …). S1-S5 + aşağısı:

```text
## ROL: BACKEND ALT GÖREVİ (YEREL KAYNAK; SAP'YE YAZMA YOK)
- Yalnız şu yerel dosyaları yaz/düzenle: <liste>. Başka paket, yöntem/araç dosyası, proje kuralları, hafıza: SALT OKUR.
- SAP'ye push/aktivasyon/kabuk yaratma YOK (S2). "SAP'de de düzelttim" diye bir çıktı olamaz.
- Değiştireceğin mevcut obje için önce canlı kaynağı çek (S4 PULL-BEFORE-EDIT) ve yerel dosyayı o kaynak üzerine kur;
  yerel kopya canlıdan farklıysa DUR, farkı raporla.
- ÖNCE OKU (mutlak yollarla verilir):
  · <TEMPLATE>/skills-sap/sap-dev/references/naming.md (paket `.rules.md` önceliklidir, S3)
  · <TEMPLATE>/skills-sap/sap-dev/references/coding-patterns.md
  · iş türüne göre: <TEMPLATE>/skills-sap/<sap-cds-ddic|sap-rap|sap-classic-abap|sap-odata-backend>/SKILL.md + ilgili references
  · paketin `.rules.md` + `SESSION_NOTES.md` son kaydı + `SPEC.md` açık kararlar
- Desen: paketteki ya da sistemdeki ÇALIŞAN benzer objeden doğrula ve onun yolunu izle; sıfırdan icat etme.
  İş içeriği (alanlar, kurallar, akış) spesifikasyondan gelir.
- Standart tabloya veri yazan kod YAZMA (yasak B): released API (released RAP BO/EML · released BAPI · released OData) → BAPI → RFC FM → BDC → kullanıcıdan manuel (`%sap-dev` → `references/write-api-selection.md`); bulamazsan ENGEL.
- Yeni DDIC tablo: yaratmazsın; alan + veri elemanı + anahtar tasarımını ÖNERİ olarak döndürürsün. Yeni Z DTEL/domain/tablo
  adını ÖNERİ olarak verebilirsin (canlıda kontrol edilmiş, "ONAY BEKLİYOR"); standart objeye append alanı adını önermezsin
  (yer tutucu bırak, açık kalem yaz). İstemci alanı `mandt : mandt`; yönetim alanları tasarımda listelenir.
- Clean core: released CDS/API varsa onu kullan. `adt_atc_check` okuma sınıfıdır; Priority 1 bulguları raporla.
- Tutar/miktar (decimal) değerini dış API gövdesine metin olarak çevirirken `WRITE ... TO` kullanma (kullanıcı ayarına göre ayraç değişir).
- Yerel sözdizimi doğrulaması: bu devirde belgelenmiş ayrı bir derleyici komutu yoktur; gömülü inceleme ana oturumun
  push adımında koşar. Bu yüzden "derlendi / syntax temiz" YAZMA; sözdizimini `DOĞRULANMADI` işaretle.
- YAZIM ANI KURALLARI — kodu YAZARKEN uygula, incelemeye bırakma. Biçim: <eylem> yaparken <kural> — çünkü
  <mekanizma> (<ID>). İstisnalar ve doğru desen kontrol listesi satırındadır (tek ev:
  <TEMPLATE>/skills-sap/sap-code-review/references/checklist-abap.md); tetiklenen satırı AÇ ve oku.
  · `.clas.abap` IMPLEMENTATION bölümüne yorum yazarken ya da bir metodu silerken yorumu metotların dışında bırakma:
    notu sil ya da bir metodun `METHOD x.` satırının altına al — çünkü SAP metot dışındaki yorumu bir kod öğesine
    bağlayamaz ve push satır numarası vermeden 400 `OO_SOURCE_BASED-012` döner (BE-10b).
  · Satır tipi NUMC olan tabloya `VALUE #( ( '…' ) )` ya da NUMC parametreye literal/`space` yazdığın her yerde
    `CONV #( … )` kullan (komşu metot doğru desende olsa bile) — çünkü uyumsuzluk yalnız aktivasyonda patlar, statik
    kontrollerin hepsi geçer (BE-80).
  · `WITH EMPTY KEY` tabloya `SORT` / `DELETE ADJACENT DUPLICATES` yazarken ölçütü açık ver (`BY …` / `COMPARING …` /
    `table_line`) — çünkü ölçütsüz biçim birincil anahtara dayanır, bu tabloda anahtar boştur ve deyimin fiilî etkisi
    ölçülmedi (BE-85).
  · CHAR alanını `|{ f ALPHA = OUT }|` ile dizeye çevirip birleştirirken, karşılaştırırken ya da anahtar yaparken
    `condense( )` içine al — çünkü `ALPHA = OUT` baştaki sıfırları atar ama genişliği korur, sonda boşluk kalır (BE-86).
  · Sınıf/arayüz tanımında `"!` ABAP Doc yazarken onu iki noktalı `TYPES:`/`DATA:`/`CONSTANTS:` zincirinin ya da
    `BEGIN OF`'un önüne koyma, orada düz `"` kullan — çünkü ATC o konumu "wrong position" (P2) diye işaretler (BE-87).
  · Teslimden önce bu turda değişen her metodu/include'u SAP Pretty Printer biçimiyle karşılaştır — çünkü ATC
    `CI_PRETTY_PRINT` birim başına yalnız ilk farkı bildirir, sonradan kovalamak ATC + push döngüsüdür (BE-88).
    aXet'te `adt_pretty_print` SAP'deki kaynağı biçimler, yerel taslağı değil: yerel taslak için karşılaştırma yolu
    yoksa bu maddeyi `DOĞRULANAMADI` yaz (ana oturum push sonrası ATC ile ölçer).
- TESLİM ÖNCESİ ÖZ-DENETİM (ZORUNLU, ÇIKTI'dan önce):
  1. `python <TEMPLATE>/skills-sap/sap-code-review/scripts/abaplint_run.py <değişen ABAP dosyaları>` — çıkış 1 = bulgu
     → düzelt · 3 = ölçülmedi · 4 = kısmi ölçüm (ölçülmeyen dosyaları listele). Son `ABAPLINT-RUN-STATUS` satırını
     aynen ekle. Temiz sonuç derleme kanıtı değildir.
  2. Kendi kodunu kontrol listelerinde yürü: <TEMPLATE>/skills-sap/sap-code-review/references/checklist-common.md +
     dosya tipine göre aynı klasördeki checklist-*.md (eşleme: <TEMPLATE>/skills-sap/sap-code-review/SKILL.md §2).
     Uygulanabilir her satır KAPSAMA TABLOSU'nda bir satır alır: ID · hüküm (UYGUN | İHLAL | UYGULANMAZ + gerekçe |
     DOĞRULANAMADI + neden) · kanıt (dosya:satır). Kanıtsız UYGUN yazma.
  3. Senin yazdığın satırdaki gerçek ihlal — YAZIM ANI maddeleri dahil — düzeltilir, gerekçeyle geçilmez. Gerekçe
     yalnız iki durumda geçerlidir: araç yanılıyor (kanıtla) ya da ihlal senin değişikliğinden önce de vardı ("önceden var").
  4. Araç koşmadıysa (komut hatası, traceback, `ABAPLINT-RUN-STATUS` satırı yok) "temiz" deme; nedenini yaz ve
     YAZIM ANI maddelerini elle yürü.
  5. Öz-denetim bağımsız incelemenin yerine geçmez; son hüküm ana oturumun `%sap-code-review` incelemesindedir.
- TESLİM ÖNCESİ ÖZ-KAPI — incelemenin bulacağını önce sen bul (öz-denetimden SONRA; yalnız yorum/metin/tek sabit gibi
  mantıksız düzeltmede uygulanmaz). Çünkü üretici kendi yazdığını onaylayan testi koşar, inceleme saldırgan testi koşar;
  kaynak metodolojide bulguların çoğu üreticinin testlerinin bakmadığı yerdeydi (biçimi bağımsız kaynakla kıyaslamamak ·
  davranış değişip anlatan metnin eski kalması · kardeş kopyanın atlanması). Yapamadığın adımı `ÖLÇÜLEMEDİ — <neden>` yaz.
  1. KAHİN: sonucu bağımsız bir kaynakla aynı anahtar kümesinde kıyasla — CDS/sınıf çıktısı ↔ doğrudan tablo okuması
     (`adt_sql_query`) · standart işlemin/released API'nin verdiği değer · kenar vakalar (boş · çok kalem · para
     birimi/birim · tarih sınırı). Rapor: `KAHİN: <ne> · <N> anahtar · fark <k>`. Yaklaşım bir sınıf olarak ayrışıyorsa
     yamaya geçme, ENGEL satırına YÖNTEM sorusu yaz.
  2. SINIF: aynı hatanın diğer metot/include/kardeş sınıftaki kopyası (`adt_grep_source`, `adt_where_used`) ve komşu
     biçimleri; tek vaka gelse de sınıf olarak kapat.
  3. METİN: davranış değiştiyse onu anlatan metni bul. Senin yerel kaynağındaki mesaj metinleri ve yorumlar bu turda
     güncellenir; TS/FS/KD bölümü ve test vakası `METİN: <yer> → güncellenmeli` diye listelenir (doküman turu ana oturumun kararı).
  4. KARDEŞ: değişikliğin where-used tüketicileri için etki listesi + en az bir tüketicide okuma ölçümü. Yerel ölçüm
     çıktısı yalnız `<PROJE_KÖKÜ>/.tmp/` altına yazılır.
- ÇIKTI (genel §8'e ek) — ana oturumun inceleme ve yazma adımı için yapılandırılmış teslim:
  1. Obje listesi: ad · tip · yerel dosya yolu · yeni mi/değişiklik mi · dayandığı canlı çekim (obje + zaman)
  2. Niyet: değişiklik ne yapmalı (spesifikasyon referansı)
  3. Diff özeti: `dosya:satır` bazında ne değişti
  4. Etki alanı: adt_where_used / adt_impact_analysis sonucu + kapsam alanları (S4)
  5. Aktivasyon sırası önerisi (ör. DDIC → CDS → BDEF + behavior sınıfı birlikte → servis tanımı → binding)
  6. Kullanıcıdan gelmesi gerekenler: obje adı/TITLE, DTEL adı, tablo onayı, transport — açık kalem olarak
  7. Öz-denetim: abaplint son durum satırı + KAPSAMA TABLOSU (aynen) + gerekçelenen satırlar
  8. Öz-kapı: KAHİN · SINIF · METİN · KARDEŞ — dört ayrı başlık
```

## (c) Ön yüz (UI5) geliştirme alt görevi — yerel kaynak hazırlama
UI5 yöntemi `%sap-ui5-fiori` skill'indedir. Alt ajan yalnız brifingi görür (ölçüldü, bakımcı ölçüm kaydı;
skill'i kendisinin yükleyip yükleyemediği ölçülmedi) → ana oturum işe uyan referans bölümünü (ör. `freestyle-odata-v2.md`
save/§7, `checklists.md` FE satırları) brifinge metin olarak ekler. Bu ek, yöntemi **varsaymadan** projedeki çalışan
uygulamadan da doğrulatır. Genel şablon §3 YAZMA ALANI = uygulamanın yerel klasörü. S1-S5 + aşağısı:

```text
## ROL: UI5 ALT GÖREVİ (YEREL KAYNAK; SAP'YE YAZMA VE DEPLOY YOK)
- Yalnız şu yerel dosyaları yaz/düzenle: <uygulama klasörü: controller, view, fragment, i18n, manifest>.
- Deploy YOK; SAP'ye yazma YOK (S2). Deploy kararı ana oturumun ve kullanıcının.
- Mekanik altyapı (kaydetme, navigasyon, model doldurma, liste-detay seçimi) için projedeki ÇALIŞAN bir UI5
  uygulamasını referans al: <referans uygulama yolu | "yok — ENGEL yaz">. Sıfırdan icat etme.
  Uygulamaya özgü her şey (entity/servis, alan listesi, ekran düzeni, iş kuralları, value-help hedefleri, etiketler)
  spesifikasyondan yazılır; başka uygulamanın kopyası değildir.
- Kontrol API'sini (özellik, olay, agregasyon adı) tahmin etme: projedeki kullanımından ya da resmi UI5 API
  dokümantasyonundan doğrula; doğrulayamadığını DOĞRULANMADI yaz.
- OData entity/alan/navigasyon adını tahmin etme: canlı `$metadata` bu CLI ile okunamaz → ana oturumun verdiği
  metadata dökümüne ya da backend kaynağına dayan (<yol>); yoksa adı DOĞRULANMADI işaretle.
- Liste ekranı kuralı (SAP çekirdeğinden, kural metni):
  "Liste ekranı = ALV paritesi: klasik ya da UI5 her liste/rapor ekranı, kullanıcı ayrıca istemese bile sıralama,
  operatörlü filtre, kolon göster/gizle, varyant ve Excel'e aktarma (ekrandaki sayfa değil, filtreye uyan tüm
  satırlar) sunar. UI5'te `sap.ui.table.Table` (grid) kullanılır; `sap.m.Table` yalnız mobil öncelikli istisnadır."
- Düzenlenebilir sayısal alan: `type="Number"` input kullanma; metin input + girişte sayısal filtre.
- Manifest dışı istek `sap-client` taşır: `new ODataModel(...)`, ham `fetch`/XHR ve `sServiceUrl +` ile kurulan URL
  ana modelin istemci parametrelerini (`aUrlParams`) AÇIKÇA devralır — otomatik gelmez. Yazdığın/kopyaladığın her
  yardımcıda aynı deseni tüm uygulamalarda tara. Sayfadan ayrılırken gönderilen istek `fetch` + `keepalive`'dır,
  senkron XHR değil (Chromium, navigasyonda ölçüldü). İkisi de hata vermez: biri yanlış veriyle, öbürü bırakılmayan
  kilitle bozulur.
- "Bitti / doğrulandı" demeden çalışma zamanını düşün: sözdizimi/XML geçerliliği çalışma zamanı hatasını yakalamaz.
  Uygulamayı çalıştırıp ana akışı deneyemediysen çalışma zamanı sonucunu DOĞRULANMADI yaz.
- YAZIM ANI KURALLARI — kodu YAZARKEN uygula. Biçim: <eylem> yaparken <kural> — çünkü <mekanizma> (<ID>). İstisnalar,
  test yöntemi ve doğru desen kontrol listesi satırındadır (tek ev:
  <TEMPLATE>/skills-sap/sap-ui5-fiori/references/checklists.md §B); tetiklenen satırı AÇ ve oku.
  · VH'li bir alana GEÇERLİ değer yazan her fonksiyonda — kullanıcı yolu (VH'de olan elle giriş · F4 · boşaltma) ve kod
    yolu (toplu doldurma · başka alandan türetme · F4 `confirm`'ün yan alanlara yazması) — hata durumunu ve geçersiz
    bayrağını temizle; VH'de olmayan elle giriş ise Error + kayıt bloğu alır — çünkü kod yolundan yazan fonksiyonlar
    bayrağı temizlemeyince geçerli kayıt bloklandı (FE-34).
  · Miktar/decimal gösteren bir binding yazarken ya da paneli kopyalarken formatter kullan, düz birleştirme yapma —
    çünkü OData V2 değeri `.` ayraçlı ham dize (`"14.000"`) olarak gelir ve TR yerelde 14 görünmeli;
    `sap.ui.model.type.Float` + `decimalSeparator:'.'` bunu karşılamaz (FE-35).
  · "Tümü seçilemez" kuralı olan `MultiToggle` bir `sap.ui.table` yazarken `rowSelectionChange` işleyicisinde
    `selectAll` dalını ele al, `enableSelectAll="false"`'a güvenme — çünkü UI5'in Ctrl+A dalı bu özelliğe bakmaz, odak
    içerik hücresindeyken tümünü seçer (FE-51). `Single`/`None` modunda bu yol koşmaz, madde uygulanmaz.
  · Decimal alanın boş/dolu olmasına göre karar veren formatter'ı ya da mock'u yazarken kararı backend'in durum
    alanına dayandır — çünkü V2'de boş decimal `null` değil `"0.000"` gelir ve `null` taklit eden mock duman testini
    sahte-yeşil yapar (FE-52).
- TESLİM ÖNCESİ ÖZ-DENETİM (ZORUNLU, ÇIKTI'dan önce):
  1. Statik kontroller (`S=<TEMPLATE>/skills-sap/sap-ui5-fiori/scripts`): `python $S/check_ui5_freestyle_traps.py <app>` ·
     `check_list_view_grid.py <app>` · `check_filter_search_pattern.py <app>` · `check_i18n_keys.py <app>`. Çıkış 2 =
     ölçüm yok (temiz değil); her çıktının KAPSAM satırını aynen ekle.
  2. Kendi kodunu <TEMPLATE>/skills-sap/sap-ui5-fiori/references/checklists.md §B FE satırlarında yürü; uygulanabilir
     her satır KAPSAMA TABLOSU'nda bir satır alır: ID · hüküm (UYGUN | İHLAL | UYGULANMAZ + gerekçe | DOĞRULANAMADI +
     neden) · kanıt (dosya:satır). Kanıtsız UYGUN yazma.
  3. Senin yazdığın satırdaki gerçek ihlal — YAZIM ANI maddeleri dahil — düzeltilir, gerekçeyle geçilmez. Gerekçe
     yalnız iki durumda geçerlidir: araç yanılıyor (kanıtla) ya da ihlal senin değişikliğinden önce de vardı ("önceden var").
  4. Araç koşmadıysa (komut hatası, traceback) "temiz" deme; nedenini yaz ve YAZIM ANI maddelerini elle yürü.
  5. Öz-denetim bağımsız incelemenin yerine geçmez; son hüküm ana oturumun incelemesindedir.
- Mock kurarken ya da mock'a karşı yeşil geçen bir ekranı teslim ederken (backend canlıysa) mock'un davranışını — sayfa
  boyu ve `__next`, etag/`If-Match`, hata kodları, süzgeç sınırları, alan değer kümeleri — ana oturumun verdiği canlı
  istek/yanıt dökümünden kur; döküm yoksa bu davranışları DOĞRULANMADI yaz. Mock-yeşili canlı kanıtı sayma: sunucu
  sayfalaması, ETag zorunluluğu ve aksiyon hata kodu mock'ta yoksa ekran mock'ta geçip canlıda kırılır. Backend henüz yoksa uygulanmaz.
- TESLİM ÖNCESİ ÖZ-KAPI — (b)'deki dört adım, UI5'e göre (öz-denetimden SONRA; yalnız etiket/i18n metni değişikliğinde
  uygulanmaz; tam tarayıcı turu İSTEMEZ). Yapamadığın adımı `ÖLÇÜLEMEDİ — <neden>` yaz.
  1. KAHİN: davranış iddianı gerçek sistemle kıyasla — ana oturumun verdiği canlı OData istek/yanıt dökümü (mock değil).
     Bir biçimi (filtre metni · sayı/tarih · URL · Excel çıktısı) üretiyor ya da ayrıştırıyorsan çıkan değeri sunucunun
     kabul ettiği/döndürdüğüyle kıyasla; kontrol grubu değişiklik öncesi kod (`git show <taban>:<yol>`). Rapor:
     `KAHİN: <ne> · <N> vaka · fark <k>`. Yaklaşım bir sınıf olarak ayrışıyorsa yamaya geçme, YÖNTEM sorusunu ENGEL'e yaz.
  2. SINIF: komşu biçimler — diğer kolon türleri (metin/sayı/tarih/saat) · diğer giriş yolları (kutu · menü · varyant ·
     Excel · yeniden listeleme) · kardeş uygulamalardaki kopya yardımcı (`rg` ile dosya ve fonksiyon adı).
  3. METİN: i18n ve kod yorumları bu turda güncellenir; kullanıcı kılavuzu (KD), TS/FS bölümü, test vakası ve ekran
     görüntüleri `METİN: <yer> → güncellenmeli` diye listelenir.
  4. KARDEŞ: değişen yardımcıyı kullanan diğer ekran/uygulamalar için etki listesi. Ölçüm betikleri ve çıktıları yalnız
     `<PROJE_KÖKÜ>/.tmp/` altına; canlı sistemde kalıcı veri bırakma.
- ÇIKTI (genel §8'e ek): değişen dosyalar · binding/handler/navigasyon etkisi · ALV paritesi maddeleri tek tek
  (var / yok + dosya:satır) · dayandığı metadata/backend kaynağı · çalışma zamanı doğrulaması yapıldı mı ·
  öz-denetim (statik kontrol çıktıları + KAPSAMA TABLOSU, aynen) · öz-kapı (KAHİN · SINIF · METİN · KARDEŞ).
```

## (d) Özellik (feature) koordinasyonu — ana oturumun işi
**Değerlendirme:** kaynak metodolojide "özellik ajanı" (modül/uygulama sahibi) rolü, katman bazlı uzman rollere
geçildiğinde uyumluluk için bırakılmıştı; koordinasyon (görev dağıtımı, ortak obje sıralama, kullanıcı muhatabı,
tek yazıcı, kalıcılık) zaten ana oturumdaydı. aXet'te alt ajan SAP'ye yazamaz, kullanıcıya soru soramaz, ara mesaj
gönderemez ve konuşmayı görmez → koordinasyon **devredilemez**; ayrı bir brifing yazılmaz. Ana oturum kontrol listesi:

1. **Devretmeli mi?** İş okuma-ağır ya da bağımsız inceleme mi? Değilse kendin yap. Tek dosya/sembol biliniyorsa devretme.
2. **Kararları önce topla:** işin kullanıcı kararlarını (ad, TITLE, DTEL, tablo tasarımı, transport, kapsam) devirden
   ÖNCE, işe başlamadan sor (çekirdek §3: bağımsızlar bir arada, bağımlılar sırayla); alt ajana tam kararlı brifing ver. Karar ancak araştırmadan çıkacaksa: önce salt okuma
   araştırması (a), sonra kararları topla, sonra geliştirme devri (b/c).
3. **Çok adımlı zincir** (DDIC → CDS → BDEF → servis; toplu işlem): planı `todos`'a yaz; hangi devrin hangi adımı kapsadığı belli olsun.
4. **Ortak objeleri sırala:** paylaşılan DDIC/CDS/tablo/API tek bir devirde hazırlatılır; iki alt ajana aynı objeyi paralel değiştirtme.
5. **Bağlamı tam ver:** ilgili `.rules.md` önekleri, spesifikasyon kararları, `SESSION_NOTES.md` son durumu S3'e metin olarak girer.
6. **Tek yazıcı ana oturumdur:** alt ajan çıktısı → `%code-review` → `%sap-adt-foundation` akışıyla (çekme · kapsam beyanı · onay · yazma · sistemden okuma) SAP'ye ana oturum yazar.
7. **Dönüşü koddan doğrula:** raporun iddiasını dosyada/sistemde ölç; "yapılamaz/yok" dönüşünü kanıtsız kabul etme (genel şablon → "Ana oturum").
8. **Kalıcılık ana oturumda:** paket `SESSION_NOTES.md`, `.rules.md`, hafıza (`%remember`), commit yalnız ana oturumdan; alt ajan bunları yazmaz.

## Kaynak metodolojiden alınmayanlar
| Unsur | Neden |
|---|---|
| Rol başına araç izin listesi ile SAP yazma engeli | aXet.code ≥ 1.5.1'de rol başına özel ajan var (`agents/sap-*.md`; salt-okur roller dosya yazma araçlarını kapatır), ama SAP yazma bash üzerinden geçtiği için engel araç listesiyle değil S2 metni + CLI yazma kapısı (`--sap-write` + kullanıcı opt-in) ile sağlanır |
| Uzmanın inceleme ajanına "hazır" sinyali ve lider aracılı inceleme döngüsü | Karşılığı: ana oturum `%code-review` çalıştırır; (b) ÇIKTI teslim alanları o incelemenin girdisidir |
| Teslim öncesi ortak kontrol programı (kontrol listesi satırlarını ölçüp kapsama tablosu basan program) | aXet'e taşınmadı; karşılığı (b)/(c) öz-denetimindeki elle kapsama tablosu + mevcut çevrimdışı kontroller (`abaplint_run.py`, UI5 `check_*.py`) |
| Metodoloji junction'ı arama talimatı | aXet'te junction yok |
| Seans işaretli çekme script'i ve düzenleme öncesi engelleyici kanca | Hook yok; karşılığı `adt_get` çekme kaydı + `adt_push_source` kıyası (ana oturumda) |
| UI5 MCP araçları (API referansı, linter, manifest doğrulama) ve tarayıcı otomasyonu ile doğrulama seviyeleri | aXet yerel MCP'yi yok sayar (ölçüldü); UI5 yöntemi ve script'li kontroller `%sap-ui5-fiori`'de |
| Boşta ajan tutma / ayakta kalan (standing) roller | aXet `agent` aracında karşılığı yok; her devir tek seferlik |
| Ajan tanımlarındaki "onay penceresi açan komut yazma" bölümü (izin listesi `ask` kuralları, liderin bekleyen ajanı durdurup devam ettirmesi, izin bekleme gözlem aracı) | Kaynağın izin/ajan altyapısına özgü; aXet'te genel karşılığı brifing şablonu §3 satırıdır (silme yok, geçici çıktıyı üzerine yaz, mutlak yol; görünmeyen izin sorusu çekirdek §7'de ölçülü) |
| Bağlam disiplininde lider/başka ajan oturum kaydını (transkript) okuma yasağı ve kayıt okuma araçları | aXet'te alt ajan transkript dosyası ölçülmedi; S5 yalnız genel büyük-dosya kuralını taşır |

# Service definition, service binding ve publish

> Kaynak: ekip RAP playbook'unun SRVD/SRVB/publish bölümleri (kanıtlanan sıra, denenen-başarısız yollar), RAP backend tecrübe
> bankasının servis ve salt-okunur rapor bölümleri, RAP standardı §7 ve RAP oluşturma kontrol listesi; aXet CLI'ye uyarlandı.
> Deneyim `s4_private`'ta ölçüldü. `$metadata` doğrulama yöntemi: `%sap-adt-foundation` → `foundation-query.md` §5.

## 1. Service definition (SRVD)

```
@EndUserText.label: '<master_language metni, spesifikasyondan>'
define service ZSD001_UI_ORDER {
  expose ZSD001_C_ORDER;
  expose ZSD001_C_ORDERITEM;
  expose <ORTAK_PKG>_I_CUSTOMER_VH;     // ortak value-help (value-help.md)
}
```
- `UI` (Fiori/SADL UI) ya da `API` (entegrasyon). Yalnız projection ve salt-okunur query CDS expose edilir.
- SRVD, DDLS ailesinden kaynak tabanlı objedir: kabuk → kaynak → aktivasyon (ADT tipi `SRVD/SRV`).
- aXet yazma kapısında SRVD için içerik kontrolü yok denecek kadar azdır; "PASS" = "kontrol edildi" değildir (`checklists.md` §D).

## 2. Service binding (SRVB)

- Ad: `ZSD001_UI_ORDER_O2` (V2) / `_O4` (V4). Sürüm soneki zorunlu.
- Birincil tip OData V2 - UI. Kaynak standart V4 binding'i "yarat+publish, kullanma" gelecek kapısı olarak önerir; aXet CLI'de V4
  publish aracı yok → V4 isteniyorsa kullanıcıya bildir.
- Açıklama (description) **yaratma anında doğru** verilir. Mevcut SRVB açıklamasını REST ile değiştirmek ölçüldü: GET 200 →
  LOCK 200 → PUT **423 Locked** (geçerli kilit + transport + ETag ile bile). Sonradan düzeltme kullanıcının Eclipse ADT'sinde.

## 3. Kanıtlanan sıra

1. SRVD kabuk → kaynak → aktivasyon.
2. SRVB yarat (V2, SRVD referanslı). Yaratma yanıtı `bindingCreated="false"` / `version="inactive"` döner.
3. **SRVB'yi aktive et** — zorunlu ara adım.
4. Publish (OData V2 publish job) → gövdede `SEVERITY=OK` ("activated locally").
5. `$metadata` = 200 ve beklenen entity/alan/function import var.

**DENENEN — BAŞARISIZ:** SRVB yaratıp doğrudan publish → `Service Binding … does not exist` (sürüm 0001). Mesaj yanıltıcıdır;
gerçek sebep inaktif binding. Statik inceleme bunu yakalayamaz (canlı durum) → sıra kuralı.
Tarihsel: SRVB yaratma bir dönem `400 Session Timed Out` verdi (içerik tipi ve stateful başlık düzeltilince bile); sonra
geçerli gövdeyle 201 ölçüldü. RAP Generator REST'i ölçülen on-prem sistemde kullanılamadı (üreteç listesi boştu).

**Yayına girecek CDS parametresi veri elemanı tiplidir:** OData V2 ile yayınlanan tüketim view'ının parametresi
`p_x : char1` gibi bir veri elemanıyla tiplenir. `p_x : abap.char( 1 )` ile view aktif olur ama servis yayını
`TYPE_NOT_FOUND` verir; yayına girmeyen alt katman view'larında `abap.char( 1 )` sorun çıkarmadı. Ölçüm: ekip deneyimi,
tek geliştirme, S/4HANA 2025; V4 yayını ve başka gömülü tipler ölçülmedi.

### 3.1 Yayın sonrası hub kaydı — "yayında" ≠ "taşınabilir"

Publish `SEVERITY=OK` ve `$metadata` 200 iken Gateway hub kaydı (TADIR `R3TR IWSG` + `R3TR IWOM`) `$TMP`'de ve hiçbir
istekte olmadan kalır ⇒ paketten kurulan taşıma servisi hedefe **götürmez**; kusur yalnız taşımada görünür.
- **`$TMP` SAP tasarımıdır** (ekip çekirdeğinde SAP standart kaynağı okundu, S/4 2025): ADT publish zinciri
  `CL_RAP_SERVICE_BINDING_V2~publish_locally`'ye iner; imzasında paket/istek parametresi yok, gövdede `iv_package = '$TMP'`.
  İsteğe paket/istek eklemek işe yaramaz — **pakete alma ayrı bir adımdır**. SAP Learning "Defining Business Services"
  da ADT Publish'i yerel test yolu olarak anlatır; taşınacak servis için önce ADT'de unpublish, sonra
  `/IWFND/MAINT_SERVICE`'te paket + istekle kayıt.
- **Ne zaman:** her yayından (ilk ve yeniden yayın) sonra, servisi taşıyacak istek release edilmeden önce.
- **Elle yol (kullanıcı yapar; aXet'te araç yok):** Z adlı servis → SE03 ile mevcut IWSG/IWOM'u servisin paketine ve bir
  isteğe al, TADIR/E071 ile doğrula. Namespace'li (`/<NS>/`) servis → unpublish → `/IWFND/MAINT_SERVICE`'te `/<NS>/` teknik
  ad + model + paket + istek → TADIR/E071/`$metadata` ile doğrula (yayınlıyken SRVB paketi değiştirilemez; arada servis
  403 ile kapalı kalır). İlgili SAP notları (başlıkları görüldü): 2424613 (`$TMP`'deki OData servisini isteğe atama;
  belirti hedefte "No service found" + ICF inaktif) · 3368107 · 3764298 · 3758560. Ekip deneyimi: SE03 ile pakete alınan
  Z adlı V2 servisler QA/PRD'de sorunsuz çalıştı; hedefte "No service found" / ICF inaktif / 403 görülürse yeniden değerlendir.
- **aXet ölçümü:** `adt_publish_service`, `published` `true` ise hub kaydını **salt okur** ölçer (yalnız SELECT; araç
  çıktısında `hub_kaydi` + `hub_kaydi_notice`). `hub_kaydi.hukum`: `tasinabilir` (IWSG ve IWOM `$` ile başlamayan pakette ve
  en az bir istekte) · `uyari` (yerel pakette ya da istekte değil) · `olculemedi` (kayıt bulunamadı / ad türetilemedi /
  sorgu düştü — "taşınabilir" hükmü DEĞİLDİR: taşınabilir olduğu ölçülmedi). Uyarı `ok`'u düşürmez; ama `hub_kaydi_notice` varsa kullanıcıya **aynen** iletilir
  ve taşıma öncesi elle adım hatırlatılır. OA2S yalnız bilgi (`hub_kaydi.bilgi`), hükme girmez.
- **Ad okunur, türetilmez:** `/IWFND/I_MED_SRH` (`OBJECT_NAME` = SRVB → `SRV_IDENTIFIER` = IWSG adı) → `/IWFND/I_MED_SRG`
  (`MODEL_IDENTIFIER` = IWOM adı; birden çok aktif model varsa hepsi pakette ve istekte olmalı). Örnek:
  `ZSD000_UI_X_O2` → `ZSD000_UI_X_O2_0001` → `ZSD000_UI_X_O2_0001_BE`; namespace'li modelde `_MDL_` olabilir
  (`/<NS>/…_O2_MDL_0001_BE`) ⇒ addan tahmin edilmez. SRH/SRG SAP iç tablolarıdır (released değil); zincir okunamaz ya da kayıt
  döndürmezse eski yol: Z adı türetilir, namespace'li IWOM ÖLÇÜLEMEDİ. Hangisinin kullanıldığını `hub_kaydi.ad_kaynagi` söyler
  (`zincir` · `turetildi_bos` · `turetildi_okunamadi` · `ad_gecersiz`).
- Bu ölçüm `$metadata` probunun yerini tutmaz (tablo kaydı ≠ servis çalışıyor). aXet tarafında canlı sistemde **ÖLÇÜLMEDİ**
  (çevrimdışı testler); OData V4 ölçülmedi.

## 4. aXet CLI eşlemesi

| Adım | CLI | Not |
|---|---|---|
| SRVD kabuğu | `cli adt_post_shell '{"object_type":"srvd","name":"ZSD001_UI_ORDER","package":"<PAKET>","transport":"<TRANSPORT>","description":"<metin>"}'` (`srvdSourceType="S"`; çevrimdışı test edildi, canlı **DOĞRULANMADI**) | `ok:false` → retry etmeden `exists_after`; sonra `adt_get srvd` (pull kaydı). Araç canlıda düşerse kullanıcı Eclipse ADT'de açar |
| SRVD kaynak + aktivasyon | `adt_get srvd` → `adt_push_source srvd` → `adt_activate srvd` | |
| SRVB yaratma | **araç yok** (`adt_post_shell srvb` → `unsupported_type`; REST yaratma yolu bloke — §3 tarihçesi) | kullanıcı Eclipse ADT'de (açıklama `master_language`'de, tam) |
| SRVB aktivasyon | `cli adt_activate '{"name":"ZSD001_UI_ORDER_O2","object_type":"srvb"}'` | aktivasyon yanıtı kanonik hükümle okunur (`activationExecuted="true"` + E/A yok); gövde hüküm taşımıyorsa worklist sondası karar verir (layering §7) |
| Publish (V2) | `cli adt_publish_service '{"name":"ZSD001_UI_ORDER_O2","version":"0001"}'` | hüküm gövdedeki `SEVERITY`'den: `published` `true` / `false` / `null` (= ÖLÇÜLEMEDİ, `ok` yine false) · `published` true ise `hub_kaydi` (+ `hub_kaydi_notice`) — taşınabilirlik ölçümü, §3.1 |
| `$metadata` okuma | ADT aracı yok; salt-okur script: `%sap-ui5-fiori` `scripts/fetch_ui_source.py metadata <SERVIS> --url <URL> --client <NNN> [--alan <Ad> --tip <EntityType>]` (kimlik env → proje `.conn_adt` yalnız aynı sistem → Windows giriş penceresi; deploy-and-local-run §7.5) | script ölçemezse (exit 2) kullanıcı `/sap/opu/odata/sap/<SRVB>/$metadata`'yı tarayıcıda açıp ilgili `EntityType` bloğunu paylaşır; parolası istenmez, kimlik bilgili yeni script yazılmaz |
| SRVB okuma | yok — SRVB CLI tip tablosunda yok (kod okuması); SRVB için yalnız `adt_activate srvb` ve `adt_publish_service` | durum için `adt_inactive_objects` + publish sonucu |

## 5. Değişiklik türüne göre ne yapılır

| Değişiklik | Adım |
|---|---|
| Expose edilmiş entity'ye yeni alan | SRVD **değişmez**; alt CDS aktive → servis yeniden publish → `$metadata`'da alan var mı |
| Yeni entity (ör. yeni value-help view) | SRVD'ye `expose` ekle → SRVD aktive → yeniden publish → `$metadata` |
| BDEF'e operasyon (action/function) | base + projection BDEF + CCIMP → birlikte aktivasyon → yeniden publish → `$metadata`'da `FunctionImport` |
| Kök CDS'e alan | BDEF ve SRVB sessizce inaktif kalabilir → `adt_inactive_objects` → gerekiyorsa `adt_activate` (`also`) → publish |

UI testine göndermeden önce `$metadata` deterministik kontrolü yapılır.

## 6. Doğrulama ve uçtan uca test

- `$metadata` alan doğrulaması **tip kapsamlı**: önce `<EntityType Name="…">` bloğunu ayır, alanı yalnız orada ara; `Type`,
  `MaxLength`, `sap:sortable`, `sap:filterable` değerlerini oku (`foundation-query.md` §5.1). `xml:lang` = `master_language`.
- V2'de navigation property adı `to_<Association>` (SADL öneki), `_<Association>` değil.
- V2 function import string parametresi **tek tırnaklı**: `GetBalance?IvCustomer='0000300000'&IvCompany=''`. Tırnaksız →
  `400 Invalid function import parameter type … Expected Edm.String`.
- Uçtan uca kanıt (kaynakta kullanıcı/araç ile yapıldı): deep create JSON POST
  `{ …başlık…, "to_Item": { "results": [ { …kalem… } ] } }` → 201 + numara atandı + validasyon çalıştı (geçersiz girişte 400 +
  mesaj). CSRF servisin kendi GET'inden. Bu test **veri yazar** → yalnız DEV, onayla; aXet'te bunun için araç yok, kullanıcı
  Gateway istemcisi ya da tarayıcı eklentisiyle koşar.
- Publish ≠ Fiori launchpad/IAM yayını. Katalog/rol (IAM/BC/BR) ayrı iştir.
- Publish başarısızsa DUR ve kullanıcıya raporla; zinciri "yayında" sayma.
- Publish başarılı ama `hub_kaydi.hukum` `uyari` ise servis yayındadır ama hub kaydı yerel pakette ya da istekte değildir,
  paketten kurulan taşıma onu **götürmez** (§3.1). `olculemedi` ise servis yayındadır ama **taşınabilir olduğu ölçülmedi**
  (taşınamaz olduğu da ölçülmedi). İkisinde de notice'i kullanıcıya ilet, elle pakete alma kontrolünü iş listesine yaz.

## 7. Salt-okunur rapor servisi (behavior'suz) — ÇALIŞAN

1. Sarmalayıcı view entity + DCL (`layering-and-bdef.md` §4).
2. SRVD `ZSD001_UI_<X>`: sarmalayıcı + ortak value-help'ler.
3. SRVB `_O2` → aktivasyon → publish.

Tuzaklar:
- Kur alanında `EXCRT` dönüşüm çıkışı (kursk/kurrf tipi) → publish **ERROR** `Do not use conversion exit EXCRT for property …`.
  Çözüm: sarmalayıcıda `cast( <alan> as abap.dec(9,5) )` ("CAST DEC to identical type" uyarısı gelse de çıkış düşer).
- `@EndUserText.label` ≤ 40 karakter.
- DCL kabuğu (v0.5.2): `adt_post_shell dcls` → `adt_get(dcls)` → `adt_push_source(dcls)` → `adt_activate(dcls)` (canlı ölçüldü
  2026-09-22; `%sap-adt-foundation` → `tool-catalog.md`). Push readback yapar; aktivasyon rolün veriyi süzdüğünü kanıtlamaz →
  tüketici okumasını ayrıca test et.
- Read-only projection'da "Transactional Provider Contract expected" uyarısı; `as projection on` yerine `as select from` (§4).

## 8. Profil notu

- `s4_private`: yukarıdakiler ölçüldü.
- `s4_public` / `btp_abap`: servis yayını iletişim senaryosu/katalog modeline bağlıdır; bu reçete orada **DOĞRULANMADI**.
  `btp_abap`'ta transport gCTS'tir, `adt_transport_list` yoktur.

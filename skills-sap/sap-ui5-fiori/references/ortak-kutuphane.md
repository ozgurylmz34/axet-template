# Rapor ekranı = projenin ORTAK EKRAN KÜTÜPHANESİ (varyant + seçim varyantı + kolon filtresi + toplam / ara toplam)

> **Kural §0'dadır, reçete §1–§8'dedir.** §0 *ne* yapılacağını (bağla, kopyalama · toplam yöntemi · seçim varyantı · sürüm
> tabanı) söyler; §1–§8 *nasıl*: kütüphane yoksa kurulum, tüketim, uygulamaya özel farklar, yayın sırası, geri dönüş,
> tuzaklar, FS kararları. Şablon: `templates/ui5-freestyle/library/` (kütüphane) + `app/` (onu bağlayan rapor) +
> `backend-referans/` (varyant servisi) — giriş `templates/ui5-freestyle/README.md` §1 adım 0 (gövde seçim tablosu).
> **Kullanma:** işlem ekranı (giriş / onay / değişiklik) → kütüphanesiz gövde `app-bagimsiz/` (§0 KAPSAM).
> Grid davranış sözleşmesi `list-grid-alv.md` · seçim ekranı kuralları `list-grid-alv.md` §6 · save/plumbing
> `freestyle-odata-v2.md` · deploy `deploy-and-local-run.md`.

## 0. KURAL — rapor ekranı projenin ortak kütüphanesini BAĞLAR

- **NE:**
  1. **Bağla, kopyalama.** Rapor (seçim → grid liste) ekranının varyant penceresi, kolon filtresi ve Excel'i
     **projenin ortak ekran kütüphanesinden** gelir: manifest `sap.ui5.dependencies.libs["<kütüphane>"]` (`lazy` DEĞİL;
     kütüphanenin yeni bir modülüne bağlanan tüketici `"minVersion"` yazar — §5 madde 3) + `ortak` ResourceModel
     (`<kütüphane>.messagebundle`) + `index.html` resource-roots'ta kütüphane kökü. Uygulamaya `TablePersonalizer` /
     `VaryantServisi` / `VaryantPenceresi` / `SecimVaryanti` / `TarihKurali` / `KolonFiltrePenceresi` /
     `ColumnFilterParser` / `Toplam*` / `ExcelAktar` kopyası **konmaz**. Uygulamaya özel fark kütüphane seçenekleri ve
     kancalarıyla verilir (§4), kütüphane kodu kopyalanıp değiştirilerek değil.
  2. **Projede kütüphane yoksa ve backend UI5 ≥ 1.120 ise önce kurulur** — şablondan (`templates/ui5-freestyle/library/`,
     §2). Backend < 1.120 ise kütüphane kurulmaz; yol aşağıdaki **SÜRÜM TABANI** tablosundadır. ≥ 1.120'de "projede
     kütüphane yok" kopya util için gerekçe değildir.
  3. **Toplam / ara toplam:** raporda **tutar ya da miktar kolonu varsa yöntem A** varsayılandır — grid içinde ara
     toplam satırları + genel toplam satırı (`ToplamYoneticisi`); tutar para birimi kolonuna, miktar ölçü birimi kolonuna
     bağlanır, farklı birimler ayrı Σ satırı alır. Tutar/miktar kolonu yoksa toplam kararı FS'te yazılır ("toplam yok"
     da gerekçeli bir karardır). **Yöntem B** (grid dışında toplam paneli) yalnız FS'te gerekçesi yazılmış istisnadır
     (`ToplamYoneticisi` panel seçenekleri — `panelTable` · `panelModel` · `panelEntity`; §3.1).
  4. **FS taslağı üç kararı açıkça yazar — her biri kendi satırında, öğeleri tam:**
     - **Toplam satırı** = yöntem (A · B + gerekçe · yok + gerekçe) + A ya da B'de toplanan kolonlar + birim eşlemesi
       (tutar → para birimi kolonu, miktar → ölçü birimi kolonu, birimsiz).
     - **Varyant satırı** (grid **düzen** varyantı: kolon görünürlüğü / sırası / filtresi) = **mekanizma** + rapor kimliği
       (`persoKey`, varyant servisinde `ReportId`). Mekanizma: backend ≥ 1.120'de projenin ortak kütüphanesinin varyantı
       (kişisel + genel); backend < 1.120'de (kütüphanesiz gövde) kullanılan alternatif (ör. uygulamanın kendi varyant
       penceresi) + gerekçesi; mevcut kopya util'li raporun taşınmayan revizyonunda uygulamanın mevcut varyant
       mekanizması (taşıma ayrı iştir — KAPSAM).
     - **Seçim varyantı satırı** (seçim ekranı değerleri — madde 6) = **mekanizma** + seçim varyantı kimliği (düzen
       `persoKey`'inden harf duyarsız karşılaştırmada FARKLI) + dinamik tarih kuralı alan tarih alanları (tarih alanı
       yoksa "yok"). Mekanizma: backend ≥ 1.120'de kütüphanenin `SecimVaryanti`'si; kütüphanesiz gövdede ya da taşınmayan
       kopya util'li revizyonda "yok" ya da kullanılan alternatif + gerekçesi.
     Satırlardan biri yoksa ya da bir satırda bu öğelerden biri eksikse karar eksiktir (`sap-fs-ts-docs` DOC-FS-09).
  5. **Toplam'lı grid'de satır modu `visibleRowCountMode="Auto"`** (+ `minAutoRowCount`) — `rowMode` /
     `sap.ui.table.rowmodes.Auto` DEĞİL ve şablonun `SurumParca.satirModu`'su çağrılmaz. Ölçüldü (UI5 1.120.23):
     `rowMode` ile kurulan grid'de genel toplam satırının `fixedBottomRowCount` sabitlemesi yok sayılır, GT satırı yalnız
     kaydırınca görünür. `app-skeleton.md` §7.1'deki "1.120 hattında `rowMode`" eşleşmesi **toplamsız** grid içindir.
     **Geçerlilik:** kütüphaneli (≥ 1.120) her Toplam'lı grid'de; gerekçe 1.120.23'te ölçüldü — sonraki sürümde `rowMode`
     davranışı ölçülüp §8'e işlenene kadar geçerli (1.120 dışındaki 1.12x/1.13x ÖLÇÜLMEDİ).
  6. **Seçim varyantı — rapor seçim ekranında ZORUNLU.** Kullanıcı seçim ekranının değerlerini ad vererek kaydeder, sonra
     seçip uygular. Kütüphanenin `SecimVaryanti` modülü bağlanır (bağlantı örneği: şablon `app/` `Filter.controller.js` +
     `Filter.view.xml`; §3.3):
     - **Düzen varyantından ayrıdır:** aynı varyant servisi ve tablosu, **farklı rapor kimliği** — seçim varyantı kimliği
       düzen `persoKey`'inden **harf duyarsız karşılaştırmada** farklı olmak ZORUNDA (aynıysa iki varyant türü tek kayıt
       kümesinde karışır; düzen kimliği istemciden karışık harfle gidip sunucuda büyük harfle saklanır — `<önek>_list` ile
       `<ÖNEK>_LIST` aynı kimliktir). Kimlik **BÜYÜK harfle**, ≤ 40 karakter (servisteki `ReportId` büyük harf biçimlidir);
       öneri `<persoKey öneki>SEL`.
     - **Tarih alanı** sabit ya da dinamik kuralla saklanır: Bugün · Dün · Bu hafta (Pazartesi–Pazar) · Bu ay · Geçen ay ·
       Bu yıl · Son N gün (bugün dahil, N 1–366). Dönem tamdır; gün tarayıcının yerel takviminde yıl/ay/gün ile hesaplanır —
       milisaniye eklemek yaz saati geçişinde günü kaydırır.
     - **★ varsayılan varyant yalnız DOLDURUR:** açılışta seçim ekranını doldurur, **listeyi getirmez** (liste isteği /
       `navTo` YOK — kullanıcı Listele'ye kendisi basar). Ekranda henüz Enter'lanmamış yazı varsa (`kirliMi`) ★ uygulanmaz.
     - **Temizle → Standart** (`standart()`). Görünen adlar: düğme "Seçim Varyantı", etiket "Varyant: <ad>" / "(Standart)".
     - **Tüketici yükümlülükleri (kütüphane zorlayamaz):** `kirliMi` kancası **verilir** — kütüphanede isteğe bağlıdır;
       verilmezse ★ Enter'lanmamış yazıyı `sifirla()` ile sessizce siler · `al()` / `uygula()` / `kirliMi()` seçim ekranının
       **TÜM** alanlarını kapsar (ekrana alan eklenince üçüne de eklenir) · `al()` token değerini kontrolden okur ·
       `uygula()` model ile kontrolü birlikte yazar ve VH alanının hata durumunu temizler (FE-34) · `uygula()` liste isteği
       atmaz / `navTo` yapmaz.
     **İşlem ekranına** seçim varyantı kendiliğinden EKLENMEZ — eklemeden önce kullanıcıya sorulur. **Kütüphanesiz gövde**
     (`app-bagimsiz/`) seçim varyantı taşımaz; o gövdedeki rapor ekranında FS'te gerekçeli karar yazılır (madde 4). İşlem
     ekranı için kullanıcı **evet** derse ekran kendi gövdesinde kalır: backend ≥ 1.120 ise yalnız kütüphane bağlanır
     (madde 1'in üç bağ öğesi; util kopyalanmaz) ve `SecimVaryanti` bu maddedeki gibi kurulur; < 1.120'de kütüphane
     yüklenemez ⇒ seçim varyantı kurulamaz — bu kullanıcıya söylenir.
- **KAPSAM:** YALNIZ rapor ekranları. **İşlem ekranları** (giriş · onay · değişiklik · iş akışı ekranı) kapsam dışıdır
  (kaynak ekibin kullanıcı kararı); orada bu bölüm uygulanmaz, kütüphane modülleri gerekirse kullanılabilir.
  **Rapor ↔ işlem ekranı ölçütü:** ekranın birincil amacı kayıt üzerinde işlem ise (giriş · onay/red · değişiklik · iş
  akışı adımı) **işlem ekranıdır, liste içerse de**; birincil amacı listeleyip okumak / dışa aktarmak ise **rapor
  ekranıdır**. Bu ölçütün tek evi burasıdır; FE-58 ve DOC-FS-09 buraya atıf verir. Mevcut kopya util'li bir rapor bu kural
  yüzünden zorla taşınmaz — taşıma ayrı bir iştir; revizyon kütüphane adlı yeni kopya ekleyemez (madde 1), bu yüzden o
  rapora toplam ancak taşımayla gelir, taşınmıyorsa FS'te gerekçeli "toplam yok" yazılır.
- **SÜRÜM TABANI (ölçülmüş): ≥ 1.120.** Kütüphane `sap/ui/core/Lib` modülünün `getResourceBundleFor` fonksiyonunu 7
  modülde (`TablePersonalizer` · `VaryantServisi` · `VaryantPenceresi` · `SecimVaryanti` · `ToplamYoneticisi` ·
  `ExcelAktar` · `Surum`) çağırır. Ölçüm `GET https://ui5.sap.com/<sürüm>/resources/sap/ui/core/Lib-dbg.js`:
  1.71.85 → 404 · 1.108.57 → 404 · **1.114.10 → 200 ama `getResourceBundleFor` 0 eşleşme** · 1.120.52 → 200 + 2 eşleşme;
  1.115.1–1.119.0 CDN'de 404 (ÖLÇÜLEMEDİ). Tüketici şablonu 1.120 hattında doğrulandı (kaynak kurulum UI5 1.120.23).

  | Backend UI5 | Rapor ekranı |
  |---|---|
  | ≥ 1.120 | madde 1-6 (kütüphane + yöntem A + seçim varyantı) |
  | 1.114 – 1.119 | kütüphane ÇALIŞMAZ (1.114.10'da `Lib.getResourceBundleFor` yok; 1.115–1.119 ölçülemedi) ⇒ kütüphanesiz gövde (`app-bagimsiz/` + `surum/1.71`) + FS'te toplam, varyant ve seçim varyantı için gerekçeli karar |
  | < 1.114 (ECC / 1.71 dahil) | kütüphane yüklenemez (`sap/ui/core/Lib` yok) ⇒ kütüphanesiz gövde + FS'te gerekçeli karar |

  Eski sürüm **muafiyet değil yönlendirmedir**: FS kararı yine yazılır.
- **NEDEN:** rapor başına kopyalanan varyant / filtre / toplam kodu bir düzeltmenin her kopyaya ayrı ayrı taşınmasını
  gerektirir ve kopyalar zamanla ayrışır. Kaynak kurulumda kütüphaneye geçiş pilot + iki dalgada 11 rapor olarak yapıldı ve
  kullanıcı testinden geçti; tutar/miktar raporunda toplamın grid içinde (A) olması, raporlarda seçim varyantı ve ★'ın
  yalnız doldurması kullanıcı kararlarıdır (kaynak ekip).
- **NE ZAMAN:** yeni rapor ekranı kurulurken · rapora tutar/miktar kolonu eklenirken · mevcut rapora toplam eklenirken ·
  kütüphaneli rapora seçim varyantı bağlanırken · rapor kütüphaneye taşınırken · rapor FS taslağı yazılırken · işlem
  ekranına seçim varyantı istendiğinde (önce kullanıcıya sor) · kütüphaneye dokunan her değişiklikte (§5).
- **NEREDE:** bu bölüm kanonik metindir; kontrol: `checklists.md` **FE-58** · FS tarafı `sap-fs-ts-docs` **DOC-FS-09**.
  Otomatik kapı yok — kontrol inceleyici yargısıdır; statik tarayıcılar kütüphane kaynağını da tarar (`check_ui5_freestyle_traps`,
  `check_filter_search_pattern`: `src/` altında `.library` kökü).

### 0.1 Önce sürüm ve ekran türü

| Soru | Cevap → |
|---|---|
| Ekran **işlem ekranı** mı? (ölçüt: §0 KAPSAM) | bu reçete UYGULANMAZ → `app-bagimsiz/` |
| Backend UI5 ≥ 1.120 mi? (`<backend>/sap/public/bc/ui5_ui5/resources/sap-ui-version.json` → `version`; `app-skeleton.md` §7.1) | evet → §1 · hayır → `app-bagimsiz/` + **FS'te toplam, varyant ve seçim varyantı için gerekçeli karar** |

## 1. Projede kütüphane var mı? (sıfır kurulum vakası)

Proje kökünde ara: `**/ui/*/src/**/.library` (`<source_root>` altında; aXet klonunda DEĞİL).

- **Bir sonuç** → o kütüphaneyi kullan: kimliği `.library` `<name>`'den, BSP adı `ui5-deploy.yaml` `app.name`'den, sürümü
  `util/Surum.js` `SURUM`'dan oku. **Şablon `app/`'ı kopyalayacaksan önce** kütüphanede `util/SecimVaryanti.js` ·
  `util/TarihKurali.js` · `util/VaryantServisi.js` var mı bak — yoksa kütüphane şablondan eskidir (seçim varyantı şablon
  kütüphanesine 1.1.0 ile geldi) ve kopyalanan app açılışta `SecimVaryanti`'yi yükleyemez (modül isteği 404): önce
  modülleri §5 madde 3'e göre kütüphaneye ekle ve yayınla, sonra §3.
- **Sonuç yok** → §2 (kurulum). Kopya util ile "şimdilik" rapor yazılmaz (§0 madde 2).
- **Birden fazla** → DUR, kullanıcıya sor (projede tek ortak kütüphane beklenir; hangisinin kanonik olduğu iş kararıdır).

## 2. Kurulum — projede kütüphane yoksa (ilk kez; yalnız backend UI5 ≥ 1.120)

1. **Yer:** ortak paketin ui-root'u altında tek başına dizin — `<source_root>/<MODÜL>/<ORTAK_PAKET>/ui/ui_lib/`.
   `templates/ui5-freestyle/library/` içeriğini buraya kopyala (kaynak `src/<ns-yolu>/` altında; `webapp/` YOK).
2. **Kimlik** (projede bir kez, sonra değişmez): `com.example.sd.reuse` → projenin kütüphane ns'i (noktalı + eğik çizgili
   iki biçim, `src/` dizin yolu dahil); `Example Company` → kurum adı. Kimlik altı yerde aynı olmalı: `.library` `<name>` ·
   `library.js` `name` · `src/` yolu · `ui5.yaml` + `ui5-deploy.yaml` `metadata.name` · `package.json` `name` (şablon
   testi K1 ölçer).
3. **Varyant servisi:** `backend-referans/README.md`'deki objeler bu sistemde yoksa önce onlar (tablo → I/C CDS → BDEF →
   davranış sınıfı → SRVD/SRVB OData V2; `%sap-rap`). Adlar `util/Config.js` `VARYANT_SERVISI`'ne. Servis kurulmadan
   kütüphane varyant işlemlerini kapatır ve iletiyle söyler — tarayıcıya yedek YOK. ⛔ SAP objelerini kullanıcının verdiği
   paket/transport'ta yarat (kesin yasak C/D).
4. **Build:** `npm run build` (= `ui5 build --config=ui5.yaml --include-task generateResourcesJson --output-style Flat
   --clean-dest --dest dist`). Flat + `resources.json` + `library-preload.js` kökte olmalı (`deploy_ui.py` Flat olmayan
   dist'i koşturmaz).
5. **Yayın:** `ui5-deploy.yaml` yer tutucuları (`<BSP_ADI>` · `<SAP_PAKET>` · `<TRANSPORT_NO>` · host) — BSP adı, paket ve
   **transport kullanıcıdan** alınır (AI transport yaratmaz). Komut yalnız `deploy_ui.py` (`deploy-and-local-run.md` §3,
   **kullanıcı OK'undan sonra**) — kütüphane tipi `ui5.yaml type: library`'den otomatik tanınır (aşağıdaki not).
6. **Canlı doğrulama:** `deploy_ui.py verify <lib>` → canlı `library-preload.js` == dist · `GET /sap/bc/ui5_ui5/sap/<bsp-küçük>/library-preload.js` 200 ·
   `/UI5/APPIDX` (ya da `ui5_app_info_json`) kütüphane satırında token + güncelleme zamanı deploy anına geçti.
7. **Etiket:** `git tag ui-lib-<SURUM>` (geri dönüşün dayanağı, §5).

> **Kütüphane deploy'unda aXet araçlarının sınırı (gerçek BSP'de DOĞRULANMADI):** `deploy_ui.py` `ui5.yaml type: library`'yi tanır
> (`prepare` Flat düzeni + `library-preload.js` + `.library` tanım dosyasını ölçer; Namespace düzenli `dist/resources/` deploy
> ÖNCESİ reddedilir; `verify` `library-preload.js`'i karşılaştırır). **Ölçülmeyenler, kodda açıkça ÖLÇÜLEMEDİ basılır, sessiz
> PASS değildir:** canlının **tam dosya listesi** (`verify --tam`) ve deploy sonrası **`.canli/` anlık görüntüsü** library için
> kurulmaz (aracın anlık görüntü / tam liste katmanı uygulama düzenine — `webapp/` + `Component-preload.js` — göre yazılıdır).
> **Sonuç — HER kütüphane deploy'unda (ilk deploy'dan sonrakiler dahil) `drift` kapısı `--anliksiz` ister:** BSP canlıda VARSA ve
> `.canli/` anlık görüntüsü yoksa deploy "canlıdaki değişiklik ezilebilir" diye DURUR (fail-closed); kütüphanede anlık görüntü
> hiç kurulmadığı için bu her deploy'da tekrarlanır. Kütüphanede iletisi `fetch_ui_source.py anlik-kur` / `indir` ÖNERMEZ
> (`anlik-kur` kütüphanede ÖLÇÜLEMEDİ döner ve `.canli/` yazmaz; `indir` uygulama iskeleti kurar — çıkmaz). Kütüphane kaynağı bu projede zaten
> sürümlenen ve sahibi belli tek yerdense (§1: projede tek kütüphane) kullanıcı **bilerek** `--anliksiz` verebilir; bu bayrak
> yalnız kayma kıyasını atlar, kimlik · kapsam · transport · tier kapılarını ve deploy sonrası `library-preload.js`
> hash doğrulamasını atlamaz ⇒ canlı ≠ dist ise başarı yine beyan edilmez. **Güvenli** olmasının koşulu: deploy'dan önce canlı
> kütüphanenin başkasınca değiştirilmediği (ör. `/UI5/APPIDX` güncelleme zamanı / son sürüm etiketi) kullanıcıyla teyit
> edilmiş olmalı. Kütüphane için anlık görüntü katmanı ayrı iştir (IS-LISTESI'ne kalem).

## 3. Tüketim — rapor uygulaması

`templates/ui5-freestyle/app/`'i `ui/<uygulama>/`'ya kopyala (**`surum/` parçası UYGULANMAZ** — `app/` kendi `index.html`'ini
ve 1.120 parçasının bayt kopyası `util/SurumParca.js`'i taşır). Yer tutucular: uygulama ns'i · kütüphane ns'i (§1'de okunan
GERÇEK kimlik) · `<KUTUPHANE_BSP_KUCUK>` · `<KUTUPHANE_DIZINI_GORELI>` (şablon README §2).

### 3.1 Toplanan kolonları işaretle (yöntem A)

`List.controller.js` → `TOPLANAN` tablosu: `<ölçü kolonu key> → <birim kolonu key>` ya da `"-"`.

| Kolon türü | `sum` değeri | Örnek |
|---|---|---|
| Tutar | para birimi kolonunun key'i | `NetAmount: "Currency"` |
| Miktar | ölçü birimi kolonunun key'i | `OrderQuantity: "OrderQuantityUnit"` |
| Birimsiz sayı (adet, kalem sayısı) | `"-"` (birimsiz aile) | `ItemCount: "-"` |
| Birim kolonunun kendisi | işaretlenmez (toplanmaz) | `Currency` |

- **Farklı birimler ayrı Σ satırı alır** (aile × birim); birim kolonu gridde görünmüyorsa da gruplama yapılır — birim kolonu
  `columnsMeta`'da olmalıdır (gizli olabilir).
- **Birimi boş satır:** varsayılan ayrı "birimsiz" Σ alır. Hiç toplanmasın isteniyorsa `ToplamYoneticisi`'ne `birimsizAtla: true`.
- **Yalnız istemcide toplanabilen ölçü** (sunucu toplamı sorgulanamayan): kolon meta'sına `istemci: true` — JSON modunda
  toplanır, panel modunda sorgulanmaz, panel altında not görünür.
- **Ara toplam kırılımına uygun olmayan kolon** (hücresi metin taşımayan): `araToplamYok: true`.
- **Tam sayı kolonu:** `int: true` (kolon filtresi kesirli değeri reddeder).
- **Hücre biçimi:** tutar hücresi para birimine bağlanır — `parts: [{ path: '<tutar>' }, { path: '<para birimi>' }]` +
  `type: 'Currency'` (view `core:require` `Currency: 'sap/ui/model/type/Currency'`) + `formatOptions: { showMeasure: false }`.
  Kısıtsız `Decimal` tutarda sondaki sıfırı düşürür (`"12.50"` → `12,5`; JPY gibi ondalıksız para biriminde Currency `1.250`
  verir — UI5 1.120.50'de ölçüldü). Miktar hücresi kısıtsız `type: 'Decimal'` kalır (`"14.000"` → `14`, FE-35). Σ satırı para
  birimini de taşır ⇒ aynı hane.
- **Toplam yok kararı** (tutar/miktar kolonu yok ya da FS gerekçesi): `TOPLANAN`'ı boşalt, view'dan Toplam düğmesini,
  controller'dan `ToplamYoneticisi`/`ToplamMenusu`'nu kaldır; `rows` bağlamasını view'a geri yaz. Varyant + kolon filtresi +
  Excel kütüphaneden kalır. **Satır modu da değişir** — grid artık toplamsızdır ve `app-skeleton.md` §7.1 ≥ 1.119 backend'de
  toplamsız grid'de `visibleRowCountMode`'u yasaklar: view'dan `visibleRowCountMode="Auto"` + `minAutoRowCount`'u kaldır,
  `List.controller.js` `onInit`'te `SurumParca.satirModu(oTable, <en az satır>)` çağır ve oradaki "satirModu BURADA
  ÇAĞRILMAZ" yorumunu sil (o yorum Toplam'lı grid içindir).
- **Yöntem B (gerekçeli istisna):** `ToplamYoneticisi`'ne `panelTable` + `panelModel` (`tot` OData modeli) + `panelEntity`
  (sunucu toplam entity set'i) verilir; satır sayısı `Config.TOPLAM_TAVAN`'ı aşınca da toplam panelde gösterilir. Panel
  entity'si backend'de ayrıca tasarlanır — FS'te gerekçe yazılı olmadan kurulmaz.

### 3.2 Sözleşme (şablonda hazır — silme)

manifest `sap.ui5.dependencies.libs["<kütüphane>"] = {}` (**`lazy` verme**: kütüphane yüklenmeden ekran açılmamalı) + `ortak`
ResourceModel · index.html resource-root · `ui5.yaml` servestatic + `package.json` `build-lib` · yaşam döngüsü (`onInit` kurulum
sırası, rota girişinde `baslat()`, başka rotada `durdur()`, `onExit` destroy) · `rowsUpdated=".onUpdateFinished"` →
`rowsGuncellendi()` · Σ satırında gezinme yok (`_rt`) · Excel "Uygulanan Filtre" sayfası `List.controller` `_secimFiltreleri`'nden
gelir: seçim alanlarının token'ları + tarih aralığı (iki sınır doluysa, `_buildFilters` ile aynı gün; seçim ekranına alan
eklersen buraya da ekle). Ayrıntı: şablon README §8.

### 3.3 Seçim varyantı (§0 madde 6 — raporda zorunlu)

Şablon `app/` bağlantıyı hazır taşır; kopyadan sonra yalnız şu üçü rapora göre yazılır:

1. **Kimlik:** `util/Config.js` `SECIM_KIMLIGI` — **BÜYÜK harf**, ≤ 40, düzen `PERSO_KEY`'inden **harf duyarsız karşılaştırmada**
   FARKLI (sunucu büyük harf saklar; öneri `<PERSO_KEY öneki>SEL`). Aynı kimlik iki varyant türünü tek listeye karıştırır.
   Küçük harfli kimlikle okuma süzgecinin davranışı ÖLÇÜLMEDİ.
2. **Ekran durumu (`Filter.controller.js`):** `_secimAl` seçim ekranının her alanını düz JSON'a çevirir (MultiInput →
   `SecimVaryanti.tokenDizisi(oMI)`, değer **kontrolden** okunur; tarih → `{from, to}`) · `_secimUygula` aynı anahtarları geri
   kurar (`SecimVaryanti.tokenKur(oMI, dizi, keyField)` + model ile kontrolü birlikte yaz + VH alanında
   `setValueState("None")`, FE-34) ve tanımadığı anahtarları döndürür (kullanıcıya "uygulanmadı" iletisi) · `_secimKirliMi`
   (**verilmesi ZORUNLU**) Enter'lanmamış yazı var mı (MultiInput DOM değeri ya da tarih kutusunun metni `getValue()`'dan
   farklı). Seçim ekranına alan eklersen üçüne de ekle (Excel "Uygulanan Filtre" sayfası gibi — §3.2).
3. **Tarih alanları:** `tarihAlanlari: [{ ad, tur: "aralik", etiket }]` — dinamik kural (Bugün … Son N gün) alacak her tarih
   aralığı. Şablon kütüphanesi yalnız `"aralik"` türünü kodlar (tek tarih / dönem alanı: kütüphaneye geriye uyumlu tür eklenir —
   §5). Projedeki kütüphanenin `SecimVaryanti` başlığındaki tür listesine bak.

Değişmezler (şablonda hazır — silme): `onInit` sonunda `new SecimVaryanti({...})` (`kirliMi` dahil) + `baslat()` (★ varsa yalnız
DOLDURUR — `_secimUygula` liste isteği atmaz, `navTo` yapmaz) · başlık düğmesi `press=".onSecimVaryanti"` → `ac()` · etiket
`{sv>/etiket}` · Temizle → `standart()` · `onExit` → `destroy()`. Şablon testi bunları A11'de, tarih kurallarını T1'de (gerçek
kodla, yaz saati dahil) ölçer (`tests/test_ui5_kutuphane_sablonu.py`).

## 4. Uygulamaya özel farklar — seçenek ve kanca, KOPYA DEĞİL

Kütüphane kodunu uygulamaya kopyalayıp değiştirmek yasaktır (§0 madde 1). Fark şu yüzeylerden verilir; yüzey yoksa
**kütüphaneye geriye uyumlu yeni seçenek** eklenir (§5 kuralları), tüketicide yama yapılmaz.

| İhtiyaç | Yüzey |
|---|---|
| Başlangıçta gizli kolon | `TablePersonalizer` `defaultHidden: [key]` |
| Kolon filtresi değişince kendi yeniden bağlaman | `onColumnFilterChange(sProp, oFilter\|null)` → `true` dönerse kütüphane süzmeyi atlar |
| İÇERİR filtresini kod listesine genişletme | kolon meta `filterExpand(sTerim) → string[]` |
| Excel: ondalık hane · boolean metni · yığılı hücreyi ayrık kolona açma · başlık eki | kolon meta `scale` · `type: "boolean"` + `boolMetin` · `excel: [...]` · `etiketEki` |
| Varyant servisini bu raporda ezmek | `variantService: { serviceUrl, entitySet, nameMaxLen }` (alan alan) · seçim varyantında `SecimVaryanti` `varyantServisi: {…}` |
| Veri OData entity set'i değil, bellekteki dizi (function import çıktısı) | `ToplamYoneticisi` `kaynak: function(): Array` (+ adlı modelde `modelAdi`) — **istemci kipi**, §6.3 harf tuzağına bak |
| Yol çalışma anında değişiyor | `entityPath: function(): string` + değişince `baslat()` |
| Gösterilen satır kümesi değişince kendi alanını sıfırlama | `onDegisti()` |
| Liste okuma hatasının iletisini uygulama verecek | `onListeHatasi()` (yöneticinin toast'ı geri çekilir) |

## 5. Yayın sırası · regresyon · geri dönüş

1. **Kütüphane ÖNCE:** `util/Surum.js` `SURUM` artır (+ `.library` · `library.js` · `package.json` aynı değer) → Flat build →
   `deploy_ui.py` (kullanıcı OK'u, §2 notu) → canlı `library-preload.js` = dist → `/UI5/APPIDX` token deploy anına geçti.
   **Tüketiciyi yeniden yayınlamak token için GEREKMEZ** (ölçüldü: token kütüphane deploy'unda değişir); tüketici yalnız
   kendi kodu değiştiyse yayınlanır.
2. **Taşıma (PRD):** önce kütüphane (BSP + SICF), sonra tüketiciler — kütüphane index'e girmeden tüketici açılmaz.
3. **Değişiklik kuralları:** geriye uyumlu (yeni `opts` anahtarı / yeni metot serbest; mevcut seçenek silinmez, anlamı
   değişmez — kırıcı gerekiyorsa yeni modül adı) · her yayında `SURUM` artar · **metin değişikliği de değişikliktir** (tek
   yerden bütün raporlara gider). **Mevcut bir kütüphaneye yeni modül** (ör. seçim varyantı: `SecimVaryanti` + `TarihKurali`,
   varyant kodunun `VaryantServisi` + `VaryantPenceresi`'ne ayrılması) aynı kurallarla gelir: `SURUM` artar, kütüphane önce
   yayınlanır, yeni modüle bağlanan tüketicinin manifest'inde kütüphane satırına `"minVersion": "<SURUM>"` yazılır
   (sürümü tutmayan kütüphanede UI5'in davranışı ÖLÇÜLMEDİ). Ortak modülü bölen refaktör tüm tüketicileri etkiler ⇒ adım
   4'teki regresyon listesi refaktörden önce ve sonra ağ iziyle karşılaştırılır.
4. **Regresyon listesi** (her kütüphane yayınından önce, kimlikli yerel sunucuda): ilk iki tüketici (pilot) + her ekran
   türünden bir rapor (OData kipi · `kaynak` kipi · panel/B kullanan · çok birimli tutar). Her birinde: varyant kaydet/yükle/
   genel yap · kolon filtresi penceresi · Toplam aç/kapat + ara toplam + GT kaydırmadan görünür · Excel · seçim varyantı bağlı
   raporda: kaydet (sabit + dinamik tarih) → ★ yap → yeniden aç → ekran dolu, liste isteği YOK (ağ sekmesi) · Temizle →
   "(Standart)".
5. **Geri dönüş:** `git restore --source=ui-lib-<eski SURUM> -- <kütüphane>/src` → aynı yayın adımları (eski sürümü yeniden
   yayınla). Ölçüldü: geri yayın canlı `SURUM`'u eski değere döndürür, **token eski değere DÖNMEZ (yeni token)** ⇒ tarayıcı
   bayat önbelleği sunmaz. Tüketici yeni bir seçeneğe bağlandıysa kütüphaneyle birlikte geri alınır.

## 6. Tuzaklar (ölçülmüş)

### 6.1 Toplam'lı grid'de `rowMode` — GT satırı kaybolur

```xml
<!-- YANLIŞ (Toplam'lı grid) — UI5 1.120.23: fixedBottomRowCount yok sayılır, GT satırı yalnız kaydırınca görünür -->
<table:Table id="listTable" rowsUpdated=".onUpdateFinished">
  <table:rowMode><rowmodes:Auto minRowCount="10"/></table:rowMode>
<!-- controller'da da aynı etki: SurumParca.satirModu(oTable, 10)  (1.120 parçası rowMode kurar) -->

<!-- DOĞRU -->
<table:Table id="listTable" visibleRowCountMode="Auto" minAutoRowCount="10" rowsUpdated=".onUpdateFinished">
```

`visibleRowCountMode` 1.119'da deprecated'dır ama 1.120'de çalışır. **Hangisi nerede:** kütüphaneyi tüketen Toplam'lı grid →
`visibleRowCountMode="Auto"`; toplamsız grid (kütüphanesiz gövde ya da kütüphaneli raporda "toplam yok" kararı, §3.1) →
`SurumParca.satirModu`. Şablon testi A7 bunu `app/` için zorlar. **Geçerlilik:** §0 madde 5.

### 6.2 Kütüphane yayını görünmüyor — önbellek / app-index token

Tarayıcı kütüphaneyi app-index token'lı URL'den önbellekler. Yayından sonra eski davranış görülüyorsa önce `/UI5/APPIDX`
satırındaki token ve güncelleme zamanının deploy anına geçtiğini ölç; geçmediyse sorun yayındadır (tüketici yeniden yayını
çözüm değildir). Yerelde: `servestatic` yerel `dist`'i sunar — kütüphane kodu değiştiyse önce `npm run build-lib`, sonra
tarayıcıyı yenile (`dist` gitignore'lu, her makinede ayrı build). Canlı kütüphaneyle kıyas için servestatic satırı geçici
yorumlanır.

### 6.3 Harf duyarlılığı KİPE bağlı

| Kip | Süzgeç nerede | Harf |
|---|---|---|
| `entityPath` (OData) | sunucuda (`$filter`) | **Eşittir harfe DUYARLI** (backend EQ); İçerir için şablonun harf varyantları |
| `kaynak` (bellekteki dizi) | istemcide | **duyarsız** (Türkçe `i → İ` / `ı → I` eşlemesiyle) |

Aynı kolon iki kipte farklı sonuç verebilir — ölçerken tek değişken (kipi sabit tut), kullanıcı testinde iki kipten birer
rapor dene.

### 6.4 Varyant adı çakışması — sahip kuralı (sunucuda)

Ad tekilliği aynı rapor kimliği (`ReportId` = `persoKey`) içinde, harf duyarsız: **özel** ad, sahibin kendi özel varyantları +
tüm genel varyantlarla; **genel** ad, o rapordaki TÜM varyantlarla (kimin olursa olsun) çakışmaz — başkasının özel
varyantıyla çakışan genel ad "başka kullanıcıda var" iletisiyle reddedilir. Başkasının genel varyantında yalnız düzen
(`Config`) değişir; ad / genel bayrağı / silme yalnız kaydedendedir. Ad büyük harfle saklanır, uzunluk `nameMaxLen` (şablon
tablosunda 14). **Varsayılan varyant tarayıcıdadır** (`<persoKey>_defVar`). Ret HTTP 400 + ileti olarak gelir; kütüphane
iletiyi gösterir (`backend-referans/README.md` §Sahiplik). Seçim varyantının adı aynı raporun düzen varyantı adıyla
çakışmaz (ayrı kimlik; kod okuması, canlıda ÖLÇÜLMEDİ); seçim varyantının ★'ı da ayrı anahtardadır (`<SECIM_KIMLIGI>_defVar`).

### 6.5 Yerel sunucu

`servestatic` bloğu proxy bloğundan **sonra** yazılır ve `beforeMiddleware: fiori-tools-proxy` alır (önce yazılınca sunucu
başlamadı — gözlem). `ui5-mock.yaml`'da proxy yoktur ⇒ `afterMiddleware: compression`. Blok build'e ve `ui5-deploy.yaml`'a
girmez. Tarayıcı turu kimlikli sunucuda (`deploy-and-local-run.md` §1).

### 6.6 Kalkan seçenekler

`bundle` / `itemsPath` kütüphanede yok sayılır (metinler kütüphane bundle'ından) — tüketici satırı uyarı üretir, silinir.
Tüketici kendi i18n'ine kütüphane anahtarlarını (`var.*` · `sv.*` · `kfp.*` · `tot.*` · `exp.*`) kopyalamaz.

## 7. FS taslağına yazılacak üç karar

```
Toplam / ara toplam: A (grid içi) | B (panel) — gerekçe: … | yok — gerekçe: …
  Toplanan kolonlar: <kolon> → <birim kolonu> ; <kolon> → birimsiz ; …
Varyant: mekanizma = projenin ortak kütüphanesi (kişisel + genel) — rapor kimliği (persoKey/ReportId): <ANAHTAR>
Seçim varyantı: mekanizma = projenin ortak kütüphanesi (SecimVaryanti; kişisel + genel) — seçim varyantı kimliği
  (ReportId, persoKey'den harf duyarsız farklı, BÜYÜK harf): <ANAHTAR>SEL — dinamik tarih kuralı: <tarih alanı> | yok
```

Kütüphanesiz gövde seçildiyse (sürüm < 1.120) aynı üç satır **gerekçesiyle** yazılır; varyant satırında mekanizma kullanılan
alternatiftir:

```
Varyant: mekanizma = uygulamanın kendi varyant penceresi (kişisel + genel) — gerekçe: backend <sürüm>, kütüphane
  yüklenemez — rapor kimliği (persoKey/ReportId): <ANAHTAR>
Seçim varyantı: yok — gerekçe: backend <sürüm>, kütüphane yüklenemez; kütüphanesiz şablon seçim varyantı taşımaz
  (ya da kullanılan alternatif + gerekçe)
```

Mevcut kopya util'li raporun taşınmayan revizyonunda (rapora tutar/miktar kolonu ekleniyor; kütüphaneye taşıma ayrı iştir — §0
KAPSAM) üç satır yine yazılır — toplam kütüphane bağı olmadan gelmediği için toplam satırı "yok" + gerekçedir; varyant
satırında mekanizma uygulamanın mevcut varyant mekanizmasıdır; seçim varyantı da taşımayla gelir:

```
Varyant: mekanizma = uygulamanın mevcut varyant penceresi (kopya util; kütüphaneye taşıma ayrı iş) — rapor kimliği
  (persoKey/ReportId): <ANAHTAR>
Seçim varyantı: yok — gerekçe: kopya util'li rapor, kütüphaneye taşımayla gelir
```

İşlem ekranı FS'i bu satırları taşımaz; işlem ekranına seçim varyantı ancak kullanıcıya sorulup onaylanırsa eklenir (§0 madde
6) — eklenirse FS'e aynı biçimde "Seçim varyantı:" satırı yazılır. Satırların öğe listesi kanonik olarak §0 madde 4'tedir; bir
öğe eksikse (ör. mekanizması yazılmamış varyant satırı) `sap-fs-ts-docs` DOC-FS-09 EKSİK der.

## 8. Ölçülmeyen / sınırlar

- Tüketici şablonu (`app/`) tarayıcıda açılarak DENENMEDİ — statik kanıt (statik kontroller + bağımlılık çözümü,
  `tests/test_ui5_kutuphane_sablonu.py`; `ui5 build` CLI'sı bu testte koşmaz). Aynı tüketim deseni kaynak kurulumda rapor
  uygulamalarında kullanıcı testinden geçti (UI5 1.120.23).
- UI5 1.114.10'da kütüphane ÇALIŞMAZ (ölçüldü: `Lib.getResourceBundleFor` yok); 1.115–1.119 CDN'de olmadığından
  ÖLÇÜLEMEDİ; 1.120 dışındaki 1.12x/1.13x sürümlerinde `rowMode` ↔ `fixedBottomRowCount` davranışı ÖLÇÜLMEDİ (§6.1 yalnız 1.120.23).
- Genel varyant sahiplik kurallarının ikinci gerçek kullanıcıyla senaryoları kaynak kurulumda ÖLÇÜLMEDİ.
- **Seçim varyantı (§3.3):** kaynak kurulumda pilot raporda kullanıcı testinden geçti; şablonun `app/` bağlantısı tarayıcıda
  DENENMEDİ (statik: A11 + T1). ÖLÇÜLMEDİ: `Config` alanının sunucu tarafı fiili boyut sınırı · istemci saati yanlışsa "bugün" de
  yanlıştır (sunucu günü kullanılmaz — bilinçli sınır) · tek tarih / dönem (YYYYMM) türündeki alanlar (kütüphane yalnız
  `"aralik"` kodlar) · başka kullanıcının genel seçim varyantı canlıda iki gerçek kullanıcıyla.
- **aXet araç zinciri:** `deploy_ui.py` library kipi (Flat gate · `library-preload.js` doğrulaması · `.library` stray muafiyeti) ve
  `verify_ui_static_assets.py` (kaynak kökü `src/<ns-yolu>`) çevrimdışı testlerle ölçüldü (`tests/test_deploy_ui_kutuphane.py`);
  **gerçek BSP/ICF'de library yayını DOĞRULANMADI.** Tam dosya listesi + anlık görüntü library için ÖLÇÜLMEZ (§2 notu).
- `servestatic`in mock kipinde (`ui5-mock.yaml`) yerel kütüphaneyi sunduğu tek ölçümde geçersiz çıktı (port çakışması) — ilk
  kullanımda ölç: `GET /sap/bc/ui5_ui5/sap/<bsp>/library-preload.js` gövdesi yerel `dist` ile aynı mı.

## Bu dosyada ÇIKARILAN / DEĞİŞTİRİLEN
- 2026-12-15 (uyum turu 9, kulvar U): kaynağın standart bölümü (rapor ekranı = ortak kütüphane, §0) ve kurulum/tüketim/yayın
  reçetesi (§1–§8) tek dosyada birleştirildi; kaynakta ayrı dosyalardı. Karar günlüğü, kaynak kurulumun iç kayıt numaraları ve
  yeni-gate-yok notları alınmadı. `deploy_ui.py` komutları aXet'in `prepare/verify/deploy` + kullanıcı OK'u akışına çevrildi;
  kütüphane için tam liste / anlık görüntü sınırı aXet'e özgü eklendi (§2 notu).

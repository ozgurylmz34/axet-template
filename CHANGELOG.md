# Değişiklik günlüğü

<!-- ÜRETİLEN DOSYA — elle düzenlemeyin. Kaynak: `guncelle/yayinlar.json` · üretici: `yayin_hazirla.py` (yayın anında). -->

Her başlık bir yayın etiketidir (`git tag`). Kalem numaraları yayın commit'inin `Guncelleme-Kalemi:` trailer'larıyla ve `%guncelle` planıyla AYNIDIR: bir kalemi seçmek, aşağıda o kalemin altında listelenen DOSYALARI almak demektir. Yayın başına tek commit atıldığı için (Q2) kalem seçimi yalnız bu eşlemeyle, dosya düzeyinde yapılabilir; aynı dosyaya dokunan kalemler birlikte alınır.

★ = kritik kalem (`%guncelle` planında varsayılan olarak SEÇİLİ gelir).

## v0.5.25 — 2026-12-15

### 0.5.25-01 · Rapor ekranı için ortak ekran kütüphanesi şablonu: `library/` + onu bağlayan `app/`; kütüphanesiz gövde `app-bagimsiz/` (yetenek)

- **neden:** Rapor (seçim → grid liste) ekranlarının varyant penceresi, kolon filtresi, toplam / ara toplam ve Excel kodu her uygulamaya kopyalanınca düzeltmeler tek tek taşınıyor ve kopyalar ayrışıyordu. Şablonda artık `library/` (UI5 reuse library: kolon + düzen varyantı, seçim ekranı varyantı, kolon filtresi penceresi, toplam / ara toplam, Excel) ve onu manifest `libs` + `ortak` modeli + resource-roots ile BAĞLAYAN rapor uygulaması `app/` var; eski kopya-util gövdesi `app-bagimsiz/` olarak kaldı (backend UI5 < 1.120 ya da işlem ekranı için). Seçim varyantı: seçim ekranı değerleri ad verilerek kaydedilir, tarih alanı sabit ya da dinamik kuralla (bugün, dün, bu hafta, bu ay, geçen ay, bu yıl, son N gün) saklanır, ★ varsayılan yalnız doldurur, listeyi getirmez. Tutar/miktar kolonunda tutar hücresi para birimine bağlı `Currency` tipiyle gösterilir; Excel'in 'Uygulanan Filtre' sayfası seçim tarihlerini de yazar. Kütüphane UI5 >= 1.120 ister (1.114.10'da `Lib.getResourceBundleFor` yok; ölçüldü). Varyant servisi RAP referansı seçim varyantını taşıyacak biçimde tazelendi. Şablon tarayıcıda ve gerçek bir backend'de açılarak denenmedi (statik kanıt + 18 negatif kip). Mevcut projelerdeki kopya util'li raporlar bu değişiklikle kendiliğinden değişmez; yalnız yeni rapor şablonu ve kütüphane şablonu gelir.
- **dosyalar:** `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/README.md`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/package.json`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/ui5-deploy.yaml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/ui5.yaml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/Component.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/controller/App.controller.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/controller/BaseController.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/controller/Change.controller.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/controller/Filter.controller.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/controller/List.controller.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/css/style.css`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/i18n/i18n.properties`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/i18n/i18n_tr.properties`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/manifest.json`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/model/models.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/util/ColumnFilterParser.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/util/Config.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/util/KolonFiltrePenceresi.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/util/Sayi.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/util/TablePersonalizer.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/util/Tarih.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/util/TokenValidator.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/view/App.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/view/Change.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/view/Filter.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/view/List.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/package.json`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/ui5.yaml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/controller/BaseController.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/controller/Change.controller.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/controller/Filter.controller.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/controller/List.controller.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/i18n/i18n.properties`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/i18n/i18n_tr.properties`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/index.html`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/manifest.json`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/Config.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/SurumParca.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/view/Filter.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/view/List.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/README.md`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZCL_SD000_UI_VARIANT.ccimp.abap`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZSD000_C_UI_VARIANT.ddls.cds`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZSD000_I_UI_VARIANT.bdef`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZSD000_I_UI_VARIANT.ddls.cds`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZSD000_T_UIVAR.tabl.abap`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/package.json`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/.library`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/fragment/ToplamPaneli.fragment.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/fragment/ToplamPopover.fragment.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/library.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/messagebundle.properties`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/messagebundle_tr.properties`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/themes/base/library.source.less`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/themes/sap_fiori_3/library.source.less`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/themes/sap_fiori_3_dark/library.source.less`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/themes/sap_fiori_3_hcb/library.source.less`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/themes/sap_fiori_3_hcw/library.source.less`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/themes/sap_horizon/library.source.less`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/themes/sap_horizon_dark/library.source.less`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/themes/sap_horizon_hcb/library.source.less`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/themes/sap_horizon_hcw/library.source.less`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/ColumnFilterParser.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/Config.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/ExcelAktar.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/KolonFiltrePenceresi.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/PanelVeri.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/Sayi.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/SecimVaryanti.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/Surum.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/TablePersonalizer.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/Tarih.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/TarihKurali.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/Toplam.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/ToplamMenusu.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/ToplamPaneli.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/ToplamYoneticisi.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/TumSatir.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/VaryantPenceresi.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/src/com/example/sd/reuse/util/VaryantServisi.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/ui5-deploy.yaml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/library/ui5.yaml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/surum/1.120/README.md`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/surum/1.120/webapp/util/SurumParca.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/surum/1.71/README.md`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/surum/1.71/webapp/util/SurumParca.js`, `skills-sap/sap-ui5-fiori/tests/test_ui5_sablon.py`, `skills-sap/sap-ui5-fiori/tests/test_ui5_kutuphane_sablonu.py`, `skills-sap/README.md`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/ColumnFilterParser.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/KolonFiltrePenceresi.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/Sayi.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/TablePersonalizer.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/Tarih.js`
- **test:** `cd skills-sap/sap-ui5-fiori/tests && python run_tests.py -k test_ui5_sablon`, `cd skills-sap/sap-ui5-fiori/tests && python run_tests.py -k test_ui5_kutuphane_sablonu`
- **gerektirir:** —

### 0.5.25-02 · Kural: rapor ekranı util kopyalamaz, projenin ortak kütüphanesini bağlar (toplam yöntem A, seçim varyantı, sürüm tabanı ≥ 1.120) (kural)

- **neden:** Yeni `references/ortak-kutuphane.md`: rapor ekranında varyant / kolon filtresi / Excel kütüphaneden bağlanır; tutar ya da miktar kolonu varsa toplam / ara toplam grid içinde (yöntem A, birim kolonuna bağlı); Toplam'lı grid'de satır modu `visibleRowCountMode="Auto"` (UI5 1.120.23'te `rowMode` genel toplam satırının sabitlenmesini bozuyor); seçim ekranında seçim varyantı zorunlu; işlem ekranları kapsam dışı; backend UI5 < 1.120 ise kütüphane yüklenemez ve FS'te gerekçeli karar yazılır. Reçete: kütüphane yoksa kurulum, tüketim, kancalar, yayın sırası ve geri dönüş, tuzaklar. Kontrol listesine FE-58 eklendi; UI-PERSO-01 kütüphane bağlamaya göre güncellendi; SKILL yönlendirmeleri, grid, iskelet ve PRE-FLIGHT referansları ve bilinen hatalar indeksi güncellendi. Kütüphane deploy'unda canlının tam dosya listesi ve anlık görüntü kıyası ölçülmez (kodda ÖLÇÜLEMEDİ basılır); kütüphanede anlık görüntü kurulmadığı için kayma kapısı her kütüphane deploy'unda `--anliksiz` ister — nedeni ve güvenli olma koşulu referansta yazılı.
- **dosyalar:** `skills-sap/sap-ui5-fiori/references/ortak-kutuphane.md`, `skills-sap/sap-ui5-fiori/references/list-grid-alv.md`, `skills-sap/sap-ui5-fiori/references/app-skeleton.md`, `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`, `skills-sap/sap-ui5-fiori/references/checklists.md`, `skills-sap/sap-ui5-fiori/references/known-errors-ui5.md`, `skills-sap/sap-ui5-fiori/SKILL.md`
- **test:** `python tests/run_tests.py -k test_kimlik_hizasi`
- **gerektirir:** `0.5.25-01`

### 0.5.25-03 · FS taslağı rapor ekranında toplam, varyant ve seçim varyantı kararını üç ayrı satırla yazar (DOC-FS-09) (kural)

- **neden:** Rapor ekranı FS'inde toplam / ara toplam, düzen varyantı ve seçim varyantı kararı yazılı değilse geliştirici bunları kendisi seçiyor ve kullanıcı testi ekranda fark ediyordu. Doküman kontrol listesine DOC-FS-09 eklendi (her satırın öğeleri: toplam = yöntem + kolonlar + birim eşlemesi; varyant = mekanizma + rapor kimliği; seçim varyantı = mekanizma + düzen kimliğinden farklı büyük harfli kimlik + dinamik tarih kuralı) ve FS yazım rehberine kısa bölüm eklendi. İşlem ekranı FS'i bu satırları taşımaz; kütüphanesiz gövdede satırlar gerekçesiyle yazılır.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/references/doc-checklist.md`, `skills-sap/sap-fs-ts-docs/references/fs-authoring.md`
- **test:** `python tests/run_tests.py -k test_kimlik_hizasi`
- **gerektirir:** `0.5.25-02`

### 0.5.25-04 · `deploy_ui.py` ve `verify_ui_static_assets.py` UI5 kütüphane kipini tanır (Flat dist, `library-preload.js`) (yetenek)

- **neden:** `ui5.yaml` içinde `type: library` olan dizin artık kütüphane olarak tanınır: `prepare` build çıktısının Flat düzende olmasını ister (Namespace düzenli `dist/resources/` ile deploy BSP'ye yanlış kökten yükler ve yine 'Deployment Successful' der — deploy ÖNCESİ reddedilir), canlı doğrulama `library-preload.js` ile yapılır, `.library` tanım dosyası gizli-dosya kuralından muaftır, statik varlık doğrulaması kaynak kökü olarak `src/<ns-yolu>`'nu kullanır. Kütüphane tipi yalnız Python standart kütüphanesiyle okunur (PyYAML kurulumu gerekmez); okunamazsa (yinelenen anahtar, şema dışı tip, çoklu ya da boş belge, akış stili) uygulama yolu koşar ve deploy ÖNCESİ reddedilir. Sınır: kütüphane için canlının tam dosya listesi ve `.canli/` anlık görüntüsü ölçülmez — `verify --tam` ÖLÇÜLEMEDİ basar (sessiz geçmez); `fetch_ui_source.py anlik-kur` kütüphanede ÖLÇÜLEMEDİ döner ve `.canli/` yazmaz; kütüphanede her deploy'da kayma kapısı `--anliksiz` ister (iletisi `anlik-kur`/`indir` önermez, teyit + `--anliksiz` yolunu gösterir); gerçek BSP'de kütüphane yayını DOĞRULANMADI.
- **dosyalar:** `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-fiori/scripts/deploy_ui.py`, `skills-sap/sap-ui5-fiori/scripts/fetch_ui_source.py`, `skills-sap/sap-ui5-fiori/scripts/verify_ui_static_assets.py`, `skills-sap/sap-ui5-fiori/tests/test_deploy_ui_kutuphane.py`
- **test:** `cd skills-sap/sap-ui5-fiori/tests && python run_tests.py -k test_deploy_ui`, `cd skills-sap/sap-ui5-fiori/tests && python run_tests.py -k test_static_assets`
- **gerektirir:** `0.5.25-02`

### 0.5.25-05 · UI5 statik tarayıcıları kütüphane kaynağını da tarar (düzeltme)

- **neden:** `check_ui5_freestyle_traps.py` ve `check_filter_search_pattern.py` yalnız yolunda `webapp` olan dosyaları tarıyordu; UI5 kütüphanesinin kaynağı `src/<ns-yolu>/` altında durduğu için bu tarayıcılar kütüphane dosyalarına hiç bakmıyordu (sessiz kapsam kaybı). Artık `src/` altında `.library` bulunan ağaç da taranır ve KAPSAM çıktısı kütüphane dosya sayısını her koşumda yazar. Kütüphane kaynağına sokulan ihlal tarayıcıyı kırmızı yapar (negatif test). Kök olarak `<lib>/src` ya da `<lib>/src/<ns-yolu>` verilince de tanınır; KAPSAM'ın webapp sayısı kütüphane dosyalarını içermez (ayrı satır); `.library`'siz `src/` için ÖLÇÜM YOK iletisi kütüphane kök dizini ipucunu verir.
- **dosyalar:** `skills-sap/sap-ui5-fiori/scripts/_ui5scan.py`, `skills-sap/sap-ui5-fiori/scripts/check_ui5_freestyle_traps.py`, `skills-sap/sap-ui5-fiori/scripts/check_filter_search_pattern.py`, `skills-sap/sap-ui5-fiori/tests/test_ui5_kutuphane_sablonu.py`
- **test:** `cd skills-sap/sap-ui5-fiori/tests && python run_tests.py -k test_ui5_kutuphane_sablonu`, `cd skills-sap/sap-ui5-fiori/tests && python run_tests.py -k test_static_checks`
- **gerektirir:** `0.5.25-01`

### 0.5.25-06 · Dersler: kütüphane sonrası deploy ölçümü, canlı kontrol probu ve uygulama içi kılavuz (kural)

- **neden:** Deploy sonrası taşıma isteği ölçülürken ikili varlıklar (PNG) `R3TR SMIM` satırı olarak düştüğü için yalnız `LIMU WAPP` süzgeci 'eksik' gösterir; eski bir uygulamanın `ui5-deploy.yaml` transport'u çoktan release edilmiş olabilir (yayın öncesi istek durumu okunur, yeni numarayı kullanıcı verir); 'canlıda Fiori uygulamaları çalışıyor mu' sorusu yönetim tablosuyla değil `$metadata` ve `index.html` salt-okunur HTTP probuyla yanıtlanır; ekran davranışı değişen build planına uygulama içi kılavuz (KD kopyası) girer ve kılavuz için yeniden deploy gerekir. Başvuru: deploy referansı §4/§5, runtime doğrulama referansı §4.4a.
- **dosyalar:** `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-fiori/references/runtime-verification.md`
- **test:** `python tests/run_tests.py -k test_kimlik_hizasi`
- **gerektirir:** —

### 0.5.25-07 · Rapor şablonu: tutar hücresi para birimine bağlı `Currency` tipi, kısıtsız `Decimal` sondaki sıfırı düşürmez (düzeltme)

- **neden:** UI5 1.71 ve 1.84'te kısıtsız `Decimal` sayı hücresi kesri atar (`"12.50"` → `12`); 1.96 ve sonrasında sondaki sıfırı düşürür (`12,5`). Kütüphanesiz şablonda sayı hücresi `scale: 'variable'` kısıtını taşır; kütüphaneli rapor şablonunda tutar hücresi para birimine bağlıdır (`Currency` tipi, para biriminin ondalık hanesi) ve miktar hücresi kısıtsız `Decimal` kalır. Kaynak ekibin tarayıcı ölçümü (iki sürüm); aXet'te ayrıca ölçülmedi; 1.71/1.84'te para biriminin hanesinden fazla haneli tutar kesilir (sınır).
- **dosyalar:** `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app-bagimsiz/webapp/view/List.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/view/List.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/controller/List.controller.js`
- **test:** `cd skills-sap/sap-ui5-fiori/tests && python run_tests.py -k test_ui5_kutuphane_sablonu`
- **gerektirir:** `0.5.25-01`

### 0.5.25-20 · Servis yayınından sonra Gateway hub kaydının taşınabilirliği ölçülür (IWSG/IWOM paket + istek) (yetenek)

- **neden:** `adt_publish_service` SEVERITY=OK dönüp `$metadata` 200 verdiğinde servis yayında görünüyordu, ama SAP'nin ADT yerel yayın yolu hub kaydını (TADIR IWSG + IWOM) tasarım gereği `$TMP`'ye ve hiçbir isteğe girmeden yazar; paketten kurulan taşıma servisi hedefe götürmez ve kusur yalnız taşımada görünür. Yayın başarılıysa araç artık hub kaydını salt okur SELECT'lerle ölçer: ad önce `/IWFND/I_MED_SRH` → `/IWFND/I_MED_SRG` zincirinden okunur (namespace'li modelde `_MDL_` olabildiği için tahmin edilmez; zincir okunamazsa Z adı türetilir), sonra TADIR paketi ve E071 isteği. Sonuç `hub_kaydi.hukum`: `tasinabilir` · `uyari` (yerel pakette ya da istekte değil) · `olculemedi` (bulunamadı ≠ taşınabilir); uyarı `ok`'u düşürmez, `hub_kaydi_notice` ile görünür ve elle pakete alma yolunu (Z: SE03; namespace'li: unpublish → /IWFND/MAINT_SERVICE) söyler. RAP yayın rehberine ayrı bölüm eklendi. Çevrimdışı 34 test; canlı sistemde aXet tarafında ölçülmedi. Ad ve sürüm yalnız ASCII ile kabul edilir: ASCII dışı harf büyük harfe çevrilip başka bir nesnenin adına dönüşmez, Unicode rakam sorguya girmez.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/rap_service.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/tests/test_publish_hub_kaydi.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-rap/references/service-publish.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_hub_`
- **gerektirir:** —

### 0.5.25-21 · BE-89 kardeş ekseni: get_as_ranges aynı alanda NB üretebilir — sorgu sağlayıcısının seçenek CASE'i 10 seçeneği kapsar (kural)

- **neden:** Custom entity sorgu sağlayıcısında çerçeve aynı alandaki tek dahil BT aralığını bir hariç koşulla birleştirirken `E NB`'ye çevirebiliyor; seçenek CASE'i NB'yi tanımayan sağlayıcı 500 döndürdü (dış bildirim, düzeltmeden sonra 18/18 sorgu varyantı beklenenle eşit). BE-89 yalnız alanlar arası `or` eksenini anlatıyordu. İnceleme satırına ve RAP katman rehberine eklendi: CASE 10 seçeneğin hepsini işler, `NB` → `NOT ( col BETWEEN lo AND hi )`, canlı ölçüm matrisine 'tek dahil BT ∧ hariç' satırları konur. Tetik koşulunun tamamı izlenmedi; 7.58, sayısal/tarih anahtar ve managed BO ölçülmedi.
- **dosyalar:** `skills-sap/sap-code-review/references/checklist-rap.md`, `skills-sap/sap-rap/references/layering-and-bdef.md`
- **test:** `python -m unittest discover -s skills-sap/sap-code-review/tests -p test_checklists.py`
- **gerektirir:** —

### 0.5.25-22 · Push çıktısı E071 kaydını doğrulanmış gibi göstermez; aktivasyon ucuyla yapılan sözdizimi denetiminin metni düzeltildi (düzeltme)

- **neden:** Push, sınıf/program için transport ön kaydı isteği 2xx dönünce `[OK] R3TR entry registered` basıyordu; oysa kayıt E071'den okunmuyor ve 2xx'e rağmen E071'de kayıt oluşmayan vaka ölçüldü. Satır artık `[INFO] … E071 kaydi DOGRULANMADI (SE09/E071 ile bak)`. Ayrıca kütüphanedeki aktivasyon ucu tabanlı sözdizimi denetiminin açıklaması 'aktive etmeden' diyordu; ölçüm temiz inaktif sürümün bu çağrıda AKTİVE EDİLDİĞİNİ gösterdi. Metinler düzeltildi, davranış değişmedi; bu yolun tek çağıranı yazma kapısından geçen push akışıdır, salt okur denetim `adt_syntax_check` (checkrun) olarak kalır. Metin pinleri test edildi. Kütüphanedeki `register_object_in_transport` açıklaması da 'kayıt eklendi / tekrar eklemek zararsız' diyordu; artık `registered` alanının yalnız isteğin kabul edildiğini söylediğini, E071'in okunmadığını yazar.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/tests/test_metin_durustlugu.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_metin_`
- **gerektirir:** —

### 0.5.25-23 · Mermaid CLI kurulum önerisi sürüm pinli: @mermaid-js/mermaid-cli@11.17.1 (düzeltme)

- **neden:** `doc_tools` mmdc bulamayınca pinsiz kurulum komutu öneriyordu; pinsiz kurulum 12.x hattını getirir, render reçetesi yalnız 11 hattında ölçüldü. Kurulum önerisi 11.17.1'e (düşük şiddetli güvenlik danışmanlığı sonrası yama) pinlendi.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/scripts/doc_tools.py`, `skills-sap/sap-fs-ts-docs/references/pdf-with-screenshots.md`
- **test:** `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k mmdc`
- **gerektirir:** —

### 0.5.25-24 · abaplint pin 2.120.89 → 2.120.141 (yan yana ölçüldü, bulgu kümesi birebir) (düzeltme)

- **neden:** Yazma kapısının abaplint pin'i ekip çekirdeğindeki güncel sürüme alındı. Bu depodaki 14 ABAP dosyası her iki sürümle dosya başına sıralı koşuldu: ikisinde de 6 OK · 8 FINDING · 11 bulgu; sürüm adı dışında çıktı (bulgu satırları, durum satırı, çıkış kodu) 14/14 dosyada aynı. Negatif kontrol: var olmayan sürüm (2.120.9999) FAIL measured=false verdi. Kod incelemesi aracının pin'i eşitlik testine uygun olarak aynı sürüme alındı.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_abaplint.py`, `skills-sap/sap-code-review/scripts/abaplint_run.py`, `skills-sap/sap-code-review/references/abaplint.md`
- **test:** `python -m unittest discover -s skills-sap/sap-code-review/tests -p test_abaplint_run.py`
- **gerektirir:** —

### 0.5.25-25 · SAP dersleri: CDS birim cast'i ve V2 parametre tipi · SE54 görünüm kümesi kurulumu · Türkçe oturumda muhatap rolü ekran kodu · revizyonda atıl obje taraması (kural)

- **neden:** Ekip deneyiminden dört ders ilgili rehberlere eklendi. CDS: UNIT alanı cast ile metne çevrilmez (substring yedeği); OData V2'ye açılan view parametresi veri elemanı tipli olmalı, `abap.char` yayında `TYPE_NOT_FOUND` verir. Klasik: iki seviyeli SE54 kümesinde kök alan bağımlılığı, alt nesnede bakım görünümü + `S` özelliği + `MANDT`, SE93'te `VCLDIR-VCLNAME`; tablo ile ölçüm yolu. SD: Türkçe oturumda muhatap rolü dahili kodla değil ekran koduyla verilir (dahili AG = ekran SV; 'AG' yazılırsa TU kaydolur, IDoc partner profili bulunamaz). Intake: revizyon/geçiş kapanışında bu ve önceki değişikliklerin bıraktığı atıl kod/i18n/DDIC/Z nesne/uygulama taranır, silme listesi onayla.
- **dosyalar:** `skills-sap/sap-cds-ddic/references/cds.md`, `skills-sap/sap-rap/references/service-publish.md`, `skills-sap/sap-classic-abap/references/known-errors-classic.md`, `skills-sap/sap-intake-triage/references/modules/sd.md`, `skills-sap/sap-intake-triage/references/protocol.md`
- **test:** `python tests/run_tests.py -k sap_skill`
- **gerektirir:** —

### 0.5.25-26 · CDS rehberi: namespace'li sqlViewName önek uzunluğu hesabı düzeltildi (düzeltme)

- **neden:** CDS rehberindeki hesap '3 harfli namespace + 2 harfli modülde `/NS/SD001_V_` 12 karakter ⇒ 2 kalır' diyordu; örnekteki namespace 2 harfliydi, hesap kendi içinde çelişkiliydi. `len()` ile ölçüldü: `/ABC/SD001_V_` 13 karakter (14 sınırında 1 kalır), `/NSPC/SD001_V_` 14 karakter (sığmaz). Metin bu ölçüme göre düzeltildi; öneri aynı: namespace'li pakette view entity tercih edilir.
- **dosyalar:** `skills-sap/sap-cds-ddic/references/cds.md`
- **test:** `python tests/run_tests.py -k sap_skill`
- **gerektirir:** —

### 0.5.25-40 · %basla açılış prosedürü: önceki gün sonunun izi, açık işler üç kovada, önerilen adım ve kapanış tablosu (yetenek)

- **neden:** Açılış yalnız özetten en fazla 5 satır aktarıyordu; önceki günün kapanışının eksiksiz olup olmadığına hiç bakılmıyordu (ekip deneyiminde 15 açılışın hiçbirinde bu kontrol yapılmamıştı). Oturum özeti (`session_brief.py`) artık ayrı bir ÖNCEKİ GÜN SONU bölümü basar: remote yoksa ana dala birleşmemiş dallar; remote varsa push'lanmamış dal ya da commit, uzak dalı silinmiş yerel dal ve main dışı push'lu dallar (bu dalların main'e girip girmediği ölçülmez — PR squash ile birleşince git bunu göremez, satır bunu söyler); ayrık HEAD ve upstream'i tanımsız (`-u`'suz push'lanmış) dal da ölçülür; git hatasında satır ÖLÇÜLEMEDİ der, sessiz geçmez; iş listesinin son commit günü yalnız bilgi satırıdır (uyarı değil), hiç commit'lenmemiş iş listesi uyarıdır. `%basla` bu uyarıları raporun ilk maddesi yapar, açık işleri üç kovada (bizde · bekleyen · tetik) tablo olarak gösterir, tek bir sonraki adım önerir, adım adım kısa kapanış tablosu yazar ve kullanıcı seçene kadar işe başlamaz. Adımlar istemin kısalığına göre atlanmaz; gereksiz adım `gerekmedi — <neden>` diye yazılır. Tetikler: '%basla', 'nerede kaldık', 'en son ne yaptık'. `%basla` oturum ortasında da çağrılabilir: özet taze koşar, rapor ondan kurulur; kimlik satırı konuşmada bir kez yazılır.
- **dosyalar:** `skills/basla/SKILL.md`, `scripts/session_brief.py`, `tests/test_session_brief.py`, `README.md`, `docs/onboarding.md`
- **test:** `python tests/run_tests.py -k test_session_brief`
- **gerektirir:** —

### 0.5.25-41 · %gun-sonu prosedürdür: kalem başına karar, iş listesi önce → sonra tablosu, geçici dosya kontrolü ve kapanış tablosu (kural)

- **neden:** Gün sonu adımları istemin ayrıntısına göre eksik yürüyebiliyordu (ekip deneyiminde kısa istemli gün sonlarında birden çok adım birlikte atlandı). `%gun-sonu` artık 'gün sonu yap' kadar kısa bir istemde de adımları sırayla ve eksiksiz yürütür; gereksiz adım kapanış tablosuna `gerekmedi — <neden>` diye yazılır, her adım kanıt bırakır. İş listesinde dokunulan her kalem için karar verilir (KAPANDI ölçüm satırıyla · İPTAL karar cümlesiyle · KATILDI · AÇIK — güncellendi · dokunulmadı) ve rapora önce → sonra tablosu girer. Commit öncesi geçici dosya (ekran görüntüsü, deneme çıktısı, log) commit'e alınmaz, `.tmp/`'ye taşınması önerilir; gün sonunda silme yapılmaz. Rapor adım · durum · kanıt kapanış tablosuyla biter; `✗` satırı varken 'gün kapandı' denmez. 'iş listelerini güncelle' de bu skill'i çağırır. Gün sonu dalı main'e birleştirmez (değişmedi: birleştirme ayrı onayla `%commit-pr`). `%handoff` açıklaması diğer skill'lerle aynı blok biçimine getirildi; devir notunun `%basla` raporundaki yeri yazıldı.
- **dosyalar:** `skills/gun-sonu/SKILL.md`, `skills/handoff/SKILL.md`
- **test:** `python tests/run_tests.py -k test_skill_yonlendirme`, `python tests/run_tests.py -k test_yerel_birlestirme`
- **gerektirir:** —

### 0.5.25-42 · Çekirdek: oturum komutları prosedürdür; soru biçimi — her soru ayrı karar, bağımsızlar bir arada, bağımlılar tek tek (kural)

- **neden:** Çekirdek §0'a eklendi: 'nerede kaldık / en son ne yaptık' `%basla`'yı, 'gün sonu / iş listelerini güncelle' `%gun-sonu`'yu çağırır; komut adı yazılmasa da skill okunur ve adımlar sırayla yürür, ikisi de kapanış tablosuyla biter; açılışta kullanıcı seçmeden işe başlanmaz. Çekirdek §3'teki soru biçimi netleşti: her soru ayrı bir karardır (kısa bağlam, seçenekler, önerilen seçenek ilk sırada '(Önerilen)'); birbirinden bağımsız sorular bir arada sorulur, birinin cevabı ötekini değiştiren sorular tek tek ve sırayla; mesaja düz soru listesi yazılmaz. Önceki 'tek seferde' ifadesi bağımlı soruları da bir araya topluyordu. 'Kararları önce topla' ve 'kullanıcının bildiğini ölçme, sor' dersleri soru biçimi için çekirdek §3'e atıf verir. Oturum açılış kimliği `AXET-CORE-0.10.3` olur. Aynı biçim skill metinlerinde (intake-triage, odata-backend, gui-scripting, rol brifleri, FS/TS) ve kurulum kılavuzunda da uygulandı.
- **dosyalar:** `core/00-temel.md`, `memory/feedback_kararlari-once-topla.md`, `memory/feedback_kullanicinin-bildigini-olcme-sor.md`, `skills-sap/sap-intake-triage/SKILL.md`, `skills-sap/sap-intake-triage/references/protocol.md`, `skills-sap/sap-odata-backend/SKILL.md`, `skills-sap/sap-gui-scripting/SKILL.md`, `skills-sap/sap-dev/references/role-briefs.md`, `skills-sap/sap-fs-ts-docs/SKILL.md`, `skills-sap/sap-fs-ts-docs/references/fs-authoring.md`, `skills-sap/sap-fs-ts-docs/references/ts-authoring.md`
- **test:** `python tests/run_tests.py -k test_doctor`, `python tests/run_tests.py -k test_session_brief`
- **gerektirir:** —

### 0.5.25-43 · Ekip hafızasına 5 yeni çalışma dersi: yürütme yolu, kanıtlı öneri, belge statü turu, commit öncesi index, orantılı doğrulama (yetenek)

- **neden:** Yeni dersler: ① 'kod X durumunda Y yapar' demeden önce satır içi yorumu değil girişten o dala kadar yürütme yolunu oku (bayat bir yorum doğru 3 kılavuz cümlesini yanlışa çevirtmişti) ② görüş sorulunca kullanıcının beğenisinden bağımsız, ölçüme dayalı öneri ver ve karşı seçeneğin kazandığı koşulu yaz ③ belge durum turunda kapak satırıyla yetinme, gövdedeki statü bloklarını ve sürüm satırlarını da metinle ara ④ dosyaları adıyla eklemek index'te önceden staged duran başka işi commit'ten çıkarmaz: `git add`'den önce `git diff --cached --name-only` boş mu bak ⑤ alt göreve verilen doğrulama seviyesini gerekçesiz ağırlaştırma; ağır tur gerekiyorsa tek eksene daralt ve süreyi baştan söyle.
- **dosyalar:** `memory/MEMORY.md`, `memory/feedback_kod-yorumu-kanit-degil.md`, `memory/feedback_fikir-sorulunca-kanitli-oneri.md`, `memory/feedback_belge-durum-turunda-tum-statu-ifadeleri.md`, `memory/feedback_commit-oncesi-index-bos-mu.md`, `memory/feedback_alt-gorev-dogrulamasi-ise-orantili.md`
- **test:** `python tests/run_tests.py -k test_recall`
- **gerektirir:** —

### ★ 0.5.25-60 · Davranış değişikliği: abapGit teslim denetimi namespace'i ilk harfine göre değil, projedeki bildirime göre kabul eder (düzeltme)

- **neden:** abapGit çevrimdışı teslim denetimi (`abapgit_zip.py check|pack`) namespace'li nesneyi namespace'in ilk harfine bakarak müşteri sayıyordu: bildirilmemiş `/ZNS/…` kabul ediliyor (kesin yasak A kapısı açık kalıyordu), projede `customer_namespaces` ile bildirilmiş `/NSPC/…` ise reddediliyordu. Karar artık SAP çekirdeğindeki ad politikasından gelir (Z/Y · kilit nesnesi EZ/EY · `sap-project.json` → `customer_namespaces` ile bildirilmiş `/<NS>/`): bildirilmemiş `/Z…/`, `/Y…/` de RED (yazma kapısı 0.5.22-05'ten beri aynı kuralı uyguluyor). Namespace kabulü proje `sap-project.json` bildirimine dayanır; komut proje kökünden koşulur (ya da `AXET_SAP_PROJECT_DIR` = `--project-dir`), aksi hâlde namespace'li nesne RED, sebebi FAIL satırında yazar. Bağlantısız (`.conn_adt`'siz) projede de bildirim yeterlidir (0.5.25-64). Ad politikası yüklenemezse Z/Y eski yerel desenle sürer, namespace'li nesne RED. ASCII dışı harf içeren ad reddedilir (büyük harfe çevrilince başka bir ada dönüşmesin: `zcl_ß` → `ZCL_SS` olmaz).
- **dosyalar:** `skills-sap/sap-abapgit-delivery/scripts/abapgit_zip.py`, `skills-sap/sap-abapgit-delivery/SKILL.md`, `skills-sap/sap-abapgit-delivery/tests/run_tests.py`
- **test:** `python skills-sap/sap-abapgit-delivery/tests/run_tests.py -k namespace`, `python skills-sap/sap-abapgit-delivery/tests/run_tests.py -k policy`
- **gerektirir:** —

### 0.5.25-61 · Klasik program iskeleti namespace'li program adı üretir (yetenek)

- **neden:** `scaffold_classic_program.py` yalnız Z/Y önekli program adını kabul ediyordu; namespace'li projede `/NSPC/SD001_P_…` adı "desteklenmiyor" diye reddediliyordu. Ad kararı artık SAP çekirdeğindeki ad politikasından gelir: projede `customer_namespaces` ile bildirilmiş namespace'te program `/NSPC/SD001_P_X`, include'lar `/NSPC/SD001_I_X_T01` … olur; yerel dosya adları abapGit biçimindedir (`#nspc#sd001_p_x.prog.abap`); CLI planı Git Bash için `MSYS_NO_PATHCONV=1` notunu basar. Bildirilmemiş namespace ya da SAP namespace'i RED kalır (bağlantısız projede bildirim yeterli, 0.5.25-64). Z/Y adında hüküm ve çıktı değişmez. Uzunluk sınırları (26/30) namespace dahil sayılır; SAP'nin namespace'li program adı sınırı ölçülmedi. ASCII dışı harf içeren ad reddedilir (büyük harfe çevrilince başka bir ada dönüşmesin: `zcl_ß` → `ZCL_SS` olmaz).
- **dosyalar:** `skills-sap/sap-classic-abap/scripts/scaffold_classic_program.py`, `tests/test_scaffold_namespace.py`
- **test:** `python tests/run_tests.py -k scaffold`
- **gerektirir:** —

### 0.5.25-62 · UI5 kaynak indirme: namespace'li BSP adı OData yolunda kodlanır (düzeltme)

- **neden:** Deploy edilmiş UI5 uygulamasını indiren ve canlıda var mı diye bakan araçlar (`fetch_ui_source.py`, `deploy_ui.py`) UI5 repository OData yolunu BSP adını kodlamadan kuruyordu: `/NSPC/ORDER` için `Repositories('/NSPC/ORDER')`, ad içindeki `/` yol ayıracı gibi okunuyordu. Ad artık aynı dosyadaki ADT yolu gibi kodlanır (`Repositories('%2FNSPC%2FORDER')`); harf korunur, Z/Y adında yol eskisiyle bayt bayt aynıdır. Namespace'li gerçek bir BSP'ye canlı OData isteği ölçülmedi.
- **dosyalar:** `skills-sap/sap-ui5-fiori/scripts/_bspkaynak.py`, `skills-sap/sap-ui5-fiori/tests/test_bspkaynak_odata_namespace.py`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py -k bspkaynak`
- **gerektirir:** —

### 0.5.25-63 · Adlandırma standardı: namespace'li projede view entity adı ve klasik SQL view sınırı (kural)

- **neden:** `sap-dev` adlandırma standardı namespace'li projede CDS view entity adının nasıl yazılacağını söylemiyordu (`/NS/I_…` mi, `/NS/R_…` mi belirsizdi). Kural yazıldı: namespace Z/Y önekinin yerine geçer, paket gövdesi ve tip harfi korunur — `/NSPC/SD001_I_ORDER`, `/NSPC/SD001_C_ORDER`; `/NSPC/I_ORDER` biçimi yoktur. Behavior definition kök view adıdır, behavior sınıfı `/NSPC/CL_SD001_ORDER`. Klasik view'ın `sqlViewName`'i en çok 14 karakter olduğu için namespace'li pakette sığmaz (`/NSPC/SD001_V_` tek başına 14 karakter, 3 karakterli namespace'te 13) → view entity kullanılır. Kontrol listesine namespace öneki eklendi.
- **dosyalar:** `skills-sap/sap-dev/references/naming.md`
- **test:** `python tests/run_tests.py -k sap_skill_bilgi`
- **gerektirir:** —

### 0.5.25-70 · Güncelleme planı hızlandı: git süreç sayısı kayıtlı dosya sayısıyla büyümüyor (düzeltme)

- **neden:** `%guncelle`'de plan hesabı (ön kontrol, geri dönüş noktası ve plan adımlarında üç kez koşar) her güncellemeden sonra yavaşlıyordu: önceki güncellemelerde uygulanan her dosya için ayrı bir git süreci açılıyordu. Ölçüldü: 546 kayıtlı bir klonda tek plan 1076 git süreci açıyordu (~100 sn); şimdi 202 süreç. Plan sonucu birebir aynı. Yeni bir test, süreç sayısının kayıt sayısıyla birlikte büyümediğini denetliyor. Çok eski bir sürümden (ör. v0.1.0) güncellenen klonda kapanış, birikmiş yüzlerce dosya yolunu git'e tek komut satırıyla verdiği için Windows'un komut satırı sınırına takılıp duruyordu (`WinError 206`); yol listesi artık sınıra sığan parçalara bölünüyor ve `git add` bir parçada başarısız olursa plandaki tüm yolların index'i yine HEAD'e geri alınıyor.
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`, `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k Z224GitSurecButcesi`, `python tests/run_tests.py -k Z224YayinDurumu`, `python tests/run_tests.py -k test_yayin_surumleri`
- **gerektirir:** —

### 0.5.25-71 · Kesintiden sonra güncelleme kaldığı adımdan sürer (`guncelle.py devam`) (yetenek)

- **neden:** Model ağ geçidi 429 verince ya da oturum kapanınca "devam et" akışı baştan alıyordu. Her seferinde yeni bir geri dönüş etiketi atılıyor ve plan yeniden hesaplanıyordu. Motorun yarım yazdığı dosyalar da "yerel anlık" commit'e girebiliyordu. Artık `guncelle.py devam`, `.axet-guncelleme/` dosyalarının zamanından kalınan adımı söylüyor ve akış oradan sürüyor. `hazirla`, kapanış mührü yazılmamış (FAIL veren kapanış turu kapatmaz) ve 24 saatten yeni bir turda yeniden çağrılırsa bu turun etiketini kullanıyor, yeni etiket atmıyor. Bunun şartı, değişmiş her dosyanın içeriğinin motorun bu turda yazıp doğruladığı içerik olması. Kullanıcının elle değiştirdiği dosya varsa eskisi gibi anlık commit ve yeni etiket atılıyor.
- **dosyalar:** `scripts/guncelle.py`, `GUNCELLE.md`, `skills/guncelle/SKILL.md`, `tests/test_guncelle.py`, `README.md`
- **test:** `python tests/run_tests.py -k Z225KesintidenSurme`
- **gerektirir:** —

### 0.5.25-72 · Kapanış gereken install.py'yi kendisi koşar ve tek satırla "kapat-aç" der (düzeltme)

- **neden:** İzin/config ya da kurulum betiği değişen bir güncellemede akış "önce install.py, sonra kapat-aç" diyordu ama model yalnız "kapat-aç" dedi. Yeni izin kuralları global config'e yazılmadan kalabiliyordu. Artık kapanış, bu turda diske inen dosyalar gerektiriyorsa install.py'yi kendisi koşar. Bayraksız koşar: SAP paketi ve SAP yazma durumu korunur. Sonucu makinece okunur bir `YENİDEN BAŞLAT:` satırıyla bildirir; başarısızlıkta satır elle koşulacak komutu içerir. RAPOR.md'nin "aXet'i kapat-aç" bölümü de aynı ölçütle yazılıyor: yalnız bu turda diske inen dosyalara bakılıyor.
- **dosyalar:** `scripts/guncelle.py`, `GUNCELLE.md`, `skills/guncelle/SKILL.md`, `tests/test_guncelle.py`, `README.md`
- **test:** `python tests/run_tests.py -k Z241KapanisInstall`
- **gerektirir:** —

### 0.5.25-73 · Kesin yasak damgası yalnız yasak metni değişince eskir; SAP çekirdeğinin başka düzenlemeleri projelerde doctor FAIL üretmez (düzeltme)

- **neden:** SAP projelerinin AGENTS.md'sindeki kesin yasak damgası SAP çekirdeğinin sürüm satırına bağlıydı. Yasak metni değişmese de SAP çekirdeğindeki her düzenleme tüm SAP projelerinde `doctor` FAIL'i ve iki elle adım (`%guncelle-proje` + `KURULUMU-TAMAMLA`) üretiyordu. Artık damga kimliği yasak metninden türüyor ve yasak bölümü çekirdekte açık işaretlerle sınırlanıyor. Eski biçim damgalı projeler, yasak metni aynıysa FAIL vermez; doctor yalnız bir not yazar. Çekirdek değiştiği için aXet'i kapatıp açmak gerekir.
- **dosyalar:** `core/sap/00-sap.md`, `scripts/sap_stamp.py`, `scripts/doctor.py`, `tests/test_sap_stamp.py`, `tests/test_guncelle_proje.py`, `tests/test_sap_skill_bilgi.py`
- **test:** `python tests/run_tests.py -k test_sap_stamp`, `python tests/run_tests.py -k Z55EskiDamgaGuncelSablon`, `python tests/run_tests.py -k test_doctor`, `python tests/run_tests.py -k test_sap_skill_bilgi`
- **gerektirir:** —

### 0.5.25-74 · Güncellemenin bütünlük adımına (`guncelle.py butunluk`) üç uyarı kontrolü: memory indeksi, skill referansları, markdown bağlantıları (yetenek)

- **neden:** Güncellemeden sonra ders indeksinde kırık bağlantı, skill metninde var olmayan bir dosya atfı ya da kırık bir markdown bağlantısı kalırsa bunu hiçbir araç söylemiyordu. `%guncelle`'nin bütünlük adımı (`guncelle.py butunluk`) artık bunları ölçüyor ve RAPOR.md'nin "Ek kontroller" bölümüne yazıyor. Her kontrol kapsamını da yazıyor. Kontroller yalnız uyarıdır; güncellemeyi durdurmaz.
- **dosyalar:** `scripts/guncelle.py`, `GUNCELLE.md`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k P8EkKontrolBirim`, `python tests/run_tests.py -k P8ButunlukEkKontrol`
- **gerektirir:** —

### ★ 0.5.25-64 · Davranış değişikliği: bağlantısız projede de müşteri namespace'i `sap-project.json` bildirimiyle kabul edilir (düzeltme)

- **neden:** Müşteri namespace'i (`/<NS>/`) kabulü proje kökünde `.conn_adt` dosyasının varlığını şart koşuyordu; bağlantısız projede (SAP bağlantısı kurulmamış, ör. abapGit çevrimdışı teslim) bildirilmiş `/NSPC/…` adı abapGit teslim denetiminde, program iskeletinde, paket iskeletinde (`new_package.py`), BSP adı hazırlığında (`deploy_ui.py prepare`), OData servis kökü seçiminde ve standart tablo yazma taramasında RED alıyordu. Artık `sap-project.json` → `customer_namespaces` bildirimi yeterlidir: proje kökü, istemcinin `.conn_adt`'yi aradığı dizindir (env `AXET_SAP_PROJECT_DIR` ya da çalışma dizini); dosyanın kendisi gerekmez. Değişmeyenler: bildirim yoksa namespace'li ad RED · bildirilmemiş `/ZNS/` RED · bozuk/yinelenen/liste olmayan bildirim tüm listeyi kapatır · verilen proje kökü bu dizinden farklıysa KAPALI · Z/Y kararı aynı. SAP'ye YAZMA gevşemez: yazma kapısı tier'ı `.conn_adt`'den okur, dosya yoksa `tier_not_writable` ile reddeder. abapGit `check`/`pack` için `--project-dir` verilirse o projenin bildirimi kullanılır (ortamdaki `AXET_SAP_PROJECT_DIR` ezilir; deploy_ui/new_package ile aynı kural); verilmezse komutun koştuğu projenin bildirimi uygulanır — başka projenin dizininden koşarken `--project-dir` ver.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/ad_politikasi.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/guardrails.py`, `skills-sap/sap-adt-foundation/tests/test_ad_politikasi.py`, `skills-sap/sap-adt-foundation/tests/test_std_dml_scan.py`, `skills-sap/sap-abapgit-delivery/SKILL.md`, `skills-sap/sap-abapgit-delivery/scripts/abapgit_zip.py`, `skills-sap/sap-abapgit-delivery/tests/run_tests.py`, `skills-sap/sap-classic-abap/scripts/scaffold_classic_program.py`, `tests/test_scaffold_namespace.py`, `scripts/new_package.py`, `tests/test_new_package.py`, `skills-sap/sap-ui5-fiori/scripts/deploy_ui.py`, `skills-sap/sap-ui5-fiori/scripts/check_ui_odata_refs.py`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`, `skills-sap/sap-ui5-fiori/tests/test_bsp_adi_namespace.py`, `skills-sap/sap-ui5-fiori/tests/test_odata_refs.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_ad_politikasi`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k StdDmlNamespace`, `python skills-sap/sap-abapgit-delivery/tests/run_tests.py -k without_connection`, `python tests/run_tests.py -k test_scaffold_namespace`, `python tests/run_tests.py -k test_new_package`, `python skills-sap/sap-ui5-fiori/tests/run_tests.py -k baglanti_dosyasi`
- **gerektirir:** `0.5.25-60`, `0.5.25-61`

### 0.5.25-44 · İş listesinde kova etiketi: başkasını bekleyen kalem `durum: bekliyor (<kim>: <ne>)`, %basla onu Bekleyen kovasına koyar (yetenek)

- **neden:** %basla açık işleri üç kovaya (bizde · bekleyen · tetik) ayırırken kalemin durum metnini okuyup tahmin ediyordu. Proje iş listesi şablonu artık başkasının dönüşünü bekleyen kalem için `durum: bekliyor (<kim>: <ne>)` etiketini gösterir (ör. `bekliyor (kullanıcı: test sonucu)`); %gun-sonu kalemi güncellerken bu etiketi yazar, %basla etiketli kalemi Bekleyen kovasına kim bilgisiyle koyar, `Ertelenmiş tetikler` kalemini Tetik kovasına. Oturum özeti etiket varsa 'Aktif işler' satırına etiketli sayıyı ve kimleri ekler; etiket yoksa çıktı eskisiyle birebir aynıdır. `<kim>` alanı parantez ve iki nokta içermez; içerirse kalem etiketsiz sayılır. Mevcut projelerin iş listesi değişmez (şablon yorumu yalnız yeni projeye ya da %guncelle-proje ile gelir); etiketsiz kalem eskisi gibi metninden sınıflanır.
- **dosyalar:** `templates/project/.axet-code/memory/project_is-listesi.md`, `scripts/session_brief.py`, `skills/basla/SKILL.md`, `skills/gun-sonu/SKILL.md`, `tests/test_session_brief.py`, `README.md`, `docs/onboarding.md`
- **test:** `python tests/run_tests.py -k test_session_brief`
- **gerektirir:** `0.5.25-40`

### 0.5.25-45 · Geçici dosya temizliği: `.tmp/` için listele → plan → onaylı silme aracı (gecici_temizlik.py) ve %gun-sonu adımı (yetenek)

- **neden:** Projenin gitignore'lu `.tmp/` klasöründe deneme çıktıları birikiyordu ve gün sonu silmeyi bilerek yapmıyordu (elle silme komutu yasak). Yeni `scripts/gecici_temizlik.py` yalnız `.tmp/`'nin doğrudan alt girdilerine bakar: 7 günden eski, araç durumu olmayan (ör. SAP yerel kopya alanı `sap_scratch`), iş listesinde ya da devir notunda anılmayan, kendisine bağ işaret etmeyen girdileri listeler ve plan yazar; hiçbir şey silmez. `--sil` yalnız son planı (≤120 dk) uygular; plandaki ad `.tmp`'deki bir girdinin adıyla birebir aynı değilse ama bir girdiye çözülüyorsa (sondaki nokta, 8.3 kısa ad, harf farkı — Windows bunları aynı girdiye çözer) silmenin tamamını reddeder, sonra her yolu yeniden doğrular (KORU, çapa, ters bağ, yaş), bağların içine girmez (bağı yalnız bağ olarak kaldırır), plan dışında hiçbir şeyi silmez; proje kökü sürücü kökü, ev dizini ya da template klonuysa, `.tmp` bir bağsa reddeder. %gun-sonu listeyi gösterir ve `ask_user` ile sorar; yalnız 'Sil' cevabında silme koşar. İzin katmanı: `config/permissions.json`'a üç kısa `ask` deseni eklendi (`*.py --sil*` · `*py" --sil*` · `*py' --sil*`); araç bu kuralın kazandığını görmeden silmez; kural global config'e `install.py` ile yazılır (harita `config-izin-kok` sınıfının özel adımı; etkisi yeni oturumda). ⚠ `ask` `axet-code run` kipinde sormadan onaylar (ölçüldü 1.3.0), TUI'de pencere açtığı ÖLÇÜLMEDİ — asıl onay ask_user sorusudur. Komut tam şu biçimde yazılmalı: `--sil` tırnaksız, betikten sonra tek boşlukla — tırnaklı `"--sil"`, çift boşluk ya da sekme argv'de aynı görünür ama onay desenine uymaz ve araç bunu göremez. Liste çıktısı hazır silme komutu basmaz. Yan etki: betikten hemen sonra `--sil…` ile başlayan her python komutu (ör. `x.py --silent`) artık onay sorar.
- **dosyalar:** `scripts/gecici_temizlik.py`, `tests/test_gecici_temizlik.py`, `config/permissions.json`, `skills/gun-sonu/SKILL.md`, `guncelle/harita.json`, `README.md`, `docs/onboarding.md`, `docs/izin-kurallari.md`, `tests/parca-agirlik.json`
- **test:** `python tests/run_tests.py -k test_gecici_temizlik`, `python tests/run_tests.py -k test_install`, `python tests/run_tests.py -k test_guncelle_harita`
- **gerektirir:** —

### 0.5.25-75 · Özel SAP ajanları kuran klona bağlı: ikinci klon ya da worktree ana klonun ajanlarını yönlendirmez, silmez (düzeltme)

- **neden:** Aynı makinede ikinci bir klonda ya da worktree'de `install.py --sap` koşulunca özel SAP ajanları sessizce o klona yönleniyordu. Worktree silinince ajanlar var olmayan bir yolu gösteriyordu. `--no-sap`/`--uninstall` da hangi klon kurmuş olursa olsun ajanları kaldırıyordu. Artık ajanın işaretindeki klon yolu okunuyor: başka, hâlâ var olan bir klonun ajanına dokunulmuyor, kurulum satırı ve `doctor` uyarı veriyor. Ajanları bilerek o klona taşımak için `python scripts/ajan_kurulum.py --devral` var. Başka klonun ajanını bu klondan kaldırmak için `--kaldir --devral` var. Kuran klon silinmişse (kimlik dosyası `scripts/ajan_kurulum.py` yoksa; geride kalan boş dizin klon sayılmaz) ajan devralınıyor. Klonun sürücüsü ya da ağ paylaşımı ulaşılamıyorsa klon "yok" sayılmıyor, ajana dokunulmuyor. Bugünkü kurulumlar etkilenmez, ek adım gerekmez.
- **dosyalar:** `scripts/ajan_kurulum.py`, `scripts/doctor.py`, `agents/README.md`, `tests/test_ajan_kurulum.py`
- **test:** `python tests/run_tests.py -k test_ajan_kurulum`, `python tests/run_tests.py -k test_doctor`
- **gerektirir:** —

### 0.5.25-27 · PDF metni PATH'ten bağımsız okunur: `scripts/pdf_metin.py` (pdftotext'i Git for Windows kökünde de bulur, daima UTF-8); BMP/EMF/WMF için Pillow'suz çevirme yolu (yetenek)

- **neden:** aXet.code 1.5.1'de `read_pdf` metin katmanlı iki PDF'in ikisini de okuyamadı ve model belgeye yanlışlıkla 'taranmış' dedi. Çekirdek bu durumda 'pdftotext dene' diyordu, ama pdftotext yalnız Git for Windows'un içinde geliyor ve PATH'te yok (ölçüldü, Git 2.56.1: makine PATH'inde yalnız `Git\cmd`; çıplak `pdftotext` → 'is not recognized'). Ayrıca `-enc UTF-8` verilmezse Türkçe harfler bozuluyor (Ş düşüyor, ı → i). Yeni `scripts/pdf_metin.py` (stdlib) pdftotext'i önce PATH'te, sonra Git kökünde (`ucrt64/bin`, `mingw64/bin`; `git` konumu ve `git --exec-path` üzerinden) bulur, daima `-enc UTF-8 -layout` ile çağırır, `--cikti` ile metni dosyaya yazar (alt ajana yol vermek için). `--cikti` kaynak PDF'in kendisini gösterirse (aynı dosyanın farklı yazımı ya da sabit bağı dahil) ya da `.pdf` uzantılıysa araç yazmadan reddeder: kaynağın üzerine metin yazılıp belge kaybolmaz (bağımsız incelemede ölçülen kusur, düzeltme sonrası kaynak md5'i değişmiyor). PATH'teki pdftotext hata verir ya da boş dönerse Git kökündeki aday da denenir ve bu mesajda yazılır. `-` ile başlayan dosya adı pdftotext'e seçenek gibi gitmez. Araç yoksa (çıkış 4), metin boşsa (3), pdftotext hata verirse ya da `--cikti` reddedilir / yazılamazsa (2) tek satırlık açık mesaj basar ve 'taranmış' hükmü vermez. Çekirdek PDF satırı ve SAP çekirdeğinin PDF yönlendirmesi bu araca bakar. Görsel satırına Pillow kurulu değilken kullanılacak PowerShell `System.Drawing` tek satırı eklendi (BMP/EMF/WMF → PNG, 3/3 ölçüldü; yoldaki tek tırnak `''` yazılır, ölçüldü). Temiz Windows PATH'le giriş noktasından ölçüldü: Git kökü yolu bulundu, Türkçe metin doğru. aXet'in bash'inde modelin aracı fiilen çağırdığı ÖLÇÜLMEDİ (motor koşusu gerekir). Taranmış (yalnız görüntü) PDF'te metin çıkmaz; araç bunu yalnız 'boş' diye bildirir.
- **dosyalar:** `scripts/pdf_metin.py`, `tests/test_pdf_metin.py`, `core/00-temel.md`, `core/sap/00-sap.md`, `guncelle/harita.json`, `tests/test_sap_skill_bilgi.py`, `README.md`
- **test:** `python tests/run_tests.py -k pdf_metin`, `python tests/run_tests.py -k sap_skill_bilgi`, `python tests/run_tests.py -k guncelle_harita`
- **gerektirir:** —

## v0.5.24 — 2026-11-19

### 0.5.24-01 · Uzun içerik tek araç çağrısında üretilmez: önce iskelet, sonra her bölüm ayrı düzenleme (kural)

- **neden:** Model tek bir araç çağrısında uzun içerik üretince model ağ geçidi `504 Gateway Timeout` döndürüyor. Ölçüldü: yaklaşık 400 satırlık bir FS tek `write` ile 3 tur × 4 denemede düştü (~20 dk kayıp); aynı oturumda önce iskelet, sonra her bölüm ayrı düzenleme kesintisiz geçti (iskelet 13 sn, bölümler 20-50 sn). Çekirdek §10'a kural eklendi: `write`/`edit`/`multiedit` içeriği ya da `bash` komutu (heredoc dahil) 150 satırı aşacaksa önce iskelet yazılır, her bölüm ayrı `edit` ile doldurulur (eşik belgenin değil tek çağrının içeriğidir; 150 satırı aşan tek bölüm de bölünür); uzun heredoc yerine dosya + kısa komut; 504 gelirse aynı çağrı tekrarlanmaz, bölünür. 150 eşiği ölçülmüş bir sınır değil, paydır (ölçülen tek nokta ~400 satır). FS, TS ve KD yazım rehberleri ile `%sap-fs-ts-docs` adımları bu kurala bağlandı. Oturum açılış kimliği `AXET-CORE-0.10.2` olur.
- **dosyalar:** `core/00-temel.md`, `skills-sap/sap-fs-ts-docs/SKILL.md`, `skills-sap/sap-fs-ts-docs/references/fs-authoring.md`, `skills-sap/sap-fs-ts-docs/references/ts-authoring.md`, `skills-sap/sap-fs-ts-docs/references/kd-authoring.md`, `skills-sap/sap-fs-ts-docs/tests/test_kaynak_paketi.py`
- **test:** `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k KaynakKurali`, `python tests/run_tests.py -k test_kimlik_hizasi`
- **gerektirir:** —

### 0.5.24-02 · .docx/.xlsx istekten mekanik kaynak paketi: çıkarım kapsamındaki metin, yapılandırılmayan parçaların ham metni, görseller, gömülü nesneler ve parça bazında doğrulama (yetenek)

- **neden:** İstek Word ya da Excel dosyası olarak geldiğinde model dosyayı okuyup kendi cümleleriyle yeniden yazıyordu; ölçülen vakada 21 test satırı 13'e indi, bir başlık düştü. Aynı oturumda `view` ikili .docx'i açmadı ve alt ajan belgeyi okuyamadı (yaklaşık 20 dk kayıp; tek oturumda ölçüldü, .xlsx/.pdf denenmedi). Gömülü HTML ekran prototipi gibi nesneler de görünmüyordu. Yeni `scripts/kaynak_paketi.py cikar <dosya>` (yalnız Python standart kütüphanesi) kaynağı `.axet-code/tmp/<id>/` altına mekanik olarak çıkarır: numaralı metin (`KM-nnnn`; başlık, paragraf, tablo satırı), denklem metni (satır içinde), SmartArt ve grafik metni (kendi satırında; grafikte başlık, seri, kategori ve değer), xlsx çizimlerindeki metin kutuları, `media/` görselleri (`KG-nn`), gömülü nesneler (`KN-nn`: OLE paket nesnesinin içindeki asıl dosya — ör. HTML prototip —, gömülü Office dosyası, altChunk; tanınmayan ya da bozuk nesne ham kopya ve 'TANINMADI' notuyla) ve `INDEX.md`. Yapılandırılmış çıkarımın kapsamadığı her XML parçasının metni (üst/alt bilgi, dipnot, açıklama, grafiğin üstündeki metin kutusu, tanınmayan parçalar) ve yapılandırılmış parçalarda satıra girmeyen metin, `metin.md` sonundaki 'Yapılandırılmamış parça metni' bölümüne ham yazılır (`⟦P01 parça: …⟧`, KM numaralı). Çıkarımdan sonra kaynak bağımsız bir sayaçla yeniden sayılır ve diskteki paketle karşılaştırılır (metin bloğu, başlık, tablo, satır, karakter, denklem, SmartArt, grafik, metin kutusu, sayfa, görsel, gömülü nesne; xlsx'te karakter yalnız metin hücrelerinden). Ayrıca zip'teki HER XML parçası, çıkarımın parça listesinden bağımsız taranır ve parça başına 'metin − yok sayılan = yapılandırılmış + geri düşüş' aranır; bir sayı tutmazsa DOĞRULAMA FAIL (çıkış 1). Yapısal parçalar (stil, tema, ilişki, ayar, belge özelliği …) muaftır; liste çıktıda basılır ve her muaf parça karakter sayısıyla görünür. Muaf iddiası Microsoft Office'in kurulu 30 şablonunda ölçüldü (yalnız okundu): yapısal parçalarda 0 karakter, belge özelliği ve özel XML'de üst veri; aynı ölçümde 30/30 parça hesabı tuttu. Yok sayılan metin sınıfları dardır ve her biri karakter sayısıyla basılır: metni Choice'unkiyle aynı eski gösterim (karakter sayısı eşitliği yetmez), alan kodu, silinen metin, formül/başvuru (yalnız sayfa, grafik ve çalışma kitabı parçalarında), sayı biçim kodu (yalnız grafikte), konum değeri (yalnız değeri sayı ya da hizalama sözcüğüyse; Excel açıklama kutusu konumu dahil), mürekkep koordinatı, fonetik okunuş; aynı ad başka parçada ya da metin değeriyle geçerse pakete girer. xlsx sayfa ve paylaşılan dizge parçalarında 'yapılandırılmış' pay kaynaktan hesaplanır (pakette yalnız metin hücresi ölçülür; INDEX'te bu sınıf adıyla yazar). Boş paylaşılan dizge (`<si/>`) indeks kaydırmaz (ölçüldü: önce paket doğruyken FAIL veriyordu). XML olmayan zip üyeleri (ör. .docm'deki makro kodu, düz metin) metne çıkmaz ama adı, boyu ve notuyla INDEX'te listelenir; makro kodu 'okunmadı, iş kuralı içerebilir' notu alır. Zip üyesi gerçekten açılarak sayılır (başlıktaki boy beyanına güvenilmez); 100 MiB'ı aşan metin parçası ya da 512 MiB'ı aşan metin üyeleri toplamı okunmaz (çıkış 2; sınır ölçülmüş değil, paydır); görseller bu toplama sayılmaz, 100 MiB'ı ya da görsel toplamını (1 GiB) aşan görsel/gömülü nesne atlanır ve 'ÖLÇÜLEMEDİ — boyut' yazar, metin korunur. Bozuk, döngülü ya da sektör paylaşan OLE nesnesi paketi düşürmez, ham kopyalanır; beklenmeyen bir hata FAIL ile karışmaz, çıkış 2 olur. `.pdf`, `.doc`, `.xls` ve benzerleri 'desteklenmiyor' der (çıkış 3). Paket klasörünün aXet tarafından temizlenip temizlenmediği ölçülmedi.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/scripts/kaynak_paketi.py`, `skills-sap/sap-fs-ts-docs/tests/test_kaynak_paketi.py`, `skills-sap/sap-fs-ts-docs/tests/test_skill_structure.py`, `skills-sap/sap-fs-ts-docs/references/traceability.md`, `skills-sap/sap-fs-ts-docs/SKILL.md`, `skills-sap/README.md`
- **test:** `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k kaynak_paketi`, `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k skill_structure`
- **gerektirir:** —

### 0.5.24-03 · Kaynak → belge iz tablosu denetimi; bağımsız inceleme tabloya dayanır, belgeyi baştan okumaz (yetenek)

- **neden:** Uzun bir FS'in incelemesi kaynağı ve belgeyi baştan sona yeniden okuyordu; kaynak maddesinin belgede karşılığı olup olmadığı ise elle aranıyordu. Yeni `kaynak_paketi.py iz <paket> --tablo <iz.md> --belge <FS.md>` kaynak paketinin her maddesinin (KM/KG/KN) iz tablosunda bir belge kimliğine (FR/KR/TC …), `BİLGİ`'ye ya da gerekçeli `KAPSAM-DIŞI`'na bağlandığını mekanik olarak denetler. FAIL: eşlenmemiş madde, pakette olmayan madde, boş eşleme, belgede bulunmayan kimlik, gerekçesiz KAPSAM-DIŞI, tablodaki kaynak sha256'sının ya da km numaralandırma şemasının paketinkiyle uyuşmaması, paketin elle değiştirilmesi ya da doğrulamasının PASS olmaması. UYARI: aynı maddenin iki kez eşlenmesi, kaynağa bağlanmamış FR/KR, boş paket, sha256 ya da km şeması satırı olmayan tablo. İz tablosu git'te izlenen yerde, FS'in paketindeki `ref_docs/iz-<belge no>.md` dosyasında durur ve kaynağın adını, sha256'sını ve km şemasını taşır; paket git dışıdır, aynı kaynaktan AYNI BETİK SÜRÜMÜYLE (aynı km şeması) aynı kimliklerle yeniden üretilir — kaynak ikili dosya da `ref_docs/` altında saklanır. Betik numaralandırmayı değiştirirse şema artar ve eski tablo yeni pakete karşı FAIL verir (paketi yeniden çıkar, tabloyu yeniden eşle). Çıktı, incelemecinin elle okuyacağı satırları ayrıca listeler. Belge kontrol listesine AX-DOC-CR-06 eklendi; inceleme brifi ikili dosyanın yolunu değil paket ve iz tablosu yolunu taşır ve 'iz tablosuna dayalı inceleme' turunda incelemeci tabloyu, boş satırları ve mekanik olmayan maddeleri okur. Tablodaki eşlemenin anlamca doğru olduğunu araç ölçmez; bunu incelemeci okur.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/scripts/kaynak_paketi.py`, `skills-sap/sap-fs-ts-docs/tests/test_kaynak_paketi.py`, `skills-sap/sap-fs-ts-docs/references/traceability.md`, `skills-sap/sap-fs-ts-docs/references/doc-checklist.md`, `skills-sap/sap-fs-ts-docs/references/fs-authoring.md`, `skills-sap/sap-fs-ts-docs/references/ts-authoring.md`, `skills-sap/sap-fs-ts-docs/SKILL.md`
- **test:** `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k IzDenetimi`, `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k KaynakKurali`
- **gerektirir:** `0.5.24-02`

### 0.5.24-04 · Talep alımı ve kod inceleme brifi .docx/.xlsx kaynağı için kaynak paketini kullanır (kural)

- **neden:** Talep Word ya da Excel olarak geldiğinde `%sap-intake-triage` artık önce kaynak paketini üretip onu okur; modelin yazdığı özet kaynağın yerine konmaz, doğrulama FAIL ya da desteklenmeyen biçim kullanıcıya söylenir. S2 talep artefaktına 'Kaynak' satırı eklendi (kaynak dosyanın adı, sha256'sı, sayılar ve iz tablosunun yeri; ikili dosya yolu değil). Kod inceleme brifi de ikili dosya yerine paketin proje içi yolunu verir: bir oturumda `view` ikili .docx'i açmadı ve alt ajan okuyamadı (alt ajanın başka okuma aracı ve .xlsx/.pdf ölçülmedi).
- **dosyalar:** `skills-sap/sap-intake-triage/SKILL.md`, `skills-sap/sap-intake-triage/templates/intake-artifact.md`, `skills-sap/sap-code-review/references/reviewer-brief.md`
- **test:** `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k KaynakKurali`, `python tests/run_tests.py -k sap_skill_bilgi`, `python tests/run_tests.py -k skill_yonlendirme`
- **gerektirir:** `0.5.24-02`

### 0.5.24-05 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Her yayında üretilen kayıt dosyaları: değişiklik günlüğü, bu katalog, yayının CI sonucu ve README'nin sürüm satırı.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

### ★ 0.5.24-20 · SAP yanıtlarındaki parola ve sırlar büyük/küçük harf farkıyla da maskelenir (güvenlik)

- **neden:** Hata ve günlük metinlerindeki sırlar (parola, bağlantı bilgisi) yalnız harfi harfine aynı yazılınca maskeleniyordu. SAP bir değeri büyük harfe çevirip geri yansıtırsa (ör. parola büyük harfle), metin maskelenmeden çıktıya düşebiliyordu. Artık eşleşme harf duyarsızdır; aynı değerin her yazılışı *** olur.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/redact.py`, `skills-sap/sap-adt-foundation/tests/test_bakim_kucuk_kalemler.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_bakim_kucuk_kalemler`
- **gerektirir:** —

### 0.5.24-21 · SAP hata yanıtlarında gerçek HTTP kodu ve SAP gövdesi görünür (silme, tablo tipi / mesaj sınıfı / kilit nesnesi yaratma, araç hata yanıtı) (düzeltme)

- **neden:** Üç küçük kusur aynı sınıftandı: SAP'nin verdiği hata ayrıntısı kayboluyordu. (1) Başarısız her silmede (SAP 4xx ya da 5xx döndüğünde) hata kodu 'unknown', SAP'nin mesajı 'no response' diye raporlanıyordu; kilit desteklemeyen sistemin özel hata dalı da bu yüzden hiç çalışmıyordu. Artık gerçek kod ve SAP'nin mesajı yazılır. (2) Tablo tipi, mesaj sınıfı ve kilit nesnesi yaratma hata verince SAP gövdesi kırpılmadan ve maskelenmeden basılıyordu; artık diğer yaratma yollarıyla aynı biçimde (maskeli, 500 karakterde kesilmiş, [ERROR] [kod]) basılır. (3) Araç hata yanıtına SAP'nin HTTP kodu biliniyorsa ayrı bir status_code alanı eklenir; kodu mesaj metninden çıkarmak gerekmez.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/tests/test_bakim_kucuk_kalemler.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_bakim_kucuk_kalemler`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_msgclass`
- **gerektirir:** —

### 0.5.24-22 · Okuma amaçlı POST'un yeniden denenmesi yalnız tam uç adında olur (benzer adlı yazma ucu tekrarlanmaz) (düzeltme)

- **neden:** Bağlantı hatasında yeniden denenebilen okuma uçları (sözdizimi kontrolü, veri önizleme, paket ağacı, kullanım yeri, biçimleme) adın başından eşleniyordu. Bu yüzden aynı önekle başlayan başka bir uç (ör. '/checkruns' yerine '/checkrunsX') da yeniden denemeye giriyordu; o uç veri yazıyorsa istek bağlantı hatasında 4 kereye kadar gidebilirdi. Artık yalnız önekten sonra '/', '?' ya da adın sonu gelirse tekrar edilir; diğer istekler eskisi gibi tek gönderilir.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/tests/test_yan_etkili_tekrar.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_yan_etkili_tekrar`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_classrun_tek_post`
- **gerektirir:** —

### 0.5.24-23 · ATC sonucu bulgu sayısı tavana eşitse 'kesilmiş olabilir' der (düzeltme)

- **neden:** adt_atc_check en fazla max_verdicts (varsayılan 100) bulgu döndürür. Tam 100 bulgu geldiğinde listenin eksik olup olmadığı yanıttan anlaşılmıyordu. Artık yanıtta kesilmis_olabilir alanı ve bir kapsam cümlesi var: sayı tavana eşitse 'max_verdicts'i artırıp yeniden koş' denir. max_verdicts metin olarak gelirse ("50") sayıya çevrilir; pozitif tam sayı değilse SAP'ye gitmeden 'invalid_argument' döner.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/query.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/tests/test_bakim_kucuk_kalemler.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_bakim_kucuk_kalemler`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_cli_gate`
- **gerektirir:** —

### ★ 0.5.24-24 · Yerel UI proxy'si yalnız kendi sayfasından gelen tarayıcı isteğini SAP'ye iletir (güvenlik)

- **neden:** Yerel çalıştırma proxy'si (ui_local_proxy.py) yabancı Host'u ve yazma isteklerini reddediyordu ama tarayıcının gönderdiği köken bilgisine bakmıyordu. Aynı makinede açık başka bir web sayfası, kullanıcının oturumuyla bu proxy üzerinden SAP'ye okuma isteği gönderebilirdi. Artık Origin başlığı proxy'nin kendi adresi değilse ya da Sec-Fetch-Site 'same-origin'/'none' değilse istek 403 ile kesilir ve günlüğe REDDEDİLDİ yazılır; ön kontrol (OPTIONS) istekleri de 403 alır. Başka bir localhost portundan gelen çağrılar da artık kesilir: uygulamayı proxy'nin kendi adresinden açın. Bu başlıkları göndermeyen istemciler (curl, betik) eskisi gibi çalışır. Kullanılmayan bir sabit de kaldırıldı.
- **dosyalar:** `skills-sap/sap-ui5-fiori/scripts/ui_local_proxy.py`, `skills-sap/sap-ui5-fiori/SKILL.md`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-fiori/tests/test_fetch_ui_source.py`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py -k test_koken_basligi`, `python skills-sap/sap-ui5-fiori/tests/run_tests.py -k test_uctan_uca_yabanci_koken_sapye_gitmez`
- **gerektirir:** —

### 0.5.24-25 · UI kaynak anlık görüntüsü takasın ortasında okunursa eski görüntü okunur (düzeltme)

- **neden:** Anlık görüntü yenilenirken eski klasör kenara alınıp yenisi yerine konur. Bu iki adım arasında okuyan bir çağrı görüntüyü hiç bulamıyor ve 'anlık görüntü yok' sanıyordu. Artık o aralıkta kenara alınmış eski görüntü okunur; ikisi de yoksa davranış değişmez.
- **dosyalar:** `skills-sap/sap-ui5-fiori/scripts/_bspkaynak.py`, `skills-sap/sap-ui5-fiori/tests/test_fetch_ui_source.py`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py -k test_anlik_oku_yarim_takasta_eski_goruntuyu_okur`
- **gerektirir:** —

### 0.5.24-26 · Mock veri raporu teknik SAP__ setlerinin kod alanlarını tek NOT satırında toplar (düzeltme)

- **neden:** OData V4 servislerindeki teknik SAP__ setleri (birim, para birimi listeleri) her kod alanı adayı için ayrı UYARI satırı üretiyordu; gerçek uygulama alanlarının uyarıları bunların arasında kayboluyordu. Artık bu setlerin adayları tek bir 'NOT: teknik SAP__ setleri …' satırında set başına sayılır; diğer uyarılar değişmez, çıkış kodu değişmez.
- **dosyalar:** `skills-sap/sap-ui5-user-guide/scripts/mock_veri.py`, `skills-sap/sap-ui5-user-guide/references/mock-ortam.md`, `skills-sap/sap-ui5-user-guide/tests/test_mock_veri.py`
- **test:** `python skills-sap/sap-ui5-user-guide/tests/run_tests.py -k test_mock_veri`
- **gerektirir:** —

### 0.5.24-27 · %guncelle sonunda geçici dizin silinsin mi diye sorulur, onayla güvenli tek komutla silinir (düzeltme)

- **neden:** Güncelleme bitince geçici dizinin yolu söylenip 'silmek size kalmış' deniyordu; çoğu zaman silinmedi ve eski dizinler birikti. Artık skill, akış gerçekten bittiğinde kullanıcıya bir kez sorar. Karar adıma değil klonun durumuna bakar: bu akışta dosya uygulandı ve ne kapanış başarıyla bitti ne de tüm kalemler geri alındıysa sormaz (hangi adımda durulmuş olursa olsun), yalnız dizinin yolunu ve geri alma/kapanış için tutulduğunu söyler, çünkü o durumdan çıkış geri alma ya da kapanış ister ve ikisi de geçici dizindeki motoru kullanır; geri kalan her bitişte ve durmada ('klon güncel', dosya uygulanmadan durma ya da vazgeçme, başarılı kapanış, tümünü geri alma) sorar. Onay gelirse belgedeki tek komutu çalıştırır. Komut yalnız mutlak yolla verilen, axet_guncelle_ önekli, bağ ya da junction olmayan, klonu içermeyen ve klonun içinde olmayan dizini siler, başka bir yol verilirse hiçbir şeye dokunmadan durur. Silme yarıda kalırsa çıktı aynen gösterilir, 'silindi' denmez. Onay verilmezse dizin kalır.
- **dosyalar:** `skills/guncelle/SKILL.md`, `tests/test_guncelle_baslatici.py`
- **test:** `python tests/run_tests.py -k test_guncelle_baslatici`
- **gerektirir:** —

### 0.5.24-28 · Belge düzeltmeleri: aXet'i disk kökünde açma uyarısı, custom entity desteği, metot bloğu modülü notları (düzeltme)

- **neden:** README ve kurulum rehberi artık aXet'in diskin kökünde açılmamasını söyler (aXet açıldığı klasörde veri dizini yaratıp klasörü taramaya başlıyor; proje klasöründe açın). RAP katmanlama belgesindeki 'custom entity reddedilebilir' uyarısı kaldırıldı: kaynak kapısı custom entity'yi kabul ediyor (uçtan uca canlı yaratma hâlâ doğrulanmadı, belge bunu söylüyor). Metot bloğu sınır modülündeki 'bu kural yalnız aXet'te var' notu güncellendi: kaynak çekirdek aynı kuralı aldı, davranış eşit. Kod davranışı değişmedi.
- **dosyalar:** `README.md`, `docs/onboarding.md`, `skills-sap/sap-rap/references/layering-and-bdef.md`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/abap_metot_blok.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/diag.py`
- **test:** `python tests/run_tests.py -k readme`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_abap_metot_blok`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_diag_tools`
- **gerektirir:** —

### 0.5.24-29 · Test düzeltmeleri: kör kalan ref taraması, bozuk kaçış karakterleri, etiketler ve eksik testler (düzeltme)

- **neden:** Güncelleme talimatlarındaki kısa 'origin/main' yazımını arayan test, desendeki bozuk bir kaçış karakteri yüzünden hiçbir şey yakalayamıyordu; düzeltildi ve kendini sınayan bir kalibrasyon testi eklendi. İki test dosyasındaki görünmez kontrol karakterleri okunur kaçış dizilerine çevrildi (testin anlamı ve sonucu aynı). Bir testin etiketindeki yanlış sayı düzeltildi ve sayı hükme eklendi; mock sunucusunun 'yenile' komutu ile yayın kataloğu ve kimlik eşleme aracının hata çıktısı için testler eklendi. Kullanıcıya görünen davranış değişmedi.
- **dosyalar:** `tests/test_guncelle_uzak_ref.py`, `tests/test_kur.py`, `tests/test_kimlik_hizasi.py`, `tests/test_yayin_surumleri.py`, `skills-sap/sap-ui5-fiori/tests/test_fetch_ui_source.py`, `skills-sap/sap-ui5-user-guide/tests/test_mock_sunucu.py`
- **test:** `python tests/run_tests.py -k test_guncelle_uzak_ref`, `python tests/run_tests.py -k test_kimlik_hizasi`, `python tests/run_tests.py -k test_yayin_surumleri`, `python skills-sap/sap-ui5-fiori/tests/run_tests.py -k test_dbg_geri_kurma`, `python skills-sap/sap-ui5-user-guide/tests/run_tests.py -k test_mock_sunucu`
- **gerektirir:** —

### 0.5.24-40 · Belge türüne göre doğru okuma aracı; ikili belge alt ajana yol olarak verilmez (kural)

- **neden:** Ölçüldü (aXet.code 1.5.1): yerleşik okuma araçlarının sınırları belgeyi sessizce eksik okutuyordu — read_docx görselleri düşürüp tablo yapısını kaybediyor, read_xlsx metin hücrelerini boş getirebiliyor, read_pdf metin katmanlı PDF'te de başarısız olunca model belgeye yanlışlıkla 'taranmış' diyordu; view ikili dosyada hata verip modeli bash'e yönlendiriyordu. Yerleşik alt ajanda (task) read_* araçları hiç yok: .docx yolu verilen alt ajan belgeyi iki denemede de okuyamadı. Çekirdeğe kısa bir tür → araç rehberi eklendi (docx, xlsx, pdf, görsel, pptx) ve alt ajana .docx/.xlsx/.pdf yolu yerine çıkarılmış metnin dosya yolunu verme kuralı yazıldı. SAP paketinde FS/gereksinim belgesi için %sap-fs-ts-docs kaynak paketine yönlendirme SAP çekirdeğine girdi (paket yollarıyla alt ajan belgeyi 45 saniyede doğru okudu). Çekirdek kimlikleri `AXET-CORE-0.10.2` ve `AXET-SAP-0.5.5`: SAP projelerinde kesin yasak damgası "farklı" görünür ve `doctor` FAIL verir — `%guncelle-proje` ile `AGENTS.md` damgasını yenile, ardından proje ayarlarını yeniden onayla (`KURULUMU-TAMAMLA.cmd`'ye çift tıkla ya da `%guncelle-proje`'nin verdiği komutu kendi terminalinde koş), sonra yeni aXet oturumu aç.
- **dosyalar:** `core/00-temel.md`, `core/sap/00-sap.md`, `tests/test_sap_skill_bilgi.py`
- **test:** `python tests/run_tests.py -k CekirdekBelgeOkumaTest`, `python tests/run_tests.py -k test_sap_skill_bilgi`
- **gerektirir:** `0.5.24-02`

### 0.5.24-41 · Özel SAP alt ajanları Word, Excel ve PDF belgesini izin sorusunda takılmadan okur (düzeltme)

- **neden:** Ölçüldü (aXet.code 1.5.1, etkileşimsiz kip): özel SAP alt ajanı read_docx çağırınca ana ekranda görünmeyen bir izin sorusunda bekliyor, koşu her seferinde zaman aşımına düşüyordu (3/3, 290 saniyeden uzun). Dört alt ajan tanımına (sap-arastirma, sap-backend, sap-ui5, sap-inceleme) yalnız üç okuma aracı (read_docx, read_xlsx, read_pdf) için izin satırı eklendi; bu izinle yapılan kontrollü denemede alt ajan belgeyi okuyup 41 saniyede bitirdi. Ana ajan sap-gelistirme değişmedi. İzin yol sınırı taşımaz: alt ajan proje dışındaki belgeyi de sormadan okur (kullanıcı belgeleri çoğunlukla proje dışında olduğu için bilinçli). Komut çalıştırma ve dosya yazma izinleri değişmedi; alt ajanlarda deny kuralları her iki taraftan geçerlidir (motor referansı).
- **dosyalar:** `agents/sap-arastirma.md`, `agents/sap-backend.md`, `agents/sap-inceleme.md`, `agents/sap-ui5.md`, `agents/README.md`, `tests/test_ajan_kurulum.py`
- **test:** `python tests/run_tests.py -k test_ajan_kurulum`
- **gerektirir:** `0.5.22-01`

### 0.5.24-06 · FS yazımında kaynaktaki ekran görüntüleri okunur; okunmayan görsel iz denetiminde FAIL (yetenek)

- **neden:** Word isteğindeki ekran görüntüleri FS yazımında okunmuyordu (kullanıcı geri bildirimi): kaynak paketi görselleri `media/KG-nn_*` olarak çıkarıyor ve konumunu işaretliyordu ama hiçbir talimat modele görseli açtırmıyordu; görselin içindeki alan, düğme ve değerler FS'e girmeden kalabiliyordu. Kaynak paketi artık `gorsel-notlari.md` iskeleti üretir: her görsel (KG) ve içeriği görsel olan her gömülü nesne (KN, ör. OLE paketindeki png) için dosya yolu, konum (işaretin durduğu KM satırı), biçim ve arası boş bir işaret çifti (`<!-- gorulen:KG-nn -->` … `<!-- /gorulen:KG-nn -->`). Model her görseli `view` aracıyla açar ve gördüğünü görsel başına bir düzenlemeyle yalnız o işaretlerin arasına yazar (madde listesi ve tablo serbest); görselden FS'e giren öğenin kimliği notta ve iz tablosunda anılır. `kaynak_paketi.py iz` görüntülenebilir görselin boş notunu FAIL sayar ve adlarını basar ('GÖRSEL OKUNMADI: 2 — KG-02, KN-01'); notta anılıp o görselin iz satırında olmayan kimlik UYARI'dır. Not sınırı açık işarettir: `iz` notu yalnız işaret çiftinin arasından okur, Markdown biçiminden sınır tahmin etmez — başlık temelli önceki sınır bug gate'te sona eklenen yatay çizgi, kalın satır, setext ya da girintili başlık, alıntı, HTML başlığı ve düz paragrafla delinmişti (boş not dolu sayılıyordu); şimdi işaret dışında kalan metin sayılmaz ve UYARI'dır, yinelenen işaret çifti UYARI'dır, açılışı ya da kapanışı eksik ya da sırası bozuk not 'GÖRSEL NOTU BOZUK' FAIL'dir. Harf/rakam içermeyen not, TODO, n/a, tbd, yok, none ya da yalnız x'lerden oluşan dizgi gibi yer tutucular ve işaretlerin arasına düşmüş iskelet satırı, başlık, kapanmamış yorum ya da boş kod çiti boş sayılır. Görüntülenebilir biçimler betikte tek bir sabittedir (`GORUNTULENEBILIR`; belgeler listeyi kopyalamaz, INDEX basar) ve aXet.code 1.5.1 ölçümüne dayanır: `view` EMF/WMF/BMP açmaz. Bu biçimlerde 'GÖRÜNTÜLENEMEZ' yazılır; talimat Pillow kuruluysa görseli `media/<kimlik>.kullanici.png` adına çevirmeyi, olmazsa kullanıcıdan aynı ada PNG istemeyi söyler (betik dönüştürmez, bağımlılık eklenmedi). Kopya varken boş not FAIL'dir; kopyası olmayanın boş notu ÖLÇÜLEMEDİ'dir. Word'ün SVG + PNG yedeği (`svgBlip`) eşlenir: SVG o PNG'nin bölümünde okunur (SVG dosyası `view` ile açılmaz; ölçülmedi). Sözlük/yapı taşı görselleri (`word/glossary/`) gövde başvurmadıkça belgede görünmediği için KG sayılmaz, notuyla XML dışı üye olarak listelenir. Görsel klasör adından değil görsel ilişkisinden ve uzantısından tanınır; dosyaya bağlanamayan başvuru ve dışa bağlı görsel (`⟦harici görsel bağlantısı — pakette yok⟧`) INDEX'te ve `iz`'de UYARI'dır; görsel + gömülü sayısı 500'ü aşarsa INDEX uyarır. Aynı kaynakla yeniden çıkarım yazılmış notları silmez; kaynak, km şeması, not biçimi ya da imza değişirse eski notlar ve `media/<kimlik>.kullanici.png` kopyaları (ad harfe duyarsız tanınır, `.PNG` dahil) birlikte, ezilmeden kenara alınır (kullanıcı PNG'si kaynağa bağlıdır: başka kaynağın aynı kimlikli görseli onunla açılmaz) ve aynı kaynak yeniden çıkarılınca birlikte geri yüklenir; okunamayan kenar dosyası UYARI ile atlanır; eski işaretsiz not biçimi dönüştürülmez, kenara alınır. Aynı turda kaynak paketinde: XML gibi başlayıp ayrıştırılamayan üye sessizce düşmez, 'XML gibi başlıyor, ayrıştırılamadı' notuyla listelenir ve metni düzenli ifadeyle geri düşüşe alınır (iz tablosunda eşlenir); boşlukla başlayan XML üyesi ikili sayılmaz; büyük makro ya da yazı tipi gibi XML olmayan ikili üye kendi boyut payından sayılır, aşarsa ÖLÇÜLEMEDİ yazılır ve paket düşmez; gömülü yazı tipi adıyla notlanır; zip üye adındaki satır sonu ve denetim karakteri iskelette, INDEX'te ve metin.md'de kaçırılır (sahte bölüm üretmez; kaçış birebirdir, ters bölü de kaçırılır; tablo hücresinde dikey çizgi kaçırılır); çıkarılan dosya adında kabukta anlam taşıyan tırnak, dolar, ters tırnak ve yüzde işareti alt çizgiye çevrilir (çevirme komutu bozulmaz); çözülemeyen altChunk başvurusu da UYARI'ya girer. Belge kontrol listesine AX-DOC-CR-07 eklendi; inceleme brifi `gorsel-notlari.md` ve `media/` yolunu taşır, incelemeciye her görseli (varsa kullanıcı PNG'sini) `view` ile açıp notu görselle karşılaştırmasını söyler ve betik koşturma adımı içermez (`iz` çıktısını ana oturum yapıştırır; ölçüldü: yerleşik görev alt ajanında kabuk yoktur). Kaynak `.pdf` ise paket yoktur (çıkış 3): belgeler kullanıcıdan `.docx`/`.xlsx` hâlini ya da çıkarılmış metin dosyasının yolunu ister, PDF için paket yolu vermez. `iz` notun görseli doğru anlattığını ölçmez, yalnız dolu olduğunu sayar; uyumu incelemeci okur.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/scripts/kaynak_paketi.py`, `skills-sap/sap-fs-ts-docs/tests/test_kaynak_paketi.py`, `skills-sap/sap-fs-ts-docs/references/traceability.md`, `skills-sap/sap-fs-ts-docs/references/doc-checklist.md`, `skills-sap/sap-fs-ts-docs/references/fs-authoring.md`, `skills-sap/sap-fs-ts-docs/SKILL.md`, `skills-sap/sap-intake-triage/SKILL.md`, `skills-sap/sap-code-review/references/reviewer-brief.md`
- **test:** `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k Gorsel`, `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k KaynakKurali`, `python tests/run_tests.py -k sap_skill_bilgi`
- **gerektirir:** `0.5.24-02`, `0.5.24-03`

### 0.5.24-50 · Kullanıcı belgeleri: güncelleme sonundaki geçici dizin sorusu, belge okuma sınırları, Word/Excel istekte kaynak paketi ve görsel notları (düzeltme)

- **neden:** Kullanıcı belgeleri bu yayının değişikliklerine göre güncellendi. README: güncelleme bölümü %guncelle bitince geçici dizinin silinip silinmeyeceğinin bir kez sorulduğunu (yarım kalmış güncellemede sorulmadığını) söyler; Bilinen sınırlar belge okuma araçlarının sınırlarını yazar (aXet.code 1.5.1'de ölçüldü: read_docx görselleri düşürür ve tablo yapısını kaybeder, read_xlsx bazı metin hücrelerini boş getirir, read_pdf metin katmanlı PDF'te de başarısız olabilir, .pptx okuyan araç yok, view BMP/EMF/WMF açmaz, yerleşik görev ajanında okuma araçları yok) ve dört özel SAP alt ajanının Word, Excel ve PDF belgesini proje dışında da sormadan okuduğunu anlatır; Gereksinimler'de Pillow'un Word isteğindeki EMF/WMF/BMP görselini PNG'ye çevirmek için de kullanıldığı yazar. Kurulum rehberi (docs/onboarding.md) Word/Excel istekte kaynak paketi akışını ve güncelleme sonundaki soruyu anlatır; SAP skill listesi talep alımında kaynak paketini ve FS yazımında görsel notlarını anar. Kod davranışı değişmedi.
- **dosyalar:** `README.md`, `docs/onboarding.md`, `skills-sap/README.md`
- **test:** `python tests/run_tests.py -k readme`, `python tests/run_tests.py -k onboarding`
- **gerektirir:** `0.5.24-02`, `0.5.24-04`, `0.5.24-06`, `0.5.24-27`, `0.5.24-40`, `0.5.24-41`

## v0.5.23 — 2026-11-17

### 0.5.23-01 · Özel SAP ajanları aXet.code 1.5.1'den eski motorda kurulmaz; motoru güncelle uyarısı verilir (düzeltme)

- **neden:** v0.5.22 SAP rollerini aXet.code kullanıcı ajanı olarak kuruyordu ama motor sürümüne bakmıyordu. Özel ajanların çalıştığı yalnız 1.5.1 ve üstünde ölçüldü (1.3.0'da çalışmıyordu). Eski motorda ajan dosyaları yine kuruluyor, doctor 'özel ajanlar güncel' diyordu ve kurallar motorun tanımadığı ajanları öneriyordu. Artık kurulum `axet-code -v` ile motoru ölçer: 1.5.1'den eskiyse ajanları kurmaz ve 'AJANLAR: ATLANDI — aXet.code <sürüm> < 1.5.1: … güncelle, sonra aXet'te %guncelle yaz …' satırını basar; doctor aynı durumda tek uyarı verir. Motor güncellenince bir sonraki %guncelle ajanları kurar. Sürüm ölçülemezse (motor PATH'te yok) kurulum eskisi gibi sürer, satırda 'sürümü ölçülemedi' yazar. Ajanları kaldırma (SAP paketini kapatma, kaldırma) motor sürümüne bakmaz.
- **dosyalar:** `scripts/ajan_kurulum.py`, `scripts/install.py`, `scripts/doctor.py`, `tests/test_ajan_kurulum.py`, `agents/README.md`, `GUNCELLE.md`, `docs/onboarding.md`
- **test:** `python tests/run_tests.py -k test_ajan_kurulum`, `python tests/run_tests.py -k test_install`, `python tests/run_tests.py -k test_doctor`
- **gerektirir:** `0.5.22-01`

### 0.5.23-02 · Özel SAP ajanları Windows'ta motorun okuduğu dizine kurulur; v0.5.22'nin yanlış dizindeki kopyaları kaldırılır (düzeltme)

- **neden:** v0.5.22 ajanları `~/.config/axet-code/agents` dizinine yazıyordu. Ölçüldü (aXet.code 1.5.1, Windows): XDG_CONFIG_HOME tanımlı değilken motor kullanıcı ajanlarını `%LOCALAPPDATA%\axet-code\agents` dizininden okuyor (global config dosyası ise `~/.config`'te kalıyor). Sonuç: %guncelle 'AJANLAR: TAMAM' dediği hâlde beş ajan `axet-code agent list`'te görünmüyordu. Artık ajanlar motorun okuduğu dizine kurulur, eski dizindeki şablon kopyaları (yalnız şablonun işaretlediği dosyalar; kendi ajanına dokunulmaz) kaldırılır, doctor eski konumda kopya görürse uyarır. XDG_CONFIG_HOME ya da AXET_AGENTS_DIR tanımlıysa davranış değişmez.
- **dosyalar:** `scripts/ajan_kurulum.py`, `scripts/doctor.py`, `tests/test_ajan_kurulum.py`, `agents/README.md`, `docs/onboarding.md`, `tests/test_kur.py`, `guncelle/harita.json`
- **test:** `python tests/run_tests.py -k test_ajan_kurulum`, `python tests/run_tests.py -k test_doctor`, `python tests/run_tests.py -k GercekDamgaBekcisiTest`
- **gerektirir:** `0.5.22-01`

### 0.5.23-03 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Her yayında üretilen kayıt dosyaları: değişiklik günlüğü, bu katalog, yayının CI sonucu ve README'nin sürüm satırı.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.22 — 2026-11-17

### 0.5.22-01 · SAP rolleri aXet özel ajanı olarak kurulur: sap-arastirma · sap-backend · sap-ui5 · sap-inceleme · sap-gelistirme (yetenek)

- **neden:** aXet.code 1.5.1 kullanıcı tanımlı ajanları destekliyor. SAP paketi açıkken kurulum (ve her %guncelle) şablonun beş ajanını kullanıcı ajan dizinine yazar. Ölçüldü: bu ajanlar yerleşik görev ajanından farklı olarak çekirdek kuralları, SAP kurallarını, ekip hafızasını ve proje AGENTS.md'sini görür — brifinge kuralları kopyalamak gerekmez, yalnız işin kendisi yazılır. sap-arastirma ve sap-inceleme'de dosya düzenleme araçları kapalı (bash açık; salt okuma istemle sağlanır). sap-gelistirme isteğe bağlı bir ana ajandır (`axet-code --agent sap-gelistirme`): her mesajda önce kapsam sınıflaması yapar (yeni talepte 'INTAKE: S0|S1|S2', devam mesajında 'INTAKE: devam'), sonra uygulamaya geçer; varsayılan ajan değiştirilmez. Kullanıcının aynı adlı kendi ajanı varsa ona dokunulmaz; SAP paketi kapatılınca ya da kaldırmada yalnız şablonun kurduğu ajanlar silinir. doctor kurulu ajanların güncel olup olmadığını gösterir; şablondan çıkarılmış (emekli) bir ajan kuruluysa uyarır. Güncelleme yarım kalıp `agents/` klasörü gelmezse kurulu ajanlara dokunulmaz.
- **dosyalar:** `agents/README.md`, `agents/sap-arastirma.md`, `agents/sap-backend.md`, `agents/sap-ui5.md`, `agents/sap-inceleme.md`, `agents/sap-gelistirme.md`, `scripts/ajan_kurulum.py`, `scripts/install.py`, `scripts/doctor.py`, `tests/test_ajan_kurulum.py`, `tests/_helpers.py`, `guncelle/harita.json`, `guncelle/kartlar/sinif-kurulum-bakim-scripti.md`, `GUNCELLE.md`, `skills/guncelle/SKILL.md`, `README.md`, `AGENTS.md`, `docs/onboarding.md`, `tests/test_kur.py`
- **test:** `python tests/run_tests.py -k test_ajan_kurulum`, `python tests/run_tests.py -k test_install`, `python tests/run_tests.py -k guncelle_harita`
- **gerektirir:** —

### 0.5.22-02 · Alt ajan kuralları aXet.code 1.5.1 ölçümüne göre güncellendi (düzeltme)

- **neden:** Çekirdek ve SAP rol brifleri 'aXet'te özel ajan çalışmaz' diyordu; 1.5.1'de çalışıyor. Kurallar artık iki durumu ayırır: yerleşik görev ajanı çekirdeği ve proje kurallarını görmez (brifing her şeyi metin olarak taşır), özel sap-* ajanları görür ama konuşmayı ve paket .rules.md'sini görmez. Bağımsız inceleme için salt-okur sap-inceleme ajanı önerilir. Davranış ölçümleri belgesine 1.5.1 satırları (özel ajan, fazlar, alt ajan bağlamı) eklendi. Ölçüldü (1.5.1, run kipi): yerleşik görev ajanının çalışma dizini dışındaki klasöre `ls`'i görünmeyen izin sorusunda asılı kalıyor, aynı yerdeki dosyaya `view` geçiyor — kural artık alt ajana dış yol verilecekse klasör değil dosyanın tam yolunun verilmesini söyler.
- **dosyalar:** `core/00-temel.md`, `skills-sap/sap-code-review/references/reviewer-brief.md`, `skills-sap/sap-dev/references/role-briefs.md`, `skills-sap/sap-dev/SKILL.md`
- **test:** `python tests/run_tests.py -k sap_skill_bilgi`, `python scripts/doctor.py`
- **gerektirir:** —

### 0.5.22-03 · Güncelleme aracı yayın kataloğunu ve kartları daima uzak daldan okur (düzeltme)

- **neden:** Güncelleme aracı yayın kataloğunu, güncelleme kartlarını ve CI kaydını `origin/main` kısa adıyla okuyordu. Klonda aynı adlı bir etiket varsa git kısa adı etikete çözer ve kalemler yanlış kaynaktan okunurdu (oturum özetindeki aynı kusur da düzeltildi). Artık git'e daima tam uzak dal adı verilir — %guncelle talimatının motoru çıkardığı ve sürümü sorduğu komutlar dahil (gölge etiket motorun kendisini seçebiliyordu); ekrandaki mesajlar değişmedi. Fonksiyon grubu belgesindeki ad kuralı da müşteri ad alanına göre güncellendi.
- **dosyalar:** `scripts/guncelle.py`, `scripts/guncelle_proje.py`, `tests/test_guncelle_uzak_ref.py`, `skills-sap/sap-classic-abap/references/fugr-fm.md`, `skills/guncelle/SKILL.md`, `GUNCELLE.md`
- **test:** `python tests/run_tests.py -k test_guncelle_uzak_ref`, `python tests/run_tests.py -k test_guncelle_proje`
- **gerektirir:** —

### ★ 0.5.22-04 · Müşteri namespace'i (/<NS>/) desteği: ad kapısı ve SAP ad doğrulaması (yetenek)

- **neden:** Kendi SAP namespace'ini kullanan projeler artık sap-project.json'daki customer_namespaces listesine /<NS>/ yazarak o namespace'teki objeleri yaratıp değiştirebilir. Listede olmayan namespace (ör. /ABC/), SAP'nin kendi namespace'leri ve standart objeler eskisi gibi reddedilir; liste bozuk, çift yazılmış ya da proje kökünde bağlantı dosyası yoksa yalnız Z/Y kabul edilir. Transport yaratma/release hâlâ yok. Red mesajı namespace'in neden kabul edilmediğini söyler.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/ad_politikasi.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/guardrails.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-adt-foundation/tests/test_ad_politikasi.py`
- **test:** `python tests/run_tests.py -k ad_politikasi`, `python tests/run_tests.py -k guard`, `python tests/run_tests.py -k namespace`
- **gerektirir:** —

### ★ 0.5.22-05 · Davranış değişikliği: bildirilmemiş /Z…/ ve /Y…/ tablolar artık standart sayılır (düzeltme)

- **neden:** Kaynakta standart tabloya doğrudan INSERT/UPDATE/DELETE/MODIFY ve standart objeyi genişletme (append/extend) denetimleri eskiden her /Z…/ ve /Y…/ namespace'ini müşteri sayıyordu. Artık yalnız Z/Y adlı ya da customer_namespaces ile bildirilmiş namespace'teki hedef serbest. Projeniz kendi /Z…/ namespace'ine yazıyorsa ve bu güncellemeden sonra yazma reddediliyorsa çözüm: o namespace'i sap-project.json customer_namespaces listesine ekleyin.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/std_dml_scan.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/std_ext_scan.py`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sap-adt-foundation/tests/test_std_dml_scan.py`, `skills-sap/sap-adt-foundation/tests/test_std_ext_gate.py`
- **test:** `python tests/run_tests.py -k StdDml`, `python tests/run_tests.py -k std_ext`
- **gerektirir:** —

### 0.5.22-06 · İnceleme kapıları namespace'li ve çözülemeyen adı 'temiz' saymaz (yetenek)

- **neden:** Yazma öncesi inceleme denetimleri obje adını tek bir ortak ad kuralıyla okur. Namespace'li adlar (/NSPC/…) artık denetlenir; adı çözülemeyen (ör. /AB/X) ya da namespace'i bildirilmemiş kaynakta denetim 'kapsam dışı/temiz' yerine 'ölçülemedi' der. RAP consumption katmanı kuralı Y ve bildirilmiş namespace adlarını da görür, abapGit .bdef.asbdef dosyalarını BDEF sayar. İnceleme raporu DCL (erişim kontrolü) dosyalarının hiç denetlenmediğini açıkça yazar. Yorum satırı (`//eski_alan : tip;`, `/* … */`) artık alan sanılmaz: tablo/yapı kapıları alanları yorumlar ayıklanmış metinde tarar — önceki taslakta boşluksuz yorumlu bir alan satırı kapıyı 'ölçülemedi'ye düşürüp Z/Y projede de yazmayı engelliyordu. Standart tablo alan denetimi `_Item` gibi ilişki adlarını ve rakamla başlayan parçaları alan saymaz. Tablo ve yapı ADI da yorum ayıklanmış metinden okunur: yorumdaki eski `define table` adı yanlış objenin kıyaslanmasına (obje yoksa sahte 'temiz') yol açmaz.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_rap_readonly_consumption.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_reuse_gate.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_sap_active_version.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_sap_struct_consistency.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_struct_field_dtel_active.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_abaplint.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_audit_fields_autofill.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_bdef_backtick.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_released_objects.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_standard_table_fields.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_dtel_creation_labels.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_sap_master_language.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_rap_managed_etag.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/run_review.py`, `skills-sap/sap-adt-foundation/tests/test_validator_ad_grameri.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_table_field_drop.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/ddl_yorum.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_cds_currency_reference.py`, `skills-sap/sap-adt-foundation/tests/test_bug_gate_tur8_duzeltme.py`
- **test:** `python tests/run_tests.py -k validator_ad`, `python tests/run_tests.py -k reviewer`, `python tests/run_tests.py -k gate_status`, `python tests/run_tests.py -k fixtures`
- **gerektirir:** —

### ★ 0.5.22-07 · Tablo değişikliğinde alan tipi daralması artık yakalanır (düzeltme)

- **neden:** Var olan tabloda alan tipini küçültmek (ör. abap.char(100) → abap.char(10), abap.int4 → abap.int2) eskiden fark edilmiyordu ve sessiz veri kaybına yol açabiliyordu. Artık alan tipleri SAP'deki gerçek uzunluk/ondalıkla karşılaştırılır: daralma, tür değişikliği ve tipi okunamayan alan yazmayı durdurur; genişleme uyarı verir; yalnız veri öğesi adı değişip fiziksel tip aynı kalıyorsa bilgi notu çıkar ve yazma engellenmez.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_table_field_drop.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/run_review.py`, `skills-sap/sap-adt-foundation/tests/test_validator_ad_grameri.py`
- **test:** `python tests/run_tests.py -k validator_ad`, `python tests/run_tests.py -k reviewer`
- **gerektirir:** —

### 0.5.22-08 · Para birimi referansında yanlış engelleme giderildi (düzeltme)

- **neden:** Koşul kaydı para birimi/birim veri öğeleri (KONWA, KONWS, KMEIN, KONMS) tanınmadığı için bu tipte para birimi alanına başvuran tutar alanı yanlışlıkla 'referans tabloda yok' diye engelleniyordu. Ayrıca sözlükte tanınmayan para birimi tipi artık engel değil uyarı, başka tabloya nitelikli başvuru geçerli, takma adsız CDS elemanları da denetlenir.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/ddic_semantics.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_cds_currency_reference.py`, `skills-sap/sap-adt-foundation/tests/test_validator_ad_grameri.py`
- **test:** `python tests/run_tests.py -k validator_ad`
- **gerektirir:** —

### 0.5.22-09 · Fonksiyon grubu include'una yazma ve aktivasyon (group argümanı) (yetenek)

- **neden:** Fonksiyon grubunun include'ları (LZ…F01 gibi) artık adt_get, adt_push_source, adt_activate ve adt_lock_check ile, object_type="fugr_include" ve group argümanı verilerek okunup yazılabilir. Yazmadan, aktive etmeden ve kilit sorgulamadan önce include'un gerçekten o gruba ait olduğu SAP'den kanıtlanır; kanıt tutmazsa hiçbir şey yazılmaz. Grup müşteri adı olmalı ve include grubun önekiyle başlamalı; standart gruba yazma kapıda reddedilir. Yazımda transport zorunludur.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/object_types.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/query.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/pull_state.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/_reviewer.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/tests/test_fugr_include_yazim.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k fugr_include`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k cli_gate`
- **gerektirir:** —

### 0.5.22-10 · BAdI enhancement spot okuma ve yazma araçları (yetenek)

- **neden:** İki yeni araç: adt_badi_spot_read bir BAdI enhancement spot'unu ve BAdI tanımlarını okur; adt_badi_spot_write müşteri spot'u yaratır, BAdI tanımı ekler, günceller ya da açıkça istenen tanımı kaldırır. Spot her yazımda SAP'den taze okunur, verilmeyen alanlar ve listede olmayan tanımlar korunur; okumadan sonra spot başkası tarafından değiştirildiyse yazılmaz. Standart spot'a ve standart BAdI adına yazma reddedilir; transport zorunludur. Yalnız s4_private profilinde açıktır.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/badi.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/object_types.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/_app.py`, `skills-sap/sap-adt-foundation/references/enhancement-spot-badi.md`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-dev/references/role-briefs.md`, `skills-sap/sap-adt-foundation/tests/test_badi_spot.py`, `skills-sap/sap-adt-foundation/tests/fixtures/enhs_badi_spot/readback_aktif.xml`, `skills-sap/sap-adt-foundation/tests/fixtures/enhs_badi_spot/put_kabul.xml`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`, `docs/sap-api-policy.md`, `skills-sap/README.md`, `skills-sap/sap-adt-foundation/references/profiles.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k badi_spot`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k cli_gate`
- **gerektirir:** —

### 0.5.22-11 · CSRF reddi dilden bağımsız tanınır; CDS custom entity kaynak denetiminden geçer (düzeltme)

- **neden:** SAP'nin CSRF reddi yalnız İngilizce hata metniyle tanınıyordu; başka dilde dönen yanıtlarda istek taze token'la yeniden denenmiyordu. Artık 403 yanıtı CSRF başlığı ya da metni taşıyorsa her yolda aynı şekilde tanınır. Ayrıca define custom entity ile başlayan CDS kaynağı artık yanlışlıkla reddedilmiyor.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/cds_metin.py`, `skills-sap/sap-adt-foundation/tests/test_csrf_custom_entity.py`, `skills-sap/sap-adt-foundation/tests/test_ddic_textpool.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k csrf_custom`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k ddic_textpool`
- **gerektirir:** —

### 0.5.22-12 · Kaynak yazma hatasında gerçek SAP yanıtı gösterilir (düzeltme)

- **neden:** Kaynak yazımı reddedildiğinde (ör. kaynak taraması reddi) araç sonraki transport biçimlerini de deneyip yalnız sonuncunun yanıtını gösteriyordu; bu yanıt çoğu zaman kendi kilidine çarpan bir 409 olduğundan teşhis yanlış yöne gidiyordu. Artık içerik reddinde ilk yanıtta durulur ve yanıtta denenen her biçimin sonucu listelenir (bağlantı adresi ve parola temizlenmiş olarak).
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/tests/test_kucuk_duzeltmeler_tur8.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k kucuk_duzeltmeler_tur8`
- **gerektirir:** —

### 0.5.22-13 · Hayalet transport listesi okunamazsa 'yok' denmez (düzeltme)

- **neden:** Başarısız bir yazımdan sonra boş kalmış transport'ları bulan sorgu okunamadığında 'hayalet transport yok' ile aynı görünüyordu. Artık okunamazsa bunu açıkça söyler ve SE10'da elle bakılmasını önerir.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/tests/test_kucuk_duzeltmeler_tur8.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k kucuk_duzeltmeler_tur8`
- **gerektirir:** —

### 0.5.22-14 · SAP oturumu iş bitince kapatılır; SQL süresi milisaniye olarak verilir (yetenek)

- **neden:** Araç SAP'de açtığı oturumu süreç biterken kapatmaya çalışır; böylece oturum SAP tarafında zaman aşımına kadar boşta kalmaz (kapatılamazsa iş etkilenmez). adt_sql_query yanıtına SAP'nin sorgu süresi execution_time_ms alanıyla, birimi milisaniye olarak eklendi.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/query.py`, `skills-sap/sap-adt-foundation/tests/test_kucuk_duzeltmeler_tur8.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k kucuk_duzeltmeler_tur8`
- **gerektirir:** —

### 0.5.22-15 · Namespace'li obje adları SAP adreslerinde doğru kodlanır (düzeltme)

- **neden:** /NS/ ile başlayan obje adları SAP ADT adreslerine kodlanmadan yazılıyordu; bu yüzden namespace'li objelerde istek yanlış adrese gidebiliyordu. Artık bütün adres parçaları tek bir yardımcıyla kodlanır; Z/Y adlarında adres değişmez.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/rap_service.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/composite.py`, `skills-sap/sap-adt-foundation/tests/test_kucuk_duzeltmeler_tur8.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k kucuk_duzeltmeler_tur8`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k lib_regressions`
- **gerektirir:** —

### 0.5.22-16 · Behavior definition (BDEF) için where-used (yetenek)

- **neden:** adt_where_used object_type="bdef" ile artık çalışır; eskiden 'desteklenmeyen tip' hatası veriyordu. Obje önce aynı adresten var mı diye sorulur: yoksa 'tüketicisi yok' değil 'obje yok' döner; sunucu hatası 'yok' sayılmaz. Yanıt BDEF'in kendisini de bir referans olarak içerir ve count onu da sayar. Bu araç aXet'ten canlı SAP'de ölçülmedi.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/query.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/tests/test_tur8_tamamlama.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k tur8_tamamlama`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k verdict_query_tools`
- **gerektirir:** —

### 0.5.22-17 · Namespace'li obje yerel dosyası proje dışına yazılmaz/silinmez; servis yayınında $metadata yolu verilir (düzeltme)

- **neden:** Kütüphanenin yerel dosya adı türeten üç yeri (indirme, yazma, silme) /NS/ ile başlayan adı olduğu gibi dosya yoluna koyuyordu; Windows'ta bu yol sürücü köküne kaçar ve silme oradaki aynı adlı dosyayı silebilirdi. Artık ad #ns#x biçimine çevrilir; Z/Y adları değişmez. adt_publish_service yanıtına doğrulama için okunacak metadata_path eklendi (Z/Y: /sap/opu/odata/sap/<AD>/$metadata; namespace'li servis /sap/opu/odata/<ns>/<AD>/$metadata — namespace'li yol canlıda ölçülmedi). adt_set_description açıklaması namespace'li müşteri adlarını da anar. Obje SAP'de silindiği hâlde yerel dosya adı çevrilemezse sonuç artık 'başarısız' değil 'silindi' döner (yerel temizlik uyarıyla atlanır).
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/rap_service.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/description.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/tests/test_tur8_tamamlama.py`, `skills-sap/sap-adt-foundation/tests/test_bug_gate_tur8_duzeltme.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k tur8_tamamlama`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k set_description`
- **gerektirir:** —

### 0.5.22-18 · Kanonik freestyle UI5 şablonu (1.71 / 1.120 sürüm parçalı) (yetenek)

- **neden:** Yeni liste/rapor uygulaması artık sıfırdan ya da proje içindeki eski bir kopyadan değil, skill'le gelen şablondan kurulur: seçim ekranı → grid liste → değişiklik ekranı, kişiselleştirme util'i (kolon göster/gizle, varyant, Excel, kolon filtresi penceresi) ve backend UI5 sürümüne göre seçilen sürüm parçası. Proje kopyalarının birbirinden yüzlerce satır ayrıştığı ölçülmüştü. Değişiklik ekranı alt kalem yolunda kalem anahtarındaki tırnak da kaçırılır. Şablon dosyaları her platformda LF olarak çıkar (Windows klonunda CRLF'e çevrilmez).
- **dosyalar:** `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/README.md`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/package.json`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/ui5-deploy.yaml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/ui5.yaml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/Component.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/controller/App.controller.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/controller/BaseController.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/controller/Change.controller.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/controller/Filter.controller.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/controller/List.controller.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/css/style.css`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/i18n/i18n.properties`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/i18n/i18n_tr.properties`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/manifest.json`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/model/models.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/ColumnFilterParser.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/Config.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/KolonFiltrePenceresi.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/Sayi.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/TablePersonalizer.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/Tarih.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/util/TokenValidator.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/view/App.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/view/Change.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/view/Filter.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/app/webapp/view/List.view.xml`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/README.md`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZCL_SD000_UI_VARIANT.ccimp.abap`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZCL_SD000_UI_VARIANT.clas.abap`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZSD000_C_UI_VARIANT.bdef`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZSD000_C_UI_VARIANT.ddls.cds`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZSD000_I_UI_VARIANT.bdef`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZSD000_I_UI_VARIANT.ddls.cds`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/backend-referans/ZSD000_T_UIVAR.tabl.abap`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/surum/1.120/README.md`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/surum/1.120/webapp/index.html`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/surum/1.120/webapp/util/SurumParca.js`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/surum/1.71/README.md`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/surum/1.71/webapp/index.html`, `skills-sap/sap-ui5-fiori/templates/ui5-freestyle/surum/1.71/webapp/util/SurumParca.js`, `skills-sap/sap-ui5-fiori/tests/test_ui5_sablon.py`, `skills-sap/sap-ui5-fiori/SKILL.md`, `skills-sap/sap-ui5-fiori/references/list-grid-alv.md`, `.gitattributes`
- **test:** `cd skills-sap/sap-ui5-fiori/ && python tests/run_tests.py -k ui5_sablon`
- **gerektirir:** —

### ★ 0.5.22-19 · UI5 sürümü ve tema backend'den ölçülür; sürüme bağlı kontroller tablosu (yetenek)

- **neden:** minUI5Version ve tema örnekten kopyalanınca eski backend'de açılmayan kontrol (modül 404) ya da sessizce temel temaya düşen sahte Horizon çıkıyordu. app-skeleton §7.1 ölçüm komutlarını ve @since tablosunu verir; manifest i18n her iki hatta çalışan dizgi biçimine çevrildi (1.71.85 nesne biçimini ve supportedLocales/fallbackLocale'i okumaz).
- **dosyalar:** `skills-sap/sap-ui5-fiori/references/app-skeleton.md`, `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`, `skills-sap/sap-ui5-fiori/references/fiori-elements-ux.md`
- **test:** `cd skills-sap/sap-ui5-fiori/ && python tests/run_tests.py -k ui5_sablon`
- **gerektirir:** —

### 0.5.22-20 · Grid kolon filtresi: kutuda düz arama, koşul Filtre… penceresinden (kural)

- **neden:** Kolon başlığı kutusuna koşul sözdizimi yazmak kullanıcının bilmesi gereken gizli bir dildi; kutu artık düz arama yapar, koşul yazımı uyarıyla reddedilir ve önceki filtre korunur, koşullar tip duyarlı tanımlı listeden pencerede seçilir. Satır modu ve boş durum sürüme bağlandı; AnalyticalTable tuzakları eklendi.
- **dosyalar:** `skills-sap/sap-ui5-fiori/references/list-grid-alv.md`, `skills-sap/sap-ui5-fiori/references/known-errors-ui5.md`
- **test:** `cd skills-sap/sap-ui5-fiori/ && python tests/run_tests.py -k ui5_sablon`
- **gerektirir:** —

### 0.5.22-21 · FE-53..FE-57 inceleme maddeleri (yetenek)

- **neden:** Sürüm/tema/@since seçimi, sunucu sayfalaması (ölçülen 100 satır, d.__next), instance action'da eTag (428), mükerrer anahtarda 400 ve custom entity'de alanlar arası or (500) için inceleme satırları; FE-32 ve FE-46, UI-BOOT-01, UI-PERSO-01 güncellendi.
- **dosyalar:** `skills-sap/sap-ui5-fiori/references/checklists.md`, `skills-sap/sap-ui5-fiori/references/known-errors-ui5.md`
- **test:** `python maintenance/sync_check.py --kimlik-denetle`
- **gerektirir:** —

### ★ 0.5.22-22 · BSP adı müşteri namespace'ini tanır (deploy_ui prepare + ICF yolu) (yetenek)

- **neden:** prepare BSP adını yalnız Z ile sınırlıyordu; artık Z/Y ve sap-project.json'da bildirilmiş /<NS>/ kabul edilir, karar SAP yazma kapısıyla aynı müşteri ad politikasından gelir (yüklenemezse reddeder). Namespace'li BSP'nin canlı ICF yolu doğru kurulur, deploy görevinde yinelenen anahtar ihlal sayılır. Bildirilmemiş namespace reddedilir.
- **dosyalar:** `skills-sap/sap-ui5-fiori/scripts/deploy_ui.py`, `skills-sap/sap-ui5-fiori/scripts/_bspnet.py`, `skills-sap/sap-ui5-fiori/tests/test_bsp_adi_namespace.py`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-fiori/SKILL.md`
- **test:** `cd skills-sap/sap-ui5-fiori/ && python tests/run_tests.py -k bsp_adi`, `cd skills-sap/sap-ui5-fiori/ && python tests/run_tests.py -k deploy_ui`, `cd skills-sap/sap-ui5-fiori/ && python tests/run_tests.py -k static_assets`
- **gerektirir:** —

### 0.5.22-23 · check_ui_odata_refs namespace'li servisleri çözer (yetenek)

- **neden:** /sap/opu/odata/<ns>/<AD>/ adresli servisler /NS/<AD> adıyla eşlenir; ana servis otomatik seçimi yalnız bildirilmiş müşteri namespace'inde yapılır, aksi hâlde açık --metadata istenir.
- **dosyalar:** `skills-sap/sap-ui5-fiori/scripts/check_ui_odata_refs.py`, `skills-sap/sap-ui5-fiori/tests/test_odata_refs.py`, `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`
- **test:** `cd skills-sap/sap-ui5-fiori/ && python tests/run_tests.py -k odata_refs`
- **gerektirir:** —

### 0.5.22-24 · check_i18n_keys dinamik önekli anahtarı tanır (düzeltme)

- **neden:** getText("kfp.op." + sOp) gibi önekli kullanım eksik anahtar sanılıp yanlış ERROR veriyordu (şablonda görüldü); artık o önekle başlayan en az bir anahtarın temel ve dil dosyalarında bulunması aranır. Birleştirme olmadan noktayla biten bir anahtar (`getText("btn.")`) önek sayılmaz, eksikse raporlanır.
- **dosyalar:** `skills-sap/sap-ui5-fiori/scripts/check_i18n_keys.py`, `skills-sap/sap-ui5-fiori/tests/test_static_checks.py`, `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`
- **test:** `cd skills-sap/sap-ui5-fiori/ && python tests/run_tests.py -k TestI18n`
- **gerektirir:** —

### 0.5.22-25 · XML yorum maskesi senaryo testleri (yetenek)

- **neden:** T1–T4 tuzak taramasının yorum içindeki metni saymadığı ve satır numarasını koruduğu kaynak senaryolarla test edildi (davranış zaten vardı).
- **dosyalar:** `skills-sap/sap-ui5-fiori/tests/test_ui5_xml_yorumu.py`
- **test:** `cd skills-sap/sap-ui5-fiori/ && python tests/run_tests.py -k xml_yorumu`
- **gerektirir:** —

### 0.5.22-26 · UI test ve deploy dersleri (kural)

- **neden:** Kesilen deploy'da BSP yine yaratılmış olabilir; UI testinde DOM varlığı görünürlük değildir, olay parametresi kaynaktan okunur, son kontrol sunucu durumunu ölçer; MessageBox'ta firePress ters çalışır; yapıcıda süslü parantez bağlamadır; onay diyaloğu Esc kilidi; MockServer ETag ':' sahte 412; maket CDN sürümü kütüphane dosyasıyla ölçülür.
- **dosyalar:** `skills-sap/sap-ui5-fiori/references/runtime-verification.md`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-fiori/references/known-errors-ui5.md`
- **test:** —
- **gerektirir:** —

### ★ 0.5.22-27 · PDF: klasör adında # olan belge artık doğru basılıyor; dizin listesi açılırsa durur (düzeltme)

- **neden:** html_to_pdf.js girdi yolunu düz metin birleştirerek URL'e çeviriyordu; klasör adındaki # URL parçası sayılıyor, tarayıcı üst klasörün dizin listesini basıyor ve araç yine 'PDF OK' diyordu (sessiz yanlış çıktı). Yol artık kodlanarak açılır; açılan sayfa bir dizin listesiyse PDF yazılmaz, çıkış 2. \\localhost\ UNC yolu 127.0.0.1 üzerinden açılır.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/scripts/html_to_pdf.js`, `skills-sap/sap-fs-ts-docs/tests/test_node_scripts.py`
- **test:** `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k node`
- **gerektirir:** —

### ★ 0.5.22-28 · PDF: geniş görsel, pre ya da tablo artık bütün belgeyi küçültmüyor (düzeltme)

- **neden:** Sayfadan taşan tek bir öğe Chromium'un bütün belgeyi küçültmesine yol açıyordu (gövde 10,5 → 7 pt) ve geniş pre sağdan kırpılıyordu. html_to_pdf.js basmadan önce yalnız taşan/kırpık öğeye ve taşan tabloya PDF'e özel CSS uygular (sığan tablo değişmez). Her koşumda YERLESIM satırı basılır; düzeltilemeyen taşma kalırsa PDF yazılır ama 'PDF UYARILI' + stderr uyarısı (çıkış 0). Bayraksız page.pdf seçenekleri aynı; taşan öğeli belgenin PDF'i bilinçli olarak değişir.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/scripts/html_to_pdf.js`, `skills-sap/sap-fs-ts-docs/scripts/build_doc_pdf.py`, `skills-sap/sap-fs-ts-docs/scripts/build_kd_pdf.py`, `skills-sap/sap-fs-ts-docs/references/pdf-with-screenshots.md`, `skills-sap/sap-fs-ts-docs/tests/test_node_scripts.py`
- **test:** `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k node`, `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k build_verify`
- **gerektirir:** —

### ★ 0.5.22-29 · Alan tablosu üreticisi: custom entity, -- yorumu ve namespace'li adlar doğru okunuyor (düzeltme)

- **neden:** gen_field_table.py custom entity adını '?' yapıyor ve başlık annotation'ındaki { işaretini gövde sanabiliyordu; -- satır yorumundaki eski 'define' başlığı ad olarak alınıyor, yorumlu alan satırı listeyi boşaltıyordu; etiket içindeki // metni kesiyordu; /NS/X adlı entity yanlış gövdeyle sessizce yanlış tablo üretiyordu. Yorum ayıklama string'e duyarlı oldu, ad grameri namespace'i tanıyor, komşu dosya #ns#x adıyla aranıyor. Yardımcı modül yalnız standart kütüphane kullanır (SAP bağlantısı ya da proje ayarı okumaz). Namespace'li kaynak alanı (`/nspc/fld as X`, `_tab./nspc/fld`) tabloya alınır; çözülemeyen alan satırı sessizce düşmez, belgede 'çözülemedi' satırıyla listelenir.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/scripts/gen_field_table.py`, `skills-sap/sap-fs-ts-docs/scripts/doc_ad_metin.py`, `skills-sap/sap-fs-ts-docs/tests/test_field_table.py`
- **test:** `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k field_table`
- **gerektirir:** —

### 0.5.22-30 · Taslak FS/TS üreticisi namespace'li tabloları kaybetmiyor (düzeltme)

- **neden:** program_to_spec.py ad yakalamasında / tanınmadığı için FROM /ns/tab hiçbir listeye girmiyordu. Namespace'li adlar artık katı gramerle alınır ve ayrı 'Namespace'li tablolar' satırında listelenir (müşterinin mi SAP'nin mi olduğu teyit edilecek); Türkçe sözcükler kesilmez.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/scripts/program_to_spec.py`, `skills-sap/sap-fs-ts-docs/tests/test_program_to_spec.py`
- **test:** `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k program_to_spec`
- **gerektirir:** —

### 0.5.22-31 · Klasik program iskeleti: Git Bash'te / ile başlayan ad için ipucu (yetenek)

- **neden:** Git Bash / ile başlayan argümanı Windows yoluna çevirir (/NS/X → C:/Program Files/Git/NS/X); ad reddi bu durumda nedenini söylemiyordu. Red mesajı artık MSYS_NO_PATHCONV=1 ipucu verir. Namespace'li program adı kabulü bu turda yok (ad kararı Z/Y).
- **dosyalar:** `skills-sap/sap-classic-abap/scripts/scaffold_classic_program.py`, `tests/test_kural_hatirlatma.py`
- **test:** `python tests/run_tests.py -k kural_hatirlatma`
- **gerektirir:** —

### 0.5.22-32 · Kod inceleme kontrol listeleri: BE-89 yeni; BE-12/13/20/26/55 güncel (yetenek)

- **neden:** RAP sorgu sağlayıcıda get_as_ranges ile alanlar arası 'or' filtresi 500 döndürüyor (BE-89). ATC P1 kuralında mevcut koddaki clean-core ailesi muaf (proje politikası aksini demiyorsa); BY \_assoc okumada varsayılan FIELDS ( … ) WITH (ALL FIELDS türetilmiş alanlı view'da dökümle bitebiliyor); RAP işleyicide SUBMIT/iş planlama yasak; arayüz parametresinde satır içi tablo tipi ve türetilmiş RAP tipi isimli tip ister; yeni yapı da onay ister. validator-map fonksiyon grubu include anahtarlarını listeler.
- **dosyalar:** `skills-sap/sap-code-review/references/checklist-abap.md`, `skills-sap/sap-code-review/references/checklist-rap.md`, `skills-sap/sap-code-review/references/checklist-cds-ddic.md`, `skills-sap/sap-code-review/references/validator-map.md`, `skills-sap/sap-code-review/tests/test_checklists.py`
- **test:** `cd skills-sap/sap-code-review && python -m unittest discover -s tests -p test_checklists.py`
- **gerektirir:** —

### 0.5.22-33 · CDS/DDIC: namespace önekli adlar, başka tabloya para birimi başvurusu, tablo yaratma maddeleri (kural)

- **neden:** Paket öneki müşteri namespace'i de olabilir (/NSPC/SD001_V_ 14 karakter — classic view sığmaz, view entity tercih edilir). CURR alanı başka tablonun para birimi alanına nitelenmiş olarak başvurabilir. Yeni tablo için C-TBL-CRE-01 (DTEL'siz alan listesi, WARNING) ve C-TBL-CRE-02 (onay kaydı, BLOCKER); C-STR-FIELD-01 WARNING oldu; tip değişikliği fiziksel tiple kıyaslanır; etiket metnini AI önerir ama kullanıcı onaylar; mevcut koddaki ham tablo kullanımı tek başına bulgu değildir.
- **dosyalar:** `skills-sap/sap-cds-ddic/references/cds.md`, `skills-sap/sap-cds-ddic/references/checklists.md`, `skills-sap/sap-cds-ddic/references/tables-structures.md`
- **test:** `cd skills-sap/sap-code-review && python -m unittest discover -s tests -p test_checklists.py`
- **gerektirir:** —

### 0.5.22-34 · RAP dersleri: etag, custom entity, BY \_assoc niteleyicisi, SUBMIT yasağı, BO dışı tampon (kural)

- **neden:** Ölçülmüş RAP hataları referanslara eklendi: etag satırı üç save biçimini kapsar; aynı tabloyu paylaşan iki managed kök; custom entity + query sınıfı (araç desteği henüz yok); ALL FIELDS WITH kardinalitesi bozuk view'da HANA -305; işleyicide SUBMIT/JOB yasak (DESTINATION NONE serbest); additional save'de READ ENTITIES BO dışı tabloyu görmez; eski sürümde snapshot notu.
- **dosyalar:** `skills-sap/sap-rap/references/troubleshoot.md`, `skills-sap/sap-rap/references/layering-and-bdef.md`, `skills-sap/sap-rap/references/behavior-impl.md`
- **test:** —
- **gerektirir:** —

### 0.5.22-35 · Klasik ABAP dersleri: güncelleme modülü, türetilmiş RAP tipi, ABAP Unit sahte sıfır, exit include (kural)

- **neden:** Güncelleme modülü (IN UPDATE TASK) metadata PUT ile kurulur; kanıt aktivasyon sonrası TFDIR-UTASK. Arayüzde türetilmiş RAP tipi isimli TYPES ister. Aktivasyondan hemen sonraki ABAP Unit koşusu sahte 0 test verebilir (doğrulama sırası yazıldı). Standart programa bağlı exit include'larda kısa yorum kuralı.
- **dosyalar:** `skills-sap/sap-classic-abap/references/classes.md`, `skills-sap/sap-classic-abap/references/fugr-fm.md`, `skills-sap/sap-classic-abap/references/known-errors-classic.md`, `skills-sap/sap-classic-abap/references/programs-includes.md`
- **test:** —
- **gerektirir:** —

### 0.5.22-36 · Temel ADT notları: ATC sırası ve muafiyeti, ENHO'lu include, 1909 profili (kural)

- **neden:** ATC aktif sürümü ölçer (push → aktive → ATC), öncesi ↔ sonrası kıyaslanır, ölçülemeyen tip temiz sayılmaz, mevcut koddaki clean-core P1 ailesi iş kalemi değildir; paket ATC'si pahalıdır. ENHO'ya bağlı include tek başına aktive edilebilir. s4_private 1909'da view entity ve BDEF strict yok.
- **dosyalar:** `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sap-adt-foundation/references/foundation-query.md`, `skills-sap/sap-adt-foundation/references/profiles.md`
- **test:** —
- **gerektirir:** —

### 0.5.22-37 · OData ETag: callFunction için eTag açıkça verilir (kural)

- **neden:** UI5 V2 otomatik If-Match başlığını yalnız update/remove'da ekler; ETag'li BO'da instance action callFunction eTag'siz 428 alır. Backend referansına not eklendi.
- **dosyalar:** `skills-sap/sap-odata-backend/references/segw-service.md`
- **test:** —
- **gerektirir:** —

### 0.5.22-38 · TS build'den önce yazılır (kural)

- **neden:** Yeni geliştirmede sıra: FS onayı → TS → build → inceleme → SAP yazma; TS'i kodu yazan ajan yazmaz.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/references/ts-authoring.md`
- **test:** `cd skills-sap/sap-fs-ts-docs/tests && python run_tests.py -k skill_structure`
- **gerektirir:** —

### 0.5.22-39 · SD modülü dersleri (SD-D1…SD-D11) (yetenek)

- **neden:** SD iş alımı için ölçülmüş saha dersleri ayrı dosyada: fiyat onayı/koşul kaydı, teslimat planı, embedded EWM, sessiz yanlış fiyatın görünür eksikten ağır olması, canlı testte kâhinin standart tablo kaydı olması. sd.md ilgili tetikleyicilerden bu derslere işaret eder.
- **dosyalar:** `skills-sap/sap-intake-triage/references/modules/sd-dersler.md`, `skills-sap/sap-intake-triage/references/modules/sd.md`
- **test:** —
- **gerektirir:** —

### ★ 0.5.22-40 · Müşteri namespace'i kesin yasak metninde tanımlandı (yetenek)

- **neden:** SAP'de kendi namespace'ini (/<NS>/) kullanan projeler artık bunu sap-project.json'daki customer_namespaces listesiyle bildirebilir; yasak metni neyin müşteri adı, neyin standart obje olduğunu açıkça söyler (SAP'nin kendi namespace'leri ve bildirilmemiş namespace standarttır). Proje AGENTS.md damgası ve alt görev brifleri aynı metni taşır. Yeni proje sihirbazı AGENTS.md'deki namespace satırını sap-project.json'dan doldurur (bildirim yoksa 'yok').
- **dosyalar:** `core/sap/00-sap.md`, `skills-sap/sap-dev/references/role-briefs.md`, `templates/project-sap/sap-project.json`, `templates/project/AGENTS.md`, `skills-sap/sap-dev/references/naming.md`, `tests/test_new_project.py`, `scripts/yeni_proje.py`
- **test:** `python tests/run_tests.py -k test_sap_stamp`, `python tests/run_tests.py -k test_sap_skill_bilgi`, `python tests/run_tests.py -k test_new_project`, `python tests/run_tests.py -k test_doctor`
- **gerektirir:** —

### 0.5.22-41 · new_package.py namespace'li paket klasörü kurar (yetenek)

- **neden:** Bildirilmiş müşteri namespace'iyle paket (/<NS>/SD001_CLC) açılabilir: klasör adı abapGit biçiminde (#ns#…), adlandırma kuralları namespace önekiyle üretilir. Namespace bildirilmemişse ya da SAP paketi kurulu değilse yalnız Z/Y kabul edilir; Z/Y paketlerinin çıktısı değişmedi. Git Bash ad başındaki `/`'yı Windows yoluna çevirirse (`C:/Program Files/Git/NSPC/…`) yanıltıcı ret yerine `MSYS_NO_PATHCONV=1` ipucu verilir; `--project-dir` ortamdaki eski proje değişkenini ezer.
- **dosyalar:** `scripts/new_package.py`, `templates/package/.rules.md.tmpl`, `scripts/check_package_naming.py`, `tests/test_new_package.py`
- **test:** `python tests/run_tests.py -k test_new_package`, `python tests/run_tests.py -k test_package_naming`
- **gerektirir:** —

### 0.5.22-42 · Alt görev brifleri: bağlam disiplini ve teslim öncesi öz-kapı (kural)

- **neden:** SAP alt görevleri büyük tablo/kaynak okurken bağlamı şişirmesin diye okuma kuralları eklendi; backend ve UI5 alt görevleri teslimden önce sonucu bağımsız kaynakla kıyaslar, aynı hatanın kopyalarını ve etkilenen metinleri arar. İnceleme brifi uzun kaynakta bölge okumayı ve kapsama tablosunda madde başına tek satırı ister. Brif şablonu onay soran komut biçimlerinden ve gereksiz ağır doğrulamadan kaçınmayı söyler.
- **dosyalar:** `skills-sap/sap-dev/references/role-briefs.md`, `skills-sap/sap-code-review/references/reviewer-brief.md`, `skills/code-review/SKILL.md`, `skills/explore/references/brief-template.md`, `skills/research/SKILL.md`, `skills-sap/sap-dev/SKILL.md`
- **test:** `python tests/run_tests.py -k test_sap_skill_bilgi`, `python tests/run_tests.py -k test_skill`
- **gerektirir:** —

### 0.5.22-43 · Onay soran komut biçimi çekirdek kuralı (kural)

- **neden:** Kullanıcı ekranda değilken izin soran bir komut işi saatlerce durdurabilir; çekirdek artık geçici çıktıyı silmek yerine üzerine yazmayı, çalışma dizini dışına çıkmamayı ve reddedilen komutu tekrarlamamayı söyler.
- **dosyalar:** `core/00-temel.md`
- **test:** `python tests/run_tests.py -k test_doctor`
- **gerektirir:** —

### 0.5.22-44 · Gün sonu: push etmek main'e girmek değildir (kural)

- **neden:** Gün sonunda dal push'lansa da iş main'e girmemiş olabilir; artık iş listesinde dalın durumu (PR yok / PR açık) yazılır, bitmiş iş için PR akışı önerilir ve incelemesi koşmamış iş main'e alınmaz.
- **dosyalar:** `skills/gun-sonu/SKILL.md`
- **test:** `python tests/run_tests.py -k test_skill`
- **gerektirir:** —

### 0.5.22-45 · Açılış özeti yayın listesini aynı adlı etiketle karıştırmaz (düzeltme)

- **neden:** Klonda origin/main adlı bir etiket varsa açılış özeti güncelleme kalemlerini yanlış kaynaktan okuyabiliyordu; artık uzak dalın tam adı kullanılır.
- **dosyalar:** `scripts/session_brief.py`, `tests/test_session_brief.py`
- **test:** `python tests/run_tests.py -k test_session_brief`
- **gerektirir:** —

### 0.5.22-46 · Ekip hafızasına 10 yeni çalışma dersi, 4 ders güncellendi (yetenek)

- **neden:** Yeni dersler: engellenen silmeyi kullanıcıya komut olarak vermemek, iş parametresini koda gömmemek, kayıt tarihini ölçmek, kurulumdan sonra yeni partiyi sormak, Python ile bayt kipinde düzenlemek, uygulama testini onayla yazmak, yeniden incelemeyi dar tutmak, aralıklı hata avına bütçe koymak, kaynağa işaret önermeden önce aramak, belge incelemesini iki turda yapmak. Kabuk kaçışı, deploy kapsamı, kararları önce toplama ve yeniden sınıflandırma derslerine yeni vakalar eklendi.
- **dosyalar:** `memory/MEMORY.md`, `memory/feedback_engellenen-silmeyi-komut-olarak-verme.md`, `memory/feedback_is-parametresini-koda-gomme.md`, `memory/feedback_kayit-tarihini-olc.md`, `memory/feedback_kurulumdan-sonra-yeni-parti-sorulur.md`, `memory/feedback_python-yerinde-duzenleme-bayt-kipi.md`, `memory/feedback_uygulama-testi-onayla-yazilir.md`, `memory/feedback_yeniden-inceleme-dar-kapsam.md`, `memory/feedback_aralikli-hata-avina-butce.md`, `memory/feedback_isaret-onermeden-once-prior-art.md`, `memory/feedback_belge-incelemesi-iki-tur.md`, `memory/feedback_bash-heredoc-turkce-kacis.md`, `memory/feedback_deploy-kullanici-testi-sonrasi.md`, `memory/feedback_kararlari-once-topla.md`, `memory/feedback_kendi-isini-yeniden-siniflandirip-kural-disina-cikma.md`
- **test:** `python tests/run_tests.py -k test_recall`
- **gerektirir:** —

### 0.5.22-47 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Her yayında üretilen kayıt dosyaları: değişiklik günlüğü, bu katalog, yayının CI sonucu ve README'nin sürüm satırı.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.21 — 2026-10-28

### ★ 0.5.21-01 · Metot bloğu sınırı tek yerden bulunur: sınır belirsizse metot include'una yazılmaz · `adt_get_method` tek satırlık metodu da okur (düzeltme)

- **neden:** Aktivasyon geri dönüşünde sınıfın metot include'larına yazılırken metodun bitişi satır başındaki `ENDMETHOD` ile aranıyordu. Tek satırlık metot (`METHOD a. … ENDMETHOD.`), satır ortasındaki `ENDMETHOD.` ya da çok satırlı metin şablonu içinde satır başına gelen `ENDMETHOD` yanlış bloğu seçtirip komşu metodun gövdesini yanlış include'a yazdırabiliyordu. Artık okuma (`adt_get_method`) ve yazma yolu aynı modülü kullanır: bitiş, `METHOD`'dan sonraki ilk `METHOD`/`ENDMETHOD` deyimidir (satırın neresinde olursa); yorum satırları, tırnak/şablon içleri ve `method = …` gibi tanımlayıcılar bitiş sayılmaz. Sınır belirlenemiyorsa (araya başka `METHOD` giriyorsa ya da `ENDMETHOD.`'dan sonra aynı satırda `ENDCLASS.` gibi bir deyim varsa) ya da blok kapanmıyorsa kilit alınmaz ve PUT yapılmaz; AMDP bloğu bu yolla yazılmaz. `adt_get_method` hata kodları aynıdır; tek satırlık metot ve satır ortasındaki `ENDMETHOD.` artık `found:true` döner (önceden `belirsiz`). `ENDMETHOD. ENDCLASS.` satırında biten metot ise `belirsiz` döner (gövde dönmez). Gerçek bir sistemde 6 sınıfın 85 metodu eski ve yeni kodla okundu: başlangıç, bitiş ve gövde 85'inde de birebir aynı. Kritik işaretli, çünkü yanlış include'a yazılan gövde sessiz kaynak bozulmasıdır.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/abap_metot_blok.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/diag.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/tests/test_abap_metot_blok.py`, `skills-sap/sap-adt-foundation/tests/test_checkrun_sozdizimi.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_abap_metot_blok`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_checkrun_sozdizimi`
- **gerektirir:** —

### ★ 0.5.21-02 · Yaratma çağrısında 500 hatası yeniden gönderilmez · son denemenin SAP yanıtı kaybolmaz · hata gövdesi gizlenip kısaltılarak log'a yazılır (düzeltme)

- **neden:** Beş yaratma çağrısının kendi yeniden deneme döngüsü HTTP 500'de de isteği üç kez gönderiyor ve son denemeden sonra da bekleyip SAP'nin yanıt gövdesini kaybediyordu; teşhis yalnız "başarısız" olarak kalıyordu. Artık 500 yeniden denenmez (502/503/504, 408 ve CSRF yenilemesi eskisi gibi), son denemeden sonra beklenmez ve son yanıt gövdesiyle döner. Obje yaratma hatasında SAP'nin hata gövdesi log'a eklenir: önce bağlantı adı, parola ve bilinen sırlar gizlenir, sonra gövde de SAP'nin sebep metni de 500 karaktere kısaltılır ("KESİLDİ" notuyla); gizleme modülü yüklenemezse gövde hiç yazılmaz. Transport yaratma bu eke dahil değildir. Hata özetindeki HTTP durum kodları yalnız aracın kendi satırından okunur; SAP gövdesindeki `[404]` gibi metin durum kodu sayılmaz. Kritik işaretli, çünkü yan etkili bir isteğin tekrarı geri alınamaz.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/tests/test_yan_etkili_tekrar.py`, `skills-sap/sap-adt-foundation/tests/test_msgclass_domain.py`, `skills-sap/sap-adt-foundation/tests/test_ddic_textpool.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-cds-ddic/references/cds.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_yan_etkili_tekrar`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_msgclass_domain`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_ddic_textpool`
- **gerektirir:** —

### 0.5.21-03 · PDF sayfa numarası: ölçüm sayfanın stilinden etkilenmez · altbilgi kendi sayfasında ölçülür · eski PDF kaldığında uyarı (düzeltme)

- **neden:** `html_to_pdf.js --sayfa-no` altbilgi yüksekliğini sayfanın kendi CSS'iyle ölçüyordu; belge stili (yazı tipi, kenar boşluğu) ölçümü değiştirip numarayı içerikle çakıştırabiliyordu. Ölçüm artık yalıtılmış bir gölge kökte, altbilgi ayrı bir A4 sayfasında yapılır. Dönüştürme yazmadan biterse (işlem durduruldu, tarayıcı başlatılamadı ya da hata) ve hedefte önceki bir PDF duruyorsa, o dosyanın bu çalıştırmada üretilmediği uyarısı basılır. Girdi dosyası bulunamadığında uyarı basılmaz.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/scripts/html_to_pdf.js`, `skills-sap/sap-fs-ts-docs/references/pdf-with-screenshots.md`, `skills-sap/sap-fs-ts-docs/tests/test_node_scripts.py`
- **test:** `python skills-sap/sap-fs-ts-docs/tests/run_tests.py -k test_node_scripts`
- **gerektirir:** —

### 0.5.21-04 · Bilgi notları: `$TMP`'de hangi aracın transport istediği · CDS T7 kapsamı · SALV de released değil (kural)

- **neden:** ① Bilinen hatalar G-1 artık araca göre yazılır: `$TMP` paketinde kabuk, domain, veri elemanı ve tablo tipi yaratma transportsuz geçer; yapı/tablo yaratma ve kilitli kaynak yazma adımları transport ister. Önceki cümle bunun tersini söylüyordu. ② CDS: T7'deki "çalışır" yalnız view entity'de ölçüldü; yeni T7-b — DDIC tabanlı view'da (`define view` + `sqlViewName`) `CASE WHEN` koşulunda aritmetik geçmez, fark alt katmanda düz alan olarak üretilir. ③ Kodlama kalıpları: SALV de released değildir (`CL_SALV_TABLE` / `CL_SALV_TREE` için released kaydı yok, canlı ölçüldü) ⇒ GRID → SALV geçişi clean core kazandırmaz; ALV ağacı satırı buna göre düzeltildi.
- **dosyalar:** `skills-sap/sap-adt-foundation/references/known-errors-adt.md`, `skills-sap/sap-cds-ddic/references/cds.md`, `skills-sap/sap-dev/references/coding-patterns.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_static`
- **gerektirir:** —

### 0.5.21-05 · abaplint sürümü 2.120.89 (düzeltme)

- **neden:** Yazma kapısı ve kod inceleme betiği abaplint `2.120.64` yerine `2.120.89` sürümünü çeker (ikisi aynı sürümde kalmak zorunda; test zorlar). 13 örnek ABAP dosyasında iki sürümün çıktısı sürüm adı dışında birebir aynı. Tüketici makinede yeni sürüm ilk koşuda `npx` ile indirilir; ağ yoksa denetim SKIP verir.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_abaplint.py`, `skills-sap/sap-code-review/scripts/abaplint_run.py`, `skills-sap/sap-code-review/references/abaplint.md`
- **test:** `python -m unittest discover -s skills-sap/sap-code-review/tests -p test_abaplint_run.py`
- **gerektirir:** —

### 0.5.21-06 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Her yayında üretilen kayıt dosyaları: değişiklik günlüğü, bu katalog, yayının CI sonucu ve README'nin sürüm satırı.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.20 — 2026-10-20

### ★ 0.5.20-01 · SAP obje yaratma gövdelerinde XML kaçışı tek yerden yapılır · sorumlu kişi çözülemezse istek hiç gönderilmez (düzeltme)

- **neden:** Obje yaratırken açıklama ya da alan metninde `&`, `<`, `"` gibi karakter geçince ADT'ye giden XML bozulabiliyordu: kaçış yedi ayrı yerde kopyalanmıştı ve bazı obje tiplerinde hiç yoktu. Artık sınıf, program, veri elemanı, yapı/tablo, CDS, tip grubu, fonksiyon grubu/modülü, DDLX, DCL, BDEF, davranış sınıfı, tablo tipi, mesaj sınıfı ve kilit objesi gövdeleri tek bir kaçış modülünden geçer (öznitelik ve eleman metni ayrı). Sorumlu kişi (responsible) bağlantıdan çözülemezse araç ağa hiç çıkmadan hata verir; önceden gövdeye `None` yazılıyordu. Kritik işaretli, çünkü bozuk gövdeyle yaratılan obje SAP'de yanlış metinle kalabilir.
- **dosyalar:** `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/ddic_ttyp.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/xml_kacis.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/description.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/msgclass.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/shells.py`, `skills-sap/sap-adt-foundation/tests/test_xml_kacis.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_xml_kacis`
- **gerektirir:** —

### ★ 0.5.20-02 · `adt_syntax_check` artık salt-okur (aktive etmeden sözdizimi kontrolü) · yeni `adt_get_method` · kilit bildirimi · yan etkili istekler 5xx'te yeniden gönderilmez (düzeltme)

- **neden:** ① `adt_syntax_check` önceden objeyi aktive ederek ölçüyordu, bu yüzden adına rağmen yazma aracıydı. Artık yalnız salt-okur kontrol çağrısını (checkrun, inaktif sürüm) kullanır ve okuma sınıfındadır; araç sayısı 44 (29 okuma · 15 yazma). İnaktif sürümü olmayan tabloda sonuç `notProcessed` döner ve araç bunu ÖLÇÜLEMEDİ der; sınıfta aktif sürüm denetlenir (canlı ölçüldü). Push öncesi ön kontrol eski yolunu kullanmaya devam eder. ② Yeni okuma aracı `adt_get_method`: sınıf kaynağından tek metodun bloğunu döner; blok sınırı belirsizse (tek satırlık metot, aynı satırda zincirlenmiş `ENDMETHOD.`) komşu metodu döndürmek yerine `found:null` verir. ③ Kilit çakışmasında kimin kilitlediği bildirilir. ④ Genel HTTP katmanı yan etkili istekleri (yaratma, PUT, aktivasyon, silme, kilit, transport kaydı, ATC/ABAP Unit koşusu) 5xx'te artık yeniden göndermez; okuma istekleri eskisi gibi yeniden denenir. Bilinen sınır: uygulama katmanındaki üç döngü (kaynak yazma, silme, bir yaratma yolu) hâlâ tekrar edebilir — canlı ölçüm bekliyor. Kritik işaretli, çünkü iki kez giden yan etkili istek geri alınamaz.
- **dosyalar:** `docs/sap-api-policy.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sap-adt-foundation/references/foundation-query.md`, `skills-sap/sap-adt-foundation/references/known-errors-adt.md`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/__init__.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/diag.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/query.py`, `skills-sap/sap-adt-foundation/tests/fixtures/checkrun_sozdizimi/cds_hatali_inactive.resp.xml`, `skills-sap/sap-adt-foundation/tests/fixtures/checkrun_sozdizimi/cls_hatali_active.resp.xml`, `skills-sap/sap-adt-foundation/tests/fixtures/checkrun_sozdizimi/cls_hatali_inactive.req.xml`, `skills-sap/sap-adt-foundation/tests/fixtures/checkrun_sozdizimi/cls_hatali_inactive.resp.xml`, `skills-sap/sap-adt-foundation/tests/fixtures/checkrun_sozdizimi/cls_temiz_inactive.resp.xml`, `skills-sap/sap-adt-foundation/tests/fixtures/checkrun_sozdizimi/fm_hatali_inactive.resp.xml`, `skills-sap/sap-adt-foundation/tests/fixtures/checkrun_sozdizimi/tab_hatali_inactive.resp.xml`, `skills-sap/sap-adt-foundation/tests/fixtures/checkrun_sozdizimi/tab_temiz_inactive.resp.xml`, `skills-sap/sap-adt-foundation/tests/test_checkrun_sozdizimi.py`, `skills-sap/sap-adt-foundation/tests/test_classrun_tek_post.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`, `skills-sap/sap-adt-foundation/tests/test_kilit_bildirimi.py`, `skills-sap/sap-adt-foundation/tests/test_static.py`, `skills-sap/sap-adt-foundation/tests/test_verdict_activation.py`, `skills-sap/sap-adt-foundation/tests/test_yan_etkili_tekrar.py`, `skills-sap/sap-cds-ddic/SKILL.md`, `skills-sap/sap-classic-abap/SKILL.md`, `skills-sap/sap-code-review/SKILL.md`, `skills-sap/sap-code-review/references/quality-scorecard.md`, `skills-sap/sap-code-review/references/reviewer-brief.md`, `skills-sap/sap-code-review/scripts/quality_scorecard.py`, `skills-sap/sap-code-review/tests/test_quality_scorecard.py`, `skills-sap/sap-dev/references/role-briefs.md`, `skills-sap/sap-fs-ts-docs/references/live-confirmation-tour.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_checkrun_sozdizimi`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_yan_etkili_tekrar`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_kilit_bildirimi`, `python -m unittest discover -s skills-sap/sap-code-review/tests`
- **gerektirir:** —

### 0.5.20-03 · İnceleme kontrol listelerinin madde kimlikleri kaynak metodolojiyle hizalandı · aXet'e özgü maddeler `AX-` önekli (kural)

- **neden:** ABAP, CDS/DDIC, OData, clean core, UI5 ve doküman kontrol listelerinde aynı madde numarası iki ayrı anlam taşıyabiliyordu. Artık ortak ailelerde (BE/FE/OD/CC/DOC/C/UI …) numara kaynak metodolojiyle birebir aynıdır; aXet'e özgü maddeler `AX-` önekiyle ayrılır. Eski inceleme raporlarında geçen numaralar değişmiş olabilir; yeni raporlar yeni kimlikleri kullanır. FS analiz günlüğü denetçisi `AX-DOC-*` kimliklerini de yakalar. Kimliklerin tekil ve kayıtlı olduğunu yeni bir test korur.
- **dosyalar:** `memory/feedback_inceleme-bulgusu-kontrol-listesine.md`, `memory/feedback_ui5-elle-kurulan-istek-sap-client.md`, `memory/feedback_ui5-sayfadan-ayrilirken-senkron-xhr.md`, `skills-sap/sap-cds-ddic/references/cds.md`, `skills-sap/sap-cds-ddic/references/checklists.md`, `skills-sap/sap-classic-abap/references/checklists.md`, `skills-sap/sap-classic-abap/references/forms-f1-help.md`, `skills-sap/sap-code-review/SKILL.md`, `skills-sap/sap-code-review/references/checklist-abap.md`, `skills-sap/sap-code-review/references/checklist-cds-ddic.md`, `skills-sap/sap-code-review/references/checklist-clean-core.md`, `skills-sap/sap-code-review/references/checklist-common.md`, `skills-sap/sap-code-review/references/checklist-odata-backend.md`, `skills-sap/sap-code-review/references/clean-core.md`, `skills-sap/sap-code-review/references/validator-map.md`, `skills-sap/sap-code-review/tests/test_checklists.py`, `skills-sap/sap-dev/references/coding-patterns.md`, `skills-sap/sap-fs-ts-docs/SKILL.md`, `skills-sap/sap-fs-ts-docs/references/doc-checklist.md`, `skills-sap/sap-fs-ts-docs/references/fs-authoring.md`, `skills-sap/sap-fs-ts-docs/references/kd-authoring.md`, `skills-sap/sap-fs-ts-docs/references/traceability.md`, `skills-sap/sap-fs-ts-docs/scripts/check_fs_no_analysis_log.py`, `skills-sap/sap-fs-ts-docs/tests/test_fs_no_analysis_log.py`, `skills-sap/sap-rap/references/draft-and-locks.md`, `skills-sap/sap-ui5-fiori/references/checklists.md`, `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`, `skills-sap/sap-ui5-fiori/references/known-errors-ui5.md`, `tests/test_kimlik_hizasi.py`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`
- **test:** `python tests/run_tests.py -k test_kimlik_hizasi`, `python skills-sap/sap-fs-ts-docs/tests/run_tests.py -k test_fs_no_analysis_log`, `python -m unittest discover -s skills-sap/sap-code-review/tests`
- **gerektirir:** —

### 0.5.20-04 · Yeni skill `diagnosing-bugs` (kök neden döngüsü) · Clean ABAP ve Clean Core referansları, ECC→S/4 yeniden yazım ve toplu karar kuyruğu reçeteleri · FS özet ve entegrasyon sayfası şablonları (yetenek)

- **neden:** Sebebi bilinmeyen hata, dump, yanlış veri ya da yavaşlamada `%diagnosing-bugs` önce yeniden üretilebilir bir geri bildirim döngüsü kurar, 3-5 çürütülebilir hipotezi sırayla dener ve düzeltmeyi kusurun yaşadığı birimde yapar; `sap-dev` yönlendiricisi ve `sap-intake-triage` bu ayrımı gösterir. `sap-dev`'e Clean ABAP kuralları, ECC→S/4 yeniden yazım reçetesi ve toplu karar kuyruğu; `sap-code-review`'a ATC düzeltme desenleri ve clean core seviye notları; `sap-fs-ts-docs`'a FS özet ve entegrasyon sayfası şablonları eklendi. Salt-okunur listede `CL_SALV_TABLE`, düzenlenebilir ya da olay gerektiren ekranda GRID kuralı senaryoya göre yazıldı. abaplint sürüm sabiti 2.120.38 → 2.120.64: tüketicide ilk koşuda `npx` yeni sürümü bir kez indirir, ağ yoksa abaplint kontrolü SKIP olur (diğer kontroller etkilenmez). Yeni lisans kayıtları `THIRD_PARTY_NOTICES.md`'de.
- **dosyalar:** `THIRD_PARTY_NOTICES.md`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/check_abaplint.py`, `skills-sap/sap-code-review/SKILL.md`, `skills-sap/sap-code-review/references/abaplint.md`, `skills-sap/sap-code-review/references/atc-fix-patterns.md`, `skills-sap/sap-code-review/references/clean-core.md`, `skills-sap/sap-code-review/scripts/abaplint_run.py`, `skills-sap/sap-code-review/scripts/released_successors.py`, `skills-sap/sap-code-review/tests/test_released_successors.py`, `skills-sap/sap-dev/SKILL.md`, `skills-sap/sap-dev/references/batch-judgment-queue.md`, `skills-sap/sap-dev/references/clean-abap.md`, `skills-sap/sap-dev/references/ecc-to-s4-rewrite.md`, `skills-sap/sap-fs-ts-docs/SKILL.md`, `skills-sap/sap-fs-ts-docs/templates/FS-summary-template.md`, `skills-sap/sap-fs-ts-docs/templates/integration-sheet-template.md`, `skills-sap/sap-fs-ts-docs/tests/test_build_verify.py`, `skills-sap/sap-fs-ts-docs/tests/test_skill_structure.py`, `skills-sap/sap-intake-triage/SKILL.md`, `skills/diagnosing-bugs/SKILL.md`, `skills/diagnosing-bugs/references/dongu-adaylari.md`, `skills-sap/sap-dev/references/coding-patterns.md`
- **test:** `python -m unittest discover -s skills-sap/sap-code-review/tests`, `python skills-sap/sap-fs-ts-docs/tests/run_tests.py -k test_skill_structure`
- **gerektirir:** —

### 0.5.20-05 · Belge PDF'lerinde sayfa numarası (`--sayfa-no`) ve başlıklardan yer imi (`--yer-imi`) (yetenek)

- **neden:** `build_doc_pdf` ve `build_kd_pdf` iki yeni isteğe bağlı bayrak alır: `--sayfa-no` her sayfanın altına numara basar, `--yer-imi` belge başlıklarından PDF yer imi (outline) üretir. Altbilgi için sayfa alt boşluğu ölçülür; boşluk yetmiyorsa ya da ölçülemiyorsa araç DURDU der ve önceki PDF'i silmez. Bayraksız kullanım değişmedi (FS/KD/TS şablonlarında sayfa sayısı ve metin birebir aynı). `build_doc_pdf` artık başarılı dönüşte de tarayıcının uyarılarını gösterir.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/references/pdf-with-screenshots.md`, `skills-sap/sap-fs-ts-docs/scripts/build_doc_pdf.py`, `skills-sap/sap-fs-ts-docs/scripts/build_kd_pdf.py`, `skills-sap/sap-fs-ts-docs/scripts/html_to_pdf.js`, `skills-sap/sap-fs-ts-docs/tests/test_build_verify.py`, `skills-sap/sap-fs-ts-docs/tests/test_kd_build.py`, `skills-sap/sap-fs-ts-docs/tests/test_node_scripts.py`
- **test:** `python skills-sap/sap-fs-ts-docs/tests/run_tests.py -k test_node_scripts`, `python skills-sap/sap-fs-ts-docs/tests/run_tests.py -k test_build_verify`
- **gerektirir:** —

### 0.5.20-06 · Yayın sızıntı taraması testleri genişledi (düzeltme)

- **neden:** Yalnız test dosyası değişir; tüketicinin kullandığı bir akışı etkilemez. Yayın hazırlığının depo taraması yayına giren yollarda iç ad sınıflarını engelleyici sayar, yapısal kimlik izlerini (bulut host adı, transport numarası) içeriğini basmadan uyarır ve JSON dosyalarının çözülmüş değerlerini de tarar; bu testler o davranışı korur.
- **dosyalar:** `tests/test_yayin_hazirla.py`
- **test:** `python tests/run_tests.py -k test_yayin_hazirla`
- **gerektirir:** —

### 0.5.20-07 · Çekirdek `AXET-CORE-0.10.0`: yeniden denemeden önce ara, Türkçe harf varyantı, ölçümlü kapanış, dosyaları adıyla ekle · doctor bulgu sınıfları · güncelleme raporunda ATLANDI ≠ ÖLÇÜLEMEDİ (kural)

- **neden:** Çekirdek kurallarına dört satır girdi: başarısız bir işlemi aynı amaçla yeniden denemeden önce ara; Türkçe karakterli aramada harf varyantını iki yönde dene (ASCII desen ↔ Türkçe metin sahte sıfır verir); iş yaparak kapanan maddenin kapanış kaydı bir ölçüm satırıdır; commit'e dosyaları adıyla ekle. Oturum açılış kimliği `AXET-CORE-0.10.0` olur. Kural yazım standardı `%write-skill`'e özetlendi. doctor FAIL/WARN satırları üç sınıfa ayrıldı (ONAR · KULLANICI · ŞABLON HATASI; tek açıklama `docs/onboarding.md` §5) ve skill'leri koşacak Python yorumlayıcısını yoklayan yeni bir WARN satırı geldi. `%guncelle` raporunda koşul gereği atlanan bütünlük adımı artık ÖLÇÜLEMEDİ diye görünmez.
- **dosyalar:** `GUNCELLE.md`, `core/00-temel.md`, `docs/onboarding.md`, `scripts/doctor.py`, `scripts/guncelle.py`, `skills/guncelle/SKILL.md`, `skills/hata-bildir/SKILL.md`, `skills/onboard/SKILL.md`, `skills/remember/SKILL.md`, `skills/write-skill/SKILL.md`, `tests/test_doctor.py`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k test_doctor`, `python tests/run_tests.py -k test_guncelle`
- **gerektirir:** —

### 0.5.20-08 · SAP bağlantı rehberi `conn/README.md` → `docs/sap-baglanti.md`; `conn/` artık yalnız git'e girmeyen bağlantı dosyasını taşır (düzeltme)

- **neden:** Proje şablonunda bağlantı rehberi gizli bağlantı dosyasıyla aynı klasördeydi ve `.gitignore`'da istisna gerektiriyordu; rehberin commit'i kullanıcıya düşüyordu. Rehber `docs/sap-baglanti.md`'ye taşındı, `.gitignore` istisnası kalktı. Mevcut projede `%guncelle-proje` yeni rehberi getirir ve eski `conn/README.md` silmesini yalnız o dosya için sahneler (commit atmaz); dosya git'te hiç izlenmiyorsa git işi önermez; `geri-al` sahnelemeyi de geri alır. doctor'un yorumlayıcı yoklaması 30 → 10 sn.
- **dosyalar:** `README.md`, `docs/onboarding.md`, `guncelle/kartlar/V6.md`, `scripts/guncelle_proje.py`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills/guncelle-proje/SKILL.md`, `templates/project-sap/conn/README.md`, `templates/project-sap/docs/sap-baglanti.md`, `templates/project/.gitignore`, `tests/test_guncelle_proje.py`, `tests/test_new_project.py`, `tests/test_proje_tamamla.py`, `scripts/doctor.py`, `tests/test_doctor.py`
- **test:** `python tests/run_tests.py -k test_guncelle_proje`, `python tests/run_tests.py -k test_guncelle_kartlar`, `python tests/run_tests.py -k test_new_project`
- **gerektirir:** —

### 0.5.20-09 · Yeni inceleme maddeleri (ABAP BE-82..88, UI5 FE-44/50..52, doküman DOC-FS/TS/CR) · inceleme brifinde kanıt tipi, kapsama tablosu ve "sistemde kalan doğrulamalar" (kural)

- **neden:** Kontrol listeleri kaynak metodolojiyle hizalandı: ABAP'ta BE-82..88 (BE-82 DOĞRULANMADI şerhli) ve yeniden yazılan BE-10b/76/80, UI5'te FE-44 ve FE-50..52 (TR yerel ayarda sayı, boş Decimal, metin → token), doküman listesinde DOC-FS-08, DOC-TS-06..08, DOC-CR-04..06. İnceleme brifi her bulgunun kanıt tipini (canlı · kaynak · doküman) ister: yalnız dokümana dayanan davranış iddiası en fazla WARNING olur ve "sistemde kalan doğrulamalar" bölümüne girer; liste yürüyüşü kapsama tablosuna dönüştü. `cleancore_policy` boşsa clean core bulgusu WARNING yazılır ve politika sorulur. Rol brifleri araç listesini CLI ile hizalı gösterir.
- **dosyalar:** `skills-sap/sap-classic-abap/SKILL.md`, `skills-sap/sap-code-review/references/checklist-abap.md`, `skills-sap/sap-code-review/references/validator-map.md`, `skills-sap/sap-dev/references/coding-patterns.md`, `skills-sap/sap-fs-ts-docs/references/doc-checklist.md`, `skills-sap/sap-ui5-fiori/references/checklists.md`, `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`, `skills-sap/sap-code-review/references/reviewer-brief.md`, `skills-sap/sap-dev/references/role-briefs.md`, `skills/code-review/SKILL.md`, `tests/test_sap_skill_bilgi.py`, `skills-sap/sap-code-review/references/checklist-clean-core.md`, `skills-sap/sap-code-review/references/clean-core.md`
- **test:** `python tests/run_tests.py -k test_sap_skill_bilgi`, `python -m unittest discover -s skills-sap/sap-code-review/tests`
- **gerektirir:** —

### 0.5.20-10 · 33 yeni ders skill referanslarına işlendi · SD modül referansı (tablo, işlem kodu, BAPI, SPRO, LO-VC) · kullanım kılavuzu önceki KD'nin git geçmişine bakar (kural)

- **neden:** Kaynak metodolojinin 42 yeni dersi tek tek değerlendirildi: 33'ü ilgili skill referanslarına satır olarak girdi (ADT, klasik ABAP ve UI5 bilinen hataları, ATC düzeltme desenleri, CDS etiketi, ambalaj talimatı, ALV, liste/grid, filtre-arama, çalışma zamanı doğrulaması, uygulama iskeleti, PDF ekran görüntüsü, mock ortam, görsel kontrol), dört disiplin dersi ekip hafızasına eklendi. `sap-intake-triage` modül paketine SD referans klasörü geldi (tablolar, işlem kodları, BAPI, geliştirme noktaları, SPRO, iş akışları, LO-VC belge konfigürasyonu, karakteristik hızlı giriş). `sap-ui5-user-guide` yeni KD yazmadan önce önceki KD'nin git geçmişine bakar (tuzak T28).
- **dosyalar:** `memory/MEMORY.md`, `memory/feedback_git-stash-u-yarim-kalabilir.md`, `memory/feedback_is-kurali-sessizce-gomulmez.md`, `memory/feedback_paralel-oturum-ayni-calisma-agaci.md`, `memory/feedback_verilmis-karar-yeniden-sorulmaz.md`, `memory/feedback_yerel-suit-ci-ikizi-degil.md`, `skills-sap/sap-adt-foundation/references/known-errors-adt.md`, `skills-sap/sap-cds-ddic/references/cds.md`, `skills-sap/sap-cds-ddic/references/packing-instruction.md`, `skills-sap/sap-classic-abap/references/alv-report.md`, `skills-sap/sap-classic-abap/references/classes.md`, `skills-sap/sap-classic-abap/references/known-errors-classic.md`, `skills-sap/sap-code-review/references/atc-fix-patterns.md`, `skills-sap/sap-fs-ts-docs/references/pdf-with-screenshots.md`, `skills-sap/sap-intake-triage/SKILL.md`, `skills-sap/sap-intake-triage/references/modules/README.md`, `skills-sap/sap-intake-triage/references/modules/referans/README.md`, `skills-sap/sap-intake-triage/references/modules/referans/sd/bapi.md`, `skills-sap/sap-intake-triage/references/modules/referans/sd/enhancements.md`, `skills-sap/sap-intake-triage/references/modules/referans/sd/karakteristik-hizli-giris.md`, `skills-sap/sap-intake-triage/references/modules/referans/sd/lovc-belge-konfigurasyonu.md`, `skills-sap/sap-intake-triage/references/modules/referans/sd/spro.md`, `skills-sap/sap-intake-triage/references/modules/referans/sd/tables.md`, `skills-sap/sap-intake-triage/references/modules/referans/sd/tcodes.md`, `skills-sap/sap-intake-triage/references/modules/referans/sd/workflows.md`, `skills-sap/sap-intake-triage/references/modules/sd.md`, `skills-sap/sap-odata-backend/references/filter-search.md`, `skills-sap/sap-ui5-fiori/references/app-skeleton.md`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-fiori/references/known-errors-ui5.md`, `skills-sap/sap-ui5-fiori/references/list-grid-alv.md`, `skills-sap/sap-ui5-fiori/references/runtime-verification.md`, `skills-sap/sap-ui5-user-guide/SKILL.md`, `skills-sap/sap-ui5-user-guide/references/akis.md`, `skills-sap/sap-ui5-user-guide/references/gorsel-kontrol.md`, `skills-sap/sap-ui5-user-guide/references/mock-ortam.md`, `skills-sap/sap-ui5-user-guide/references/tuzaklar.md`, `skills-sap/sap-ui5-user-guide/tests/test_skill_structure.py`
- **test:** `python skills-sap/sap-ui5-user-guide/tests/run_tests.py -k test_skill_structure`
- **gerektirir:** —

### 0.5.20-11 · Yayın kataloğu, README sürüm satırı ve CI kaydı · README ve kurulum rehberinin skill listelerine `%diagnosing-bugs` (düzeltme)

- **neden:** Her yayında üretilen kayıt dosyaları: değişiklik günlüğü, bu katalog, yayının CI sonucu ve README'nin sürüm satırı. README "Günlük kullanım" ve `docs/onboarding.md` genel skill listesi yeni `%diagnosing-bugs` skill'ini gösterir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`, `docs/onboarding.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.19 — 2026-10-04

### 0.5.19-01 · Yeni skill `sap-pdf-output`: SFP form objesi olmadan ABAP'ten PDF (XDP şablonu + `CL_FP_ADS_UTIL=>RENDER_PDF`), çok belge → tek PDF, CL_BCS mail eki · XDP denetçisi, bağlama simülasyonlu XDP → ABAP üreticisi, deneme sınıfı + base64 çözücü (yetenek)

- **neden:** Basit bir PDF çıktısı (ör. irsaliye özeti, mail eki) için SFP form + arayüz objesi açmak gerekmiyor: `s4_private` sistemde AI'ın yazdığı XFA 3.3 XDP şablonu ve XML veri `CL_FP_ADS_UTIL=>RENDER_PDF` ile doğrudan PDF'e çevrilir. Skill adım adım reçeteyi (şablon, veri, render, çok belgeyi tek PDF'te birleştirme, CL_BCS ile mail eki), ADS'nin sessizce bozduğu noktaları denetleyen bir kontrol listesini (sütun toplamı kapsayıcıdan 1 mm dar, büyük İ, minH + multiLine, Arial + font gömme, `ALPHA=OUT` sondaki boşluk …) ve SAP'ye bağlanmayan üç script'i getirir: `xdp_denetle.py` (şablon denetçisi), `xdp_abap_uret.py` (veri bağlarını simüle eder, şablonu ve veriyi ABAP metotlarına gömer, `--check` ile bayatlığı ölçer), `pdf_coz.py` (deneme sınıfının konsola bastığı base64'ü PDF'e çevirir; `pypdf` kuruluysa sayfa sayısını kıyaslar). Deneme sınıfı şablonunda mail varsayılan KAPALIDIR. SFP form, NAST/çıktı yönetimi ve yasal çıktılar `sap-classic-abap`'ta kalır. `sap-dev` yönlendiricisi ve SAP skill listesi yeni skill'i gösterir; README'ye isteğe bağlı `pypdf` satırı eklendi.
- **dosyalar:** `skills-sap/sap-pdf-output/SKILL.md`, `skills-sap/sap-pdf-output/references/kontrol-listesi.md`, `skills-sap/sap-pdf-output/references/mail-eki.md`, `skills-sap/sap-pdf-output/references/recete.md`, `skills-sap/sap-pdf-output/scripts/_xdp_ortak.py`, `skills-sap/sap-pdf-output/scripts/pdf_coz.py`, `skills-sap/sap-pdf-output/scripts/xdp_abap_uret.py`, `skills-sap/sap-pdf-output/scripts/xdp_denetle.py`, `skills-sap/sap-pdf-output/templates/cok-belge-veri.xml`, `skills-sap/sap-pdf-output/templates/cok-belge.xdp`, `skills-sap/sap-pdf-output/templates/deneme-classrun.clas.abap`, `skills-sap/sap-pdf-output/templates/tek-belge-veri.xml`, `skills-sap/sap-pdf-output/templates/tek-belge.xdp`, `skills-sap/sap-pdf-output/tests/_common.py`, `skills-sap/sap-pdf-output/tests/run_tests.py`, `skills-sap/sap-pdf-output/tests/test_pdf_coz.py`, `skills-sap/sap-pdf-output/tests/test_skill_structure.py`, `skills-sap/sap-pdf-output/tests/test_xdp_abap_uret.py`, `skills-sap/sap-pdf-output/tests/test_xdp_denetle.py`, `.github/workflows/testler.yml`, `guncelle/harita.json`, `skills-sap/README.md`, `skills-sap/sap-dev/SKILL.md`, `tests/test_run_tests_cli.py`
- **test:** `python skills-sap/sap-pdf-output/tests/run_tests.py`, `python tests/run_tests.py -k test_run_tests_cli`
- **gerektirir:** —

### ★ 0.5.19-02 · `adt_classrun` yan etkili koşuyu artık iki kez göndermez — 500/502/503/504 ve zaman aşımında tek POST, sonuçta "işlenmiş olabilir" işareti (düzeltme)

- **neden:** Mail gönderen ya da veri yazan bir deneme sınıfı `adt_classrun` ile koşturulunca istek iki katmanda tekrarlanıyordu: 500'de araç kendisi ikinci kez POST atıyordu, 502/503/504'te ve okuma zaman aşımında HTTP katmanı isteği 4 kez gönderiyordu. Sonuç: aynı mail 2-4 kez gidebiliyordu (yerel sahte sunucuya karşı ölçüldü). Artık classrun istekleri tekrarsız bir bağlantıdan gider: yalnız bağlantı hiç kurulamadıysa yeniden denenir (istek sunucuya ulaşmamıştır). Oturumun eski sınıf yüklemesini gördüğü bilinen durumda (200 + `does not implement if_oo_adt_classrun~main`) oturum sıfırlanıp bir kez daha denenir; bu yanıtta sınıf hiç koşmamıştır. Sınıfın kendi çıktısında "does not implement" geçmesi artık tekrar tetiklemez. Belirsiz sonuçta yanıt `islenmis_olabilir: true` taşır ve yeniden koşmadan önce yan etkiyi (ör. SOST) kontrol etmeni söyler (bilinen hata K-28). Kritik işaretli, çünkü tekrar gönderilen mail geri alınamaz. Diğer ADT çağrılarının (aktivasyon, push …) tekrar davranışı değişmedi.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/hints.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/references/known-errors-adt.md`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/tests/test_classrun_tek_post.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_classrun_tek_post`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_hints_labels`
- **gerektirir:** —

### 0.5.19-03 · Skill dosyalarını okumak artık klasör başına onay sormaz (`skill` izin alanı) · kullanıcının kendi ask/deny kararı korunur (düzeltme)

- **neden:** aXet oturum onayını skill adına değil dosyanın klasörüne bağlıyordu: aynı skill'in `SKILL.md`'si, `references/` ve `templates/` dosyaları ayrı ayrı soruldu (bir KD turunda 4 soru, ~3,5 dk bekleme). İzin şablonu artık skill dosyalarının OKUNMASINA izin verir (`skill: {"*": "allow"}`); yazma eskisi gibi `edit` kurallarından geçer (lab'da ölçüldü). `skill` alanında kendin `ask` ya da `deny` kararı verdiysen kurulum onu ezmez ve kaldırmada silmez, yalnız UYARI basar; doctor bunu bilgi satırı olarak gösterir. Güncellemeden sonra `python scripts/install.py` yeniden çalıştırılır ve aXet kapatılıp açılır. aXet'in ekranlı oturumunda sorunun kalktığı henüz ölçülmedi (ilk oturumda doğrulanacak).
- **dosyalar:** `config/permissions.json`, `scripts/install.py`, `scripts/doctor.py`, `docs/izin-kurallari.md`, `tests/test_install.py`, `tests/test_doctor.py`
- **test:** `python tests/run_tests.py -k SkillOkumaIzniTest`, `python tests/run_tests.py -k SikilastirilmisAllowDoctorTest`
- **gerektirir:** —

### 0.5.19-04 · KD turu kuralları: koddan açılan onay pencereleri envantere girer (T27), şekil numaraları belge sırasında, görsel kontrolde mesaj başına tek görüntü (kural)

- **neden:** Son KD turunda üç kusur ölçüldü. ① Koddan açılan `MessageBox`/`Dialog` pencereleri (ör. "varyantın üzerine yaz" onayı) view/fragment'te görünmediği için keşif envanterine girmedi ve kılavuzda eksik kaldı. Artık keşif adımı kodu da `MessageBox\.` / `new Dialog\(` ile tarar (yeni tuzak T27, DOC-KD-03). ② Şekil numaraları belge sırasında değil kare çekim sırasında akıyordu (1…8, 11, 12, 9, 10). Eşleme ve kontrol listesi artık belge sırasını şart koşar. ③ Aynı mesajda iki görsel açılması bir oturumu kullanılamaz hâle getirdi (motor hatası, bildirildi). Görsel kontrol yöntemi mesaj başına tek görüntü ister.
- **dosyalar:** `skills-sap/sap-ui5-user-guide/SKILL.md`, `skills-sap/sap-ui5-user-guide/references/akis.md`, `skills-sap/sap-ui5-user-guide/references/gorsel-kontrol.md`, `skills-sap/sap-ui5-user-guide/references/tuzaklar.md`, `skills-sap/sap-fs-ts-docs/references/doc-checklist.md`, `skills-sap/sap-fs-ts-docs/references/kd-authoring.md`, `skills-sap/sap-fs-ts-docs/references/pdf-with-screenshots.md`, `skills-sap/sap-fs-ts-docs/scripts/build_kd_pdf.py`
- **test:** `python skills-sap/sap-ui5-user-guide/tests/run_tests.py -k test_skill_structure`, `python skills-sap/sap-fs-ts-docs/tests/run_tests.py -k test_kd_build`
- **gerektirir:** —

### 0.5.19-05 · ABAP mail ve inceleme kuralları: gönderen politikası, SOST/SOES, CL_BCS konu satırı, RAP'te ayrı LUW · yeni inceleme maddeleri BE-80/BE-81 · yeni projede proje hafızası git'e açık kalır (kural)

- **neden:** `sap-classic-abap` mail rehberi genişledi: gönderen adresi politikası, SOST/SOES ile gönderim kontrolü, uzun konu için `set_message_subject`, PDF ekinin `sap-pdf-output`'a yönlendirilmesi, canlı doğrulama kapsamı ve RAP davranışından mail için ayrı LUW kuralı; formlar rehberine SFP'siz PDF yolu (Yol D) eklendi. Kod incelemesine iki madde girdi: BE-80 (BLOCKER) ve BE-81 (WARNING); validator haritasındaki toplam sayı ölçülerek düzeltildi (89 → 92). Ekip hafızasındaki bir ders düzeltildi. Yeni proje akışına proje hafızasının git'e açık kaldığını kilitleyen bir test eklendi.
- **dosyalar:** `skills-sap/sap-classic-abap/SKILL.md`, `skills-sap/sap-classic-abap/references/email.md`, `skills-sap/sap-classic-abap/references/forms-f1-help.md`, `skills-sap/sap-classic-abap/references/checklists.md`, `skills-sap/sap-code-review/SKILL.md`, `skills-sap/sap-code-review/references/checklist-abap.md`, `skills-sap/sap-code-review/references/validator-map.md`, `memory/MEMORY.md`, `memory/feedback_ortam-normal-hukmu-hata-metnini-oku.md`, `tests/test_new_project.py`
- **test:** `python -m unittest discover -s skills-sap/sap-code-review/tests`, `python tests/run_tests.py -k test_proje_hafizasi_git_e_acik`
- **gerektirir:** —

### 0.5.19-06 · Yayın kataloğu, README sürüm satırı ve CI kaydı · README güncelleme cümlesi düzeltildi (düzeltme)

- **neden:** Her yayında üretilen kayıt dosyaları: değişiklik günlüğü, bu katalog, yayının CI sonucu ve README'nin sürüm satırı. README'nin giriş cümlesi "güncelleme tüm projelere birden yansır" diyordu; projelerdeki şablon kopyaları (`AGENTS.md`, `.githooks` …) ise `%guncelle-proje` ile gelir — cümle düzeltildi.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.18 — 2026-10-04

### ★ 0.5.18-01 · UI5 kullanıcı kılavuzu: mock sunucu tek komutla başlar ve durur (`mock_sunucu.py baslat|durum|durdur|yenile`) · arka planda başlatılan sunucu aXet'i artık kilitlemez · yalnız kendi başlattığı süreçleri kapatır (düzeltme)

- **neden:** KD turunda mock sunucu (`npm run start-mock`) arka planda başlatıldı; aXet sunucuyu durdururken süresiz bekledi ve oturum kilitlendi, port dolu kaldığı için sonraki ölçüm eski sunucuya gitti (T26). `mock_sunucu.py baslat --app <uygulama>` sunucuyu ayrı süreç grubunda başlatır, gerçek adresi sunucunun kendi log'undan okur, uygulama yanıt verene kadar bekler ve `MOCK SUNUCU: HAZIR · <adres> · PID` satırıyla döner — ön planda çağrılır, aXet arka plan işi tutmaz. `durdur` yalnız bu aracın başlattığı ve soyu süreç oluşturma zamanıyla kanıtlanan süreçleri kapatır; portu dinlemek kimlik sayılmaz, başkasının sunucusu kapatılmaz (`--port` dolu ise başlatılmaz). Port boşalmazsa ya da ölçülemezse `durdur` çıkış 1 verir ve "DURDU" demez; zaman aşımında da kayıt tutulur, durum dürüst raporlanır. `kd_ortam.py check` mock başlatma komutunu `KOMUT` satırı olarak hazır basar. Kritik işaretli, çünkü takılma KD akışını kilitliyordu. Belgeler (SKILL adım 2, akış §2/§5, mock-ortam §6, tuzak T16/T26, `sap-fs-ts-docs` PDF ekran görüntüsü A.3) arka planda `start-mock` talimatından arındırıldı.
- **dosyalar:** `skills-sap/sap-ui5-user-guide/scripts/mock_sunucu.py`, `skills-sap/sap-ui5-user-guide/scripts/kd_ortam.py`, `skills-sap/sap-ui5-user-guide/tests/test_mock_sunucu.py`, `skills-sap/sap-ui5-user-guide/tests/test_kd_ortam.py`, `skills-sap/sap-ui5-user-guide/SKILL.md`, `skills-sap/sap-ui5-user-guide/references/akis.md`, `skills-sap/sap-ui5-user-guide/references/mock-ortam.md`, `skills-sap/sap-ui5-user-guide/references/tuzaklar.md`, `skills-sap/sap-fs-ts-docs/references/pdf-with-screenshots.md`
- **test:** `python skills-sap/sap-ui5-user-guide/tests/run_tests.py -k test_mock_sunucu`, `python skills-sap/sap-ui5-user-guide/tests/run_tests.py -k test_kd_ortam`
- **gerektirir:** —

### 0.5.18-02 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Her yayında üretilen kayıt dosyaları: değişiklik günlüğü, bu katalog, yayının CI sonucu ve README'nin sürüm satırı.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.17 — 2026-10-03

### ★ 0.5.17-01 · OData `$metadata`: `--kaydet` ile uygulamanın `metadata.xml`'i SAP yanıtıyla yenilenir · kimlik env → `.conn_adt` → giriş penceresi · yönlendirmede kimlik başka sunucuya gitmez (yetenek)

- **neden:** KD turunda bayat `metadata.xml`'e elle satır eklendi ve kullanıcıdan tarayıcıda kaydetmesi istendi. `fetch_ui_source.py metadata <SERVIS> --kaydet --app <app>` artık tam `$metadata`'yı bayt bayt yazar (yol: `ui5-mock.yaml` → manifest `localUri` → mainService; önce/sonra alan farkı basılır; yanıt EDMX değilse yazmaz, exit 2). Bu salt-okur komutun kimliği sırayla env `FIORI_TOOLS_*`, proje `.conn_adt` (yalnız aynı URL + client; başka sisteme gönderilmez) ve Windows giriş penceresinden gelir; parola çıktıya, komut satırına ya da log'a girmez. `.conn_adt` kolunda sertifika kuralı ADT kanalıyla aynıdır (`ADT_SAP_SSL_VERIFY`). Kritik işaretli, çünkü ortak HTTP yardımcısı da düzeltildi: SAP isteği başka bir sunucuya yönlendirirse `Authorization` artık oraya taşınmaz (önceden `indir`/`drift` dahil taşınıyordu). `indir`/`drift`/`anlik-kur`/deploy kimliği değişmedi (yalnız env). Belgeler (`sap-ui5-fiori` SKILL ve §7.5, foundation-query §5, `sap-rap` service-publish) eski "kullanıcıdan tarayıcıda kaydetmesini iste" talimatından arındırıldı.
- **dosyalar:** `skills-sap/sap-ui5-fiori/scripts/fetch_ui_source.py`, `skills-sap/sap-ui5-fiori/scripts/_bspnet.py`, `skills-sap/sap-ui5-fiori/tests/test_fetch_ui_source.py`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-fiori/SKILL.md`, `skills-sap/sap-adt-foundation/references/foundation-query.md`, `skills-sap/sap-rap/references/service-publish.md`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py -k test_fetch_ui_source`
- **gerektirir:** —

### 0.5.17-02 · KD ekran çekimi: `fill` / `press` / `scroll_reset` adımları, merkezi playwright-core'u kendisi bulur · KD'de yer tutucu kalırsa doğrulama HATA verir (yetenek)

- **neden:** KD turunda seçim alanına düz metin yazılıp "seçildi" sanıldı, tanıtım karesi kaydırılmış konumda çekildi ve çekim betiği merkezi kurulumu bulamadığı için projeye ayrıca `playwright-core` kurmak gerekti. `capture_kd_screens.js` artık `fill`, `press` ve `scroll_reset` adımlarını destekler (dry-run zorunlu alanları denetler); playwright-core'u env > klonun merkezi kurulumu > npm global sırasıyla bulur ve kullandığı kaynağı basar. Ayrıca KD 2 yer tutucuyla teslim edilmişti: `verify_doc_html.py` `[EKRAN GÖRÜNTÜSÜ …]`, `[GÖRSEL: …]`, "… eklenecek", TODO/TBD/FIXME gibi kalıpları artık HATA sayar (`[Açık Konu]` meşru, sayılır); yeni denetim maddesi DOC-KD-17.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/scripts/capture_kd_screens.js`, `skills-sap/sap-fs-ts-docs/scripts/verify_doc_html.py`, `skills-sap/sap-fs-ts-docs/references/pdf-with-screenshots.md`, `skills-sap/sap-fs-ts-docs/references/doc-checklist.md`, `skills-sap/sap-fs-ts-docs/tests/samples/capture/config_etkilesim_bad.json`, `skills-sap/sap-fs-ts-docs/tests/samples/capture/config_etkilesim_ok.json`, `skills-sap/sap-fs-ts-docs/tests/samples/capture/ui5_sahte.html`, `skills-sap/sap-fs-ts-docs/tests/samples/html/temiz_kd.html`, `skills-sap/sap-fs-ts-docs/tests/samples/html/yer_tutucu.html`, `skills-sap/sap-fs-ts-docs/tests/test_build_verify.py`, `skills-sap/sap-fs-ts-docs/tests/test_capture_assert.py`, `skills-sap/sap-fs-ts-docs/tests/test_node_scripts.py`, `README.md`
- **test:** `python skills-sap/sap-fs-ts-docs/tests/run_tests.py -k test_build_verify`, `python skills-sap/sap-fs-ts-docs/tests/run_tests.py -k test_capture_assert`, `python skills-sap/sap-fs-ts-docs/tests/run_tests.py -k test_node_scripts`
- **gerektirir:** —

### 0.5.17-03 · UI5 kullanıcı kılavuzu akışı: tek koşu çekim komutu hazır gelir · mock veride gerçek kod değerleri (`--sabit-degerler`) · akış belgeleri hız ve doğruluk dersleriyle güncellendi (yetenek)

- **neden:** KD turu ~1 saat sürdü; kare başına ayrı tarayıcı açıldı, `npx` her çağrıda ~2 sn ekledi, kareler klon klasörüne yazıldı ve mock veride sistemde olmayan kod değerleri göründü. `kd_ortam.py check` artık keşif ve tek koşu çekim komutlarını `node` ile hazır basar (`KOMUT` satırları). `mock_veri.py --sabit-degerler Set.Alan=A,B|@dosya.json` kod alanlarına gerçek değerleri verir (MaxLength aşımı reddedilir); beslenmemiş kod alanı adayları `UYARI: kod alanı adayı` satırıyla listelenir. Akış belgeleri: metadata `--kaydet`, keşifte ekran görüntüsü yok, tek koşu çekim, `out_dir` uygulama içinde, Markdown kanonik, beklenen görsel sayısı düşürülmez (G7/G12/G13, T24/T25).
- **dosyalar:** `skills-sap/sap-ui5-user-guide/scripts/kd_ortam.py`, `skills-sap/sap-ui5-user-guide/scripts/mock_veri.py`, `skills-sap/sap-ui5-user-guide/tests/test_kd_ortam.py`, `skills-sap/sap-ui5-user-guide/tests/test_mock_veri.py`, `skills-sap/sap-ui5-user-guide/SKILL.md`, `skills-sap/sap-ui5-user-guide/references/akis.md`, `skills-sap/sap-ui5-user-guide/references/gorsel-kontrol.md`, `skills-sap/sap-ui5-user-guide/references/kesif-playwright-cli.md`, `skills-sap/sap-ui5-user-guide/references/mock-ortam.md`, `skills-sap/sap-ui5-user-guide/references/tuzaklar.md`
- **test:** `python skills-sap/sap-ui5-user-guide/tests/run_tests.py -k test_kd_ortam`, `python skills-sap/sap-ui5-user-guide/tests/run_tests.py -k test_mock_veri`
- **gerektirir:** `0.5.17-01`, `0.5.17-02`

### 0.5.17-04 · Çekirdek AXET-CORE-0.9.0: "bitti" demeden ölç · sır `ask_user` ile istenmez · dosya okumak için alt ajan yok · örneklerde bash yerine `rg`/python · KD'nin yeri (kural)

- **neden:** KD turunda model ölçmeden "tamam" dedi, elle yamayı ve düşürülen beklentiyi raporlamadı, kullanıcıdan parolasını `ask_user` ile istedi (cevap log'a düz metin düşer) ve yalnız dosya okumak için alt ajan açtı (alt ajanın izin sorusu ekranda görünmüyor). Çekirdek §4/§7/§11 bu dersleri taşır; `verify-done` raporuna "elle yama / düşürülen eşik" satırı eklendi. Skill örneklerindeki bash komutları (Windows'ta izin sorusu çıkaran) `rg`/python ile değiştirildi. README ve SAP skill listesi KD'nin nerede olduğunu (`%sap-fs-ts-docs` + `%sap-ui5-user-guide`) açıkça söyler. aXet'i yeniden açınca ilk satır `AXET-CORE-0.9.0` gösterir.
- **dosyalar:** `core/00-temel.md`, `skills/verify-done/SKILL.md`, `tests/test_doctor.py`, `skills-sap/sap-code-review/references/checklist-common.md`, `skills-sap/sap-code-review/references/quality-scorecard.md`, `skills-sap/sap-ui5-fiori/references/app-skeleton.md`, `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-user-guide/references/mock-ortam.md`, `skills-sap/sap-fs-ts-docs/SKILL.md`, `skills-sap/README.md`, `README.md`
- **test:** `python tests/run_tests.py -k test_doctor`
- **gerektirir:** —

### 0.5.17-05 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Her yayında üretilen kayıt dosyaları: değişiklik günlüğü, bu katalog, yayının CI sonucu ve README'nin sürüm satırı.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.16 — 2026-10-03

### 0.5.16-01 · SAP SQL sorgusu: 255 karakteri aşan satır otomatik kırılır — sessiz yanlış sonuç ve anlaşılmaz 400 hatası kapandı (düzeltme)

- **neden:** ADT veri önizleme ucu her SQL satırını 255. karakterde keser. Kesim bir kelimenin ortasına gelirse 400 döner; geçerli bir yere gelirse kırpılmış sorgu SESSİZCE çalışır ve eksik/yanlış veri döner (canlıda ölçüldü: aynı sorgu kırmadan 200 + 0 satır, kırınca doğru 3 satır). `adt_sql_query` ve SQL gönderen diğer iki nokta artık uzun satırı boşluktan kırar; literal, backtick ve yorum bölünmez, sütun-1 `*` yorumu korunur. Kırılamayan satırda (ör. 255'ten uzun tek literal) istek HİÇ gönderilmez, açık hata döner. SAP'nin 400 gövdesi artık kırpılmadan taşınır, gerçek sebep görünür. Belgedeki eski "5'ten fazla OR → 400" teşhisi yanlıştı, düzeltildi.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/populate.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/query.py`, `skills-sap/sap-adt-foundation/references/foundation-query.md`, `skills-sap/sap-adt-foundation/tests/test_sql_satir_kirma.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_sql_satir_kirma`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_populate_hat`
- **gerektirir:** —

### 0.5.16-02 · Yeni `adt_dump_read` (ST22 dump okuma) · dump listesinde başka client'ın dump'ları varsayılan gizli · araç gürültüsü etiketi (yetenek)

- **neden:** Dump listesi yalnız başlık veriyordu; içerik okunamıyordu. `adt_dump_read` tek dump'ı salt-okur getirir: varsayılan yapılandırılmış alanlar, `summary=True` özet bölümleri, `formatted=True` düz metin (bayt tavanlı, kesildiyse `truncated`). Geçersiz kimlik SAP'ye istek atılmadan reddedilir. Aynı sunucuda başka client'ın (ör. test client'ı) dump'ı kişisel veri taşıyabileceği için `adt_dump_list` onları varsayılan GİZLER ve sayar ("dump yok" değil); `acknowledge_risk=True` olmadan başka client'ın dump içeriği okunmaz. aXet'in kendi SQL sorgularının ürettiği bilinen dump (`GENERATE_SUBPOOL_DIR_FULL` + veri önizleme sınıfı) `arac_gurultusu` olarak etiketlenir (canlıda: 51 dump'ın 36'sı). Okuma araçları 26 → 27.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/query.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/references/foundation-query.md`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/tests/test_dump_okuma.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`, `docs/sap-api-policy.md`, `skills-sap/sap-dev/references/role-briefs.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_dump_okuma`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_cli_gate`
- **gerektirir:** `0.5.16-01`

### 0.5.16-03 · playwright-cli ile parola/token: `run-code` kodu çıktıda aynen geri basar — sır komut metnine yazılmaz (kural)

- **neden:** playwright-cli `run-code` çalıştırdığı kodu (ve `--filename` dosyasının içeriğini) çıktıda aynen gösterir; koda yazılan parola ya da token sohbet geçmişine düşer. `run-code` içinde ortam değişkeni de okunamaz. `sap-ui5-fiori` runtime-verification §4.6'ya kural ve güvenli yol eklendi: sır `open` anında geçici bir config + secrets dosyasıyla verilir, form alanına sırrın ADI yazılır, çıktı maskelenir. Ölçüm playwright-cli 0.1.17'de; aXet'in kurduğu 0.1.21'de ölçülmedi (belgede yazıyor).
- **dosyalar:** `skills-sap/sap-ui5-fiori/references/runtime-verification.md`, `tests/test_sap_skill_bilgi.py`
- **test:** `python tests/run_tests.py -k test_sap_skill_bilgi`
- **gerektirir:** —

### 0.5.16-04 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Her yayında üretilen kayıt dosyaları: değişiklik günlüğü, bu katalog, yayının CI sonucu ve README'nin sürüm satırı.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.15 — 2026-10-02

### 0.5.15-01 · `%guncelle` uzun test takımı koşmaz: koşulmayan takımlar test borcu olur, yeni `%testler` onları sonradan koşar (yetenek)

- **neden:** Klonda tek bir yerel artık yayının CI sonucunu kullanılamaz kılınca güncelleme tam test takımlarını yerelde koşmaya başlıyordu (ölçüldü: 11 dakika sonra hâlâ bitmemişti; aynı güncelleme artık atılınca ~4 dk). Artık güncelleme hiçbir koşulda test takımı koşmaz: CI hükmü ağaca kefilse onu kullanır, değilse etkilenen takımları `.axet-guncelleme/test-borcu.json`a yazar ve `[ÖLÇÜLMEDİ]` der (ölçülmedi ≠ yeşil). Bütünlük turu toplam 60 sn bütçelidir; süreyi aşan kontrol ÖLÇÜLEMEDİ olur, akışı durdurmaz. Kapanış borç varken `KAPANDI — test borcu var: %testler` der (çıkış 0). Yeni `%testler` (`scripts/testler.py`) borcu, tek takımı ya da hepsini düşük öncelikte koşar; önce süre tahmini basar, her kırmızı için kaynak dosya/yayın kalemi ve dört seçenek gösterir (geri al · yayın sürümünü al · `kur.cmd -Sifirla` · `%hata-bildir`), hiçbirini kendisi uygulamaz; yeşil takım borçtan düşer. `doctor` borç sürdükçe WARN verir. Ayrıca: yerel değişikliğin tamamı yeni sürümde zaten varsa dosya artık yargı vakası değil, otomatik V4i vakasıdır. **Davranış değişikliği:** sınıf kartlarındaki "takımı koş" adımları test borcuna yönlendirir.
- **dosyalar:** `scripts/guncelle.py`, `scripts/testler.py`, `scripts/doctor.py`, `skills/testler/SKILL.md`, `skills/guncelle/SKILL.md`, `GUNCELLE.md`, `guncelle/harita.json`, `guncelle/kartlar/V4c.md`, `guncelle/kartlar/V4i.md`, `guncelle/kartlar/V4t.md`, `guncelle/kartlar/sinif-config-izin.md`, `guncelle/kartlar/sinif-depo-hijyeni.md`, `guncelle/kartlar/sinif-guncelleme-motoru.md`, `guncelle/kartlar/sinif-kesin-yasak-kanonigi.md`, `guncelle/kartlar/sinif-kurulum-araci.md`, `guncelle/kartlar/sinif-kurulum-bakim-scripti.md`, `guncelle/kartlar/sinif-proje-sablonu.md`, `guncelle/kartlar/sinif-skill-scripti.md`, `guncelle/kartlar/sinif-test-fixture.md`, `guncelle/kartlar/sinif-validator-ailesi.md`, `README.md`, `docs/onboarding.md`, `tests/test_guncelle.py`, `tests/test_guncelle_baslatici.py`, `tests/test_testler.py`
- **test:** `python tests/run_tests.py -k test_guncelle`, `python tests/run_tests.py -k test_testler`
- **gerektirir:** —

### 0.5.15-02 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Her yayında üretilen kayıt dosyaları: değişiklik günlüğü, bu katalog, yayının CI sonucu ve README'nin sürüm satırı.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.14 — 2026-09-27

### 0.5.14-01 · `adt_revisions` davranış tanımı (BDEF), tablo ve servis tanımında sürüm geçmişini bulur (düzeltme)

- **neden:** Bu obje tiplerinde SAP sürüm bağlantısını `./<ad>/source/main/versions` biçiminde verir; bu biçim obje adresinin EBEVEYNİNE göredir. Araç `./`'yi atıp bağlantıyı objenin altına ekliyordu, ad iki kez yazılıyor ve istek 404 dönüyordu (araç `revisions_feed_failed` hatası veriyordu, sessiz değildi). Artık `./` ile başlayan bağlantı standart göreli adres kuralıyla çözülür; diğer göreli bağlantılar eskisi gibi obje altına eklenir.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/tests/test_lib_regressions.py`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

### 0.5.14-02 · UI5 deploy, canlıdaki uygulamanın anlık görüntüsü yoksa durur; yeni `fetch_ui_source.py anlik-kur` ve ilk deploy sonrası otomatik anlık görüntü (yetenek)

- **neden:** Deploy'un kayma kapısı (canlı, son bilinen hâlden sonra başkası tarafından değişti mi) yalnız uygulamada `.canli/` anlık görüntüsü VARSA ölçüyordu; yoksa ölçmeden geçiyordu ve başkasının canlıdaki değişikliği sessizce ezilebilirdi. Ayrıca repoda doğan uygulama başarılı deploy'dan sonra da anlık görüntü almadığı için korumaya hiç kavuşmuyordu. Artık: `.canli/` yoksa deploy BSP'nin canlıda olup olmadığını salt okuma ile sorar — varsa DURUR (çıkış 1; `fetch_ui_source.py anlik-kur <app>` önerir), iki okuma yolu da 404 derse ilk deploy sayılır ve sürer, ölçülemezse (yetki/ağ/sunucu hatası) DURUR (çıkış 2; okunamadı "yok" sayılmaz). `--anliksiz` kullanıcının canlıyı bilerek ezmesidir ve günlükte ayrı işaretlenir. Başarılı deploy + tam liste doğrulaması anlık görüntüyü kurar ve `.gitignore`'a `.canli/` ekler. `anlik-kur`: yerel build ile canlının tam dosya listesini karşılaştırır, eşitse anlık görüntüyü yazar, farklıysa farkı gösterip hiçbir şey yazmaz (`--kabul` = farkı gördüm). **Davranış değişikliği:** `.canli/`'si olmayan, canlıda zaten duran bir uygulamanın deploy'u artık önce `anlik-kur` ister.
- **dosyalar:** `skills-sap/sap-ui5-fiori/scripts/_bspkaynak.py`, `skills-sap/sap-ui5-fiori/scripts/deploy_ui.py`, `skills-sap/sap-ui5-fiori/scripts/fetch_ui_source.py`, `skills-sap/sap-ui5-fiori/tests/test_deploy_ui.py`, `skills-sap/sap-ui5-fiori/tests/test_fetch_ui_source.py`, `skills-sap/sap-ui5-fiori/SKILL.md`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py`
- **gerektirir:** —

### 0.5.14-03 · Test ve CI altyapısı: kök takım ölçülmüş sürelerle parçalara bölünür, iki büyük test sınıfı bölündü, CI tek toplayıcı kontrolle biter (düzeltme)

- **neden:** Kök test takımı CI'da tek işte ~19 dakika sürüyordu. `tests/run_tests.py --parca k/n` takımı sınıf kümelerine göre n parçaya böler (her küme tam olarak bir parçaya düşer; denge `tests/parca-agirlik.json`'daki ölçülmüş sürelerle kurulur, `--agirlik-yaz` bu dosyayı yeniler; bayat dosya yalnız dengeyi bozar, test düşürmez). En uzun iki sınıf (`test_guncelle.AkisTest`, `test_kur.KurTest`, ~12'şer dakika) parça süresinin tavanıydı; testleri değişmeden üçer sınıfa bölündü. CI: kök ve public-düzen kök takımları parçalı koşar, küçük skill takımları ayrı `skill` işinde koşar, `CI tamam` işi hepsinin sonucunu toplar. Tüketici etkisi yok: yalnız test ve CI dosyaları.
- **dosyalar:** `tests/run_tests.py`, `tests/test_run_tests_cli.py`, `tests/parca-agirlik.json`, `tests/test_yayin_hazirla.py`, `tests/test_guncelle.py`, `tests/test_kur.py`, `.github/workflows/testler.yml`
- **test:** `python tests/run_tests.py -k run_tests_cli`
- **gerektirir:** —

### 0.5.14-04 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Her yayında üretilen kayıt dosyaları: değişiklik günlüğü, bu katalog, yayının CI sonucu ve README'nin sürüm satırı.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.13 — 2026-09-26

### 0.5.13-01 · UI5 uygulamasının kaynağı yerelde yoksa SAP'den indirilir, yerelde birebir doğrulanır ve salt-okur proxy ile çalıştırılır; deploy canlıdaki değişikliği görmeden yazmaz (yetenek)

- **neden:** Kaynağı yerelde olmayan bir Fiori uygulamasını değiştirmek için önce SAP'deki BSP'den kaynağı çıkarmak gerekiyordu ve bunun aracı yoktu. Yeni `fetch_ui_source.py`: `indir` (BSP'yi OData, olmazsa ADT dosya deposu üzerinden indirir; `-dbg.js` dosyalarından gerçek kaynağı UI5 build aracının adlandırma kuralıyla kurar — `.controller`, `.view`, `.fragment`, `.designtime`, `.support`; zip'teki güvensiz dosya adlarını yazmaz, yazım yarıda kalırsa bu koşumun yazdıklarını geri alır; `.canli/` altına canlı anlık görüntüyü yazar), `eslik` (değiştirmeden build alıp canlıdaki dosya listesiyle birebir karşılaştırır ve canlının kaynak haritalarının `-dbg` dosyasını gösterdiğini doğrular — fark ya da TypeScript gibi dönüşüm izi varsa değişikliğe başlanmaz), `drift` (anlık görüntüden bu yana canlı değişti mi) ve `metadata` (servis `$metadata`'sında bir alanın DOĞRU EntityType'ta olduğunu tip kapsamlı doğrular). `ui_local_proxy.py` uygulamayı yerelde canlı servise bağlar ama yalnız okuma isteklerini geçirir: GET/HEAD ve yalnız GET parçalı `$batch` — bu batch SAP'ye istemcinin gövdesiyle değil, proxy'nin baştan kurduğu temiz gövdeyle gider. Geri kalan her isteğe 403 verir, yalnız 127.0.0.1'e bağlanır ve yabancı Host başlığını reddeder. `deploy_ui.py deploy` artık build'den ÖNCE canlıyı anlık görüntüyle karşılaştırır: canlı değişmişse durur (çıkış 1), ölçülemezse durur (çıkış 2); deploy sonrası tam dosya listesini doğrular, eşitse anlık görüntüyü günceller. Akış sırası: SKILL.md §8a.
- **dosyalar:** `skills-sap/sap-ui5-fiori/SKILL.md`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-fiori/scripts/_bspkaynak.py`, `skills-sap/sap-ui5-fiori/scripts/deploy_ui.py`, `skills-sap/sap-ui5-fiori/scripts/fetch_ui_source.py`, `skills-sap/sap-ui5-fiori/scripts/ui_local_proxy.py`, `skills-sap/sap-ui5-fiori/tests/_helpers.py`, `skills-sap/sap-ui5-fiori/tests/test_deploy_ui.py`, `skills-sap/sap-ui5-fiori/tests/test_fetch_ui_source.py`, `skills-sap/sap-adt-foundation/references/foundation-query.md`, `skills-sap/README.md`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py`
- **gerektirir:** —

### 0.5.13-02 · DDLX/DCL kabuğu artık araçla yaratılabildiği hâlde "yok" diyen bayat not düzeltildi (sap-dev + Fiori Elements UX) (düzeltme)

- **neden:** `sap-dev` ve `sap-ui5-fiori/references/fiori-elements-ux.md` metadata extension (DDLX) ve erişim kontrolü (DCL) kabuğunun araçla yaratılamadığını söylüyordu; araç bunu bir süredir yapıyor. Model bu yüzden kullanıcıdan gereksiz elle adım istiyordu.
- **dosyalar:** `skills-sap/sap-dev/SKILL.md`, `skills-sap/sap-ui5-fiori/references/fiori-elements-ux.md`
- **test:** `python tests/run_tests.py -k skill`
- **gerektirir:** —

### 0.5.13-03 · SAP kaynağı dosya üzerinden okunur/yazılır: `adt_get output_path` ve `adt_push_source source_path`; build'den önce paket klasörü + indir-düzenle-diff-onay-push sırası (yetenek)

- **neden:** Kaynak şimdiye kadar yanıtın içinde taşınıyordu; büyük kaynakta model metni elle kopyalıyor, bazen kısaltıyordu. `adt_get` artık kaynağı proje kuralına uyan bir yerel dosyaya yazabiliyor (`output_path`, `overwrite`), `adt_push_source` kaynağı dosyadan okuyabiliyor (`source_path`; `source` ile birlikte verilemez; dosya yok/boş/UTF-8 değilse ya da yol kural dışıysa red). Yazma kapısı dosyadan okunan metni de Yasak A/B taramasından geçirir. `sap-dev` §3.4 ve intake adım 8 build planının sırasını söyler: paket klasörü → kaynağı indir → yerelde düzenle → diff göster → onaydan sonra push; intake şablonuna "Build planı" satırı eklendi.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/project.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/diag.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/tests/test_pull_before_edit.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`, `skills-sap/sap-dev/SKILL.md`, `skills-sap/sap-intake-triage/SKILL.md`, `skills-sap/sap-intake-triage/references/s2-artifact-schema.md`, `skills-sap/sap-intake-triage/templates/command-intake.md`, `skills-sap/sap-intake-triage/templates/intake-artifact.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_pull_before_edit`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_cli_gate`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k intake`
- **gerektirir:** —

### 0.5.13-04 · Push ve aktivasyondan sonra obje hâlâ inaktifse araç bunu söyler (`inactive_count`) (düzeltme)

- **neden:** "Aktive edildi" yanıtı objenin gerçekten aktif olduğunu kanıtlamıyordu: `also=` ve servis bağlama yollarında SAP aktivasyonu yaptım dediği hâlde obje inaktif listesinde kalabiliyor ve araç `ok:true` dönüyordu. Artık `adt_push_source` (yükleme olduysa) ve `adt_activate`'in dört yolu hedefin inaktif listedeki kaydını sayar (`inactive_count`); aktivasyon iddiası varken obje listedeyse `ok:false` + `activation_not_executed`, ölçülemezse `inactive_warning`.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/tests/test_verdict_activation.py`, `skills-sap/sap-adt-foundation/tests/test_new_write_tools.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_verdict_activation`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_new_write_tools`
- **gerektirir:** —

### 0.5.13-05 · Push öncesi "silinen satır" uyarısı büyük kaynakta saniyeler yerine anında hesaplanır (düzeltme)

- **neden:** Silinen satır uyarısı büyük kaynakta (10.000 satır) 5-7 saniye sürüyordu. Hesap sayım tabanlı yapıldı: yeri değişen satır artık "silindi" sayılmıyor, yinelenen bir satırın eksik kopyası sayılıyor.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/tests/test_pull_before_edit.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_pull_before_edit`
- **gerektirir:** —

### 0.5.13-06 · Yeni salt-okur araç `adt_textpool_read`: program metin havuzunu (seçim ekranı metinleri, text symbol'ler) okur (yetenek)

- **neden:** Metin havuzu yalnız yazma aracının içinde okunabiliyordu; bir programın metinlerine bakmak için ayrı bir okuma yolu yoktu. Yeni araç yalnız GET yapar, `version` (active/working) ve `parts` ile seçim alır, okuma sınıfındadır (onay istemez). Okuma aracı sayısı 25 → 26.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/textpool.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/textpool.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/references/profiles.md`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/tests/test_ddic_textpool.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`, `docs/sap-api-policy.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k textpool`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_cli_gate`
- **gerektirir:** —

### 0.5.13-07 · Standart obje genişletme taramasının açıkları kapandı (çapasız EXTENSION, tipsiz kaynak, ters bölü kaçışı, `--extend`, abapGit taraması) (düzeltme)

- **neden:** Standart objeyi genişleten kaynağı yakalayan tarama bazı biçimlerde sessizce geçiyordu: başında görünmez karakter olan `EXTENSION`, tipi verilmemiş kaynakta DDL genişletmesi, dize içinde ters bölüyle kaçırılmış tırnak, `--extend` bitişik yazım. Bunlar artık ya red ya "emin değilim" (`?`) verir. abapGit paketlemesinde standart tablo yazma taraması hata verirse eskiden traceback ile düşüyordu; artık yapılandırılmış FAIL verir. Büyük kaynakta tarama hızlandı (100k satır: 14 sn → 1,5 sn). Bilinen sınır: yorum içindeki `;` Z→Z davranış tanımında yanlış "emin değilim" üretebilir (belgede).
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/std_ext_scan.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/ddic_dtel.py`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sap-adt-foundation/tests/test_std_ext_gate.py`, `skills-sap/sap-adt-foundation/tests/test_verdict_reviewer_k1_d1.py`, `skills-sap/sap-abapgit-delivery/scripts/abapgit_zip.py`, `skills-sap/sap-abapgit-delivery/tests/run_tests.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k std_ext`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_verdict_reviewer_k1_d1`, `python skills-sap/sap-abapgit-delivery/tests/run_tests.py`
- **gerektirir:** —

### 0.5.13-08 · SAP araç katmanı sertleştirmesi: bozuk adreste host maskesi, doğru araç adı, mesaj sınıfında kilit altı yeniden okuma (düzeltme)

- **neden:** ① Bağlantı adresinde şablondan kalmış `<PORT>` gibi bozuk bir port varsa araç traceback veriyor ve hata metninde host adını maskesiz basabiliyordu; artık host yine maskelenir, bağlantı kontrolü güvenli tarafta kalır (red). ② Transport eksik uyarısı model tarafından çağrılamayan bir iç metod adını öneriyordu; artık `adt_transport_list` der. ③ `adt_msgclass_write` kilit alındıktan sonra her yazımda kaynağı yeniden okur: okuma ile kilit arasında başkası bir mesajı değiştirdiyse o değişikliği sessizce ezmek yerine durur (`source_changed_since_pull`). Bedeli yazım başına bir okuma daha.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/redact.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/guardrails.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/msgclass.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/tests/test_guvenlik_sertlestirme.py`, `skills-sap/sap-adt-foundation/tests/test_msgclass_domain.py`, `skills-sap/sap-adt-foundation/tests/test_populate_hat.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_guvenlik_sertlestirme`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_msgclass_domain`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_populate_hat`
- **gerektirir:** —

### 0.5.13-09 · `sap_adt_cli.py --list --grep <desen>`: araç listesinde ad/açıklamaya göre süzme (yetenek)

- **neden:** Araç listesi 40'ı geçti; doğru aracı bulmak için model tüm listeyi okuyordu. `--grep` ad ve açıklamada harf duyarsız alt dize arar, çıktı biçimi aynı kalır.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sap_adt_cli.py`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/tests/test_cli_list_suzme.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k test_cli_list_suzme`
- **gerektirir:** —

### 0.5.13-10 · Çekirdek metin: kabuk tuzakları maddelendi, tek cevaplı soruda ikinci seçenek "İptal", SAP'ye yazmadan önce `%recall` (AXET-CORE-0.8.2 · AXET-SAP-0.5.3) (kural)

- **neden:** Kabuk satırındaki dört tuzak (olmayan komutlar, `find` bayrakları, `/c/...` yolları, Türkçe kodlama) tek uzun satırdaydı ve model bunları tekrar tekrar yaşıyordu; her biri kendi hata metniyle ayrı madde oldu, `rg` bulunamazsa bash yerine arama araçlarının kullanılması eklendi. `ask_user` iki seçenek istediği için model tek cevaplı soruya ikinci bir seçenek uyduruyordu; ikinci seçenek artık "Vazgeç / iptal". SAP çekirdeğine: Z obje yazmaya ya da SAP kaynağını değiştirmeye başlamadan önce `%recall` obje tipi + işlem terimleriyle çalıştırılır. Güncellemeden sonra yeni aXet oturumu aç.
- **dosyalar:** `core/00-temel.md`, `core/sap/00-sap.md`, `tests/test_sap_skill_bilgi.py`, `tests/test_guncelle_baslatici.py`
- **test:** `python tests/run_tests.py -k test_sap_skill_bilgi`, `python tests/run_tests.py -k test_guncelle_baslatici`
- **gerektirir:** —

### 0.5.13-11 · Commit onayı dal bağlamını gösterir; başka günün `wip/` dalına sessiz commit yok; tek cevaplı sorularda "İptal" (düzeltme)

- **neden:** `%commit-pr` ve `%gun-sonu` commit onayında hangi dalda olunduğunu göstermiyordu; önceki günden kalan bir `wip/` dalına bugünün işi sessizce commit'leniyordu. Artık dal adı, `main`'e göre ileri/geri ve ileri commit listesi gösterilir; başka günün dalındaysan yeni dal önerilir, cevap yoksa commit atılmaz. Tek geçerli cevabı olan sorularda ikinci seçenek "İptal".
- **dosyalar:** `skills/commit-pr/SKILL.md`, `skills/gun-sonu/SKILL.md`, `skills-sap/sap-dev/SKILL.md`, `skills-sap/sap-intake-triage/references/protocol.md`, `tests/test_skill_yonlendirme.py`
- **test:** `python tests/run_tests.py -k skill_yonlendirme`
- **gerektirir:** —

### 0.5.13-12 · Var olan SAP paketi için yerel paket klasörü canlı bilgiyle kurulur: `new_package.py --mevcut` (yetenek)

- **neden:** SAP'de zaten var olan bir paketin yerel klasörü kurulurken sorumlu, başlangıç tarihi ve üst paket tahminle ya da boş yazılıyordu. `--mevcut` bunları canlıdan salt-okur okur (TADIR/TDEVC). Sorumlu canlıda yoksa ya da `--owner` ile çelişirse durur (çıkış 2); canlı okunamazsa ya da paket yoksa durur (çıkış 3); iki durumda da klasör yazılmaz, varsayılan değer yazılmaz. Normal kip değişmedi.
- **dosyalar:** `scripts/new_package.py`, `templates/package/.rules.md.tmpl`, `templates/package/README.md.tmpl`, `templates/package/SESSION_NOTES.md.tmpl`, `tests/test_new_package.py`, `skills-sap/sap-dev/SKILL.md`, `README.md`
- **test:** `python tests/run_tests.py -k test_new_package`
- **gerektirir:** —

### 0.5.13-13 · `%guncelle` yapılacak iş yokken geri dönüş etiketi ve anlık commit bırakmaz; güncelleme sırasında akış dışı test koşulmaz (düzeltme)

- **neden:** Bekleyen kalemler dosya değişikliği gerektirmediği hâlde `onkontrol`/`hazirla` geri dönüş etiketi ve anlık commit bırakıyordu (plan "klon güncel" derken). Artık bekleyen kalem varsa planın hesabı yazmadan koşulur; iş yoksa etiket atılmaz, hesap hata verirse eski güvenli yol korunur. Bedel: yalnız işi olan turlarda birkaç saniye. Ayrıca güncelleme akışında adım dışı test koşmak yasaklandı (turları uzatıyordu); kural güncellemeden sonraki ilk `%guncelle`de etkin.
- **dosyalar:** `scripts/guncelle.py`, `GUNCELLE.md`, `skills/guncelle/SKILL.md`, `tests/test_guncelle.py`, `tests/test_guncelle_baslatici.py`
- **test:** `python tests/run_tests.py -k test_guncelle.`, `python tests/run_tests.py -k test_guncelle_baslatici`
- **gerektirir:** —

### 0.5.13-14 · `%guncelle-proje`: `conn/` altındaki dosyaları model git'e eklemez; `conn/README.md` commit'i kullanıcıda (düzeltme)

- **neden:** Proje şablonu `conn/README.md`'yi git'te izler ama model "commit et" denince `conn/` altını eklemeye çalışıyordu (izin katmanı engelledi). Kapanış raporu artık "conn/ — commit kullanıcının" bölümünü ve gereken komutu verir; skill kuralı README dahil `conn/` altında hiçbir dosyanın model tarafından eklenmeyeceğini söyler. README ve kurulum belgesindeki "`conn/` git'e girmez" cümlesi "yalnız `conn/README.md` izlenir" diye düzeltildi.
- **dosyalar:** `scripts/guncelle_proje.py`, `skills/guncelle-proje/SKILL.md`, `README.md`, `docs/onboarding.md`, `tests/test_guncelle_proje.py`
- **test:** `python tests/run_tests.py -k test_guncelle_proje`
- **gerektirir:** —

### 0.5.13-15 · `%gun-sonu` açılış özeti komutu (`--no-fetch`) artık onay sormaz (düzeltme)

- **neden:** `%gun-sonu`'nun `session_brief.py --no-fetch` komutu izin kuralına uymadığı için her gün sonunda onay soruyordu. Kurulum bu biçim için jokersiz, birebir bir izin kuralı yazar; ek argümanlı ya da zincirlenmiş (`&&`, `;`, `|`) komşu biçimler yine sorulur. `--project-dir` biçimine bilerek kural yok (değişken yol joker ister, joker zincirli komuta da uyar). İzin belgesi güncellendi. Güncellemeden sonra `python scripts/install.py` yeniden çalıştırılır; o zamana kadar doctor "eksik izin kuralı" uyarısı verir.
- **dosyalar:** `scripts/install.py`, `config/permissions.json`, `docs/izin-kurallari.md`, `skills/gun-sonu/SKILL.md`, `skills/basla/SKILL.md`, `skills/onboard/SKILL.md`, `tests/test_install.py`
- **test:** `python tests/run_tests.py -k test_install`, `python tests/run_tests.py -k skill`
- **gerektirir:** —

### 0.5.13-16 · doctor klondaki `scripts/` ve `templates/` elle değişikliğini de gösterir; Git kimliği eksikse önce kurulumu önerir (düzeltme)

- **neden:** Klondaki elle değişiklik yalnız çekirdek ve skill klasörlerinde görünüyordu; `scripts/` ve `templates/` altındaki değişiklik fark edilmiyordu. Artık doctor bunları da uyarı olarak gösterir (engel değil). Git kimliği eksikken doctor önce aXet-Kur.cmd'nin yeniden çalıştırılmasını, olmazsa elle `git config` komutunu önerir.
- **dosyalar:** `scripts/behavior_manifest.py`, `scripts/doctor.py`, `README.md`, `tests/test_behavior_manifest.py`, `tests/test_doctor.py`
- **test:** `python tests/run_tests.py -k test_behavior_manifest`, `python tests/run_tests.py -k test_doctor`
- **gerektirir:** —

### 0.5.13-17 · aXet-Kur.cmd `-Kaldir` ile çalışıp Python bulamazsa doğru kapanış mesajını verir (düzeltme)

- **neden:** Kaldırma kipinde Python bulunamazsa kapanış mesajı kurulum mesajıydı; artık "aynı komutla (-Kaldir ile) yeniden çalıştır" der.
- **dosyalar:** `aXet-Kur.cmd`, `kur.ps1`, `tests/test_kur.py`
- **test:** `python tests/run_tests.py -k test_kur.`
- **gerektirir:** —

### 0.5.13-18 · Test ve CI altyapısı: geçici klasör git reposu dışında, kırılgan brief testi, güncelleme haritasında satır atıfı yok, CI'da UI5 takımı (düzeltme)

- **neden:** Testlerin geçici klasörü bir git reposunun içine düşerse "git reposu değil" testleri yanlış kırılıyordu; artık kök repo dışına sabitlenir, sabitlenemezse test "ölçülemedi" diye atlanır. Açılış özeti testi commit başlığındaki bir ifadeye takılıyordu; artık yalnız durum satırına bakar. Güncelleme haritasındaki satır numarası atıfları (kod kayınca bayatlıyordu) başlık/sembol çapasına çevrildi. CI artık sap-ui5-fiori takımını da koşar. Worktree'lerde `.claude/` klasörü git dışında tutulur. Bakım araçlarının testleri araç yoksa kendini atlar.
- **dosyalar:** `tests/_helpers.py`, `tests/test_gecici_kok.py`, `tests/test_session_brief.py`, `guncelle/harita.json`, `.github/workflows/testler.yml`, `.gitignore`, `tests/test_axet_iz.py`, `tests/test_yayin_hazirla.py`, `tests/test_yayin_provasi.py`
- **test:** `python tests/run_tests.py -k test_gecici_kok`, `python tests/run_tests.py -k test_session_brief`, `python tests/run_tests.py -k harita`
- **gerektirir:** —

### 0.5.13-19 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) ve README'nin sürüm satırı — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.12 — 2026-09-26

### 0.5.12-01 · Yeni skill `%basla`: her aXet oturumunu bununla aç — taze oturum özeti, kimlik satırı ve devam sorusu (yetenek)

- **neden:** Açılış özeti kendiliğinden tetiklenmiyordu: aXet'te hook yok ve model, ilk mesaj bir emir ya da başka bir `%skill` olunca açılışı atlayabiliyordu (ölçüm: skill ile açılan oturumlarda 2/3, emirle açılanlarda özet koşumu 2/10). Otomatik tetiklemeyi zorlamak yerine açılış tek komuta bağlandı: `%basla` oturum özetini (`session_brief.py`) taze çalıştırır, kimlik satırını ve özetten en fazla 5 satırı yazar, açık iş varsa hangisiyle devam edileceğini sorar. README ve kurulum belgesi her oturumun `%basla` ile açılmasını söyler. Mevcut açılış kuralları ve bağlamdaki son özet olduğu gibi kalır; `%basla` ile açılmayan oturumda model en fazla son özeti görür. Güncellemeden sonra yeni aXet oturumu aç ve `%basla` yaz.
- **dosyalar:** `skills/basla/SKILL.md`, `docs/onboarding.md`
- **test:** `python tests/run_tests.py -k skill`, `python tests/run_tests.py -k onboard`
- **gerektirir:** —

### 0.5.12-02 · Yayın kataloğu, README (açılış komutu + sürüm satırı) ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) ve README — her yayında beyan edilir. Bu yayında README'nin "Günlük kullanım" ve "Yeni projede kabul kontrolü" bölümleri oturumun `%basla` ile açılmasını anlatır.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

## v0.5.11 — 2026-09-25

### 0.5.11-01 · Oturum `%skill` ile açılınca da ilk yanıt kimlik satırı + açılış özetiyle başlar (AXET-CORE-0.8.1) (düzeltme)

- **neden:** v0.5.10 ile açılış özeti her oturumda bağlama giriyordu ama oturum `%recall`, `%commit-pr` gibi bir skill ile açılınca model kimlik satırını ve özeti hiç yazmıyordu (ölçüm: 0/8 oturum). Sebep çekirdekteki "skill'in SKILL.md'sini okumadan işe başlama" kuralının açılış kuralıyla yarışmasıydı. Artık aynı satır, bu konuşmada henüz kimlik satırı yazılmadıysa ilk metnin yine kimlik satırı + açılış özetiyle başlamasını söyler; sonraki mesajlarda tekrar etmez. Skill dosyalarına dokunulmadı. Çekirdek kimliği `AXET-CORE-0.8.1`: güncellemeden sonra yeni aXet oturumu aç.
- **dosyalar:** `core/00-temel.md`, `tests/test_session_brief.py`
- **test:** `python tests/run_tests.py -k session_brief`
- **gerektirir:** —

### 0.5.11-02 · Açılış özeti, yayınla birebir aynı klonda eski "kritik güncelleme atlandı" uyarılarını artık basmıyor (düzeltme)

- **neden:** `%guncelle` klona kendi commit'lerini yazdığı için yayın etiketi klonun atası olmuyordu; açılış özeti de geçmişte "atlandı" diye işaretlenmiş kritik kalemleri her açılışta uyarı olarak basıyordu (klon yayınla aynıyken bile, kalıcı gürültü). Artık klonun içeriği bir yayın etiketiyle aynıysa o yayın ve öncekiler karşılanmış sayılır (yalnız en yeni 5 yayına bakılır; ölçülemezse uyarı eskisi gibi kalır). "Yapılacak iş yoktu" gerekçesiyle atlanan kritik kalem de `%guncelle` ile aynı biçimde sessizce karşılanmış sayılır. Başka gerekçeyle atlanan ve klonda olmayan kritik kalem uyarmaya devam eder.
- **dosyalar:** `scripts/session_brief.py`, `tests/test_yayin_surumleri.py`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k session_brief`
- **gerektirir:** —

### 0.5.11-03 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) ve README'nin sürüm satırı — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.5.10 — 2026-09-25

### 0.5.10-01 · Açılış özeti her oturumda bağlamda: ilk mesaj ne olursa olsun görünür (AXET-CORE-0.8.0) (yetenek)

- **neden:** aXet'te oturum açılışında otomatik çalışan bir adım olmadığı için model açılış özetini bazen atlıyordu (özellikle oturum `%skill` ile açılınca). Artık `session_brief.py` özeti `.axet-code/acilis-brief.md`'ye de yazar ve proje `.axet-code.json` bu dosyayı her oturumda bağlama koyar: model özeti çalıştırmasa da son özeti üretim saatiyle görür, tarihi bugün değilse "BAYAT" der ve yenilemeyi önerir. Özette kalıcı hatırlatmalar, SAP projelerinde ayrıca SAP profili ve kesin yasakların özeti var. Dosya git'e girmez; her özet koşusu, `%gun-sonu` ve `%guncelle-proje` onu yeniler. `doctor.py` proje config'i brief'i yüklemiyorsa uyarır. Çekirdek kimliği `AXET-CORE-0.8.0`: her projede `%guncelle-proje` çalıştır (config'e brief satırı eklenir; `.axet-code.json`'ı kendin değiştirdiysen otomatik eklenmez, `%guncelle-proje` satırı elle eklemeyi önerir), sonra yeni aXet oturumu aç.
- **dosyalar:** `README.md`, `core/00-temel.md`, `scripts/doctor.py`, `scripts/session_brief.py`, `skills/gun-sonu/SKILL.md`, `skills/guncelle-proje/SKILL.md`, `templates/project/.axet-code.json`, `tests/test_doctor.py`, `tests/test_session_brief.py`
- **test:** `python tests/run_tests.py -k session_brief`, `python tests/run_tests.py -k acilis_brief`, `python tests/run_tests.py -k cekirdek_satir_siniri`
- **gerektirir:** —

### 0.5.10-02 · Kullanım kılavuzu ekran görüntüleri: mock ortam SAP'siz açılır, `kd_ortam.py check` yaml'ı denetler (düzeltme)

- **neden:** Yeni bootstrap yolu (UI5 kalemi 0.5.10-03) mock'ta da SAP'ye gider: mock yapılandırma üreticisi `ui5-mock.yaml`'ı canlı `ui5.yaml`'dan kopyaladığı için SAP bağlantısı mock'a taşınır; backend yokken `sap-ui-core.js` 500 döner ve sayfa boş kalır. Belgedeki mock yaml artık backend'siz; UI5 yolu CDN'e eşleniyor (tarayıcıda ölçüldü: UI5 yüklendi, dışarıya SAP isteği yok). `kd_ortam.py check` mock yaml'da backend satırını, UI5 yolu eşlemesini ve middleware paketini denetler; `--config` verilmemişse yalnız eklemesini söyler, canlı `ui5.yaml`'a dokunmayı önermez. Workspace üyesi uygulama için kurulum önerisi kökte yapılır. Mock sunucuyu kapattıktan sonra portun boşaldığını `netstat -ano` ile doğrula: arka plan görevini durdurmak `node` sürecini kapatmayabilir.
- **dosyalar:** `skills-sap/sap-ui5-user-guide/references/akis.md`, `skills-sap/sap-ui5-user-guide/references/mock-ortam.md`, `skills-sap/sap-ui5-user-guide/scripts/kd_ortam.py`, `skills-sap/sap-ui5-user-guide/tests/test_kd_ortam.py`, `skills-sap/sap-ui5-user-guide/tests/test_skill_structure.py`
- **test:** `python skills-sap/sap-ui5-user-guide/tests/run_tests.py`
- **gerektirir:** —

### 0.5.10-03 · UI5 uygulaması UI5'i kendi SAP sisteminden yükler; workspace'te middleware paket adları uygulamada; tarih ve function import için iki yeni inceleme maddesi (düzeltme)

- **neden:** Yeni UI5 uygulaması iskeletinde `index.html` UI5'i sabit sürümlü CDN'den değil, uygulamanın çalıştığı SAP sisteminin kendi UI5'inden (`/sap/public/bc/ui5_ui5/resources/sap-ui-core.js`) yükler; yerel önizlemede aynı yol proxy üzerinden gelir. Neden: CDN'de sabitlenen patch bakım dışı kalınca siliniyor, `cldr/tr.json` 404 verince UI5 hata vermeden İngilizceye düşüyordu. Kontrol listesi buna göre değişti: FE-43 / UI-BOOT-01 artık CDN adresini (sabit sürümlü olsa da) BLOCKER sayar — eski kurala göre kurulmuş uygulamalarda `index.html`'deki bootstrap satırını elle değiştir (`app-skeleton.md` §7). Mock (SAP'siz) çalıştırmada bu yol güncel UI5 CDN'ine eşlenir (0.5.10-02, bu kalemle birlikte seçilir). Workspace (tek `node_modules`) kullanan projelerde uygulamanın `package.json`'ı, `ui5*.yaml`'ın kullandığı middleware paketlerinin adlarını taşımalıdır; yoksa yerel sunucu açılmaz (UI5 CLI 4 ölçüldü). Kurulum yine workspace kökünde yapılır. Kontrol listesine iki yeni HIGH madde: FE-44 (tarih-yalnız alana yerel gece yarısı gidince gateway bir önceki günü alır) ve FE-45 (`callFunction` parametresinde `null` → 400). Ölçüm sınırı: adların uygulamada bulunması gerektiği ikinci bir UI5 CLI 4 sürümünde de görüldü; UI5 CLI 3, build/deploy yolu ve adlar eklendikten sonra yeniden kurulum gerekip gerekmediği ölçülmedi — şüphede kurulumu workspace kökünde yeniden koş.
- **dosyalar:** `skills-sap/sap-ui5-fiori/SKILL.md`, `skills-sap/sap-ui5-fiori/references/app-skeleton.md`, `skills-sap/sap-ui5-fiori/references/checklists.md`, `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`, `skills-sap/sap-ui5-fiori/references/known-errors-ui5.md`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py`
- **gerektirir:** `0.5.10-02`

### 0.5.10-04 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) ve README'nin sürüm satırı — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

### 0.5.10-05 · SAP backend inceleme ve kodlama dersleri: yeni ABAP kontrol maddeleri, TABLES/CHANGING tuzağı, CDS ve belge ekleri (kural)

- **neden:** Ekip derslerinden aktarılan ölçülmüş tuzaklar SAP skill'lerine eklendi. ABAP kontrol listesine BE-71..BE-78 (sıradaki numara BE-79): ör. boş anahtarlı tabloyu tipli CHANGING parametresine vermek. `table-types.md` §5.4: TABLES/CHANGING tuzağında hata içerikten değil ilk bağlamadan gelir, boş tablo da dump eder. CDS'e yetki (DCL) ve açıklama maddeleri, klasik ABAP'a ATC ve dynpro/include notları, `sap-dev` kodlama desenleri, FS/TS belge kontrolü, intake protokolü, OData dış çağrı ve SEGW notları, RAP sorun giderme ekleri. Yeni kuralların hepsi inceleme listelerine yansıdı; mevcut kodu kendiliğinden değiştirmez.
- **dosyalar:** `skills-sap/sap-cds-ddic/references/cds.md`, `skills-sap/sap-cds-ddic/references/checklists.md`, `skills-sap/sap-cds-ddic/references/table-types.md`, `skills-sap/sap-classic-abap/references/checklists.md`, `skills-sap/sap-classic-abap/references/dynpro-dialog-fields.md`, `skills-sap/sap-classic-abap/references/programs-includes.md`, `skills-sap/sap-code-review/SKILL.md`, `skills-sap/sap-code-review/references/checklist-abap.md`, `skills-sap/sap-code-review/references/reviewer-brief.md`, `skills-sap/sap-code-review/references/validator-map.md`, `skills-sap/sap-dev/references/coding-patterns.md`, `skills-sap/sap-fs-ts-docs/references/doc-checklist.md`, `skills-sap/sap-fs-ts-docs/references/ts-authoring.md`, `skills-sap/sap-intake-triage/references/protocol.md`, `skills-sap/sap-odata-backend/references/outbound-api-call.md`, `skills-sap/sap-odata-backend/references/segw-service.md`, `skills-sap/sap-rap/references/troubleshoot.md`
- **test:** `python -m unittest discover -s skills-sap/sap-code-review/tests`, `python skills-sap/sap-fs-ts-docs/tests/run_tests.py`
- **gerektirir:** —

### 0.5.10-06 · UI5: büyük istekte HTTP 414 (FE-46), metadataUrlParams devri (FE-47), dosya yükleme sınırı ve çalışma zamanı doğrulama ekleri (kural)

- **neden:** FE-46: çok satırlı toplu isteğin adresi çok uzayınca gateway 414 döner (bir kurulumda, bir ekranda ölçüldü: satır başına ~437 bayt, ~20 satırda sınır; eşik sisteme göre değişir). FE-47: `metadataUrlParams` servis modeline devredilmezse parametre kaybolur. `freestyle-odata-v2.md` §7.3 ölçülmüş vaka ve çözümü; FileUploader `maximumFileSize` birimi MB'dir ve boş/0 değer sessizce atlanır. Bilinen hatalar, yerel çalıştırma ve çalışma zamanı doğrulama referanslarına ekler.
- **dosyalar:** `skills-sap/sap-ui5-fiori/references/checklists.md`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`, `skills-sap/sap-ui5-fiori/references/known-errors-ui5.md`, `skills-sap/sap-ui5-fiori/references/runtime-verification.md`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py`
- **gerektirir:** `0.5.10-03`

### 0.5.10-07 · ADT: kaynağı SAP'ye dokunmadan biçimleme (`adt_pretty_print`), sürüm geçmişi okuma düzeltmesi (`adt_revisions`), ATC Pretty Print reçetesi (düzeltme)

- **neden:** ATC 'Incorrect Pretty Print state' bulgusunu kapatmak için kaynağın SAP biçimleyicisinden geçmiş hâli gerekiyordu, ama bunu yalnız ADT editöründe elle yapabiliyordunuz. Yeni `adt_pretty_print` aracı biçimlenmiş metni sistemde hiçbir şeyi değiştirmeden yerel dosyaya alır; hangi bölümlerin sisteme gideceğine siz karar verirsiniz, kayıt her zamanki onaylı yazma adımıyla yapılır (`classes.md` §7.1 reçetesi). Ayrıca bir objenin sürüm geçmişi (ne zaman, kim, hangi transportla değişti) `adt_revisions` ile sınıf, include ve arayüzlerde hiç okunamıyordu: sistem aracın istek biçimini reddediyor, bağlantıyı da bulamıyordu. Artık geçmiş okunuyor; okunamadığında 'sürüm yok' diye boş liste yerine açık hata döner. İkisi de salt-okur araçtır ve canlı sistemde ölçüldü. `docs/sap-api-policy.md`'deki araç sayısı yeniden ölçüldü: 41 araç (25 okuma · 16 yazma; önceki belge 37 diyordu).
- **dosyalar:** `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sap-adt-foundation/references/foundation-query.md`, `skills-sap/sap-adt-foundation/references/known-errors-adt.md`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/diag.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`, `skills-sap/sap-adt-foundation/tests/test_diag_tools.py`, `skills-sap/sap-adt-foundation/tests/test_lib_regressions.py`, `skills-sap/sap-adt-foundation/tests/test_pretty_print.py`, `skills-sap/sap-classic-abap/references/classes.md`, `docs/sap-api-policy.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

### 0.5.10-08 · Çalışma dersleri: 15 yeni/güncel ders, gün sonu ertelenmiş iş süpürmesi, merge'de CI hükmü, 'tamam' demeden biçim kontrolü (kural)

- **neden:** Ekip hafızasına ölçülmüş çalışma dersleri eklendi (ör. sıfır sonuçla 'yok' demeden önce kontrol grubu, yeşil sinyalin kapsamını sorma, performans önerisinin de bir iddia olması, yerel test takımının CI'ın ikizi olmaması, muafiyetin gerekçesinden geniş yazılmaması). `%gun-sonu` ertelenmiş iş listesindeki kapanan/vazgeçilen kalemleri kaynağıyla arşive taşır. `commit-pr`: merge kararı `--watch` ekranından değil kontrol durum alanından okunur; koşulsuz `checks --watch ; merge` zinciri CI kırmızı bitse de birleştirir. `verify-done`: 'N dosya var' yüklenebilirlik demek değildir, dosyayı okuyan araçla sına. Bakımcı kuralı (`AGENTS.md`): çekirdek kimliği değişince sürüm, README değişiklik notu yerine yayın kataloğunda beyan edilir. Hafıza dosyaları mevcut makinede ezilmez; yeni dersler eklenir. Template reposunun bakım talimatındaki (`AGENTS.md`) kök dosya listesi güncellendi: ilk kurulum `aXet-Kur.cmd`, `kur.cmd`'nin terminal/onarım yolu olduğu, `proje-tamamla.cmd`, `GUNCELLE.md` ve üretilen `CHANGELOG.md` artık listede.
- **dosyalar:** `AGENTS.md`, `memory/MEMORY.md`, `memory/feedback_bash-heredoc-turkce-kacis.md`, `memory/feedback_github-actions-asili-kosu-pr-kapat-ac.md`, `memory/feedback_kanit-kapsam-ve-zaman-korunur.md`, `memory/feedback_karar-sormadan-once-erisilebilirlik-olc.md`, `memory/feedback_kendi-isini-yeniden-siniflandirip-kural-disina-cikma.md`, `memory/feedback_kullanicinin-bildigini-olcme-sor.md`, `memory/feedback_muafiyet-gerekcesinden-genis-olmasin.md`, `memory/feedback_olcum-onkosullu-risk-notu.md`, `memory/feedback_paylasilan-modulun-desenini-yeniden-turetme.md`, `memory/feedback_performans-onerisi-de-iddiadir.md`, `memory/feedback_sifir-sonuc-kanitla-once-kontrol-grubu.md`, `memory/feedback_sizinti-taramasi-arama-uzayi-git-deltasidir.md`, `memory/feedback_uyarlama-verisi-acik-kalem-degil.md`, `memory/feedback_yerel-suit-ci-ikizi-degil.md`, `memory/feedback_yesil-sinyal-kapsamini-sor.md`, `skills/commit-pr/SKILL.md`, `skills/gun-sonu/SKILL.md`, `skills/verify-done/SKILL.md`
- **test:** `python tests/run_tests.py -k skill`, `python tests/run_tests.py -k recall`
- **gerektirir:** —

### 0.5.10-09 · doctor: PowerShell betik politikası npm komutlarını engelliyorsa önceden uyarır (yetenek)

- **neden:** npm ile kurulan komutlar (npm, npx, ui5, fiori…) Windows'ta PATH'te görünse de PowerShell'in betik politikası `Restricted` ise PowerShell'de çalışmaz — 'running scripts is disabled' hatası verir. doctor artık bunu önceden söyler: hangi komutların etkilendiğini, cmd/Git Bash ile nasıl çalışacağını ve kalıcı çözüm olarak `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` ayarını gösterir; bu bir güvenlik ayarı olduğu için kararı sana bırakır, kendisi değiştirmez.
- **dosyalar:** `scripts/doctor.py`, `tests/test_doctor.py`
- **test:** `python tests/run_tests.py -k doctor`
- **gerektirir:** —

### 0.5.10-10 · Hata / öneri bildirimi: `%hata-bildir` kanıtlı ve kimliksiz bildirim hazırlar; GitHub hesabı gerekmez (yetenek)

- **neden:** aXet'te bir hata ya da önerin olduğunda artık `%hata-bildir` yazman yeterli: model bildirimi seninle birlikte hazırlar — aXet sürümü, klonun güncel olup olmadığı ve konunun yeni bir yayında düzeltilip düzeltilmediği, yeniden üretim adımları, kanıt (çıktı ve dosya:satır), çalıştığı bilinen bir karşılaştırma vakası ve neye bakılmadığı. Müşteri, sistem ve kişi bilgilerini temizler, son metni sana onaylatır ve projene kaydeder. GitHub hesabın varsa hazır formu doldurursun (önce aynı konu açılmış mı bakarsın); hesabın yoksa dosyayı aXet'i sana kuran kişiye iletmen yeterli, Issue'yu o açar. Model hiçbir şeyi kendi başına göndermez.
- **dosyalar:** `.github/ISSUE_TEMPLATE/config.yml`, `.github/ISSUE_TEMPLATE/hata-bildirimi.yml`, `README.md`, `docs/onboarding.md`, `skills/hata-bildir/SKILL.md`
- **test:** `python tests/run_tests.py -k skill`, `python tests/run_tests.py -k readme`
- **gerektirir:** —

### 0.5.10-11 · Bakımcı yayın taraması: kurum ve müşteri ad listesi koddan çıktı, yerel listeden okunuyor (düzeltme)

- **neden:** Yalnız bakımcıyı ilgilendirir; kullanıcı klonunda davranış değişmez. Yayın aracının sızıntı taraması, public depoya girmemesi gereken adları kendi kodunda yazılı tutuyordu — yani adı yakalayan desen adın kendisini yayınlıyordu. Artık bu adlar git'e girmeyen bir yerel listeden (ya da CI gizli değişkeninden) okunur. Liste yoksa tarama bunu açıkça "ölçülemedi" diye yazar ve gerçek yayın başlamaz; liste git'te izleniyorsa ya da geçersiz bir satır içeriyorsa araç durur ve deseni ekrana basmaz. Bu dosyadaki testler kullanıcı klonunda bakımcı klasörü olmadığı için atlanır. CI'daki aynı tarama listeyi depo gizli değişkeninden okur. Ayrıca tarama raporundaki satır numarası artık git'teki satırla aynı: bazı özel Unicode ayraçları içeren dosyalarda numara kayıyordu (tespit etkilenmiyordu).
- **dosyalar:** `.gitignore`, `tests/test_yayin_hazirla.py`, `tests/test_yayin_surumleri.py`, `.github/workflows/testler.yml`
- **test:** `python tests/run_tests.py -k yayin`
- **gerektirir:** —

### ★ 0.5.10-12 · SAP çekirdeği: standart veriye yazma sırası released API ile başlıyor (AXET-SAP-0.5.2) (kural)

- **neden:** Kesin yasak B değişmedi: standart tabloya doğrudan INSERT/UPDATE/DELETE/MODIFY hâlâ yok. Değişen yalnız izinli yolların sırası: önce released API (released RAP BO ile EML, released BAPI, released OData), sonra BAPI → RFC FM → BDC → kullanıcıdan manuel. Yazma kapısının red mesajı, oturum açılış özeti ve SAP alt görev brifingleri de yeni sırayı gösteriyor. Yazma kapısı yalnız doğrudan tablo yazımını reddeder; hangi API'nin seçildiğini zorlamaz (bunu inceleme maddesi BE-79 yakalar, 0.5.10-15). Çekirdek kimliği `AXET-SAP-0.5.2`: SAP projelerinde kesin yasak damgası "farklı" görünür ve `doctor` FAIL verir — `%guncelle-proje` ile `AGENTS.md` damgasını yenile, sonra yeni aXet oturumu aç. README artık damga yenilemesi için önce `%guncelle-proje`'yi gösterir (terminal yolu `new_project.py --sap`).
- **dosyalar:** `core/sap/00-sap.md`, `scripts/session_brief.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/std_dml_scan.py`, `skills-sap/sap-adt-foundation/tests/test_std_dml_scan.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-dev/references/role-briefs.md`, `README.md`
- **test:** `python tests/run_tests.py -k sap_stamp`, `python tests/run_tests.py -k sap_skill`, `python tests/run_tests.py -k session_brief`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k dml`, `python skills-sap/sap-adt-foundation/tests/run_tests.py -k gate`
- **gerektirir:** —

### 0.5.10-13 · Yeni: standart belgeye yazan kodda "EML mi, BAPI mi, OData mı?" karar ağacı (yetenek)

- **neden:** Standart bir belgeye ya da ana veriye (satış siparişi, teslimat, iş ortağı …) yazan kod gerektiğinde model tek bir sıralı ağaç izler: önce kodun hangi bağlamda koştuğu (commit kimde), sonra released RAP BO — EML'i seçmeden önce dört canlı teyit (BDEF var mı, operasyon açık mı, alan yazılabilir mi, metin/numara/muhatap tuzakları) — sonra released BAPI, released OData, release edilmemiş BAPI/FM, BDC, manuel. Her teyit adımında aXet'teki okuma komutu yazılı; aracı olmayan teyitlerde (OData `$metadata`) senden ekran ya da metin ister. Profil (`sap_profile`, `cleancore_policy`) hangi adımların açık olduğunu belirler; alan boşsa sana sorar. FM'in release durumunun ADT metadata'sında döndüğü ve modelin ağacı kendiliğinden bulup izlediği henüz ölçülmedi. Yapman gereken bir şey yok; `%sap-dev` bu işi kendisi yönlendirir.
- **dosyalar:** `skills-sap/sap-dev/references/write-api-selection.md`, `skills-sap/sap-dev/SKILL.md`, `skills-sap/sap-dev/references/coding-patterns.md`, `skills-sap/README.md`, `skills-sap/sap-intake-triage/references/modules/sd.md`
- **test:** `python tests/run_tests.py -k skill`, `python tests/run_tests.py -k readme`
- **gerektirir:** `0.5.10-12`

### 0.5.10-14 · RAP, klasik OData ve GUI skill'leri yazma karar ağacına bağlandı; released BO "operation not activated" satırı (kural)

- **neden:** Standart belge üzerinde RAP façade, SEGW DPC_EXT, iç OData çağrısı ya da GUI kaydından geliştirme yaparken ilgili skill artık aynı karar ağacına yönlendirir (0.5.10-13). Released BO'da "operation … is not activated" hatası için sorun giderme satırı eklendi: EML'i zorlamak yerine released BAPI, yoksa released OData.
- **dosyalar:** `skills-sap/sap-rap/SKILL.md`, `skills-sap/sap-rap/references/eml.md`, `skills-sap/sap-rap/references/layering-and-bdef.md`, `skills-sap/sap-rap/references/checklists.md`, `skills-sap/sap-rap/references/troubleshoot.md`, `skills-sap/sap-odata-backend/SKILL.md`, `skills-sap/sap-odata-backend/references/dpc-crud.md`, `skills-sap/sap-odata-backend/references/segw-service.md`, `skills-sap/sap-odata-backend/references/outbound-api-call.md`, `skills-sap/sap-gui-scripting/SKILL.md`, `skills-sap/sap-gui-scripting/references/handoff.md`, `skills-sap/sap-classic-abap/templates/classic-dynpro-dialog.prog.abap`, `skills-sap/sap-odata-backend/references/deep-insert-function-import.md`
- **test:** `python tests/run_tests.py -k skill`
- **gerektirir:** `0.5.10-13`

### 0.5.10-15 · TS'te "API seçimi" bölümü (6.4) ve yeni inceleme maddesi BE-79 (kural)

- **neden:** Standart nesneye yazan her geliştirmenin TS'inde 6.4 "API seçimi" tablosu zorunlu: değerlendirilen her yol (EML, BAPI, OData, FM, BDC), canlı durumu, released mı, commit kuralı, hata yönetimi, seçilen ve reddedilenlerin nedeni. TS yoksa aynı tablo sana sunulur ve paket notuna yazılır. `%sap-code-review` yeni BE-79 satırıyla gerekçesiz seçilmiş yazma yolunu uyarı (WARNING) olarak işaretler; BE-24'te sıra düzeltildi (released BAPI önce, sonra OData). BE-08: uzun metin kalıcılığı için `SAVE_TEXT … savemode_direct = 'X'` şartı RAP inceleme maddesine de yazıldı.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/templates/TS-template.md`, `skills-sap/sap-fs-ts-docs/references/ts-authoring.md`, `skills-sap/sap-fs-ts-docs/references/doc-checklist.md`, `skills-sap/sap-code-review/SKILL.md`, `skills-sap/sap-code-review/references/checklist-abap.md`, `skills-sap/sap-code-review/references/checklist-rap.md`, `skills-sap/sap-code-review/references/clean-core.md`, `skills-sap/sap-code-review/references/validator-map.md`
- **test:** `python skills-sap/sap-fs-ts-docs/tests/run_tests.py`, `python -m unittest discover -s skills-sap/sap-code-review/tests`
- **gerektirir:** `0.5.10-13`

### 0.5.10-16 · UI5: elle kurulan istek `sap-client` taşımalı (FE-48, UI-BOOT-06) (kural)

- **neden:** Manifest dışında kurulan ikinci OData modeli, varyant modeli ya da elle yazılan `fetch`/XHR isteği `sap-client`'ı kendiliğinden almaz. Aynı sunucunun iki client'ı aynı tarayıcıda açıkken bu istekler öbür client'ın verisini hata vermeden okuyup yazabilir. `%sap-ui5-fiori` ana modelin parametrelerini devralan hazır yardımcıyı ve iki client'la doğrulama yöntemini veriyor; büyük yük için önerilen ikinci model örneği (0.5.10-06) buna göre düzeltildi. UI5 alt görev brifingi artık `%sap-ui5-fiori`'ye yönlendirir ve bu kuralı taşır. Mevcut UI5 uygulamalarında `new ODataModel(`, `fetch(`, `XMLHttpRequest`, `sServiceUrl +` geçen yerleri tara (özellikle uygulamalar arasında kopyalanan kişiselleştirme/varyant yardımcısı).
- **dosyalar:** `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`, `skills-sap/sap-ui5-fiori/references/checklists.md`, `skills-sap/sap-ui5-fiori/references/list-grid-alv.md`, `skills-sap/sap-ui5-fiori/references/known-errors-ui5.md`, `skills-sap/sap-dev/references/role-briefs.md`, `memory/feedback_ui5-elle-kurulan-istek-sap-client.md`, `memory/MEMORY.md`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py`, `python tests/run_tests.py -k recall`
- **gerektirir:** `0.5.10-06`

### 0.5.10-17 · UI5 belge kilidi: sayfadan ayrılırken bırakma `fetch` + `keepalive` ile (FE-49, UI-SAVE-06) (kural)

- **neden:** Belge kilidini sayfadan ayrılırken bırakan senkron istek Chromium'da sunucuya hiç gitmiyordu (navigasyonda ölçüldü); kilit ancak zaman aşımıyla düşüyordu. Yeni yöntem `fetch` + `keepalive` + CSRF + client parametresi; kilit bırakıldıktan sonra kilit bayrağı da sıfırlanmalı, yoksa aynı kullanıcının başka sekmedeki kilidi düşebilir. Sekme kapatma ayırt edilemedi; Firefox, Safari ve FLP ölçülmedi. Belge kilidi kullanan ekranlarda bırakma kodunu yeni reçeteye çevir. Örnek kod ana modelin client parametresini 0.5.10-16'daki yardımcıyla alır (bu kalemle birlikte seçilir).
- **dosyalar:** `skills-sap/sap-ui5-fiori/references/freestyle-odata-v2.md`, `skills-sap/sap-ui5-fiori/references/checklists.md`, `skills-sap/sap-rap/references/draft-and-locks.md`, `memory/feedback_ui5-sayfadan-ayrilirken-senkron-xhr.md`, `memory/MEMORY.md`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py`, `python tests/run_tests.py -k recall`
- **gerektirir:** `0.5.10-16`

### 0.5.10-18 · `%hata-bildir`: Issue kapanış yorumunu görünce ne yapılır (yetenek)

- **neden:** Bakımcı bildirimleri artık yedi bölümlü bir kapanış yorumuyla kapatır: sonuç · yapılan · yapılmayan ve nedeni · senin yapacağın adımlar · dikkat · doğrulama · yeniden açma koşulu. `%hata-bildir` kapanışı görünce yapılacakları sıralar: yerel adımları sen uygularsın (`%guncelle` proje dosyalarını ve yerel ayarları değiştirmez), çıkarılan şeyi yerelde yeniden eklemezsin, düzeldiğini kendi makinende ölçer ve sonucu bildirim dosyasının `## Takip` bölümüne yazarsın; tutmuyorsa aynı Issue'ya yorum yazılır. Üretilemeyen bildirim de aynı yorumla kapanır. README'nin "Hata / öneri bildirme" bölümü de bu akışı anlatır.
- **dosyalar:** `skills/hata-bildir/SKILL.md`, `README.md`
- **test:** `python tests/run_tests.py -k hata`
- **gerektirir:** —

### 0.5.10-19 · İlk kurulum her yerde `aXet-Kur.cmd`: proje kısayolunun hata mesajı artık var olan dosyayı gösterir (düzeltme)

- **neden:** Projedeki `KURULUMU-TAMAMLA` kısayolu aXet klonunu bulamayınca "aXet'i kur.cmd ile kur" diyordu; oysa `kur.cmd` klonun içinde durur, klon yoksa o dosya da yoktur. Mesaj artık ilk kurulum dosyası `aXet-Kur.cmd`'yi (çift tık) gösterir. `%guncelle` ve `%onboard` açıklamaları da ilk kurulumu `aXet-Kur.cmd` olarak anlatır; `kur.cmd` klonun içindeki yerel onarım yoludur (bağlantısız yeniden kurulum, `-Sifirla`, `-Kaldir`). Mevcut projelerdeki kısayol `%guncelle-proje` ile yenilenir; yalnız bu hata mesajı değişti.
- **dosyalar:** `scripts/yeni_proje.py`, `tests/test_proje_tamamla.py`, `skills/guncelle/SKILL.md`, `skills/onboard/SKILL.md`
- **test:** `python tests/run_tests.py -k z70`, `python tests/run_tests.py -k skill`
- **gerektirir:** —

## v0.5.9 — 2026-09-25

### ★ 0.5.9-01 · SAP çekirdeği: standart objeler yalnız okunur; append ve Z DTEL'ini AI yaratmaz (AXET-SAP-0.5.1) (kural)

- **neden:** Standart DDIC objesi, program, FM, sınıf, BAdI, CDS ve mesaj sınıfı yalnız okunur; enhancement ve metin değişikliği de buna dahil. Standart tabloya append eklemek ve append alanının Z DTEL'ini ya da domain'ini yaratmak kullanıcıya bırakılır: adları sen versen de AI yaratımı üstlenmez, sen yaratınca sonucu sistemden okuyup doğrular. Çekirdek kimliği `AXET-SAP-0.5.1`: SAP projelerinde `%guncelle-proje` ile `AGENTS.md` damgasını yenile, sonra yeni aXet oturumu aç.
- **dosyalar:** `core/sap/00-sap.md`, `skills-sap/sap-dev/SKILL.md`, `skills-sap/sap-dev/references/naming.md`, `skills-sap/sap-dev/references/role-briefs.md`, `skills-sap/sap-cds-ddic/SKILL.md`, `skills-sap/sap-cds-ddic/references/domain-dtel.md`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sap-abapgit-delivery/SKILL.md`, `templates/package/.rules.md.tmpl`, `tests/test_sap_skill_bilgi.py`
- **test:** `python tests/run_tests.py -k kanonik_yasak_a`
- **gerektirir:** —

### ★ 0.5.9-02 · SAP yazma kapısı standart objeyi genişleten kaynağı reddeder (güvenlik)

- **neden:** Z adlı bir objenin kaynağı standart bir objeyi genişletebiliyordu (`extend type`, `extend view`, `annotate view`, BDEF `extension`) ve kapı bunu geçiriyordu. Artık yazma anahtarı açık ve bağlantı DEV olsa bile `ADR_0005_A` ile reddedilir; hedef çözülemezse de red verilir. Aynı tarama `adt_push_source`'ta ve abapGit `check`/`pack` adımlarında da çalışır.
- **dosyalar:** `skills-sap/sap-abapgit-delivery/SKILL.md`, `skills-sap/sap-abapgit-delivery/references/abapgit-delivery.md`, `skills-sap/sap-abapgit-delivery/scripts/abapgit_zip.py`, `skills-sap/sap-abapgit-delivery/tests/run_tests.py`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/scripts/sap_adt_cli.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/hints.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/std_ext_scan.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`, `skills-sap/sap-adt-foundation/tests/test_std_ext_gate.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k std_ext`, `python skills-sap/sap-abapgit-delivery/tests/run_tests.py`
- **gerektirir:** —

### ★ 0.5.9-03 · UI5 deploy artık SAP yazma kapısından geçer (davranış değişikliği) (güvenlik)

- **neden:** UI5 uygulamasını SAP'ye deploy etmek hiçbir kapıdan geçmiyordu. Artık diğer SAP yazmalarıyla aynı kapıdan geçer: SAP yazma anahtarı açık olmalı, çağrıda `--sap-write` ve kapsam beyanı (S0/S1 gerekçe ya da S2 intake) bulunmalı, bağlantı DEV olmalı, `ui5-deploy.yaml` hedefi `.conn_adt` ile aynı sistemi göstermeli (port farkı bile reddedilir), oturum dili projenin ana diliyle aynı olmalı ve `$TMP` dışı pakette transport numarası dolu olmalı. Biri eksikse deploy build'den önce durur ve sebebini söyler.
- **dosyalar:** `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-ui5-fiori/SKILL.md`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `skills-sap/sap-ui5-fiori/scripts/_bspnet.py`, `skills-sap/sap-ui5-fiori/scripts/deploy_ui.py`, `skills-sap/sap-ui5-fiori/tests/test_deploy_ui.py`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py`
- **gerektirir:** —

### ★ 0.5.9-04 · İzin kuralları: paket yöneticisiyle kapısız deploy/undeploy engellenir (güvenlik)

- **neden:** `npm`/`pnpm`/`yarn`/`bun` ile `deploy`/`undeploy` betiği ya da `ui5 build … ui5-deploy.yaml` çağırmak SAP yazma kapısını atlıyordu. 20 yeni yasak eklendi (toplam 82 bash kuralı). SAP'ye UI5 yazmanın yolu kapılı `deploy_ui.py deploy`'dur; onu zincirsiz çağır. Takma ad, bayrak ve tırnak birleşimleri hâlâ yakalanmıyor: izin kuralı güvenlik sınırı değildir. Yeni aXet oturumunda etkin olur.
- **dosyalar:** `config/permissions.json`, `tests/test_install.py`, `README.md`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`
- **test:** `python tests/run_tests.py -k PaketYoneticisiDeploy`
- **gerektirir:** —

### 0.5.9-05 · Mesaj sınıfından mesaj silme gerçekten siler (düzeltme)

- **neden:** `adt_msgclass_write` silinecek mesajı gövdeden çıkarıyordu; SAP bu durumda başarı döner ama mesajı silmez. Artık silme SAP'nin beklediği biçimde gönderilir, kilit altında canlı kaynak yeniden okunur ve sonuç okunarak doğrulanır. Olmayan numara, tüm sınıfı silme, dil uyuşmazlığı ve aynı çağrıda silme ile yazma yazmadan önce reddedilir. Metni olmayan mesaja artık `None` yazılmaz. Canlı SAP'de bu araçla ölçülmedi.
- **dosyalar:** `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/msgclass.py`, `skills-sap/sap-adt-foundation/tests/test_msgclass_domain.py`, `skills-sap/sap-cds-ddic/references/message-class.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k msgclass`
- **gerektirir:** —

### 0.5.9-06 · `%recall` tek kelimelik aramada da sonuç bulur (düzeltme)

- **neden:** Eşik sabit olduğu için tek kelimelik sorgu (ör. `transport`) boş dönüyordu. Eşik artık terim sayısına göre ölçeklenir, çok kayıtta geçen genel terimler sayıma katılmaz ve indekste önek eşleşmesi var (`transports` ↔ `transport`). `--esik N` ile elle verilebilir.
- **dosyalar:** `skills/recall/SKILL.md`, `skills/recall/scripts/recall.py`, `tests/test_recall.py`
- **test:** `python tests/run_tests.py -k recall`
- **gerektirir:** —

### 0.5.9-07 · Belge düzeltmeleri: proje denetimi sözleşmesi ve NSDM tuzağı (düzeltme)

- **neden:** `validators-local/README.md` denetim betiğine verilen değişkeni artık doğru anlatıyor: değişken dosya listesinin kendisini değil, listeyi içeren dosyanın yolunu verir. CDS rehberindeki NSDM bölümü ölçümle düzeltildi: view entity de replacement tuzağına düşer, MARC da replacement'tır (yalnız stok ve miktar alanları etkilenir); doğrulamada miktar toplamı kontrol grubuyla karşılaştırılır.
- **dosyalar:** `skills-sap/sap-cds-ddic/SKILL.md`, `skills-sap/sap-cds-ddic/references/cds.md`, `skills-sap/sap-cds-ddic/references/checklists.md`, `templates/project/validators-local/README.md`
- **test:** —
- **gerektirir:** —

### 0.5.9-08 · Kurulum 3 adım: çift tık kurulum, `%guncelle` paket adımı, bilgi veren KURULUMU-TAMAMLA (yetenek)

- **neden:** Kurulum üç adıma indi: `aXet-Kur.cmd`'ye çift tıkla → aXet içinde `%guncelle` → `%yeni-proje` ya da `%guncelle-proje`, sonra proje klasöründeki `KURULUMU-TAMAMLA`'ya çift tıkla. Kurulum eksik programları tek listede söyler, Git'i ve Python'u bilinen klasörlerde de arar, git kimliğini sorar. `%guncelle` her turda SAP Python paketlerini denetler (klon güncel olsa da). `KURULUMU-TAMAMLA` soru sormaz, Not Defteri açmaz: doldurulacak `conn\DEV.env` dosyasını tam yoluyla söyler, doldurup tekrar çift tıklayınca bağlantıyı kurar. Terminal yolu ve sorun giderme `docs/onboarding.md` §5'e taşındı.
- **dosyalar:** `GUNCELLE.md`, `README.md`, `aXet-Kur.cmd`, `docs/onboarding.md`, `kur.ps1`, `proje-tamamla.cmd`, `scripts/conn_sablon.py`, `scripts/doctor.py`, `scripts/guncelle_proje.py`, `scripts/install.py`, `scripts/yeni_proje.py`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sistem/SKILL.md`, `skills/guncelle-proje/SKILL.md`, `skills/guncelle/SKILL.md`, `skills/onboard/SKILL.md`, `skills/yeni-proje/SKILL.md`, `templates/project-sap/conn/README.md`, `tests/_helpers.py`, `tests/test_doctor.py`, `tests/test_guncelle_proje.py`, `tests/test_install.py`, `tests/test_kur.py`, `tests/test_proje_tamamla.py`, `tests/test_yeni_proje.py`
- **test:** `python tests/run_tests.py -k proje_tamamla`, `python tests/run_tests.py -k PaketAdimi`
- **gerektirir:** —

### 0.5.9-09 · README sadeleşti; izin kuralı ayrıntıları `docs/izin-kurallari.md`'de (düzeltme)

- **neden:** README'nin "Bilinen sınırlar" bölümü kullanıcının bilmesi gereken kısa maddelere indi; izin desenlerinin eşleşme kuralları, ölçümleri, bilinçli açıkları ve yanlış pozitifleri kelimesi kelimesine yeni `docs/izin-kurallari.md` belgesine taşındı, diğer maddelerin olguları README'de kısaltılarak korundu. Kaldırılmış olan klon yazma korumasını hâlâ varmış gibi anlatan eski madde silindi. "Yapı" bölümü güncel klasörleri gösteriyor.
- **dosyalar:** `README.md`, `docs/izin-kurallari.md`, `skills-sap/sap-ui5-fiori/references/deploy-and-local-run.md`, `tests/test_install.py`
- **test:** `python tests/run_tests.py -k Readme`, `python tests/run_tests.py -k IlkKurulumCmd`
- **gerektirir:** —

### 0.5.9-10 · Yayın kataloğu, README sürüm satırı ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir. README'nin başındaki `Sürüm:` satırı artık her yayında yayın etiketiyle yazılır (önceki yayınlarda elle yazılmış `0.3.0` kalmıştı); satır yoksa yayın durur.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `README.md`, `tests/test_yayin_surumleri.py`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.5.8 — 2026-09-24

### ★ 0.5.8-01 · `%guncelle` geri alma elle düzenlediğin dosyayı artık ezmez (düzeltme)

- **neden:** Güncellemeden sonra elle değiştirdiğin bir dosya, geri alma (`geri-al`) sırasında hiçbir kopyası kalmadan eski hâline dönüyordu. Artık o içerik başka yerde yoksa önce yanına `.yerel` uzantılı kopya olarak saklanır, sonra geri alınır; motorun kendi yazdığı içerik için kopya üretilmez.
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k Z82`, `python tests/run_tests.py -k geri_al`
- **gerektirir:** —

### 0.5.8-02 · `%guncelle` yapılacak iş yokken iz bırakmaz (düzeltme)

- **neden:** Klon zaten güncelken de her turda bir geri dönüş etiketi ve yerel anlık commit bırakılıyordu. Ön kontrol artık bekleyen yayın kalemi olup olmadığını ölçer; yoksa `Klon güncel:` deyip biter, etiket ve commit atılmaz. Önceki boş turlardan kalan `guncelle-oncesi-*` etiketleri olduğu gibi durur.
- **dosyalar:** `scripts/guncelle.py`, `GUNCELLE.md`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k Z69`, `python tests/run_tests.py -k Onkontrol`
- **gerektirir:** —

### 0.5.8-03 · `%guncelle` geçici klasörü proje dışında tek komutla açar (düzeltme)

- **neden:** Geçici çalışma klasörü proje klasörünün içinde boş `c\...` klasörleri bırakabiliyordu. Klasör artık hazır tek bir komutla `%LOCALAPPDATA%\Temp` altında açılır; klona ya da `.axet-code` içine düşerse durur.
- **dosyalar:** `skills/guncelle/SKILL.md`, `tests/test_guncelle_baslatici.py`
- **test:** `python tests/run_tests.py -k TmpOlustur`
- **gerektirir:** —

### 0.5.8-04 · Çekirdek: alt ajan brifinginde iş türü ve bağımsız inceleme kuralı (AXET-CORE-0.7.0) (kural)

- **neden:** Alt ajana iş verirken işin türü (bağımsız inceleme mi, yazma mı) yazılır; incelemede önceki bulgular verilmez ve incelenecek hâl commit ya da dosya hash'iyle sabitlenir. Kabuk ortamı notuna `/c/...` yol biçimi ve `$(date …)` uyarısı eklendi. Çekirdek kimliği `AXET-CORE-0.7.0`: yeni aXet oturumu aç.
- **dosyalar:** `core/00-temel.md`
- **test:** `python tests/run_tests.py -k cekirdek_satir_siniri`
- **gerektirir:** —

### 0.5.8-05 · SAP yazmada aynı hata üst üste tekrarlanınca kesici devreye girer (yetenek)

- **neden:** Aynı objeye aynı yazma hatası 2 saat içinde 3 kez alınınca SAP yazma aracı durur ve yeniden denemeden önce sebebin çözülmesini ister (`failure_streak`). Durum `.axet-code/sap-write-failures.json` dosyasında tutulur; dosya okunamazsa kesici devreye girmez ve uyarı basar.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/write_failures.py`, `skills-sap/sap-adt-foundation/scripts/sap_adt_cli.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/hints.py`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/tests/test_patinaj_kesici.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k Patinaj`
- **gerektirir:** —

### 0.5.8-06 · SAP'ye kaynak gönderilirken silinecek satırlar önceden uyarılır (yetenek)

- **neden:** Push, yazmadan önce zaten okuduğu canlı kaynakla yeni kaynağı karşılaştırır. Canlıda olup yeni kaynakta olmayan satır varsa yanıta `removed_lines_warning` (sayı + en çok 5 örnek) ve bir uyarı eklenir; yazma durmaz. Model bu satırları gösterir, onaysız tekrar yazmaz. Kasıtlı silmede de uyarı çıkar. Canlı SAP'de ölçülmedi.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/populate.py`, `skills-sap/sap-adt-foundation/tests/test_pull_before_edit.py`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k PullBefore`
- **gerektirir:** —

### 0.5.8-07 · `doctor` commit'lenmemiş proje kural ve denetim dosyalarını gösterir (yetenek)

- **neden:** Proje denetimleri (`validators-local/**/*.py`) ve paket `.rules.md` dosyaları yalnız commit anında denetleniyor; commit'lenmemiş hâlleri o ana kadar sessizce kullanılıyordu. `doctor` ve oturum açılışı artık bunları UYARI olarak listeler.
- **dosyalar:** `scripts/doctor.py`, `tests/test_doctor.py`, `tests/test_guncelle_proje.py`
- **test:** `python tests/run_tests.py -k CommitsizKural`
- **gerektirir:** —

### 0.5.8-08 · Eski Python sürümünde net mesaj; eşik her yerde 3.12 (düzeltme)

- **neden:** Python kurulu ama sürümü eskiyse kurulum 'bulunamadı' diyordu. Artık 'sürümü yetersiz (bulunan X; gerekli 3.12+)' der. `yeni-proje.cmd` ve `proje-tamamla.cmd` eski Python ile yarım koşmak yerine açıkça durur; `doctor` Python eşiği 3.9'dan 3.12'ye çıktı (kurulumla eşit, testle zorlanır).
- **dosyalar:** `scripts/install.py`, `kur.ps1`, `yeni-proje.cmd`, `proje-tamamla.cmd`, `tests/test_install.py`, `tests/test_kur.py`
- **test:** `python tests/run_tests.py -k PythonAsgari`
- **gerektirir:** —

### 0.5.8-09 · Ekran üreteci kitinde FM imza tablosu denetime bağlandı (düzeltme)

- **neden:** `screen-gen-kit.md` içindeki FM parametre tablosu FM-IMZA bloğuna alındı; tablo kaynakla ayrışırsa imza denetimi bunu yakalar.
- **dosyalar:** `skills-sap/sap-classic-abap/references/screen-gen-kit.md`
- **test:** `python skills-sap/sap-fs-ts-docs/scripts/check_fm_signature_doc_sync.py skills-sap/sap-classic-abap/references/screen-gen-kit.md --kaynak-kok skills-sap/sap-classic-abap/templates/screen-gen`
- **gerektirir:** —

### 0.5.8-10 · Kurulum bulduğu Python'u kullanıcı PATH'ine kendisi ekler (yetenek)

- **neden:** Python kurulu ama `python` komutu çalışmıyorsa (PATH'te yok ya da Microsoft Store kısayolu önde) kurulum bulduğu Python'un klasörünü kullanıcı PATH'inin başına ekler ya da başa taşır. Yönetici gerekmez; mevcut girdilerin metni değişmez; sanal ortam değil asıl kurulum eklenir; `kur.cmd -Kaldir` yalnız kurulumun eklediğini geri alır (klonu silmeden önce çalıştır). `yeni-proje.cmd` ve `proje-tamamla.cmd` `python` yoksa `py -3` ile çalışır. Yeni terminal ve yeni aXet oturumu aç.
- **dosyalar:** `kur.ps1`, `.gitignore`, `yeni-proje.cmd`, `proje-tamamla.cmd`, `README.md`, `docs/onboarding.md`, `tests/test_kur.py`, `tests/test_install.py`
- **test:** `python tests/run_tests.py -k z98`, `python tests/run_tests.py -k KurPythonYolu`
- **gerektirir:** —

### 0.5.8-11 · Kurulum SAP için gereken Python paketlerini kendisi kurar (yetenek)

- **neden:** SAP bağlantısı `requests`, `urllib3` ve `python-dotenv` paketleri olmadan açılmıyordu ve kurulum bunları kurmuyordu. Kurulum (ve `scripts/install.py`'nin değiştiği güncellemeler) eksik olanları `pip install --user` ile kurar. İnternet ya da şirket proxy'si engellerse kurulum durmaz, ne yapılacağını söyler. `doctor` eksik paketi adıyla gösterir; sürüm alt sınırı denetlenmez.
- **dosyalar:** `scripts/install.py`, `scripts/doctor.py`, `scripts/session_brief.py`, `kur.ps1`, `README.md`, `docs/onboarding.md`, `tests/_helpers.py`, `tests/test_doctor.py`, `tests/test_install.py`, `tests/test_kur.py`
- **test:** `python tests/run_tests.py -k Paket`, `python tests/run_tests.py -k z101`
- **gerektirir:** —

### 0.5.8-12 · Yayın kataloğu ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.5.7 — 2026-09-23

### 0.5.7-01 · SAP projesinde `conn/README.md` artık makine yolu taşımaz (düzeltme)

- **neden:** `conn/README.md` git'e açık tutulan tek `conn/` dosyasıdır; şablon ona aXet klonunun mutlak yolunu (kullanıcı adı dahil) yazıyordu ve dosya commit'lenirse bu yol proje geçmişine giriyordu. Parolasız bağlantı kurma komutu artık `$HOME\axet` ile yazılır (varsayılan dışı kurulum için not var). Mevcut projede `%guncelle-proje` dosyayı yeniler; kendi elinle değiştirdiysen sorar.
- **dosyalar:** `templates/project-sap/conn/README.md`, `tests/test_new_project.py`, `tests/test_proje_tamamla.py`
- **test:** `python tests/run_tests.py -k conn_readme`, `python tests/run_tests.py -k test_proje_tamamla`
- **gerektirir:** —

### 0.5.7-02 · Git kimliği: kurulum belgesinde anlatılır, `doctor` tanımsızsa söyler (yetenek)

- **neden:** Git kimliği (`user.name`/`user.email`) tanımsızsa git adresi Windows hesabından türetir ve commit hata vermeden o adresle atılır; proje uzak sunucuya push edilirse bu adres geçmişe girer. README ve `docs/onboarding.md` bir kez yapılacak `git config --global` adımını anlatır (GitHub hesabı gerekmez). `doctor.py` kimlik tanımsızsa projede remote varsa uyarır (WARN), yoksa bilgi verir (INFO); adresi basmaz, çıkış kodunu değiştirmez.
- **dosyalar:** `README.md`, `docs/onboarding.md`, `scripts/doctor.py`, `tests/test_doctor.py`
- **test:** `python tests/run_tests.py -k GitKimlik`
- **gerektirir:** —

### 0.5.7-03 · `%sap-fs-ts-docs`: yedi doküman dersi kontrol listesine girdi + FM imzası ↔ doküman denetimi (yetenek)

- **neden:** Yeni kontrol listesi maddeleri: defter tasarımında giriş/tüketim/düzeltme üçlüsü (DOC-FS-08), rapor dokümanı kaynak uygulamanın kuralını anlatmaz (DOC-CR-04), veri göçü yapılmadan "eski alan boştur" denmez (DOC-CR-05), doküman turu donmuş koda göre yapılır (DOC-CR-06), teslim paketinin içi ölçülür (DOC-CR-07), FM imzası dokümanla eş (DOC-TS-08, build sonrası); alıntı metin onaya götürülmez; FS/TS teslim biçimi varsayılanı. Yeni `scripts/check_fm_signature_doc_sync.py`: dokümandaki `<!-- FM-IMZA: FM -->` bloğunu kaynaktaki FM imzasıyla karşılaştırır (EKSİK/HAYALET); tanıyamadığı imzada sessiz kalmaz, ÖLÇÜLEMEDİ der.
- **dosyalar:** `skills-sap/sap-fs-ts-docs/SKILL.md`, `skills-sap/sap-fs-ts-docs/references/doc-checklist.md`, `skills-sap/sap-fs-ts-docs/references/fs-authoring.md`, `skills-sap/sap-fs-ts-docs/references/kd-authoring.md`, `skills-sap/sap-fs-ts-docs/references/traceability.md`, `skills-sap/sap-fs-ts-docs/references/ts-authoring.md`, `skills-sap/sap-fs-ts-docs/scripts/check_fm_signature_doc_sync.py`, `skills-sap/sap-fs-ts-docs/tests/_common.py`, `skills-sap/sap-fs-ts-docs/tests/test_fm_signature_doc_sync.py`, `skills-sap/sap-fs-ts-docs/tests/test_skill_structure.py`
- **test:** `python skills-sap/sap-fs-ts-docs/tests/run_tests.py`
- **gerektirir:** —

### 0.5.7-04 · Yayın kataloğu ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.5.6 — 2026-09-23

### 0.5.6-01 · `%guncelle`: silinen içerik yedeklenir, kapanış diski yeniden ölçer, zaman damgaları saat dilimli (düzeltme)

- **neden:** Motorun sildiği ya da yerine başkasını koyduğu dosyalar artık önce `.yerel` uzantılı yedeğe alınır; yedeksiz içerik kaybı kalmadı. `kapanis` her dosyayı diskten yeniden ölçer: `dogrulandi` kaydı diskle tutmuyorsa (dosya elle değiştirilmiş ya da silinmiş, çakışma işareti kalmış) kayıt kalıcı olarak `uygulandi`ya düşer, kalem `--kabul` ile bile `uygulandi` diye mühürlenmez ve eksik satırı ne yapılacağını söyler (`isaretle`/`uygula` ile yeniden işaretle). Bir kalem ancak KENDİ dosyaları indiğinde kapanır; başka kalemin dosyası yüzünden yanlışlıkla kapanmaz. Zaman damgaları saat dilimiyle yazılır; eski dilimsiz damgalar yerel saat sayılır (yaz saati/farklı saat dilimli makinede yanlış "süresi doldu" kararı kalmadı). Tabanı bilinmeyen taşıma (VTB) kartı eklendi.
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`, `guncelle/kartlar/V1R.md`, `guncelle/kartlar/V4R.md`, `guncelle/kartlar/V6.md`, `guncelle/kartlar/VTB.md`
- **test:** `python tests/run_tests.py -k guncelle`
- **gerektirir:** —

### 0.5.6-02 · Proje kurulumunun kullanıcı adımları tek çift tıklama: `KURULUMU-TAMAMLA.cmd` + `%sistem` (yetenek)

- **neden:** `%yeni-proje` sonunda kullanıcıya tek tek kopyalatılan dört komutun yerine proje klasörüne `KURULUMU-TAMAMLA.cmd` bırakılır. Çift tıklayınca sırayla: SAP bağlantı şablonları (`conn\DEV.env`, `conn\QA.env`) Notepad'de açılır — parola pencereye sorulmaz, sohbete girmez; doldurulunca DEV etkinleşir; proje ayarlarının (davranış yüzeyi) onayı sorulur; `doctor` koşar; aXet'i projede açmayı önerir. Onay YALNIZ çift tıklanan pencerede verilir: girdisi yönlendirilmiş (ör. `echo E | …`) çağrıda onay sorulmaz, böylece aXet oturumu kendi değişikliğini onaylayamaz. Tekrar çalıştırmak güvenlidir. Birden çok SAP sistemi arasında geçiş için `%sistem` ("QA'ya geç"). Şablon `.gitignore`'u kısayolu git'e kapatır (makineye özgü yol taşır).
- **dosyalar:** `proje-tamamla.cmd`, `scripts/conn_sablon.py`, `scripts/yeni_proje.py`, `skills-sap/README.md`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sistem/SKILL.md`, `skills/yeni-proje/SKILL.md`, `skills/onboard/SKILL.md`, `templates/project-sap/conn/README.md`, `templates/project/.axetcode-denylist`, `templates/project/.gitignore`, `guncelle/harita.json`, `docs/onboarding.md`, `README.md`, `tests/test_proje_tamamla.py`, `tests/test_yeni_proje.py`
- **test:** `python tests/run_tests.py -k proje_tamamla`, `python tests/run_tests.py -k yeni_proje`
- **gerektirir:** —

### 0.5.6-03 · `%guncelle-proje` kurulum kısayolunu mevcut SAP projelerine de getirir (yetenek)

- **neden:** `KURULUMU-TAMAMLA.cmd` yalnız yeni kurulan projeye yazılıyordu. Artık `%guncelle-proje` planında ayrı bir kalemdir: eksikse yazılır; aXet'in yazdığı ama eskimiş (ör. klon yolu değişmiş) kısayol yedeklenip yenilenir; elle yazılmış (işaretsiz) dosyaya DOKUNULMAZ, yalnız bilgi verilir. Kısayol git'e kapalı değilse uyarı çıkar (commit etme — makineye özgü yol taşır). `geri-al` kısayolu da kapsar. Bu sürümden sonra SAP projelerinde `%guncelle-proje`yi koşun.
- **dosyalar:** `scripts/guncelle_proje.py`, `skills/guncelle-proje/SKILL.md`, `tests/test_guncelle_proje.py`
- **test:** `python tests/run_tests.py -k guncelle_proje`
- **gerektirir:** `0.5.6-02`

### 0.5.6-04 · Hafıza: projeye bağlayıcı kural AGENTS.md'ye yazılır; `%recall` kayıt gövdelerini ve paket kurallarını da tarar (kural)

- **neden:** "Bu projede hep böyle yap" türü kurallar yalnız hafızaya yazılıyor, proje `AGENTS.md`'si boş kalıyordu. `%remember` artık üçüncü kapsamı bilir: bağlayıcı kural EK olarak `AGENTS.md` "Proje kuralları"na kısa madde (onayı kullanıcı verir). `%recall` yalnız indeks satırlarını değil kayıt gövdelerini ve `<source_root>/**/.rules.md` dosyalarını da tarar, zayıf eşleşmeleri "düşük güven" diye ayrı listeler. SAP'de Z obje adı önermeden önce paketin `.rules.md` adlandırma kuralı okunur; hafızayla çelişirse ikisi gösterilip sorulur. Çekirdek kimlikleri: `AXET-CORE-0.6.0`, `AXET-SAP-0.5.0` — SAP projelerinde kesin yasak damgası bu yüzden "farklı" görünür (`doctor` FAIL); `%guncelle-proje` damgayı yeniler, ardından proje ayarlarını yeniden onaylayın (`KURULUMU-TAMAMLA.cmd`).
- **dosyalar:** `core/00-temel.md`, `core/sap/00-sap.md`, `skills/recall/SKILL.md`, `skills/recall/scripts/recall.py`, `skills/remember/SKILL.md`, `skills-sap/sap-dev/SKILL.md`, `templates/project/AGENTS.md`, `scripts/yeni_proje.py`, `tests/test_recall.py`
- **test:** `python tests/run_tests.py -k recall`, `python tests/run_tests.py -k yeni_proje`
- **gerektirir:** —

### 0.5.6-05 · Uzak deposu olmayan projede dal birleştirme tarifi; cevapsız onay = HAYIR (kural)

- **neden:** Remote'suz (yalnız yerel) projede dalın `main`'e nasıl döneceği yazılı değildi. `%commit-pr` yerel repoda: açık onay → doğrulama → `git merge --no-ff` → çakışmada DUR (kendiliğinden çözme yok) → yalnız `git branch -d`. `%gun-sonu` remote yoksa push da birleştirme de yapmaz. Onay sorusu cevapsız kalırsa ya da araç etkileşimsiz ortam bildirirse ("best judgment") cevap HAYIR sayılır: geri alınamaz iş yapılmaz, bekleyen karar raporlanır.
- **dosyalar:** `core/00-temel.md`, `skills/commit-pr/SKILL.md`, `skills/gun-sonu/SKILL.md`, `tests/test_yerel_birlestirme.py`
- **test:** `python tests/run_tests.py -k yerel_birlestirme`
- **gerektirir:** —

### ★ 0.5.6-06 · İzin: birleşmemiş dalı zorla silen `git branch` biçimleri engellendi (güvenlik)

- **neden:** `git branch -df`, `-fd`, `-fD`, `-D`, `--delete --force` gibi eşdeğer yazımlar izin kuralının dışında kalıyordu ve birleşmemiş bir dal (içindeki commit'lerle) sorgusuz silinebiliyordu (ölçüldü). 12 yeni `deny` deseni bu biçimleri kapatır; `git branch -d` (birleşmiş dal) serbest kalır. Yeni izin kuralları global config'e ancak `install.py` (ya da `kur.cmd`) yeniden koşulup aXet kapatılıp açılınca etkin olur.
- **dosyalar:** `config/permissions.json`, `tests/test_install.py`, `README.md`
- **test:** `python tests/run_tests.py -k install`
- **gerektirir:** —

### 0.5.6-07 · Kurumsal kurulum: eksik araç için winget yerine şirket yazılım merkezi (düzeltme)

- **neden:** Kurulum eksik Git/Python'u winget ile kurmayı öneriyordu; şirket bilgisayarında bu yoldan gelen sürüm kurum izinli olmayabiliyor. Artık `kur.ps1` varsayılanda winget ÇAĞIRMAZ: eksik aracı şirketinin yazılım merkezinden (Software Center / Company Portal) kurmanı ya da BT'den istemeni, sonra YENİ bir PowerShell açıp komutu tekrar çalıştırmanı söyler (resmi indirme adresiyle). Eski soru akışı isteyene `-Winget` ile açıktır. `yeni-proje.cmd`, `proje-tamamla.cmd` ve `install.py` ripgrep ipucu aynı dili kullanır.
- **dosyalar:** `kur.ps1`, `kur.cmd`, `yeni-proje.cmd`, `proje-tamamla.cmd`, `scripts/install.py`, `tests/test_kur.py`, `README.md`, `docs/onboarding.md`, `skills/onboard/SKILL.md`
- **test:** `python tests/run_tests.py -k kur`, `python tests/run_tests.py -k install`
- **gerektirir:** —

### 0.5.6-08 · Çift tıklamalık ilk kurulum dosyası `aXet-Kur.cmd` (yetenek)

- **neden:** Terminal kullanmayan biri için: `aXet-Kur.cmd`yi indir (ya da ekibinden al) ve çift tıkla. README'deki tek satırın aynısını yapar, sonucu sade bir mesajla yazar ve pencereyi açık tutar. Seçenekler aynen geçer (`aXet-Kur.cmd -DenemeModu` hiçbir şey kurmaz). README "Değişiklik notu" artık bu dosyaya (CHANGELOG) yönlendirir; günlük kullanım listesine `%sistem` ve `%guncelle-proje` eklendi.
- **dosyalar:** `aXet-Kur.cmd`, `README.md`, `docs/onboarding.md`, `guncelle/harita.json`, `tests/test_kur.py`, `tests/test_yayin_hazirla.py`, `tests/test_yayin_surumleri.py`
- **test:** `python tests/run_tests.py -k kur`, `python tests/run_tests.py -k yayin`
- **gerektirir:** —

### 0.5.6-09 · Yayın kataloğu ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.5.5 — 2026-09-22

### 0.5.5-01 · `%guncelle`: ertelenen kalem sonraki güncellemede yeniden önerilir; bekleyen önkoşul kendiliğinden seçilir (yetenek)

- **neden:** Ertelenen (`atlandi/ertelendi`) bir kalem bugüne kadar bir daha önerilmiyordu; ona bağlı her kalem seçildiğinde yalnız uyarı çıkıyordu. Artık ertelenen kalem sonraki planda yeniden önerilir (planda "yeniden önerildi" notu) ve içeriği indiğinde eski erteleme kaydı temizlenir; `--kabul` ile açık bırakılan kalem kapalı kalır. Seçtiğin bir kalemin planda bekleyen önkoşulu varsa `sec` onu da kendiliğinden seçer ve bunu tek satırla söyler; önkoşulu `--cikar` ile dışladıysan ya da önkoşul planda yoksa durur ve nedenini yazar. `--cikar` paket adını da kabul eder. Dosyası sonraki bir kaleme geçmiş (ya da yeniden adlandırılmış bir dosyanın yeni yolunu beyan eden) kalem, o dosya gerçekten indirilmeden karşılanmış sayılmaz; v0.5.4'te taşıma ertelendiğinde böyle bir kalem yanlışlıkla `is-yok` diye kapanabiliyordu. Önkoşulun dosyasını devralan kalemi `--cikar` ile dışlarsan kalem kapanmaz, ertelenmiş kalır; kalıcı kapatmak yalnız `kapanis --kabul` ile olur. Test takımında kalıtım yüzünden aynı testleri iki alt sınıfta yeniden koşan kopyalar kaldırıldı (bu dosyada 56 kopya) (davranış değişmedi, takım kısaldı).
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k guncelle`, `python tests/run_tests.py -k yayin`
- **gerektirir:** —

### 0.5.5-02 · Tarayıcı hazırlığı: süre sınırı, kesinti ve geçici dosya düzeltmeleri; `kd_ortam` kilitli dosyada yeniden dener (düzeltme)

- **neden:** Tarayıcı hazırlığının en kötü durumdaki toplam süresi kurulumun ona tanıdığı süreyi aşabiliyordu; artık adımlar ortak bir süre bütçesini paylaşır ve kurulum adımı buna göre bekler. Ctrl+C ile kesildiğinde arka planda kalan npm süreçleri de kapatılır. Kapanmayan bir yardımcı süreç yüzünden geçici klasörde kalan `axet-cikti-*`/`axet-tarayici-*` dizinleri bir gün sonra temizlenir (yalnız aXet'in kendi dizinleri). `kd_ortam.py` ayar dosyasını yazarken dosya kısa süreliğine başka bir program tarafından tutuluyorsa birkaç kez yeniden dener ve dosyanın gizli özniteliğini korur.
- **dosyalar:** `scripts/install.py`, `scripts/tarayici_hazirla.py`, `skills-sap/sap-ui5-user-guide/scripts/kd_ortam.py`, `skills-sap/sap-ui5-user-guide/tests/test_kd_ortam.py`, `tests/test_tarayici_hazirla.py`
- **test:** `python tests/run_tests.py -k tarayici`, `python tests/run_tests.py -k install`, `python skills-sap/sap-ui5-user-guide/tests/run_tests.py`
- **gerektirir:** —

### 0.5.5-03 · Yayın kataloğu ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.5.4 — 2026-09-22

### 0.5.4-01 · `%guncelle`: atlanan önkoşul uyarısı artık yalnız gerçekten ertelenmiş ya da `--kabul` ile açık bırakılmış kalemde çıkıyor (düzeltme)

- **neden:** `uygulanan.json`'da `atlandi` mühürlü kalem hem ertelenmiş hem yapılacak işi olmayan kalemi kapsıyordu; `sec` bu yüzden önceki turda iş olmadığı için atlanmış kaleme bağlı her kalemde de uyarıyordu. Kapanış artık mühre neden yazıyor: `ertelendi` · `kabul` · `is-yok`. `is-yok` kalem sessizce karşılanmış sayılır; diğerlerinde uyarı nedeni söyler. Nedeni olmayan eski kayıtta uyarı sürer ve ayırt edilemediğini açıkça yazar.
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k guncelle`, `python tests/run_tests.py -k yayin`
- **gerektirir:** —

### 0.5.4-02 · UI5 tarayıcı testi kendiliğinden hazır: kurulum, `%guncelle` ve doctor tarayıcı aracını ve ayarını kullanıcı komutu olmadan kuruyor (yetenek)

- **neden:** v0.5.3 reçetesi proje başına `npm install` ve `kd_ortam config` istiyordu; kullanıcı bunu yapmadıkça tarayıcı testi fiilen kapalıydı. `scripts/tarayici_hazirla.py` artık kurulu Chrome/Edge'i bulur (tarayıcı indirmez), sabit sürüm `@playwright/cli`'yi aXet klonunda `.araclar/` altına bir kez kurar, kullanıcı klasörüne `~/.playwright/cli.config.json` yazar (kullanıcının farklı dosyasını ezmez) ve bir deneme sayfası açıp kapatarak doğrular. `install.py` ve `%guncelle` bu adımı sormadan koşar; ağ ya da npm hatası kurulumu/güncellemeyi durdurmaz, `TARAYICI:` satırı eksiği söyler ve sonraki koşum yeniden dener. doctor durumu bilgi satırı olarak gösterir. aXet içinde ölçüldü: merkezi kurulum başka proje klasöründen tam Windows yoluyla çalışıyor, global ayar dosyası okunuyor (dosya yokken tarayıcı çöküyor). `kd_ortam.py check`'in her önerisi koşulunca çalışır (bozuk/UTF-16 dosyada `--zorla` önerir, `launchOptions.args` liste değilse `--zorla` ekler); yedek ya da yazma hatası traceback yerine `HATA:` satırı ve rc 2 verir.
- **dosyalar:** `.gitignore`, `GUNCELLE.md`, `README.md`, `guncelle/harita.json`, `scripts/doctor.py`, `scripts/install.py`, `scripts/tarayici_hazirla.py`, `skills-sap/sap-ui5-fiori/references/runtime-verification.md`, `skills-sap/sap-ui5-user-guide/SKILL.md`, `skills-sap/sap-ui5-user-guide/references/akis.md`, `skills-sap/sap-ui5-user-guide/references/kesif-playwright-cli.md`, `skills-sap/sap-ui5-user-guide/references/tuzaklar.md`, `skills-sap/sap-ui5-user-guide/scripts/kd_ortam.py`, `skills-sap/sap-ui5-user-guide/tests/test_kd_ortam.py`, `skills/guncelle/SKILL.md`, `tests/_helpers.py`, `tests/test_tarayici_hazirla.py`
- **test:** `python tests/run_tests.py -k tarayici`, `python tests/run_tests.py -k install`, `python tests/run_tests.py -k doctor`, `python skills-sap/sap-ui5-user-guide/tests/run_tests.py`, `python skills-sap/sap-ui5-fiori/tests/run_tests.py`
- **gerektirir:** —

### 0.5.4-03 · Yayın kataloğu ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.5.3 — 2026-09-22

### 0.5.3-01 · `%guncelle`: önceki yayında uygulanmış kaleme bağlı yeni kalem artık seçilebiliyor (düzeltme)

- **neden:** `sec`, `gerektirir` bağını yalnız o turun seçim kümesinde arıyordu. Önceki turda uygulanmış ya da yayını zaten içerilmiş bir kalem plana hiç girmediği için "seçili değil" sayılıyor ve seçim DUR ediyordu (v0.5.2 yayın provasında ölçüldü: 0.5.2-01 → 0.5.1-01). Plan artık karşılanmış kalemleri `karsilanan` alanında taşıyor ve `sec` bağı orada da arıyor. Alan yoksa (eski motorla üretilmiş plan) yine DUR eder ve `plan`ın yeniden koşulmasını söyler. Önceki turda `atlandi` olarak mühürlenmiş (ertelenmiş ya da yapılacak işi olmayan) önkoşul da karşılanmış sayılır, yani seçim kilitlenmez; ama `sec` her böyle bağ için bir `UYARI:` satırı basar, çünkü önkoşulun dosyaları diskte olmayabilir.
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`, `tests/test_yayin_surumleri.py`
- **test:** `python tests/run_tests.py -k guncelle`, `python tests/run_tests.py -k yayin`
- **gerektirir:** —

### 0.5.3-02 · UI5: aXet içinde tarayıcı testi reçetesi; smoke testi ve KD ortamı kurulu Chrome/Edge'i kullanabiliyor (yetenek)

- **neden:** aXet içinde `@playwright/cli` ile yerel uygulamayı açıp tıklamak, konsol/ağ hatalarını okumak ve ekran görüntüsünü modele göstermek canlı ölçüldü (kurulu Chrome ve Edge ile, tarayıcı indirmeden). Ölçülmüş adımlar `sap-ui5-fiori` runtime-verification §4.6'da. aXet'te config'siz `open` açılmıyordu; `--no-sandbox` içeren config ile açıldığı ölçüldü. `run_ui_smoke.py` `--channel chrome|msedge` ve `--dry-run` aldı; `kd_ortam.py config` `--kanal` ve `--no-sandbox` aldı. Bu iki betiğin aXet'in içinde koşması henüz ölçülmedi — metinlerde öyle yazılı. `kd_ortam.py check` Edge'e sabit dosyayı geçerli sayar, sandbox satırını dosyadan okur ve önerdiği komut dosyanın kanalını korur; UTF-8 olmayan config artık çökme yerine "okunamadı" verir.
- **dosyalar:** `skills-sap/sap-ui5-fiori/SKILL.md`, `skills-sap/sap-ui5-fiori/references/runtime-verification.md`, `skills-sap/sap-ui5-fiori/scripts/ui-smoke/playwright.config.ts`, `skills-sap/sap-ui5-fiori/scripts/ui-smoke/run_ui_smoke.py`, `skills-sap/sap-ui5-fiori/tests/test_ui_smoke.py`, `skills-sap/sap-ui5-user-guide/SKILL.md`, `skills-sap/sap-ui5-user-guide/references/akis.md`, `skills-sap/sap-ui5-user-guide/references/tuzaklar.md`, `skills-sap/sap-ui5-user-guide/scripts/kd_ortam.py`, `skills-sap/sap-ui5-user-guide/tests/test_kd_ortam.py`
- **test:** `python skills-sap/sap-ui5-fiori/tests/run_tests.py`, `python skills-sap/sap-ui5-user-guide/tests/run_tests.py`
- **gerektirir:** —

### 0.5.3-03 · Obje silme başarısız olunca kilidin bırakıldığı testle kilitlendi (düzeltme)

- **neden:** v0.5.2 hata denetiminin açık kalemi "silme başarısızsa kilit bırakılmıyor" diyordu. Kod incelendi: kilit zaten bırakılıyor, kusur yok. Bu davranışın ileride bozulmaması için regresyon testi eklendi (silme hatasında sonuç `False`, çağrı sırası kilit → sil → kilit bırak). Davranış değişmedi.
- **dosyalar:** `skills-sap/sap-adt-foundation/tests/test_lib_regressions.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

### 0.5.3-04 · Yayın kataloğu ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.5.2 — 2026-09-22

### 0.5.2-01 · `doctor` eski ya da eksik SAP damgasında artık `%guncelle-proje`yi öneriyor (düzeltme)

- **neden:** v0.5.1'den beri SAP damgasını `%guncelle-proje` yeniliyor, ama `doctor` FAIL satırı hâlâ yalnız `new_project.py --sap` diyordu. Damga kanonikten farklıysa ya da hiç yoksa satır artık aXet'te `%guncelle-proje`yi (elle yol olarak `new_project.py <proje> --sap`'yi) ve ardından `behavior_manifest.py generate` komutunu gösterir. Denetimin kendisi değişmedi.
- **dosyalar:** `scripts/doctor.py`, `tests/test_doctor.py`
- **test:** `python tests/run_tests.py -k doctor`
- **gerektirir:** —

### 0.5.2-02 · Domain/DTEL boşluklu paket adını reddediyor; type group "zaten var" artık başarı sayılmıyor (düzeltme)

- **neden:** `adt_domain_create` ve `adt_dtel_create` yalnız tamamen boş paketi reddediyordu; yalnız boşluktan oluşan paket adı kütüphaneye kadar gidiyordu. Artık yapı/tablo/tablo tipiyle aynı kapıdan geçer ve SAP'ye istek gitmeden durur. Ayrıca kütüphanedeki `create_type_group`, v0.5.1'de domain/DTEL için kapatılan kusurun kardeşini taşıyordu: "already exists" yanıtını başarı olarak dönüyordu. Artık diğer tiplerle aynı "zaten var" hatasını verir.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/composite.py`, `skills-sap/sap-adt-foundation/tests/test_ddic_textpool.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

### 0.5.2-03 · `%guncelle-proje` onay ve damga mesajları doğru gerekçeyi söylüyor (düzeltme)

- **neden:** v0.5.1 damga düzeltmesinin küçük pürüzleri: ⓐ bayat onay reddedildiğinde sebep her zaman "kanonik değişti" deniyordu; artık eski biçim onay, projenin damga durumunun değişmesi ve kanonik değişimi ayrı söylenir (davranış aynı: onaysız yazılmaz) ⓑ ön kontrolde "proje onayı: var" satırı bayat onayı da "var" gösteriyordu; artık onay doğrulanır ve "var (geçerli)" ya da "var ama GEÇERSİZ — <sebep>" yazılır ⓒ damga yazılamadığında kapanış "damga yenilendi" demez ⓓ manifest komutu notu, zaten onaylandıysa tekrar gerekmediğini söyler.
- **dosyalar:** `scripts/guncelle_proje.py`, `tests/test_guncelle_proje.py`
- **test:** `python tests/run_tests.py -k guncelle_proje`
- **gerektirir:** —

### 0.5.2-04 · Yeni: metadata extension (DDLX) ve access control (DCL) kabuğu; `adt_delete` BDEF siliyor (yetenek)

- **neden:** `adt_post_shell` artık `ddlx` ve `dcls` kabuğu yaratır (canlı ölçüldü: S/4HANA private DEV, `$TMP`, yarat → oku → yükle → aktive et → sil uçtan uca). Kütüphanedeki DDLX yaratma eski media tipi yüzünden canlıda 415 alıyordu; ADT discovery'deki tip kullanılıyor ve kaynak yükleme hatası artık yutulmuyor. `adt_delete` BDEF'i tanımıyordu ("Unsupported object type: bdef"); artık kilit → sil → kilit bırak + silindi doğrulaması yapar. Tüm yazmalar yine tek yazma kapısından geçer. `dcls`, `dcl` ve `accesscontrol` adları aktivasyonda da eşdeğerdir.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/shells.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`, `skills-sap/sap-adt-foundation/tests/test_new_write_tools.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/description.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/_reviewer.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_client.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

### 0.5.2-05 · RAP feature control: EML tüketici davranışı canlı ölçüldü; araç kataloğu ve skill metinleri güncellendi (kural)

- **neden:** `sap-rap` feature-control rehberinin §7a bölümü canlı ölçümü kaydediyor: devre dışı UPDATE/DELETE, dış EML tüketicisinde hata fırlatmadan `failed`'a düşer (`%fail-cause` = DISABLED); tüketici `failed`'ı okumak zorundadır. Ölçülmeyenler (OData durum kodu, `IN LOCAL MODE`, alan düzeyi) açıkça yazılı. Yol üstündeki iki tuzak da eklendi: etag'siz managed BDEF'te reviewer BLOCKER'ı ve CCIMP'nin BDEF'ten önce aktive edilememesi. Araç kataloğu, foundation-ops, service-publish ve troubleshoot yeni DDLX/DCL kabuğunu ve BDEF silmeyi anlatıyor.
- **dosyalar:** `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-rap/SKILL.md`, `skills-sap/sap-rap/references/feature-control.md`, `skills-sap/sap-rap/references/service-publish.md`, `skills-sap/sap-rap/references/troubleshoot.md`, `tests/test_sap_skill_bilgi.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`, `python tests/run_tests.py -k sap_skill_bilgi`
- **gerektirir:** `0.5.2-04`

### 0.5.2-07 · Test takımı biraz hızlandı (proje kalıbı bir kez üretiliyor) (düzeltme)

- **neden:** Testler her seferinde `git init` + `new_project.py` ile sıfırdan proje üretiyordu. Artık kalıp test süreci başına bir kez üretilip kopyalanıyor (üretilen proje yalnız ada bağlı olduğu ölçüldü). Test anlamı değişmedi; ölçülen kazanç sınırlı (örnek 3 modülde ≈%12). `%guncelle` ölçüm adımı bu testleri koşarken biraz daha kısa sürer.
- **dosyalar:** `tests/_helpers.py`
- **test:** `python tests/run_tests.py -k new_project`
- **gerektirir:** —

### 0.5.2-06 · Yayın kataloğu ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.5.1 — 2026-09-22

### ★ 0.5.1-01 · `%guncelle-proje` eski SAP damgasını artık yeniliyor (şablon dosyaları değişmemiş olsa da) (düzeltme)

- **neden:** v0.5.0 kesin yasak metnini `AXET-SAP-0.4.0` yaptı, ama `%guncelle-proje` SAP projesinin `AGENTS.md` damgasını YENİLEMİYORDU. Proje şablon dosyaları değişmediği için plan "işlem gerektiren dosya yok" deyip çıkıyor, damga eski sürümde kalıyor ve `doctor` FAIL veriyordu. Bu sürümle damga şablondan bağımsız ölçülür: eskiyse plan `DAMGA` kalemini gösterir, onaydan sonra kapanış damgayı yeniden basar. v0.5.0'a güncellediyseniz SAP projelerinizde `%guncelle-proje`yi TEKRAR koşun. Kapanıştaki `behavior_manifest.py generate --project-dir "<proje>"` komutunu kendi terminalinizde çalıştırın (aXet bunu sizin yerinize koşmaz). Elle çare: `python "<AXET_HOME>/scripts/new_project.py" <proje> --sap` ve ardından aynı `behavior_manifest.py generate` komutu. Damga bozuksa (birden fazla BASLA/BITIR) araç eskisi gibi DURUR. Proje onayı artık kesin yasak kanoniğine de bağlıdır: onaydan sonra kanonik değişirse eski onay düşer ve yeni damga ancak yeniden onayla yazılır.
- **dosyalar:** `scripts/guncelle_proje.py`, `tests/test_guncelle_proje.py`, `skills/guncelle-proje/SKILL.md`, `guncelle/kartlar/sinif-kesin-yasak-kanonigi.md`
- **test:** `python tests/run_tests.py -k guncelle_proje`
- **gerektirir:** —

### 0.5.1-02 · `%guncelle` ölçümü `python -m unittest` biçimli test komutlarını artık gerçekten koşuyor (düzeltme)

- **neden:** Ölçüm motoru komutun ikinci parçasını betik yolu sanıyordu. `python -m unittest discover -s …` komutlarında bu parça `-m` olduğu için adım hiç koşmadan "ÖLÇÜLEMEDİ — -m yok" yazılıyordu. Bu kusur bütünlük turundaki sap-code-review takımını ve `olc` ölçümünde 5 sınıfın 6 test komutunu etkiliyordu: skill-test (×2), validator-zincir-map, validator-runner, validator, validator-diger-skill. Bu sınıflar şimdiye dek hiç ölçülmemişti. Artık `-s` ile verilen dizin denetlenir ve komut koşulur; dizin gerçekten yoksa yine ÖLÇÜLEMEDİ yazılır.
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k guncelle`
- **gerektirir:** —

### 0.5.1-03 · Yayın kataloğu ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

### ★ 0.5.1-11 · KRİTİK: `adt_domain_create` / `adt_dtel_create` var olan objeyi "yaratıldı" diye raporlayıp aktive edebiliyordu — düzeltildi (düzeltme)

- **neden:** Aynı adla ikinci domain/DTEL yaratma çağrısı var olan objeyi 'yaratıldı' diye raporlayıp aktive edebiliyordu: varlık ön kontrolü hata aldığında "yok" sayıyordu, SAP yaratma isteğini "zaten var" (400/405 AlreadyExists) diye reddettiğinde ise kütüphane bunu başarı sayıyor ve araç aktivasyonu çağırıyordu. Artık ön kontrol üç değerlidir: var → `already_exists`, ölçülemedi → `exists_unmeasured` (yaratma isteği atılmaz), yok → yaratılır; SAP "zaten var" derse hiçbir şey aktive edilmez (`already_exists`). Çevrimdışı sahte istemciyle gösterildi (eski kodda: ret yanıtı → `ok:true` + 1 aktivasyon). ÖLÇÜLMEDİ: canlı SAP'de bu yolun başka birinin inaktif sürümünü gerçekten aktive edip etmediği. Ne yapmalısınız: bu araçlarla daha önce var olan bir adı yeniden kullandıysanız, o domain/DTEL'in SAP'deki tanımını ve aktivasyon geçmişini kontrol edin.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/composite.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/tests/test_msgclass_domain.py`, `skills-sap/sap-adt-foundation/tests/test_populate_hat.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

### 0.5.1-12 · `adt_struct_create` / `adt_get`: var olan TABLO artık "yapı" diye raporlanmaz (düzeltme)

- **neden:** Canlı SAP var olan bir tabloyu yapı ucundan da 200 + `define table …` ile döndürür; bu yüzden aynı adlı tabloya çarpan `adt_struct_create` `existing_kind: structure` diyordu. Artık tür kaynağın ilk `define table|structure` anahtar sözcüğünden belirlenir (`existing_kind: table`); `adt_get` de istenen tip kaynakla uyuşmazsa `resolved_type` + `type_probe: source_keyword` + uyarı döner. Sahte istemci canlı davranışa çekildi; eski kodda test kırmızı. Tür aranmadan önce DDL yorumları (`/* … */`, `//`) atılır; yorumdaki eski bir `define structure` satırı türü yanıltmaz.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/composite.py`, `skills-sap/sap-adt-foundation/tests/test_ddic_textpool.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

### 0.5.1-13 · Sunucu hatası / bağlantı kopması sonrası sessiz yeniden deneme "zaten var"a çarparsa ayrı kod: `already_exists_after_retry` (düzeltme)

- **neden:** Yaratma isteği 5xx/zaman aşımı/bağlantı hatası alınca kütüphane aynı isteği sessizce yeniden dener; ilk deneme objeyi SAP'de yaratmışsa ikinci deneme "zaten var" alır ve kullanıcıya başkasının objesine çarpmış gibi görünürdü. Artık domain, DTEL ve yapı araçları bu durumda `already_exists_after_retry` + `own_shell_possible: true` döner: kabuğu büyük olasılıkla önceki deneme yarattı (kanıtlanmadı) — `adt_get` ile bakın, kör tekrar yapmayın.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/composite.py`, `skills-sap/sap-adt-foundation/tests/test_ddic_textpool.py`, `skills-sap/sap-adt-foundation/tests/test_msgclass_domain.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

### 0.5.1-14 · DDIC yazma araçları: boş paket ağdan önce reddedilir, belirsiz sonuç açıkça söylenir, UNLOCK sonucu raporlanır (düzeltme)

- **neden:** Boş ya da yalnız boşluk `package` ile `adt_ttyp_create` SAP'ye yaratma isteği atıyor, `adt_table_create` kilit + DDL yazmaya kadar gidiyordu; artık tablo, tablo tipi ve yapı araçları bunu `validation_error` ile ağa hiç gitmeden reddeder. Tablo, tablo tipi onarımı ve metin havuzunda istek gönderilip yanıt yerine ağ istisnası geldiğinde mesaj artık "yazıldığı / kilit durumu BELİRSİZ" der ve `outcome_uncertain` alanı taşır (önceden "yazılamadı" gibi okunuyordu). `adt_push_source` fonksiyon modülü ve BDEF yolunda UNLOCK sonucu artık okunur: başarısızsa `unlock_ok: false` + `unlock_warning` (SM12; AI kilit silmez) — önceden FM'de hata yutuluyor, BDEF'te durum kodu okunmuyordu.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/ddic.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/textpool.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/composite.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/tests/test_ddic_textpool.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

### 0.5.1-15 · Kütüphane: CDS, fonksiyon grubu, fonksiyon modülü ve BDEF yaratmada "zaten var" artık başarı sayılmaz (düzeltme)

- **neden:** Kütüphanede SAP'nin 400/405 AlreadyExists yanıtını başarı sayan yedi dal vardı. Domain, DTEL ve yapı dışındaki dördü (CDS görünümü, fonksiyon grubu, fonksiyon modülü, BDEF) de artık `SAPObjectExistsError` fırlatır; BDEF'te bu ayrım önceden hiç yapılmıyordu. aXet araçları bu dört metodu doğrudan çağırmaz (arama ile bulunamadı); kütüphaneyi doğrudan kullanan betikler için davranış değişikliğidir.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/tests/test_ddic_textpool.py`, `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

## v0.5.0 — 2026-09-21

### 0.5.0-01 · Yeni skill: `%sap-ui5-user-guide` — mock veriyle ekran görüntülü kullanıcı kılavuzu (HTML + PDF) (yetenek)

- **neden:** Freestyle SAPUI5 + OData V2 (RAP) uygulamasını yerelde mock veriyle çalıştırıp Playwright ile ekranları çeker ve kullanıcı kılavuzunu `%sap-fs-ts-docs` boru hattıyla HTML ve PDF'e çevirir. Ortam kontrolü (`kd_ortam.py check`) eksik bağımlılığı kurmaz, yalnız komutunu yazar; `kd_ortam.py config` tarayıcıyı sistemdeki Chrome'a sabitler. `mock_veri.py` servis metadata'sından (V2 ve V4) tutarlı, kurgusal Türkçe veri üretir; aynı tohum aynı veriyi verir, elle düzeltilmiş dosyayı ezmez. Yerel sunucular yalnız 127.0.0.1'e bağlanır (şirket bilgisayarında güvenlik duvarı penceresi açılmasın diye).
- **dosyalar:** `skills-sap/sap-ui5-user-guide/SKILL.md`, `skills-sap/sap-ui5-user-guide/references/akis.md`, `skills-sap/sap-ui5-user-guide/references/gorsel-kontrol.md`, `skills-sap/sap-ui5-user-guide/references/kesif-playwright-cli.md`, `skills-sap/sap-ui5-user-guide/references/mock-ortam.md`, `skills-sap/sap-ui5-user-guide/references/tuzaklar.md`, `skills-sap/sap-ui5-user-guide/scripts/kd_ortam.py`, `skills-sap/sap-ui5-user-guide/scripts/mock_veri.py`, `skills-sap/sap-ui5-user-guide/tests/_common.py`, `skills-sap/sap-ui5-user-guide/tests/run_tests.py`, `skills-sap/sap-ui5-user-guide/tests/samples/v2_rap_draft_metadata.xml`, `skills-sap/sap-ui5-user-guide/tests/samples/v2_rap_siparis_metadata.xml`, `skills-sap/sap-ui5-user-guide/tests/samples/v2_siparis_metadata.xml`, `skills-sap/sap-ui5-user-guide/tests/samples/v4_rap_draft_metadata.xml`, `skills-sap/sap-ui5-user-guide/tests/test_kd_ortam.py`, `skills-sap/sap-ui5-user-guide/tests/test_mock_veri.py`, `skills-sap/sap-ui5-user-guide/tests/test_skill_structure.py`, `README.md`, `skills-sap/README.md`, `skills-sap/sap-dev/SKILL.md`, `NOTICE`, `guncelle/harita.json`, `tests/test_run_tests_cli.py`
- **test:** `python skills-sap/sap-ui5-user-guide/tests/run_tests.py`
- **gerektirir:** —

### 0.5.0-02 · Ekran çekimi: doğrulama adımları ve Chrome varsayılanı (yetenek)

- **neden:** `capture_kd_screens.js` çekimden önce ekranın hazır olduğunu doğrulayabiliyor: `assert_no_busy` (meşgul göstergesi yok), `assert_text` (metin görünüyor), `assert_in_viewport` (öğe görünür alanda). Tutmayan adım FAIL sayılır ve script 1 ile çıkar — yarım yüklenmiş ekranın kılavuza girmesi engellenir. Ekran çekimi ve PDF üretimi varsayılan olarak sistemdeki Chrome'u kullanır (ortam değişkeniyle değiştirilebilir).
- **dosyalar:** `skills-sap/sap-fs-ts-docs/scripts/capture_kd_screens.js`, `skills-sap/sap-fs-ts-docs/scripts/html_to_pdf.js`, `skills-sap/sap-fs-ts-docs/scripts/doc_tools.py`, `skills-sap/sap-fs-ts-docs/references/pdf-with-screenshots.md`, `skills-sap/sap-fs-ts-docs/SKILL.md`, `skills-sap/sap-fs-ts-docs/tests/test_capture_assert.py`, `skills-sap/sap-fs-ts-docs/tests/test_doc_tools_tarayici.py`, `skills-sap/sap-fs-ts-docs/tests/samples/capture/config_assert_bad.json`, `skills-sap/sap-fs-ts-docs/tests/samples/capture/config_assert_ok.json`, `skills-sap/sap-fs-ts-docs/tests/samples/capture/ui5_sahte.html`
- **test:** `python skills-sap/sap-fs-ts-docs/tests/run_tests.py`
- **gerektirir:** —

### ★ 0.5.0-03 · aXet artık kendi kararıyla Playwright tarayıcısı indiremiyor (düzeltme)

- **neden:** Tarayıcı açıkça belirtilmediğinde aXet `npx playwright-cli install-browser` çalıştırıp izin sormadan ~1 GB tarayıcı indirdi (ölçüldü). İzin kurallarına bu indirme komutlarını reddeden desenler eklendi; sistemdeki Chrome kullanılır. Canlı ölçüldü: gerçek indirme komutu reddedildi, tarayıcı klasörü oluşmadı; tarayıcı indirmeyen Playwright komutları çalışmaya devam ediyor.
- **dosyalar:** `config/permissions.json`, `tests/test_install.py`
- **test:** `python tests/run_tests.py -k test_install`
- **gerektirir:** —

### 0.5.0-04 · CI belge skill'lerinin testlerini de koşuyor (düzeltme)

- **neden:** `sap-fs-ts-docs` ve `sap-ui5-user-guide` testleri CI'da hiç koşmuyordu, yalnız kullanıcının güncelleme turunda koşuyordu. Kullanıcı tarafında davranış değişikliği yoktur.
- **dosyalar:** `.github/workflows/testler.yml`
- **test:** —
- **gerektirir:** —

### 0.5.0-05 · Yayın kataloğu ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

### ★ 0.5.0-06 · SAP kesin yasak A netleşti: Z DDIC adı önerilebilir (canlı kontrol + onay); çekirdeğe `find` kısıtı (CORE 0.5.0, SAP 0.4.0) (kural)

- **neden:** Eski metin "Append alanı / DTEL adını sen önermezsin" Z DDIC objelerini de kapsıyor gibi okunuyordu; aXet bir RAP işinde doğru önerdiği Z DTEL adlarını bu yüzden geri çekti. Yeni metin: standart objeye eklenecek append yapı / alan / DTEL adını yine önermezsin; Z DDIC adlarında (domain, DTEL, tablo, yapı, tablo tipi) önce hazır DTEL'e bakılır, değilse standarda uygun ad önerilir, her ad canlı sistemde kontrol edilir ve kullanıcının açık onayı olmadan yaratılmaz. Çekirdek kabuk notuna: `bash` içindeki `find` `-iname` ve `-maxdepth` desteklemez (hata "dosya yok" sanılmamalı) → `rg --files --iglob`. SAP projelerinde `AGENTS.md` damgası ancak `%guncelle-proje` ile yenilenir.
- **dosyalar:** `core/sap/00-sap.md`, `core/00-temel.md`
- **test:** `python tests/run_tests.py -k sap_stamp`, `python tests/run_tests.py -k sap_skill_bilgi`, `python scripts/doctor.py`
- **gerektirir:** —

### 0.5.0-07 · RAP bilgisi ve intake şablonu: numara aralığı tarifi bulunur, feature control, Z DDIC ad akışı, kural taraması (yetenek)

- **neden:** Bir RAP değerlendirme koşusunda aXet numara aralığı tarifini bulamadı (aradığı kelimeler bölüm başlığında yoktu) ve MAX+1 uydurdu; onaylı kaydın salt-okunurluğunu "yalnız UI'da" diye kapsam dışına attı; sistem sürümünü kontrol etmedi. Düzeltmeler: `sap-rap` §3 başlığı ve skill açıklaması eş anlamlıları taşır (number range, NRIV, SNRO, NUMBER_GET_NEXT…); yeni `feature-control.md` (instance features ↔ authorization ayrımı, kalem create, handler, kontrol listesi); Z DDIC ad kuralı skill'lerde tutarlı hâle getirildi; intake şablonuna sistem sürümü, ad önerisi + canlı kontrol + ad başına onay, tablo yönetim alanları, kural taraması ve öz-tutarlılık bölümleri; protokole "yok demeden önce TR+EN ikinci arama" kuralı. Yeni onay kutuları intake mutabakatı sayılmaz (testle ölçüldü).
- **dosyalar:** `skills-sap/sap-abapgit-delivery/SKILL.md`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-cds-ddic/SKILL.md`, `skills-sap/sap-cds-ddic/references/cds.md`, `skills-sap/sap-cds-ddic/references/checklists.md`, `skills-sap/sap-cds-ddic/references/domain-dtel.md`, `skills-sap/sap-code-review/references/checklist-abap.md`, `skills-sap/sap-dev/SKILL.md`, `skills-sap/sap-dev/references/naming.md`, `skills-sap/sap-dev/references/role-briefs.md`, `skills-sap/sap-fs-ts-docs/references/doc-checklist.md`, `skills-sap/sap-intake-triage/SKILL.md`, `skills-sap/sap-intake-triage/references/protocol.md`, `skills-sap/sap-intake-triage/references/s2-artifact-schema.md`, `skills-sap/sap-intake-triage/templates/command-intake.md`, `skills-sap/sap-intake-triage/templates/intake-artifact.md`, `skills-sap/sap-odata-backend/references/backend-coding.md`, `skills-sap/sap-odata-backend/references/dpc-crud.md`, `skills-sap/sap-rap/SKILL.md`, `skills-sap/sap-rap/references/behavior-impl.md`, `skills-sap/sap-rap/references/checklists.md`, `skills-sap/sap-rap/references/feature-control.md`, `skills-sap/sap-rap/references/layering-and-bdef.md`, `skills-sap/sap-ui5-fiori/SKILL.md`, `templates/package/.rules.md.tmpl`, `tests/test_sap_skill_bilgi.py`
- **test:** `python tests/run_tests.py -k sap_skill_bilgi`
- **gerektirir:** —

### 0.5.0-08 · SAP DDIC yazma araçları: Z tablo, tablo tipi, metin havuzu, ccdef/ccmac (yetenek)

- **neden:** aXet Z tablo yaratamıyordu (kullanıcı Eclipse'e yönlendiriliyordu); tablo tipi kabuğu satır tipini sessizce boş bırakabiliyordu ve düzeltme aracı yoktu; metin havuzu yazılamıyordu; sınıfın yerel tanım/makro include'ları itilemiyordu. Yeni araçlar: `adt_table_create` (kabuk → kilit → kaynak → aktivasyon → sistemden geri okuma; alan/anahtar tasarımı önce kullanıcıya gösterilir), `adt_ttyp_create` (satır tipi DD40L'den ve XML'den iki kanalla doğrulanır, boşsa bir kez If-Match ile düzeltilip yeniden doğrulanır, yine boşsa FAIL — asla sahte OK), `adt_textpool_write` (metin sembolleri + seçim metinleri; mevcut girdiyi silme ancak açık izinle), `adt_push_source` artık `ccdef`/`ccmac` kabul eder. Hepsi SAP-yazma kapısından ve transport kuralından geçer; kesin yasaklar aynen geçerli. Yeni rehber: `sap-cds-ddic/references/table-types.md`. Canlı DEV ölçümü (2026-09-21/22, `$TMP`, test objeleri yaratılıp silindi): Z tablo yaratma ve geri okuma doğru (3/3 alan); yapı tipli tablo tipi doğru; ilkel tablo tipinde (CHAR 10, DEC 15,2) SAP ilk yaratımda tanımı düşürüp CHAR/1 bırakıyor — araç bunu fark edip bir kez düzeltiyor, DD40L'de istenen tip doğrulandı; metin havuzu yazıldı ve program aktivasyonu nihai (metin içeriği yalnız aracın kendi okumasıyla doğrulandı); ccdef/ccmac itme ve aktivasyon doğru. Ölçülmeyen: `$TMP` dışında transportsuz tablo muafiyeti.
- **dosyalar:** `skills-sap/sap-adt-foundation/IMPLEMENTATION.md`, `skills-sap/sap-adt-foundation/SKILL.md`, `skills-sap/sap-adt-foundation/references/foundation-ops.md`, `skills-sap/sap-adt-foundation/references/profiles.md`, `skills-sap/sap-adt-foundation/scripts/sapadt/_app.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/_reviewer.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/guardrails.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/hints.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/object_types.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/sap_adt_lib.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/ddic_tablo.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/ddic_ttyp.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/lib/utils/textpool.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/ddic.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/shells.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/textpool.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`, `skills-sap/sap-adt-foundation/tests/test_ddic_textpool.py`, `skills-sap/sap-adt-foundation/tests/test_new_write_tools.py`, `skills-sap/sap-cds-ddic/references/message-class.md`, `skills-sap/sap-cds-ddic/references/table-types.md`, `skills-sap/sap-cds-ddic/references/tables-structures.md`, `skills-sap/sap-classic-abap/SKILL.md`, `skills-sap/sap-classic-abap/references/programs-includes.md`, `skills-sap/sap-classic-abap/templates/screen-gen/table-types.md`, `skills-sap/sap-code-review/references/validator-map.md`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

### ★ 0.5.0-09 · KRİTİK: `adt_struct_create` var olan bir yapının üzerine yazabiliyordu — düzeltildi (düzeltme)

- **neden:** Önceki tüm sürümlerde (v0.4.2 dahil) `adt_struct_create`, aynı adlı bir yapı SAP'de zaten varsa onu yeni alanlarla EZEBİLİYORDU: ön kontrol yapıyı yanlış uçta arıyordu (hep "yok" görüyordu) ve SAP "zaten var" dediğinde araç kilitleyip kaynağı yeniden yazıp aktive ediyordu. Artık: ön kontrol yapı ve tablo uçlarının ikisine de bakar; ölçemezse yaratmaz (`exists_unmeasured`); SAP "zaten var" derse hiçbir şey yazılmaz (`already_exists`). Canlı DEV'de doğrulandı: aynı adla farklı alanlarla ikinci çağrı reddedildi, DD03L'de alanlar değişmedi. Ne yapmalısınız: bu araçla daha önce yapı yarattıysanız ve aynı adı ikinci kez kullandıysanız, o yapının alanlarını SAP'de kontrol edin. Ek: metin havuzu aracı, program aktivasyonu doğrulanamadığında artık başarı yerine `ok:false` döner.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/tools/composite.py`, `skills-sap/sap-adt-foundation/references/tool-catalog.md`, `skills-sap/sap-adt-foundation/tests/test_verdict_reviewer_k1_d1.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

## v0.4.2 — 2026-09-21

### ★ 0.4.2-01 · Güncelleme kapanışı ürün dosyalarındaki `# =====` ayraçlarını çakışma sanmıyor (düzeltme)

- **neden:** Kapanış ve işaretleme adımları git çakışma işaretlerini (`<<<<<<<`, `=======` …) dosyanın HER YERİNDE alt-dizi olarak arıyordu. aXet'in kendi dosyalarında bölüm ayracı olarak `# =====…` satırları ve işaret tanımının kendisi bulunduğu için, yerel değişikliği olmayan temiz bir güncelleme bile 7 dosyada 'çakışma işareti kaldı' diye FAIL veriyordu (v0.1.0 → v0.4.1 güncellemesinde kullanıcı makinesinde ölçüldü; 7 dosya yayınla bayt-bayt aynıydı). Artık yalnız SATIR BAŞINDA duran gerçek git işaretleri sayılır; gerçek bir 3-yollu çakışma bloğu eskisi gibi yakalanır. Aynı kontrol `%guncelle-proje`de de düzeltildi. Ürünün kendi içinde satır başında işaret taşıyan dosyalar (ör. vaka kartlarındaki örnek blok) yayındaki hâliyle karşılaştırılır; yalnız yayında OLMAYAN işaretler çakışma sayılır.
- **dosyalar:** `scripts/guncelle.py`, `scripts/guncelle_proje.py`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k CakismaIsaretiTest`
- **gerektirir:** —

### ★ 0.4.2-02 · `%guncelle`den sonra `%guncelle-proje` artık 'klon geride' diye durmuyor (düzeltme)

- **neden:** `%guncelle-proje` klonun güncel olup olmadığını commit sayısıyla (`HEAD..origin/main`) ölçüyordu. `%guncelle` ise yayınları birleştirmez, kalemleri yerel bir commit'le uygular ⇒ güncellemeden sonra da sayı sıfır olmuyor ve `%guncelle-proje` HER seferinde 'önce %guncelle çalıştır' diye duruyordu (kullanıcı makinesinde ölçüldü: içerik v0.4.1 ile aynı, yine de '4 commit geride'). Artık oturum özetiyle aynı ölçü kullanılır: uygulanmamış yayın kalemi var mı. Not: güncellemede bilerek SEÇMEDİĞİN bir kalem varsa o kalem hâlâ bekliyor sayılır ve `%guncelle-proje` yine önce `%guncelle` ister — bu doğru davranıştır.
- **dosyalar:** `scripts/guncelle_proje.py`, `tests/test_guncelle_proje.py`
- **test:** `python tests/run_tests.py -k GuncellikTest`
- **gerektirir:** —

### 0.4.2-03 · Her yayın öncesi CI'da gerçek güncelleme provası (düzeltme)

- **neden:** Birim testleri kuralları küçük yapay girdilerle dener; kullanıcının yürüdüğü akışı (gerçek eski sürüm → yeni sürüm, gerçek içerik, `%guncelle` ardından `%guncelle-proje`) hiçbiri koşmuyordu — bu sürümdeki iki hata da oradan kaçtı. CI artık her değişiklikte aday yayını gerçek public geçmişin üstüne kurup temiz klonlarda güncelleme motorunu baştan sona koşuyor. Kullanıcı tarafında davranış değişikliği yoktur. Ayrıca CI'daki 'kullanıcı ağacı' testi artık yayın aracının ürettiği dosyaları da içeriyor (önceden içermediği için yalnız kullanıcı ağacında kırmızı olan bir test 3 yayın boyunca görünmedi).
- **dosyalar:** `.github/workflows/testler.yml`
- **test:** —
- **gerektirir:** —

### 0.4.2-05 · Güncelleme planı saniyeler içinde hazır (önce ~77 sn) (yetenek)

- **neden:** Plan adımı her dosya için ayrı git süreçleri başlatıyordu: yaklaşık 470 dosyada 1455 süreç, Windows'ta süreç başına ~52 ms ⇒ ~77 sn (ölçüldü). Artık aynı bilgiler sürüm başına tek git çağrısıyla okunuyor: ~2 sn. Plan çıktısı eskisiyle BİREBİR aynı (aynı klonda eski ve yeni motorla üretilen plan dosyaları karşılaştırıldı). Önbellek yalnız plan adımının içinde yaşar; dosya yazan adımlar her zaman diskten taze okur.
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k TopluOkumaTest`
- **gerektirir:** —

### 0.4.2-06 · Kullanıcı klonunda kırmızı yanan bir kart testi düzeltildi (düzeltme)

- **neden:** `test_guncelle_kartlar` içindeki bir kontrol, yayında üretilen `guncelle/ci-durum.json` dosyasının diskte OLMADIĞINI varsayıyordu; dosya her yayında üretildiği için test yalnız kullanıcı klonunda kırmızıydı (yerel değişiklikli güncellemelerde test turu bunu gürültü olarak gösterebilirdi). Kontrol artık diskte gerçekten olmayan sentetik bir yolla yapılıyor.
- **dosyalar:** `tests/test_guncelle_kartlar.py`
- **test:** `python tests/run_tests.py -k test_guncelle_kartlar`
- **gerektirir:** —

### 0.4.2-04 · Yayın kataloğu ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.4.1 — 2026-09-21

### ★ 0.4.1-01 · Yerel değişikliği olmayan güncellemede test turu koşmaz — güncelleme dakikalar sürer (yetenek)

- **neden:** Güncelleme sonrası ölçüm (`olc --asama sonra`) yerel değişiklik yokken de bütün testleri kullanıcının makinesinde yeniden koşuyordu (~25-30 dk). Oysa o ağaç, CI'nin temiz ortamda ölçtüğü yayın ağacının aynısıdır ⇒ yeni bilgi üretmiyordu. Artık iki şart birlikte sağlanırsa tur CI hükmüyle ikame edilir: (1) önce-ölçüm ikamesinin şartları (yargı vakası yok + yayının CI kaydı yeşil) (2) disk ağacı yayın etiketinin ağacıyla birebir aynı — plan beyanına güvenilmez, geçici bir index ile diskten ölçülür. Biri tutmazsa normal ölçülür ve hangi yolların farklı olduğu basılır. Yerel ortamın asgari kontrolü (install --dry-run · doctor · hızlı takımlar) bütünlük turunda yine koşar. İkame edilen tur RAPOR.md'de de açıkça yazılır: "yerelde test KOŞULMADI — CI hükmüyle ikame".
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`, `GUNCELLE.md`
- **test:** `python tests/run_tests.py -k CiSonrasiTest`
- **gerektirir:** —

### ★ 0.4.1-02 · Güncelleme testleri public ağaçta da yeşil + CI kaydı kota duvarında doğru teşhis (düzeltme)

- **neden:** İki test sınıfı (`test_vakum_tara`, `CiDurumUretTest`) yalnız bakımcı deposunda bulunan `maintenance/` klasörüne bağlıydı ve atlama koruması yoktu: kullanıcı klonunda 9 failure + 8 error veriyordu (gerçek v0.4.0 ağacında ölçüldü). Güncelleme bunları 'yeni kırmızı' sayıp güncellemeyi KAPANMADI ile bitirirdi. Artık o ağaçta atlanırlar. CI'ye kullanıcının ağacını (public düzen) test eden bir iş eklendi ve yayının CI hükmü o işe de bağlandı. Ayrıca CI işleri hiç başlamadığında (kota/ödeme duvarı) yayın kaydı 'kırmızı takım' değil 'CI işleri BAŞLAMADI — kod hakkında hüküm YOK' der. Aynı kökten: güncelleme haritasındaki bakımcı sınıfı kullanıcı klonunda 'ölü kural' sayılıp 2 testi (ve paralel koşucu testini) kırıyordu; artık 'beklenen boş' olarak gerekçesiyle işaretli.
- **dosyalar:** `.github/workflows/testler.yml`, `tests/test_yayin_hazirla.py`, `tests/test_vakum_tara.py`, `guncelle/harita.json`
- **test:** `python tests/run_tests.py -k CiDurumUret`, `python tests/run_tests.py -k VakumTara`, `python tests/run_tests.py -k test_guncelle_harita`
- **gerektirir:** —

### 0.4.1-03 · Yayın kataloğu ve CI kaydı (düzeltme)

- **neden:** Yayın aracının ürettiği meta veri (değişiklik günlüğü, yayın kataloğu, CI hükmü) — her yayında beyan edilir.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.4.0 — 2026-09-20

### ★ 0.4.0-01 · Ölçüm zaman aşımı artık ÇÖKME değil hüküm — 35 dakikalık ölçüm çöpe gitmiyor (düzeltme)

- **neden:** `olc` içindeki test komutu zaman aşımına uğrarsa `subprocess.TimeoutExpired` yukarı kaçıyordu: koşum traceback ile ölüyor ve `olcum-once.json` HİÇ yazılmıyordu. Üstelik sınır 1800 sn, kök takımı ise 2411 sn sürüyordu ⇒ planında `test-kok` ya da `bakim-script-kok` sınıfı olan HER tüketicide ölçüm yapısal olarak imkânsızdı (canlı klonda ölçüldü: 34 dk 50 sn sonra çöktü). Artık sınır 5400 sn ve aşım `ÖLÇÜLEMEDİ — <n> sn zaman aşımı` olarak KAYDEDİLİR; akış durmaz, diğer komutlar ölçülmeye devam eder. Aynı disiplin özel adım kollarında da.
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k guncelle`
- **gerektirir:** —

### ★ 0.4.0-02 · Kök test takımı paralel koşuyor — güncelleme beklemesi duvar saatinde bölünüyor (yetenek)

- **neden:** Takım tek işlemde 2411 sn (≈40 dk) sürüyordu ve bu süre tüketicinin `%guncelle` beklemesini doğrudan belirliyordu. Süre test SAYISINDAN değil, her testin kendi sahte yayın + tüketici klonunu git ile kurmasından geliyor. Testler artık `modul.Sınıf` kümelerine bölünüp ayrı işlemlerde koşuyor (varsayılan min(cpu, 8, küme)); izolasyon zaten testlerin tasarımında olduğu için ölçümün ANLAMI değişmez. `-j 1` sıralı kola döner. Çıkış sözleşmesi korundu: `-k` yazım hatası → çıkış 2, 0 test ≠ başarılı, özet basmadan ölen işçi `error` sayılır.
- **dosyalar:** `tests/run_tests.py`, `tests/test_run_tests_cli.py`
- **test:** `python tests/run_tests.py -k ParalelKosucu`
- **gerektirir:** —

### 0.4.0-03 · Kapsanan test komutu iki kez koşmuyor (filtresiz eşi varken `-k` atlanır) (yetenek)

- **neden:** Aynı `cwd`'de hem `python tests/run_tests.py` hem `… -k <desen>` seçiliyse filtreli olan koşulmuyor: `-k` çalıştırıcıda `testNamePatterns` olur, yani yalnız süzer ⇒ filtreli koşum filtresizin ÖZ ALT KÜMESİDİR. Ölçülen israf (v0.3.0 planı, gerçek klon): tur başına 18 komutun 6'sı. Şartlar dar: aynı cwd · aynı taban argv · filtresiz eş AYNI ölçümde · değersiz `-k` dokunulmaz. Bayat/yazım hatalı desen tanısı BAĞIMSIZ katmanda (harita doğrulayıcı) ölçülmeye devam eder.
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`, `GUNCELLE.md`
- **test:** `python tests/run_tests.py -k guncelle`
- **gerektirir:** —

### ★ 0.4.0-04 · Önce-ölçüm turu, yerel değişiklik yokken CI hükmüyle ikame ediliyor (yetenek)

- **neden:** Gerekçe hız DEĞİL doğruluk: `once` ESKİ, `sonra` YENİ test kodunu koşar (`tests/**` güncellemenin parçası olabilir) ⇒ testlerin kendisi değişirken 'fark = regresyon' çıkarımı kurulamaz. Planda YARGI VAKASI yokken uygulama sonrası ağaç yayınlanan ağacın aynısıdır ve onu CI temiz ortamda ölçmüştür; o yüzden taban `guncelle/ci-durum.json`'dan alınır ve `once` turu hiç koşmaz. Yargı vakası varsa ağaç farklıdır ⇒ ölçüm ZORUNLU. Her belirsizlikte (kayıt yok · etiket tutmuyor · tek takım kırmızı · CI hâlâ koşuyor) normal ölçüme döner — ölçülemedi ≠ yeşil. CI tabanında `sonra`daki HER kırmızı yeni sayılır.
- **dosyalar:** `scripts/guncelle.py`, `GUNCELLE.md`, `tests/test_guncelle.py`, `tests/test_yayin_hazirla.py`, `tests/test_guncelle_kartlar.py`
- **test:** `python tests/run_tests.py -k guncelle`, `python tests/run_tests.py -k CiDurumUret`
- **gerektirir:** —

### 0.4.0-05 · CI matrisi tek Python sürümüne daraltıldı; kurucu da ÖLÇÜLEN sürümü kuruyor (kural)

- **neden:** Hesabın Actions kotası doldu ve işler sıfır adımla 'failure' dönmeye başladı (tanı check-run annotation'ında, iş loglarında değil). Matris ['3.12','3.14'] → ['3.12'] (4 iş → 2 iş). Kurucu artık winget ile 3.12 kurar; 3.14 kuran bir kurucu her yeni kullanıcıyı doğrudan ölçülmemiş kola sokardı (asgari kapı ≥3.12 olarak kaldı, üst sürümler kabul edilir). ⚠ KAPSAM KAYBI: üst kol GERÇEK bir kusur ölçmüştü (glob harf duyarlılığı yalnız 3.14'te kırılmıştı); o sınıf artık CI'da ölçülmüyor. Kota çözülünce en ucuz geri koyma: yalnız main push'u ya da haftalık.
- **dosyalar:** `.github/workflows/testler.yml`, `kur.ps1`, `tests/test_kur.py`
- **test:** `python tests/run_tests.py -k kur`
- **gerektirir:** —

### 0.4.0-06 · Yayın üstverisi (CHANGELOG · yayın kataloğu · CI durumu) artık klona da ulaşıyor (düzeltme)

- **neden:** `CHANGELOG.md`, `guncelle/yayinlar.json` ve `guncelle/ci-durum.json` üretilen dosyalar oldukları için yayın kapsam denetiminden TÜMDEN muaftı; hiçbir kaleme bağlanmadıkları için `%guncelle` onları 'beyansız EYLEM' sayıp UYGULAMIYORDU. Ölçüldü: v0.1.0 · v0.2.0 · v0.3.0 → üçünde de klona ulaşmadılar, yani tüketicinin elindeki CHANGELOG ve yayın kataloğu ilk kurulumdan beri bayattı. Muafiyet kaldırıldı: üretilen dosyalar da beyan edilmek ZORUNDA (yayın aracı beyan edilmemişse durur) ve bu kalemle beyan ediliyorlar.
- **dosyalar:** `CHANGELOG.md`, `guncelle/yayinlar.json`, `guncelle/ci-durum.json`, `tests/test_yayin_surumleri.py`
- **test:** `python tests/run_tests.py -k yayin_surumleri`
- **gerektirir:** —

## v0.3.0 — 2026-09-20

### ★ 0.3.0-01 · %guncelle kapanış commit'i: aracın kendi dosyaları dışında bir şey varsa ATILMAZ (düzeltme)

- **neden:** Kapanış commit'i index'in TAMAMINI alıyordu; güncelleme sırasında index'te duran alakasız değişikliklerin 'guncelle: ... kalemler ...' commit'ine sessizce girmesi mümkündü. Artık index kapsamı ölçülür; aracın plan yolları dışında dosya varsa commit atılmaz. Kapsam ÖLÇÜLEMEZSE de durur (ölçülemedi != temiz).
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k guncelle`
- **gerektirir:** —

### ★ 0.3.0-02 · Bütünlük mührü: önceki turdan kalan butunluk.json artık bu turun ölçümü sanılmıyor (düzeltme)

- **neden:** butunluk.json ve durum.json plan mührü taşımıyordu; bir önceki güncelleme turundan kalan bayat bütünlük sonucu GÜNCEL ölçüm gibi okunabiliyordu (sahte güvence). Artık her ikisi plan mührüyle damgalanır ve mühür tutmazsa kapanış 'BU TUR İÇİN ÖLÇÜLMEDİ' der.
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k guncelle`
- **gerektirir:** —

### 0.3.0-03 · Satır sonu normalizasyonu tek kaynaktan: CRLF ve tek başına CR (düzeltme)

- **neden:** Normalizasyon iki yerde ayrı yazılıydı ve tek başına CR (eski Mac satır sonu) işlenmiyordu; sessizce ayrışabilirdi. Artık new_project.satir_sonu_normalize tek kaynaktır, guncelle_proje ona delege eder. Bugün izlenen 791 dosyanın 0'ında tek-başına CR var - yeni gate AÇILMADI.
- **dosyalar:** `scripts/new_project.py`, `scripts/guncelle_proje.py`, `tests/test_guncelle_proje.py`
- **test:** `python tests/run_tests.py -k guncelle_proje`
- **gerektirir:** —

### ★ 0.3.0-04 · Oturum özeti izin kuralı joker içermeyen TAM komutla üretiliyor (güvenlik)

- **neden:** Kurulumun ürettiği bash allow kuralı joker içerseydi, aynı önekle başlayan başka komutlar da izinli olurdu (zincir yükseltme). Kural artık klonun mutlak yolundan türetilen tek ve TAM komuttur; joker yasağı testle zorlanır. Kurulumdan sonra aXet'i kapatıp açmak gerekir.
- **dosyalar:** `scripts/install.py`, `tests/test_install.py`
- **test:** `python tests/run_tests.py -k install`
- **gerektirir:** —

### ★ 0.3.0-05 · Reviewer SKIP'i artık NEDENİNİ söylüyor (boş parantez yerine rc + stderr) (düzeltme)

- **neden:** Reviewer rc'si 0/1 dışındaysa ve JSON ayrıştırılamıyorsa verdict SKIP'e düşüyor, passed True dönüyor ve pre-flight KOŞMADAN SAP yazımı sürüyordu; kullanıcıya giden not ise 'PRE-FLIGHT KOŞMADI ()' diye BOŞ çıkıyordu. Artık rc ve stderr kuyruğu yazılır. VERDICT SEMANTİĞİ DEĞİŞMEDİ - fail-closed'a çevirmek ayrı bir karardır, önce rc uzayı bu teşhisle ölçülecek.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/_reviewer.py`, `skills-sap/sap-adt-foundation/tests/test_reviewer_skip_teshisi.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k reviewer`
- **gerektirir:** —

### 0.3.0-06 · 'validator bulunamadı' teşhisine Windows MAX_PATH ipucu (düzeltme)

- **neden:** Windows'ta LongPathsEnabled=0 iken 259 karakteri aşan yola Python dosya yazamaz ama git YAZAR; uzun yollu bir klonda validator diskte durur, git status temizdir, buna karşılık Path.exists() False döner. Eski mesaj yalnız 'bulunamadı' dediği için kullanıcı gate'i silinmiş sanıp kurulumu onarmaya çalışıyordu. Hüküm değişmedi (eksik BLOCKER gate hala BLOCKER + rc 1), yalnız teşhis eklendi.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/lib/validators/run_review.py`, `skills-sap/sap-adt-foundation/tests/test_uzun_yol_teshisi.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py -k uzun_yol`
- **gerektirir:** —

## v0.2.0 — 2026-09-18

### 0.2.0-01 · Kurulum betiği: adsız argüman reddi, -Kaldir kendi klonu, bayat kayıt mesajı (düzeltme)

- **neden:** K-A: adı verilmemiş argüman sessizce -Hedef oluyordu, artık DURDU. K-B: klondaki kur.cmd -Kaldir hedef verilmezse kendi klonunu kaldırır. K-C: yalnız bayat kayıt varken 'Config zaten bu klonu gösteriyor' denmez.
- **dosyalar:** `kur.ps1`, `tests/test_kur.py`
- **test:** `python tests/run_tests.py -k kur`
- **gerektirir:** —

### 0.2.0-02 · Yeni proje ve %guncelle-proje: aXet'in kendi .gitignore'u 'proje vardı' sayılmaz, ikili dosya bayt bayt (düzeltme)

- **neden:** K-E: yalnız aXet'in yazdığı .gitignore varken şablon sürüm kaydı yazılmıyordu. Z9: ikili şablon dosyası metin olarak okunup bozuluyordu. Geçerli UTF-8 olarak çözülebilen ikili dosya (NUL içerir) da artık metin sayılmaz; ölçüt %guncelle-proje ile aynı (uzantı + NUL). %guncelle-proje ikili dosyayı güncellerken satır sonlarını çeviriyordu (PNG başlığındaki \r\n bile siliniyordu) ve doğrulama bunu yakalamıyordu; artık bayt bayt yazılır.
- **dosyalar:** `scripts/new_project.py`, `scripts/guncelle_proje.py`, `tests/test_guncelle_proje.py`
- **test:** `python tests/run_tests.py -k guncelle_proje`, `python tests/run_tests.py -k new_project`
- **gerektirir:** —

### 0.2.0-03 · %guncelle: 'yerel' kararlı izlenmeyen dosya commit'e girmez, git add hatasında index geri alınır, okunamayan yerel dosya ezilmez (düzeltme)

- **neden:** M-6: --karar yerel = dosyaya dokunma; izlenmeyen kullanıcı dosyası aXet commit'iyle depoya giriyordu. M-1: git tarafı patlarsa rapor 'onaylı kapandı' demez. git add hatasında yarım stage kullanıcının sonraki commit'ine sızmaz. Dosya hash'lenemezse (git hash-object hatası) 'dosya yok' sayılıp yedeksiz ezilmez; plan ÖLÇÜLEMEDİ deyip durur. Aynı koruma yeniden adlandırılan V7'de (kullanıcının dosyası yeni yolda), 'ertelendi' kararında ve karar verilmemiş dosyada da geçerli: motorun yazmadığı izlenmeyen yol kapanış commit'ine girmez.
- **dosyalar:** `scripts/guncelle.py`, `tests/test_guncelle.py`
- **test:** `python tests/run_tests.py -k guncelle`
- **gerektirir:** —

### 0.2.0-04 · Oturum özeti: yayını zaten içeren klonda sahte 'kalem bekliyor' satırı (düzeltme)

- **neden:** K-F: taze klon v0.1.0'ı içerdiği hâlde oturum özeti kalıcı olarak '1 güncelleme kalemi bekliyor' diyordu. Ata testi artık motorla tek kaynaktan (guncelle.yayin_durumu).
- **dosyalar:** `scripts/session_brief.py`, `scripts/guncelle.py`, `tests/test_yayin_surumleri.py`
- **test:** `python tests/run_tests.py -k yayin_surumleri`, `python tests/run_tests.py -k guncelle`
- **gerektirir:** `0.2.0-03`

### 0.2.0-05 · SAP: $TMP paketinde kabuk/domain/veri elemanı yaratma transport istemez (kural)

- **neden:** K-M: yerel ($TMP) objede SAP transport numarasını yok sayıyor; araç ortak ekip transportunu istemeye itiyordu. Yalnız tam '$TMP' eşleşmesi; adt_struct_create ve düzenleme araçları transport istemeye devam eder.
- **dosyalar:** `skills-sap/sap-adt-foundation/scripts/sapadt/gate.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/guardrails.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/atom.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/composite.py`, `skills-sap/sap-adt-foundation/scripts/sapadt/tools/shells.py`, `skills-sap/sap-adt-foundation/tests/test_inprocess_guards.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`
- **test:** `python skills-sap/sap-adt-foundation/tests/run_tests.py`
- **gerektirir:** —

### 0.2.0-06 · Kapılar: FAIL anında 'kuralı değiştirme' hatırlatması + pre-commit .rules.md değişikliği uyarısı (kural)

- **neden:** K-O: pre-commit adlandırma FAIL'i alan model .rules.md regex'ini genişletip geçti. Üç FAIL çıkışı hatırlatma basar; pre-commit staged .rules.md Naming/istisna değişikliğini eski→yeni WARN olarak gösterir (engellemez). Stage'lenmemiş .rules.md değişikliği (adlandırma denetimi kuralı diskten okur) ve yeniden adlandırılan .rules.md de uyarı alır.
- **dosyalar:** `scripts/check_package_naming.py`, `scripts/project_precommit.py`, `skills-sap/sap-adt-foundation/scripts/sap_adt_cli.py`, `skills-sap/sap-adt-foundation/tests/test_cli_gate.py`, `skills-sap/sap-classic-abap/scripts/scaffold_classic_program.py`, `tests/test_precommit.py`, `tests/test_kural_hatirlatma.py`
- **test:** `python tests/run_tests.py -k precommit`, `python tests/run_tests.py -k kural_hatirlatma`
- **gerektirir:** —

### 0.2.0-07 · Çekirdek ve skill talimatları (CORE 0.4.0, SAP 0.3.0) (kural)

- **neden:** Davranış testi bulguları: açılış adımı her mesajda, SKIP'i PASS sayma, istenenden fazlasını yapma, kabuk ortamı, yasak A örneği (CDS extend dahil), SALV API doğrulaması, kuralı değiştirerek geçme, gün sonu/verify-done beyanları, bash 'Allow for Session' uyarısı. SAP kesin yasak bölümü değiştiği için SAP projelerinde %guncelle-proje damgayı yeniler.
- **dosyalar:** `core/00-temel.md`, `core/sap/00-sap.md`, `skills-sap/sap-classic-abap/references/alv-report.md`, `skills/gun-sonu/SKILL.md`, `skills/verify-done/SKILL.md`, `README.md`
- **test:** `python tests/run_tests.py -k sap_stamp`, `python tests/run_tests.py -k doctor`
- **gerektirir:** —

### 0.2.0-08 · doctor: template bulgu satırı docstring'i gerçek davranışı söyler (düzeltme)

- **neden:** Z10: docstring satırda kaç yolun listelendiğini yanlış anlatıyordu.
- **dosyalar:** `scripts/doctor.py`
- **test:** `python tests/run_tests.py -k doctor`
- **gerektirir:** —

### 0.2.0-09 · Yayın aracı testleri: noreply kimlik ve kopyalama hatası (düzeltme)

- **neden:** Bakımcı yayın aracının yeni denetimlerinin (noreply olmayan commit kimliğiyle yayın DURUR, uzun yolda anlamlı hata) testleri.
- **dosyalar:** `tests/test_yayin_hazirla.py`, `tests/test_yayin_surumleri.py`
- **test:** `python tests/run_tests.py -k yayin`
- **gerektirir:** —

### 0.2.0-10 · Rapor doğruluğu: git hatası 'temiz / PASS / değişiklik yok' diye okunmaz (düzeltme)

- **neden:** Başarısız git çağrıları sessizce olumlu sonuca dönüşüyordu: doctor bozuk git'e '[PASS] git: ?' diyordu, oturum özeti bozuk index'te 'çalışma ağacı temiz' diyordu ve ilk değişen dosyanın adını 1 karakter eksik gösteriyordu, %guncelle hazırlığında geri dönüş etiketi kullanıcının değişikliğini içermeyebiliyordu, merge-file hatası '255 çakışma' sayılıyordu, %guncelle-proje paket şablonu ve ekip reposu denetimlerinde hata 'değişiklik yok / ekip yok' diye okunuyordu. Artık ÇALIŞMIYOR / ÖLÇÜLEMEDİ yazılır ya da akış durur. Git deposu olmayan projede ekip reposu satırı 'ÖLÇÜLEMEDİ' gürültüsü basmaz; bütünlük raporunun asgari güvence satırı hash hatasında ÖLÇÜLEMEDİ yazar.
- **dosyalar:** `scripts/install.py`, `scripts/session_brief.py`, `scripts/guncelle.py`, `scripts/guncelle_proje.py`, `tests/test_install.py`, `tests/test_session_brief.py`, `tests/test_guncelle.py`, `tests/test_guncelle_proje.py`
- **test:** `python tests/run_tests.py -k install`, `python tests/run_tests.py -k session_brief`, `python tests/run_tests.py -k guncelle`
- **gerektirir:** `0.2.0-03`

### 0.2.0-11 · Test takımı: mutasyon denetiminde sağ kalan kurallar teste bağlandı (düzeltme)

- **neden:** Bağımsız mutasyon denetimi 11 kuralın bozulsa bile testleri yeşil bıraktığını ölçtü (doctor SAP profil FAIL'i, bozuk manifest, V6d, %guncelle-proje kapanış/damga/savunma dalları). Ürün davranışı değişmedi; yalnız regresyon koruması eklendi. Vakum tarayıcısının kalibrasyon testleri: büyük harfli vurgu sözcükleri vaat sayılmaz, üründe geçen kısa etiket vaat sayılır.
- **dosyalar:** `tests/test_doctor.py`, `tests/test_behavior_manifest.py`, `tests/test_guncelle.py`, `tests/test_guncelle_proje.py`, `tests/test_vakum_tara.py`
- **test:** `python tests/run_tests.py -k doctor`, `python tests/run_tests.py -k behavior_manifest`, `python tests/run_tests.py -k guncelle`, `python tests/run_tests.py -k vakum_tara`
- **gerektirir:** —

## v0.1.0 — 2026-09-18

### 0.1.0-01 · İlk public yayın (yetenek)

- **neden:** aXet template'in ilk public sürümü. Bu etiket sonraki yayınların güncelleme tabanıdır; taze klon bu yayını zaten içerir, %guncelle planına girmez.
- **dosyalar:** `README.md`
- **test:** —
- **gerektirir:** —

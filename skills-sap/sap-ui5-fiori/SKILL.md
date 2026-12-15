---
name: sap-ui5-fiori
description: >
  Use for freestyle SAPUI5 / Fiori apps on OData V2 that consume RAP or SEGW services: canonical app template
  (shared screen library for reports on UI5 >= 1.120, library-free body, 1.71 / 1.120 parts), app skeleton (npm workspace, manifest, bootstrap from the backend's own UI5, UI5 version
  and theme measured from the backend, proxy), save plumbing (sequential update, to_X navigation, JSON
  edit buffer), value help, ALV-parity list screens with sap.ui.table grid, select-options filter screens,
  i18n, delete-flow UI, local run, BSP deploy after user OK, runtime verification. Triggers:
  "UI5 ekranı", "Fiori uygulaması", "freestyle UI", "liste ekranı", "rapor filtre ekranı", "F4 value help",
  "kaydetmiyor", "Kaydedilemedi", "i18n etiketi", "lokal çalıştır", "logon popup", "UI deploy", "BSP
  deploy", "manifest.json", "ortak kütüphane". Do not use for CDS, RAP or BDEF backend (sap-rap), SEGW or DPC (sap-odata-backend),
  classic Dynpro or ALV (sap-classic-abap) or triaging a new request (sap-intake-triage).
---

# Freestyle UI5 / Fiori — iskelet, plumbing, liste ekranı, deploy, doğrulama

> **Profil:** kaynak dersler `s4_private` sistemde, OData V2 (RAP ve SEGW) tüketen freestyle uygulamalarda ölçüldü.
> `ecc`'de SEGW servisine bağlı uygulamada ortak kurallar geçerlidir, RAP'e özgü satırlar (`to_X` kaynağı, BO kilidi)
> değil. `s4_public` / `btp_abap`'ta tüketilen servis türü ve BSP deploy yolu farklı olabilir — **DOĞRULANMADI**:
> `sap-project.json` `sap_profile` bunlardan biriyse DUR, kullanıcıya sor.
> Kesin yasaklar (A/B/C/D) ve liste ekranı ALV paritesi SAP çekirdeğinde (`00-sap.md`) yüklüdür; burada tekrarlanmaz.
> Backend: `%sap-rap` (CDS/BDEF/SRVD, value-help yerleşimi, silme guard'ı) · `%sap-odata-backend` (SEGW/DPC, `$filter`, serileştirme).

## When to use this skill
- Yeni bir freestyle UI5 uygulaması kurulacak ya da mevcut bir ekrana özellik eklenecekken.
- Liste/rapor ekranı, filtre ekranı, value-help, kaydet/sil akışı, i18n metni işi.
- "Kaydetmiyor", "Kaydedilemedi", "F4 yansımıyor", "arama sonuç vermiyor", "ekran açılmıyor", "logon popup'ı geçmiyor",
  "deploy oldu ama canlıda eski" gibi UI belirtileri.
- Uygulamayı lokal çalıştırma, BSP'ye deploy hazırlığı ve deploy sonrası doğrulama.
- **Kullanma:** backend objesi (CDS, BDEF, behavior sınıfı, SRVD/SRVB) → `%sap-rap` · SEGW/DPC → `%sap-odata-backend` ·
  klasik Dynpro/ALV → `%sap-classic-abap` · yeni talebin ilk ele alınışı → `%sap-intake-triage`.

## How to use this skill

### 0. Her UI işinde ortak akış
1. Talep sınıflandı mı → değilse `%sap-intake-triage`. Paket `.rules.md` ve `SESSION_NOTES.md` son kaydı (`%sap-dev`).
2. Tanıdık bir belirtiyse önce `%recall`, sonra `references/known-errors-ui5.md`.
3. **Kullanıcıdan gelir, uydurulmaz:** servis adı, alan listesi ve etiketler (spesifikasyondan), BSP adı, SAP paketi,
   transport, ortak VH mı yerel mi, varyant servisi var mı.
4. Alan/navigation/function import adı **canlı `$metadata`**'dan:
   `scripts/fetch_ui_source.py metadata <SERVIS> --alan <Ad> --tip <EntityType>` (tip-kapsamlı, salt okuma; kimlik
   sırası env → proje `.conn_adt` (yalnız aynı sistem) → Windows giriş penceresi — kullanıcıdan parola ya da tarayıcıda
   kaydetme isteme). Uygulamanın `metadata.xml`'i bayatsa `--kaydet --app <app>` (elle satır ekleme YOK;
   `references/deploy-and-local-run.md` §7.5) → `scripts/check_ui_odata_refs.py`. Kontrol API'si şüphesinde UI5 API referansı. Tahmin yok.
5. Plumbing (save, nav, `setData`, master-detail) `references/freestyle-odata-v2.md` §1–2'den; iş içeriği her ekranda ayrıca yazılır.
6. Kapanış: statik kontroller (§5) → `%code-review` → lokal çalıştır → **kullanıcı testi** → (OK ise) deploy → `verify`
   → `%verify-done` → paket `SESSION_NOTES.md`.

### 1. Yeni uygulama iskeleti
- **Şablondan başla:** `templates/ui5-freestyle/README.md` — backend UI5 sürümü + tema ölçülür (`app-skeleton.md` §7.1),
  README §1 adım 0 tablosuyla gövde seçilir: **rapor ekranı + backend ≥ 1.120 → `app/` (ortak kütüphane tüketicisi; projede
  kütüphane yoksa önce `library/` kurulur — `references/ortak-kutuphane.md`)**; backend < 1.120 ya da işlem ekranı →
  `app-bagimsiz/` + `surum/<1.71|1.120>/` parçası. Yer tutucular doldurulur. Sıfırdan iskelet yalnız şablon uymuyorsa
  (gerekçeyi kullanıcıya söyle).
- **Önce oku:** `references/app-skeleton.md` (§7.1 sürüm/tema, §13 kontrol listesi) · `references/checklists.md` Faz 1–2.
- **Yap (şablonun açıkladığı parçalar):** `ui/` workspace, sade uygulama `package.json` (middleware paket adları dahil), `ui5.yaml` (kanonik host), backend UI5'inden yükleyen `index.html`,
  manifest, Component, `App.view`, `localService/metadata.xml`, i18n iki dosya.
- **Karara bağla (kod yazmadan):** düzenlenebilir alt grid var mı (→ JSON edit-buffer), liste ekranı var mı (→ grid).
- **Doğrula:** `check_i18n_keys.py`, `check_list_view_grid.py`, `deploy_ui.py prepare <app> --no-build`.

### 2. Kaydet / oluştur / aksiyon (OData V2)
- **Önce oku:** `references/freestyle-odata-v2.md` §0–2, §5–7.
- **Yap:** `blur` + `setTimeout(0)` → `isNew ? tek nested create : başlık MERGE + kalem create(nav yolu)/update/remove`
  → `_runSeq` sıralı → `MessageBox.success` / `_parseError`. Boş tarih `null`, dolu tarih `Date`, Boolean `true/false`.
- **Doğrula:** `check_ui5_freestyle_traps.py` + `check_ui_odata_refs.py`; runtime'da 0 kalem / yalnız update /
  yalnız create / karışık yolların hepsi başarı ya da hata mesajına ulaşıyor.
- "Kaydedilemedi" → önce gerçek hata (F12 Network gövdesi / `_parseError`), sonra tek düzeltme.

### 3. Value-help
- **Önce oku:** `references/freestyle-odata-v2.md` §3 · ortak/yerel VH kararı `%sap-rap` → `references/value-help.md` (kullanıcıya sor).
- **Yap:** onayda kontrol + model birlikte; hedef çağıran input'un binding yolundan; kod + ad; elle girişte doğrulama + save guard.
- **Doğrula:** her F4'ten sonra **kendi** alanı doldu mu; boş listede servis `$metadata`'sında VH set var mı.

### 4. Liste / rapor ekranı ve filtre ekranı
- **Önce oku:** `references/list-grid-alv.md` · **rapor ekranında `references/ortak-kutuphane.md`** (§0 kural: util
  kopyalanmaz, projenin ortak kütüphanesi bağlanır; tutar/miktar varsa toplam yöntem A; seçim ekranında seçim varyantı) ·
  görsel kurallar `references/fiori-elements-ux.md` §2.
- **Kullanıcıdan:** kolonlar ve sırası, filtre alanları, projede ortak kütüphane / varyant servisi var mı, tutar/miktar
  kolonu ve toplam kararı (FS'te yazılır).
- **Yap:** rapor + backend ≥ 1.120 → şablon `app/`'i kopyala, kütüphaneyi BAĞLA (§0). Aksi hâlde şablon `app-bagimsiz/`'den:
  grid beş parça; `TablePersonalizer` (kolon göster/gizle +
  varyant + Excel + kolon filtresi kutusu/penceresi — §3, §6.4); filtre MultiInput + ValueHelpDialog, `caseSensitive` yok,
  wildcard yardımcısı yalnız seçim ekranı/VH'de. Satır modu ve boş durum sürüme bağlı (`app-skeleton.md` §7.1); Toplam'lı
  grid'de `visibleRowCountMode="Auto"`.
- **Doğrula:** `check_list_view_grid.py`, `check_filter_search_pattern.py` (kütüphane kaynağını da tarar); runtime'da
  sırala/filtrele/varyant/Excel (+ toplam, seçim varyantı).

### 5. Statik kontroller (her değişiklikten sonra)
```bash
S=<TEMPLATE>/skills-sap/sap-ui5-fiori/scripts
python $S/check_ui5_freestyle_traps.py <app>
python $S/check_list_view_grid.py <app>
python $S/check_filter_search_pattern.py <app>
python $S/check_i18n_keys.py <app>
python $S/check_ui_odata_refs.py --app <app> --metadata <kaydedilen $metadata> [--metadata-for SERVIS=dosya] [--project-dir <proje>]
```
Çıkış 2 = ölçüm yok (temiz değil). Her çıktının **KAPSAM** satırı rapora yazılır — "0 bulgu" yalnız o yüzey içindir.

### 6. Silme akışı (UI)
- **Önce oku:** `references/delete-flow-ui.md` · backend guard `%sap-rap` → `references/delete-guard.md`.
- **Duruma bağlı pasiflik** (onaylı kayıtta Düzenle/Sil/aksiyon kapalı): kural backend'de feature control'dür
  (`%sap-rap` → `references/feature-control.md` §6); freestyle UI `$metadata`'daki path özelliğine (`sap:updatable-path` …)
  `enabled`/`editable` bağlar — kendiliğinden uygulanmaz, UI'da gizlemek tek başına kural değildir.
- **Yap:** seçim temizliği tek giriş noktasında (`rowsUpdated` değil); pending guard = `onSave` payload'ı (başlık dahil);
  sıralı `remove`; çok satırlı mesaj; onay dialogu.
- **Doğrula:** §5 minimum runtime testi; **test verisi yaratma**, guard'ı kanıtlanmamış kayıtta silme deneme.

### 7. Lokal çalıştırma
- **Önce oku:** `references/deploy-and-local-run.md` §1.
- **Yap:** `npm run start-noflp` (arka planda, port çıktıdan); kullanıcıya adres ver. Kurulum yalnız `ui/` kökünde ve onayla.
- **Popup:** logda `lrep`/varyant 401 → flexibility kapat + localStorage varyant; yalnız `$metadata` 401 ısrarlı →
  **hesap kilidi**, deneme yapma, kullanıcıya söyle. Kapatırken PID ile.

### 8. Deploy (kullanıcı OK'undan sonra)
- **Önce oku:** `references/deploy-and-local-run.md` §2–6.
- **Kullanıcıdan:** BSP adı, SAP paketi, transport; lokal testten sonra sohbette açık **OK**.
- **BSP adı:** müşteri ad alanında (Z/Y ya da `sap-project.json` `customer_namespaces`'ta bildirilmiş `/<NS>/`), ≤ 15;
  namespace'li adda `prepare --project-dir <proje>` (deploy-and-local-run §2).
- **Sıra:** `deploy_ui.py prepare <app>` → lokal test kullanıcıya gösterildi → OK → (geliştirici kabuğunda
  `FIORI_TOOLS_USER`/`FIORI_TOOLS_PASSWORD` set) → `deploy_ui.py deploy <app> --user-ok "<onay cümlesi>" --sap-write
  --scope S1 --reason "<gerekçe>" --project-dir <proje>` (SAP yazma kapısı: `sap-write.local` + tier DEV +
  `ui5-deploy.yaml` hedefi == `.conn_adt`; red → çıkış 3, kullanıcıya bildir, ayar değiştirme) →
  sonuç + `verify` aynı mesajda. Statik yardım sayfaları varsa `verify_ui_static_assets.py`.
- Parola okunmaz, yazdırılmaz, komut satırına konmaz. Yalın `fiori deploy` / `npm run deploy` koşulmaz.

### 8a. Kaynak yerelde yoksa (yalnız SAP'de deploy edilmiş uygulama)
- **Önce oku:** `references/deploy-and-local-run.md` §7.
- **Sıra (atlanamaz):** `fetch_ui_source.py indir <BSP> --out <paket>/ui/<app>` → `npm install` (onayla) →
  `fetch_ui_source.py eslik <app>` — **eşit değilse düzenleme yok**, farkları kullanıcıya göster → düzenle →
  `ui_local_proxy.py <app>` ile salt-okur yerel test (yazma istekleri 403) → kullanıcı OK → `deploy_ui.py deploy`
  (drift + tam liste kendiliğinden).
- **Kaynak yerelde VAR ama `.canli/` yok** (repoda doğmuş uygulama): deploy, BSP canlıdaysa durur (`no_snapshot`) →
  `fetch_ui_source.py anlik-kur <app>`; fark çıkarsa kullanıcıya göster, kararı o verir (`--kabul` / `indir`).
  `deploy --anliksiz` YALNIZ kullanıcı canlıyı bilerek ezmeyi kabul ettiyse (§7.4).
- Kaynağı kullanıcıdan istemek bu yol denendikten sonradır; TS/Fiori Elements/eşlik FAIL → DUR, kullanıcıya sor.

### 9. Runtime doğrulama
- **Önce oku:** `references/runtime-verification.md`.
- **Yap:** `scripts/ui-smoke/run_ui_smoke.py --port <port>` (Playwright proje içi kuruluysa; kurulumu kullanıcı onaylar)
  ya da kullanıcıyla elle konsol + ana akış. Ölçüm model API'siyle ve sayıyla (`firePress`, `getModel().getData()`,
  `getSelectedIndices().length`); DOM satır sayısı ya da `click()` sonucu kanıt değil.
- aXet içinde tarayıcıyı sürmek (playwright-cli, `--no-sandbox` config, arka plan sunucu, `view` ile ekran görüntüsü,
  CDP): runtime-verification §4.6 — ölçülmüş reçete ve ölçülmeyenler orada. Smoke'ta `--channel chrome|msedge`.

## Referanslar, şablonlar ve script'ler
| Dosya | İçerik |
|---|---|
| `templates/ui5-freestyle/` | kanonik freestyle uygulama: seçim ekranı → grid liste → değişiklik ekranı; `library/` (projenin ortak ekran kütüphanesi) + `app/` (onu bağlayan rapor ekranı, UI5 ≥ 1.120) · `app-bagimsiz/` (kütüphanesiz gövde) + sürüm parçaları `surum/1.71/`, `surum/1.120/` (`SurumParca`); varyant servisi RAP referansı `backend-referans/`; kopyalama sırası ve ölçülmeyenler `README.md` |
| `references/app-skeleton.md` | adlandırma (BSP ≤ 15, müşteri ad alanı), §7.1 UI5 sürümü + tema backend'den ölçülür ve sürüme bağlı kontroller tablosu, npm workspace, devDeps, scripts, `ui5.yaml`, kanonik host, `index.html` bootstrap (backend UI5'i; mock modu), manifest şablonu + kuralları (`settings.data` tuzağı, annotation), Component, App.view, localService, CSS/kütüphaneler, iskelet kontrol listesi |
| `references/freestyle-odata-v2.md` | PRE-FLIGHT, save deseni + `_runSeq` + S1–S12, JSON edit-buffer, `to_X`, `setData` şekli, master-detail, value-help C1–C8, T1–T7 tuzakları, OData tipleri, Edm payload tipleri, sayısal input, miktar formatter, sıfır dolgusu, `MessageBox.success`, çok satırlı `_parseError`, function import, canlı `$metadata` çapraz kontrolü, i18n, `$batch` |
| `references/list-grid-alv.md` | grid kararı ve reddedilenler, grid beş parça (sürüme bağlı satır modu), kişiselleştirme util sözleşmesi (şablondan; kolonlar/varyant/Excel), grid seçimi ve dialog, `AnalyticalTable` tuzakları, SELECT-OPTIONS filtre ekranı + `_parseSearchTerm`, kolon filtresi kutu + **Filtre…** penceresi (§6.4), m.Table istisnası |
| `references/ortak-kutuphane.md` | rapor ekranı = projenin ortak ekran kütüphanesi: §0 kural (bağla, kopyalama · toplam yöntem A · seçim varyantı · sürüm tabanı ≥ 1.120), kurulum, tüketim, kancalar, yayın/geri dönüş, tuzaklar, FS kararları, kütüphane deploy sınırı (tam liste / anlık görüntü ÖLÇÜLMEZ, `--anliksiz`) |
| `references/delete-flow-ui.md` | seçim bayatlaması, pending guard = save payload'ı, sıralı `remove` + kapanış tuzağı, mesaj/i18n, minimum runtime testi |
| `references/deploy-and-local-run.md` | lokal çalıştırma, popup iki tuzak (flex ↔ hesap kilidi), PID ile kapatma, `ui5-deploy.yaml`, `deploy_ui.py` akışı ve kullanıcı OK kapısı, env kimlik, elle komut, deploy hataları, statik varlık doğrulaması, önerilen izin kuralları |
| `references/runtime-verification.md` | dört katman, statik kontroller ve KAPSAM okuma, done kriteri, Playwright smoke, aXet içinde playwright-cli reçetesi (§4.6), `firePress`/model API ölçümü, backend'siz mekanizma teyidi, test verisi kuralı, zararsız konsol gürültüsü |
| `references/fiori-elements-ux.md` | UI yaklaşımı kararı, zorunlu UX kuralları ve yapma listesi, on ilke, mesajlar, durum gösterimi, tema, erişilebilirlik, bilinen çelişkiler (`sap.f`, form yerleşimi, toast), Fiori Elements annotation'ları, tasarım kontrol listesi |
| `references/checklists.md` | oluşturma 6 faz + FE inceleme listesi; her satırda otomatik karşılık (script ya da `yok`) |
| `references/known-errors-ui5.md` | belirti → bölüm indeksi |
| `scripts/check_ui5_freestyle_traps.py` | T1 `_X` nav + T4 `f:fields` içi container = ERROR; T2 `type=Number` + T3 `core:Title` = WARN; UI5 kütüphane kaynağını (`src/` altında `.library` kökü) de tarar |
| `scripts/check_list_view_grid.py` | liste/rapor adlı view'da `sap.m.Table` |
| `scripts/fetch_ui_source.py` | kaynağı yerelde olmayan uygulama: `indir` (OData zip / ADT filestore → `webapp` geri kurma + iskelet + `.canli/`) · `eslik` (değiştirmeden build == canlı) · `drift` · `anlik-kur` (yerelde olan uygulamaya `.canli/`, Z160) · `metadata` (tip-kapsamlı alan kontrolü; `--kaydet` ile `metadata.xml`'i SAP yanıtıyla yeniler) — deploy-and-local-run §7 |
| `scripts/ui_local_proxy.py` | salt-okur yerel test sunucusu: dist'i sunar, `/sap/*` okumalarını iletir (GET/HEAD + yalnız GET parçalı `/sap/opu/odata(4)/…/$batch`; ayrıştır → doğrula → yeniden kur: parça bazlı beyaz liste — tek `Content-Type`, sınırla bölünen her parça `application/http` + tam `GET … HTTP/1.1`; emin olunamayan 403 — ve SAP'ye istemcinin baytları değil proxy'nin kurduğu kanonik gövde gider: yeni sınır, prolog/epilog yok, beyaz liste iç başlıklar), yazma istekleri, yabancı Host ve yabancı köken (`Origin` / `Sec-Fetch-Site`; başka localhost portu dahil) 403 |
| `scripts/check_filter_search_pattern.py` | `caseSensitive:false` BLOCKER; filtre VH'si MultiInput değil WARNING |
| `scripts/check_i18n_keys.py` | kullanılan anahtar iki dosyada mı (dinamik önek `"x." + v` dahil), yer tutucu kümesi, tek kesme |
| `scripts/check_ui_odata_refs.py` | kaydedilmiş `$metadata`'ya karşı entity set / function import / property (çok servisli, namespace'li servis `/NS/AD`), çevrimdışı |
| `scripts/deploy_ui.py` | `prepare` (ağ yok; BSP adı müşteri ad politikasıyla, yinelenen anahtar) · `verify` (canlı preload ↔ dist) · `deploy` (`--user-ok` + env kimlik + SAP yazma kapısı `gate.check_write`/`check_target_system` zorunlu); `ui5.yaml type: library` → library kipi (Flat dist + `library-preload.js`; tam liste / anlık görüntü ÖLÇÜLMEZ) |
| `scripts/verify_ui_static_assets.py` | canlı BSP statik dosyaları ↔ dist ↔ webapp (enjekte meta ayıklanır) |
| `scripts/ui-smoke/` | Playwright smoke: config, genel spec, hesap kilidi güvenli koşucu |
| `tests/run_tests.py` | script'lerin çevrimdışı pozitif/negatif testleri (örnek uygulamalar + sahte yerel sunucu) |

## Rules
- **Tahmin yok:** alan/navigation/function import adı, Edm tipi, kontrol API'si; önce referans ve canlı `$metadata`,
  sonra kod. Belirsizse DUR, sor. "Böyle bir desen yok" demeden paketteki çalışan UI kaynaklarını oku.
- **Plumbing icat edilmez, iş içeriği kopyalanmaz.** Save = sıralı `update(merge)`/nav yoluna `create`; nav = `to_X`;
  `setProperty` + `submitChanges` save'i, paralel OData değişikliği, `createEntry` deep nav, `caseSensitive:false`,
  düzenlenebilir sayısal `type="Number"`, liste ekranında `sap.m.Table` (mobil istisna dışında) kullanılmaz.
- **Done = statik PASS + runtime ölçümü + tam kapsam.** `node --check`, XML geçerliliği ya da script "0 bulgu"su tek
  başına yeterli değil; KAPSAM satırı okunur.
- **Kör hata düzeltme yok:** önce gerçek HTTP hatası; bir çare tutmadıysa tekrarlanmaz, teşhis sorgulanır.
- **Deploy yalnız kullanıcı lokal testten sonra sohbette açıkça OK dediğinde**, `deploy_ui.py` ile. Parola okunmaz,
  yazdırılmaz; `fiori deploy`/`npm run deploy` doğrudan koşulmaz; transport ve paket kullanıcıdan (yasak C).
- `deploy_ui.py deploy` SAP'ye yazar ⇒ `sap_adt_cli` yazmalarıyla AYNI kapıdan geçer (`references/deploy-and-local-run.md`
  §3.2a): anahtar kapalı, tier DEV değil, hedef `.conn_adt` ile aynı değil, `ui5-deploy.yaml` `app.package` boş/yer tutucu
  ya da paket `$TMP` değilken `app.transport` boş/`null`/yer tutucu (`ADR_0005_C`) → red. `ask` izin kuralı ikincil katmandır
  (oturum izni verilince sormadan geçer).
- SAP'ye yazan `deploy_ui.py deploy` etkileşimsiz `axet-code run` modunda yaptırılmaz: ask kuralları run modunda sormadan
  onaylar (ölçüldü, 1.3.0, eski `*deploy_ui.py*deploy *` deseniyle); `*deploy_ui*` deseninin kendi eşleşmesi ölçülmedi.
  TUI'de sorması beklenir (DOĞRULANMADI); desen kısa olduğu için `prepare`/`verify` da eşleşir (simülasyon).
- Lokal logon popup'ı ısrarlıysa **tekrar deneme yapılmaz** (hesap kilidi). Lokal sunucu PID ile kapatılır.
- `npm install` yalnız `ui/` kökünde ve kullanıcıya söylenerek; global kurulum yapılmaz.
- Test verisi yaratılmaz; SAP'de veri değiştiren deneme (silme, kaydetme) kullanıcı onayıyla ve öncesi/sonrası okunarak.
- i18n değişikliği iki dosyada. Paylaşılan util/yardımcı tek tüketici için değiştirilmez (önce kullanım yerleri).
- Denemelerden sonra çalışan yöntem bulunduysa ya da yeni bir UI tuzağı yaşandıysa `%remember`.

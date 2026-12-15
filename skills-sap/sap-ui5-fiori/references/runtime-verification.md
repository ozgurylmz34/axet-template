# Doğrulama — "done" kriteri, statik kontroller, runtime ölçümü

> Kural: **"node --check OK / XML well-formed / script PASS" runtime ve fonksiyonel hatayı yakalamaz.** UI işi ancak
> statik kontroller **ve** runtime ölçümü birlikte geçince bitmiştir. Kaynak ekipte altı bug-gate turu + sözdizimi +
> grep geçen bir değişiklikte bozuk dil ve yazım hatası yine de ancak ekranda görüldü.

---

## 1. Dört katman

| Katman | Ne | aXet karşılığı |
|---|---|---|
| **Plumbing reuse** | Save/nav/setData/master-detail mekaniği kanonik desenden, icat edilmez | `freestyle-odata-v2.md` §1–2 |
| **Statik tuzak kontrolü** | Deterministik, saniyeler | §2 script'leri |
| **Done kriteri** | Statik PASS + runtime smoke + tam kapsam | §3 |
| **Runtime smoke** | Uygulama açılır, konsol yakalanır, ana akış çalışır | §4 (`scripts/ui-smoke/`) ya da kullanıcıyla elle |

## 2. Statik kontroller (hepsi stdlib Python, ağa çıkmaz)

```bash
S=<TEMPLATE>/skills-sap/sap-ui5-fiori/scripts
python $S/check_ui5_freestyle_traps.py   <app> [--strict]     # T1 _X nav, T4 Form içi container = ERROR; T2 type=Number, T3 core:Title = WARN
python $S/check_list_view_grid.py        <app>                # liste/rapor adlı view'da sap.m.Table
python $S/check_filter_search_pattern.py <app>                # caseSensitive:false BLOCKER; filtre VH'si MultiInput değil WARNING
python $S/check_i18n_keys.py             <app> [--js-helper _txt] [--locale-optional]
python $S/check_ui_odata_refs.py --app <app> --metadata <main.xml> [--metadata-for SERVIS=dosya.xml]
python $S/deploy_ui.py prepare <app> --no-build               # deploy öncesi yapı (ağ yok)
```
- Çıkış: `0` bulgu yok · `1` bulgu · `2` **ölçüm yok** (yol yanlış, `webapp` yok, metadata EDMX değil). `2` temiz değildir.
- Her script sonunda **KAPSAM** satırı basar: neye bakmadığı. "0 bulgu" = "aracın baktığı yüzeyde bulgu yok"; özellikle
  sıfır bulguda KAPSAM satırı okunur ve rapora yazılır.
- UI5 linter (`@ui5/linter`) proje devDependency'si olarak kuruluysa `npx --no-install ui5lint` ek katmandır (deprecated
  API, eksik bağımlılık). Bu template'te kurulu değildir ve çıktısı DOĞRULANMADI; kurulum projede kullanıcı kararıdır.
- Kontrol API'si / property / aggregation adı şüphesinde tahmin edilmez: UI5 API referansı (proje sürümü) okunur.
- **Toplu XML/HTML düzenlemesinden (script/regex) sonra her dosyayı ayrıştır** (`xml.etree.ElementTree.parse`; JSON'da
  `json.load`). "Etiket sonuna kadar" desenleri (`[^>]*`) attribute değerindeki `>`'de erken kapanır ve UI5 binding'i
  (`{model>/yol}`) bir `>` içerir: vakada yeni attribute değerin ortasına yazıldı, 5 dosyanın 4'ü bozuldu, hata yalnız
  render'da çıktı (ekip dersi). Tırnak duyarlı desen (tırnak dışı `>` olmayan karakter ya da tırnaklı dizge tekrarı) ya da
  parser kullan; N dosyaya uygulamadan önce 1 dosyada koş ve çıktıya bak. Exit 0 değil, ayrıştırma başarısı kanıttır.

## 3. Done kriteri

1. Statik kontroller çalıştı, bulgular düzeltildi ya da gerekçeli istisna yazıldı; KAPSAM satırları raporda.
2. **Runtime smoke** geçti: uygulama açılır, **sıfır gerçek konsol hatası** (render crash yok), `$metadata` 200, ana akış
   (liste yükle → filtrele → detay → kaydet/aksiyon) en az bir kez. Dialog/view'ı **açarak** (Form içi container gibi
   hatalar yalnız render'da çıkar).
   **Her route** (ve her dialog/fragment) en az bir kez açılır: statik PASS ve geçerli XML "hazır" demek değildir — yanlış
   namespace ya da aggregation eşleşmesi geçerli XML üretir ama ekran boş açılır; otorite tarayıcıdır (ekip dersi).
3. **Tam kapsam:** çıktı istenen işin her maddesine karşı tek tek doğrulandı. Spesifikasyondaki bir kural (gating,
   cascade, zorunlu alan) **UI'da gerçekten kodlandı mı** — bir analiz/recon belgesi implementasyon değildir. Bilinçli
   ertelenen parça açıkça yazılır.
4. **Kör hata düzeltme yok:** "Kaydedilemedi" gibi opak hatada deneme-yanılma yapılmaz → önce gerçek hata alınır:
   tarayıcı F12 Network (status + yanıt gövdesi) / Console, ya da `_parseError` çıktısı. Kanıtsız tek satır bile
   değiştirilmez. Bir çare ilk denemede tutmadıysa tekrarlanmaz, dayandığı teşhis sorgulanır.
5. Alt ajandan gelen "done/verified" raporu kanıt (komut + çıktı) olmadan kabul edilmez → `%verify-done`.

## 4. Runtime ölçüm teknikleri

### 4.1 `scripts/ui-smoke/` — Playwright smoke
Tekrarlanabilir, başsız, commit'lenebilir smoke seti (config + genel spec + koşucu).
```bash
# Ön koşul (bir kez, proje kararıyla; global kurulum değil):
#   cd <TEMPLATE>/skills-sap/sap-ui5-fiori/scripts/ui-smoke && npm install
#   + ya `--channel chrome|msedge` (kurulu tarayıcı, indirme yok) ya da `npx playwright install chromium`
# Uygulama lokal çalışıyor olmalı (deploy-and-local-run.md §1); kimlik geliştiricinin kabuğunda:
#   FIORI_TOOLS_USER / FIORI_TOOLS_PASSWORD
python <TEMPLATE>/skills-sap/sap-ui5-fiori/scripts/ui-smoke/run_ui_smoke.py --port <port> [--spec ui.smoke.spec.ts] [--no-auth] [--channel chrome|msedge] [--dry-run]
```
- Koşucu Playwright'ı **kurmaz**; yoksa kurulum komutunu yazıp çıkış 2.
- `--channel chrome|msedge`: indirilmiş Chromium yerine kurulu Chrome/Edge. aXet.code'da tarayıcı indirmesi izin kuralıyla
  yasak olduğu için orada bu biçim kullanılır. Ölçüm (2026-09-22, normal kabuk = Claude Code Git Bash, aXet DIŞINDA,
  `@playwright/test` 1.63.0, indirilmiş Chromium YOK, yerel HTTP'de UI5 sayfası): `--channel chrome` ve
  `--channel msedge` çıkış 0; kanalsız kontrol çıkış 1 `Executable doesn't exist`. Bu koşucunun **aXet bash'inde**
  koştuğu **ÖLÇÜLMEDİ**.
- `--no-sandbox` seçeneği bilinçli olarak YOK: Playwright test runner `chromiumSandbox: true` verilmedikçe Chromium'a
  `--no-sandbox`'ı kendisi ekler (playwright-core kaynağı; `DEBUG=pw:browser` başlatma satırında görüldü — normal
  kabukta, chrome ve msedge). §4.6'daki
  playwright-cli çökmesi bu farktan doğuyor olabilir — DOĞRULANMADI.
- `--dry-run`: ön koşullara bakmadan komutu ve tarayıcı ayarını basar (çıkış 0); hiçbir şey koşmaz.
- **Hesap kilidi önlemi:** testten önce **tek** kimlik denemesi (`/sap/opu/odata/sap/`); 401 → çıkış 3, **tekrar denemez**
  (tekrarlı başarısız logon kullanıcıyı kilitler). `retries: 0`.
- Fiori dev proxy'si basic auth'u SAP'ye iletir → `httpCredentials` ile gerçek veri akışı test edilir (kaynakta ölçüldü).
- Spec: sayfa açılır, `$metadata` 200 + gövde boş değil, bilinen zararsız mesajlar (§5) dışında **sıfır konsol hatası**.
  Uygulamaya özel akış için spec kopyalanıp genişletilir (`--spec`).
- Etkileşimli tarayıcı otomasyonu (bir ajan için canlı tarayıcı sürmek) **gate değildir**: yavaştır ve taze bağlamda SAP
  oturumu olmadığından yalnız render görülür. Hata ayıklamada kullanılabilir.

### 4.2 Tıklama yerine UI5 API'si
Playwright `click()` bir `sap.m.Button`'da press handler'ını **tetiklemeyebilir** (koordinat/overlay/header artefaktı) —
buton enabled + visible + press bağlı olsa bile. "Düzeltme çalışmıyor" sanılır. Kaynakta: `click()` sonrası grid temizlenmedi
(5 satır kaldı); `firePress()` ve controller metodunun doğrudan çağrısı 5 → 0 yaptı.
```javascript
// page.evaluate içinde
sap.ui.core.Element.registry.get("<tam-id>").firePress();                     // gerçek press eşdeğeri
sap.ui.core.Element.registry.get("<view-id>").getController().onClearFilters(); // doğrudan çağrı
```
Buton sağlığı: `getEnabled()`, `getVisible()`, `mEventRegistry.press`, `getDomRef().offsetParent`.

⛔ **Ters yönlü istisna — `MessageBox`:** `MessageBox.confirm/error` butonunda `firePress()` `onClose`'u **tetiklemedi**
(diyalog açık kaldı, akış ilerlemedi); gerçek DOM tıklaması (`page.click('#' + id)`) ilerletti (ekip ölçümü). Mekanizma
DOĞRULANMADI (yalnız belirti ölçüldü). Kural tek yönlü değil: normal butonda `firePress()` `click()`'ten sağlam,
MessageBox butonunda tersi — ikisini de dene, hangisinin ilerlettiğini ölç; "tetiklemedi"yi ürün kusuru sanma.
`Element.registry` API'si yeni sürümlerde değişebilir — proje UI5 sürümünde DOĞRULANMADI.

**Klavye kısayolu (Ctrl+A) testi — tık değil odak:** `sap.ui.table` (`selectionMode="MultiToggle"`) hücresine fare tıkı +
Ctrl+A yolunda hiç `rowSelectionChange` gelmedi; aynı hücreye `locator.focus()` + Ctrl+A `selectAll` olayını üretti
(`enableSelectAll="false"` iken de; ekip ölçümü 2026-10-17, UI5 1.120.23, deploy edilmiş uygulama). Tık yolu "kısayol
etkisiz" sonucunu verir ve koruma kodu hiç sınanmadan yeşil görünür. Önce `focus()` yolunu koş, olay sayacıyla (ör.
`rowSelectionChange` dinleyicisi) "olay geldi" kanıtını al; olay 0 ise "olay tetiklenmedi — test yolu doğrulanmadı" yaz.
Tık yolunun neden olay üretmediği ölçülmedi.

### 4.3 Durumu DOM'dan değil modelden, sayıyla oku
- `view.getModel("<ad>").getData()` / `getProperty("/items").length` — `sap.ui.table` sanal satır DOM'u satır sayısında
  yanıltır.
- Seçim: `getSelectedIndices().length` (grid) / `getSelectedItems().length` (m.Table).
- Genişlik/hiza/scroll: `getBoundingClientRect()`, `scrollLeft` — piksel olarak ölç.
- **Kaydın son kontrolü sunucu durumunu ölçer**, ekrandaki modeli değil: başarısız kayıt modeli sıfırlamaz, kullanıcının
  yazdığı değer ekranda kalır ⇒ kirli modeli okuyan kontrol sahte yeşildir. Yeniden okuma isteği ya da mock'un kabul/ret
  sayacı. Dosya üreten akışta (xlsx/pdf) içerik hücre/düzey bazında okunur. Testin koruduğu **mutasyonla** kanıtlanır:
  ilgili kod bozulur, test kırmızıya düşmeli (ekip ölçümü: içerik denetimi eklenince 13 mutasyonun 13'ü yakalandı).
- **DOM'da var olmak görünür olmak değildir:** Playwright tıklamadan önce kaydırır ve kırpılmış kabın içindeki öğeyi de
  tıklar. Görünürlük iddiasında iki ölçüm: öğenin `getBoundingClientRect()` kutusu kabın kutusunun içinde mi ·
  `document.elementFromPoint(merkezX, merkezY)` öğenin kendisini (ya da torununu) mu döndürüyor.
- **Olay parametre adı tahmin edilmez:** `oEvent.getParameter("<ad>")`'daki ad kontrolün `-dbg.js` kaynağındaki
  `fire<Olay>({…})` çağrısından okunur; olmayan ad hata vermez, `undefined` döner (ekip vakası: `SegmentedButton`
  `selectionChange` 1.120'de yalnız `item` taşır, `key` okuyan filtre hiç uygulanmadı).
- **Üretim kodunu kopyalayan test düzeneği aynı hatayı taşır:** olay yolu gerçek tıklamayla test edilir (controller'ı
  doğrudan çağırmak hatayı gizler); kontrol grubu olarak eski kod da koşulur — eski kod kırmızı vermiyorsa test hatayı
  yakalamıyor demektir.
- "Backend doğru, UI boş/yanlış": model verisi ile OData sonucunu **aynı evaluate'te** yan yana oku (ör. iki koleksiyonun
  birleşim anahtarları) → sıfır dolgusu gibi sessiz uyumsuzluk anında görünür; aday düzeltme canlı denenir
  (`freestyle-odata-v2.md` §5.6).

### 4.4 Backend'siz mekanizma teyidi
Proxy auth'u engelliyken istemci davranışı için: `oModel.setProperty("/pool", [/* 30 geniş satır */]); oModel.refresh();`
→ gerçek render/autofit yolu çalışır, sonuç sayıyla ölçülür (kaynakta yatay scroll sıçraması 0 → 898 px ölçüldü, düzeltme
sonrası 0). Gerçek OData ile son smoke yine kimlikli ortamda.

### 4.4a "Canlıda Fiori uygulamaları çalışıyor mu" — HTTP probu, tablo kontrolü değil
Canlıda (PRD ya da başka bir hedef) Fiori/OData kontrolünde yalnız yönetim tablolarına (TADIR, `O2PAGDIR`, `ICFSERVLOC`,
`/IWFND/I_MED_SRH`) bakıp "aktif" demek YETMEZ. Her servis için `/sap/opu/odata/sap/<SERVİS>/$metadata`, her uygulama için
`/sap/bc/ui5_ui5/sap/<bsp>/index.html` adresine **salt-okunur GET** at ve HTTP durum kodunu raporla; aynı probu DEV'de kontrol
grubu olarak da koş. Tablo karşılaştırması ikinci katmandır. Probu yapamadığın katmanı raporda "ÖLÇÜLEMEDİ" yaz, "aktif" deme.
*Vaka (kaynak ekip, 2026-11-16):* yalnız tablolara bakıldı — objeler var, BSP dosyaları aynı, SICF düğümleri açık, gateway kaydı
aktif görünüyordu; oysa bir OData servisi canlıda pasifti ve kullanıcı kendisi aktive etti (aktivasyon öncesi durum sonradan
ölçülemedi). Kimlik: kullanıcının kendi oturumu / env kimliği (model parola istemez, kimlik dosyası okumaz).

### 4.5 Test verisi
- **Test verisi yaratılmaz** (SAP'de kayıt açma yok). Senaryoya uygun kayıt yoksa "DOĞRULANAMADI (sebep)" yazılır.
- Geri alınamaz işlem (silme) guard'ı canlıda var ve güncel olduğu kanıtlanmadan denenmez (`delete-flow-ui.md` §5).
- Her denemenin öncesi ve sonrası veri okunarak (OData GET / tablo okuma) "değişmedi" iddiası ölçülür.

### 4.6 aXet.code içinde tarayıcıyı sürmek (playwright-cli)
aXet'in yerleşik tarayıcı aracı yok; `bash` + `@playwright/cli` ile etkileşimli olarak açılır, tıklanır, konsol/ağ okunur,
ekran görüntüsü `view` ile modele gösterilir. **Ölçüm:** 2026-09-22, aXet.code 1.3.0 (Windows), `@playwright/cli`
0.1.21, kurulu Chrome ve Edge. Kanıt yöntemi: tıklama anında üretilen rastgele işaret, **sunucu erişim logunda**
görüldü (modelin beyanına dayanılmadı). Yeni sürümde yeniden ölçülmeden güvenilmez.

**Neler ölçüldü (aXet içinde çalıştı):** arka planda yerel HTTP sunucusu + `job_kill` ile kapatma · `open` (config ile) ·
`snapshot` · `find` · ref ile `click` · `console` · `requests` · `eval` · `close` · `view` ile PNG okuma ·
CDP `attach`/`goto`/`detach` · UI5 `sap.m.Button` için hem `click` hem `firePress()`.

**Adımlar**
1. **Kurulum OTOMATİK — kullanıcı ve ajan komut çalıştırmaz (v0.5.4):** `install.py` (kurulum) ve `%guncelle`'nin son
   adımı `scripts/tarayici_hazirla.py`'yi koşar. O betik: kurulu Chrome'u (yoksa Edge'i) bulur · template klonunda
   **merkezi** `<AXET_HOME>/.araclar/playwright-cli` dizinine `@playwright/cli@0.1.21` kurar (proje başına kurulum YOK;
   dizin gitignore'lu) · **global** `~/.playwright/cli.config.json`'u yazar · duman testi yapar. İlk satırı
   `TARAYICI: HAZIR|ATLANDI|EKSİK — …`. Durumu `doctor.py`'nin `tarayıcı testi:` satırı da gösterir. HAZIR değilse
   betiği kullanıcıya **sormadan bir kez** koşmak serbesttir (idempotent: hazır ortamda hiçbir şeyi değiştirmez); yine
   HAZIR değilse satırı AYNEN kullanıcıya aktar. Tarayıcı **indirilmez**: `install-browser` aXet'in izin kuralıyla
   reddedildi (ölçüldü) ve gerekmez; `npx playwright-cli install` da gerekmez (bir denemede `ffmpeg` indirdi).
2. **Config — global dosya, proje dosyası GEREKMEZ:** betiğin yazdığı `~/.playwright/cli.config.json`:
   ```json
   {"browser":{"browserName":"chromium","launchOptions":{"channel":"chrome","args":["--no-sandbox"]}}}
   ```
   (Chrome yoksa `"channel":"msedge"`). playwright-cli bu dosyayı her çalışma klasöründe okur (kaynak: playwright-core
   `resolveCLIConfigForCLI` → `PWTEST_CLI_GLOBAL_CONFIG ?? os.homedir()` + `.playwright/cli.config.json`).
   **Ölçüldü (2026-09-22, aXet.code 1.3.0, Z60):** proje klasöründe `.playwright/` YOKKEN aXet bash'inde merkezi
   kurulumla `open` → `snapshot` → `close` rc 0, tarayıcı süreç komut satırında `--no-sandbox` VAR; global dosya yokken
   aynı `open` → `Error: Target crashed` (kontrol grubu). Kullanıcının kendi global dosyası farklıysa betik onu
   **EZMEZ** (yalnız kanal uygun ve `--no-sandbox` eksikse onu ekler).
   **Proje-düzeyi istisna:** bir uygulamaya özel ayar gerekiyorsa `%sap-ui5-user-guide`'daki
   `kd_ortam.py config --proje <dizin> [--kanal msedge] --no-sandbox` o klasöre `.playwright/cli.config.json` yazar.
   Proje dosyası global dosyanın ÜSTÜNE birleşir ve `launchOptions` sığ birleştiği için (kaynak: `mergeConfig`) proje
   dosyasına yazılan bir `args` global `--no-sandbox`'ı **ezer** — proje dosyasında `args` varsa `--no-sandbox` orada da
   olmalı (bu birleşim aXet'te ÖLÇÜLMEDİ, kaynaktan).
   **Neden `--no-sandbox`:** aXet bash'inde config'siz `open` → `Error: Session closed` ya da
   `Error: Target crashed`. `--browser chrome` / `--browser msedge` tek başına düzeltmedi. Aynı komut normal kabukta
   açılıyor. `--no-sandbox` içeren config ile Chrome'da ve Edge'de açıldı. playwright-cli Windows'ta her kanalda
   sandbox'ı açık başlatır (kaynak: playwright-core `validateBrowserConfig` Windows'ta koşulsuz `chromiumSandbox = true`;
   kanala bağlı ifade yalnız Linux dalında). Süreç komut satırında `--no-sandbox` yok — normal kabukta (aXet DIŞINDA)
   ölçüldü. `open --browser chrome|msedge` config'teki `args`'ı korur (normal kabukta ölçüldü). aXet bash'i kısıtlı bir Windows job içinde koşuyor; çökmenin sebebinin bu olduğu **DOĞRULANMADI**
   (`--no-sandbox` ile düzelmesiyle yalnız tutarlı). `--no-sandbox` süreç izolasyonunu kapatır: **yalnız yerel/güvenilir
   sayfa**.
3. **Sunucuyu başlat:** aXet `bash` aracını **arka plan** özelliğiyle çağır (`run_in_background: true`; `&` kullanma).
   Araç bir `shell_id` döner; durum/log `job_output`. Adresi `127.0.0.1:<port>` yaz (`localhost` IPv6'ya çözülüp başka
   sürece gidebilir). Ölçülen sunucu `python -m http.server <port> --bind 127.0.0.1 --directory <klasör>` (OpenUI5
   CDN'li sayfa). `npm start` / `fiori run` / `ui5 serve` ile gerçek uygulamanın aXet'te arka planda açılması
   **ÖLÇÜLMEDİ** (komutlar: `deploy-and-local-run.md` §1).
4. **Tarayıcı akışı** (her satır ayrı `bash` çağrısı olabilir; aynı `axet-code run` içinde oturum yaşar):
   ```bash
   export NO_UPDATE_NOTIFIER=1
   PW='node "<AXET_HOME>/.araclar/playwright-cli/node_modules/@playwright/cli/playwright-cli.js" -s=ui'
   #   <AXET_HOME> = template klonu, `C:/…` biçiminde (tam yolu doctor.py / tarayici_hazirla.py basar).
   #   `/c/…` biçimi aXet bash'inde node'a `C:\c\…` olarak gitti → MODULE_NOT_FOUND (ölçüldü). -s=<ad> her komutta.
   $PW open http://127.0.0.1:<port>/index.html
   $PW snapshot                            # rol + ad + ref (e1, e2 …). UI5 async: kontrol yoksa bir kez daha snapshot
   $PW find "Kaydet"                       # uzun ağaçta ref bulmak için
   $PW click e3                            # ref ile. `click -e=e3` YANLIŞ → "Unknown option: --e" (ölçüldü)
   $PW console error                       # konsol; argümansız `console` ölçüldü, seviye argümanı --help'ten
   $PW requests                            # ağ istekleri; başarısızlar durum koduyla ([404] vb.)
   $PW eval "() => { sap.ui.getCore().byId('<id>').firePress(); return 'ok'; }"   # UI5 API (ölçüldü)
   $PW screenshot --filename=ekran.png     # sonra aXet `view ekran.png`
   $PW close
   ```
   `--config` verilmez: global dosya okunur (ölçüldü, Z60). Proje-düzeyi dosya varsa (istisna, adım 2) o da otomatik
   okunur (`--help`: varsayılan yol `.playwright/cli.config.json`).
   Sonunda sunucuyu `job_kill <shell_id>` ile kapat (ölçülen çıktı: `Background shell <id> terminated successfully`).
5. **UI5 tıklaması:** `sap.m.Button`'da `click` press'i tetikledi, `eval` ile `firePress()` da tetikledi (ölçüldü).
   Diğer kontroller (ikon butonu, `sap.ui.table` satırı, SmartField, F4) **ÖLÇÜLMEDİ** → `click` sonuç vermezse §4.2'deki
   `firePress()` / controller çağrısı yedeği kullanılır; durum §4.3 gibi modelden sayıyla okunur.
6. **Görsel kontrol:** `view` bir PNG'yi modele görüntü olarak verir (ölçüldü: tek görüntü, büyük puntolu bir sayı
   doğru okundu). Küçük yazı ya da yoğun UI ekranının okunma kalitesi **ÖLÇÜLMEDİ**. aXet içinde `screenshot` komutunun
   kendisi **ÖLÇÜLMEDİ** (ölçülen PNG normal kabukta playwright-cli ile alınmıştı; komut normal kabukta ölçülüdür,
   `%sap-ui5-user-guide` → `kesif-playwright-cli.md`).

**CDP yolu (kullanıcının açık/oturum açılmış tarayıcısı)** — Chrome aXet'in **dışında**, ayrı bir geçici profille başlatılır
(kullanıcının kendi profili kullanılmaz):
```bash
chrome.exe --headless=new --remote-debugging-port=9222 --user-data-dir=<geçici-profil>    # aXet dışında
npx playwright-cli -s=c attach --cdp=http://127.0.0.1:9222
npx playwright-cli -s=c goto <url>   # … snapshot / click / console / requests …
npx playwright-cli -s=c detach       # Chrome'u kapatmaz
```
- `--headless=new` ile aXet içinden attach → goto → click → requests → detach çalıştı. Dışarıda başlatılan Chrome aXet'in
  job'ında olmadığı için `--no-sandbox` gerekmedi.
- Görünür (headed) pencere arkada/örtülü kalınca sayfa `document.visibilityState = "hidden"` oldu ve `click`
  "visible, enabled and stable" beklerken zaman aşımına düştü — normal kabukta da aynı. Çare: `--headless=new`, pencereyi
  öne almak ya da `eval` ile JS tıklaması.
- aXet'in CDP Chrome'unu **kendisinin başlatması ÖLÇÜLMEDİ** (oturum sonunda süreçlerin öldürülmesi nedeniyle sorunlu
  olması beklenir).

**Sırlar (parola / token / auth başlığı) — DEĞER komut metnine yazılmaz**
Ölçüm (normal kabuk, `@playwright/cli` **0.1.17**, 2026-10-03, yalnız sahte değerlerle). aXet içinde ve aXet'in sabitlediği
**0.1.21**'de **ÖLÇÜLMEDİ** — davranış sürümle değişebilir, kullanmadan önce sahte değerle yeniden ölç.

| Durum | Sonuç |
|---|---|
| `run-code "<kod>"` | Kod `### Ran Playwright code` bloğunda **aynen** geri basılır — koddaki sır çıktıya (ve model geçmişine) düşer |
| `run-code --filename=<dosya>` | Dosyanın içeriği de **aynen** basılır — sırrı dosyaya taşımak çözüm değil |
| `run-code` içinde `process.env` | **Yok** (`typeof process` = `undefined`) — sır ortam değişkeninden okunamaz |
| `--raw run-code` | Kod basılmaz, ama sır yine komut metninde/dosyada durur — **çözüm değil** |
| `PLAYWRIGHT_MCP_SECRETS_FILE` ile açılmış oturum | Çıktıdaki sır değerleri `<secret>AD</secret>` olarak maskelenir; `fill <ref> AD` değeri yerine koyar |

**Kural:** sır DEĞERİ `run-code`/`fill`/`type`/`eval` metnine ve `--filename` dosyasına yazılmaz. Sır ortam değişkeninden
gelir ve oturuma **`open` anında** verilir: repo DIŞINDA geçici bir dizine `cli.config.json`
(`browser.contextOptions.httpCredentials`) + dotenv biçiminde `secrets.env` yazılır, `open --config=<dizin>/cli.config.json`
`PLAYWRIGHT_MCP_SECRETS_FILE=<dizin>/secrets.env` ile koşulur ve dizin silinir — **yazma + `open` + silme TEK `bash`
çağrısında** (alt kabuk + `trap 'rm -rf "$D"' EXIT`; değişken ve `trap` çağrılar arasında taşınmaz, bölünürse düz metin
sır diskte kalır). CLI config ile sırları `open` anında belleğe alır: dosyalar silindikten sonra ayrı çağrıda
`$PW fill <ref> PW_AUTH_PASS` (sırrın **ADI**) alanı doldurdu, çıktıda değer 0 kez göründü (0.1.17'de ölçüldü).
- `--config` verildiğinde global `~/.playwright/cli.config.json` ile birleşimi (`--no-sandbox` korunur mu) **ÖLÇÜLMEDİ**
  — aXet bash'inde `--no-sandbox` gerektiği için (adım 2) geçici config'e de `launchOptions` aynen yazılır.
- dotenv değeri **tırnakla** yazılır: tırnaksız değer `#`'de kesilir (ölçüldü: `ab#cd` → alan `ab` ile doldu). Değeri
  İÇERMEDİĞİ tırnağı seç (`'` → `` ` `` → `"`); satır sonu taşıyan ya da üç tırnak türünü de içeren sır bu yolla verilemez.
- Basic-auth için `httpCredentials` yeterli çıktı. `extraHTTPHeaders` ile elle başlık kurma **ÖLÇÜLMEDİ**.
- ⚠ **Doğrudan SAP BSP'ye (`/sap/bc/ui5_ui5/sap/<bsp>/index.html`, deploy edilmiş uygulama):** ekip ölçümünde (2026-10-15,
  Playwright node kütüphanesi) `httpCredentials` **401** ile düştü; aynı kimlik önden gönderilen başlıkla
  (`extraHTTPHeaders: { Authorization: 'Basic …' }`) index 200, `$metadata` 200 verdi. Mekanizma ölçülmedi
  (`httpCredentials` kimliği yalnız `WWW-Authenticate` meydan okumasından sonra gönderir; SAP ICF'in ilk yanıtı bu akışa
  uymuyor olabilir). 401 görünce "parola yanlış" deme, önce önden başlıkla dene. Başlık da sırdır: komut metnine yazılmaz,
  aynı geçici config yolundan verilir — playwright-cli'de `contextOptions.extraHTTPHeaders` ile **ÖLÇÜLMEDİ**. Lokal
  `fiori run` turu ayrı yoldur (proxy kimliği, `deploy-and-local-run.md` §1).
- Sızma şüphesinde: çıktıyı redakte et, geçici dosyaları sil, kimlik bilgisinin değiştirilmesini kullanıcıya öner.

**Sınırlar**
- Tarayıcı oturumu `axet-code run` bitince ölür (ölçüldü: `list` → `(no browsers)`). Aynı `run` içinde ardışık `bash`
  çağrıları arasında yaşar. Etkileşimli TUI oturumundaki ömrü **ÖLÇÜLMEDİ**.
- `file:` URL'leri engelli (`Access to "file:" protocol is blocked`) → daima yerel HTTP sunucusu.
- `.playwright-cli/` klasörüne snapshot ve konsol logları yazılır (sayfa metni içerir) → `.gitignore`'a ekle.
- aXet bash'inde `netstat` engelli (`command is not allowed for security reasons`); port kontrolü için başka yol
  (`curl` vb.) aXet'te **denenmedi**.
- Model "tıkladım, çalıştı" diyebilir: kanıt sunucu logu, `requests` çıktısı, model verisi ya da `view` ile bakılan
  görüntüdür.
- `%sap-ui5-user-guide`'ın ekran çekim betiği ve bu dosyanın `ui-smoke` koşucusu aXet'te **ÖLÇÜLMEDİ**.

## 5. Zararsız konsol gürültüsü — kovalanmaz
Build yapılmadan dev modda:
- `Component-preload.js` 404
- `favicon` 404
- `fallbackLocale 'en' not in supported locales` (locale uyarısı)
- "Defining object type 'Object' is deprecated"

Yalnız gerçek `Error` / kırmızı stack incelenir. Smoke spec'indeki IGNORE listesi bunlardır.

---

## Bu dosyada ÇIKARILAN / DEĞİŞTİRİLEN
- 2026-11-17 (uyum turu 8, ekip dersleri): §4.2 MessageBox ters istisnası; §4.3 "son kontrol sunucu durumu + mutasyon",
  "DOM varlığı ≠ görünürlük", "olay parametresi kaynaktan", "kopya test düzeneği" maddeleri eklendi; kaynak vakalardaki
  uygulama/paket adları alınmadı.
- Kaynakta "runtime gate aracı yalnız playwright-cli" kararı vardı; aXet'te gate Node Playwright tabanlı
  `scripts/ui-smoke/` (proje içi kurulum) + elle konsol kontrolüdür. playwright-cli etkileşimli hata ayıklama için
  §4.6'daki ölçülmüş reçeteyle kullanılır (proje içi kurulum; genel skill'i alınmadı).
- Kaynak koşucu kimliği proje bağlantı dosyasından okuyordu; aXet'te geliştiricinin ortam değişkeninden.
- Kaynaktaki özel bir akış spec'i (müşteri sevkiyat ekranı) ve yardımcı self-test'i alınmadı.
- Lider/alt ajan rol ayrımı (UI'ı kim sürer) aXet'te yok; kural "kanıtsız done kabul edilmez" olarak kaldı.
- UI5 linter'ın kaynaktaki araç entegrasyonu alınmadı; proje devDependency'si olarak opsiyonel bırakıldı.
- 2026-09-25 eşitleme (ekip dersleri): §2'ye toplu XML düzenleme sonrası ayrıştırma, §3 madde 2'ye "her route açılır"
  eklendi; kaynaktaki dosya/ekran adları alınmadı.

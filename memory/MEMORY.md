# EKİP HAFIZASI — indeks
MEMORY-ID: AXET-TEAM-MEMORY

> Her satır bir kayda işaret eder: `- [Başlık](dosya.md) — tek satır özet`. İçerik indekse yazılmaz.
> Kayıt biçimi ve ne zaman yazılacağı: `%remember`. Bu indeks her oturum yüklenir; kısa tutulur.
> Burada yalnız her projede geçerli çalışma dersleri durur. Projeye özel bilgi proje reposunun `.axet-code/memory/` klasörüne yazılır.
> Buraya yapılan değişiklik tüm ekibe git ile gider: commit/PR ile girer.

## Çalışma dersleri (feedback)

- [Kararları önce topla](feedback_kararlari-once-topla.md) — uzun işe/devre başlamadan kullanıcı kararlarının hepsi işe başlamadan (soru biçimi: çekirdek §3); teknik kararı kendin ver
- [Spec mutabakatı build'den önce](feedback_spec-mutabakat-once-build.md) — yeni program: ekran + fonksiyonel spec iste → sentezle → madde madde onay → sonra kod
- [Deploy kullanıcı testinden sonra](feedback_deploy-kullanici-testi-sonrasi.md) — yerelde sun, kullanıcı OK demeden SAP/ortak sisteme deploy yok
- [Yeni teknolojide önce araştır](feedback_yeni-teknoloji-once-arastir.md) — deneme-yanılma yerine kanıtlı yöntem; ilk SAP yazımından önce kural seti; çıktıyı say
- [Çapraz kesen işte önce envanter](feedback_envanter-once-capraz-is.md) — çok katman/uygulama değişikliğini tek tek yamalama; yüzeyin tamamını tara
- [Bayat sayı ve satır referansı](feedback_bayat-sayi-referans.md) — kalıcı metinde içerik çapası; başarıyı önce/sonra iki sayıyla kanıtla
- [Kopya silmeden önce referans ölç](feedback_kopya-silmeden-referans-olc.md) — aynı hash ≠ aynı kullanım; tüketicileri bağlamadan silme
- [git diff ve satır sonu tuzakları](feedback_git-diff-ve-satir-sonu.md) — `A...B` ≠ `A..B`; CRLF diff'i şişirir → `--ignore-cr-at-eol`
- [PowerShell BOM ve tırnak](feedback_powershell-bom-ve-tirnak.md) — PS 5.1 utf8 BOM ekler; gömülü çift tırnak git'i bozar; aXet write BOM'suz
- [Geçici dosyalar .tmp/'ye](feedback_scratch-dosyalari-tmp.md) — ekran görüntüsü/deneme çıktısı repo köküne değil gitignore'lu `.tmp/`'ye
- [Skill frontmatter YAML tuzağı](feedback_skill-frontmatter-yaml.md) — tırnaksız `: ` → aXet skill'i sessizce düşürür; `>` blok + doctor.py
- [Bağımsız tam doküman](feedback_bagimsiz-tam-dokuman.md) — uygulama/tip dokümanı başka dokümana göre fark raporu değil, kendi başına tam
- [İnceleme bulgusu kontrol listesine](feedback_inceleme-bulgusu-kontrol-listesine.md) — tekrar edebilir tuzak: yöntem referansı + inceleme kontrol listesi maddesi (öner, onayla gir)
- [Kontrol yazarken kör nokta](feedback_kontrol-yazarken-kor-nokta.md) — koştu ≠ baktı; metin/hedef, ikinci yüzey, fail-open testi; dar + uyarı modunda devreye al
- [Devredilen işi etkiyle doğrula](feedback_devredilen-isi-etkiyle-dogrula.md) — önerdiğin adla 0 eşleşme ≠ yapılmadı; önce git status, sonra etki
- [Kural yazımı: konum ve koşul](feedback_kural-yazim-konum-ve-kosul.md) — kural eylemin geçtiği yerde; yanlış kural eksikten kötü; çürütme koşullu; yanlışı kaynağında düzelt
- [Kullanıcı meta-uyarısında dur](feedback_kullanici-meta-uyari-dur.md) — "yine yapıyorsun / okudun mu / bi dur" → dur, %recall, yapısal önlem, onay
- [UI5 plumbing reuse + runtime done](feedback_ui5-plumbing-reuse-runtime-done.md) — save/nav/setData mekaniği kanonik desenden; done = statik + runtime
- [UI5 i18n iki dosya](feedback_ui5-i18n-iki-dosya.md) — TR uygulamada metin/anahtar i18n + i18n_tr ikisinde, sonra Ctrl+F5
- [UI5 runtime sayıyla doğrula](feedback_ui5-runtime-sayiyla-dogrula.md) — click() değil firePress/model API; dolgu farkını runtime'da yan yana oku
- [UI5 lokal popup ↔ hesap kilidi](feedback_ui5-lokal-popup-hesap-kilidi.md) — lrep/varyant 401 teknik; ısrarlı $metadata 401 = kilit, deneme yapma
- [UI5 elle kurulan istek sap-client taşımaz](feedback_ui5-elle-kurulan-istek-sap-client.md) — ikinci model/ham istek ana modelin `aUrlParams`'ını devralır; iki client + ayırıcı veriyle ölç
- [UI5 sayfadan ayrılırken senkron XHR gitmez](feedback_ui5-sayfadan-ayrilirken-senkron-xhr.md) — kilit bırakma `fetch`+`keepalive`+CSRF; bırakınca bayrağı sıfırla (navigasyonda ölçüldü)
- [Kanıtın kapsamı ve zamanı korunur](feedback_kanit-kapsam-ve-zaman-korunur.md) — aktarırken niteleyici/birim düşmez; önce/sonra kıyasında zaman damgası; ölçüm artefaktın kendi join/filtresiyle; üreticinin girdisi
- [Sıfır sonuçtan önce kontrol grubu](feedback_sifir-sonuc-kanitla-once-kontrol-grubu.md) — "0 eşleşme" ≠ "yok": TR karakter varyantı, ASCII kaynak, CRLF'li liste, hiç koşmamış komut; bilinen-pozitifle sına
- [Yeşil sinyalin kapsamını sor](feedback_yesil-sinyal-kapsamini-sor.md) — exit 0/OK/0 bulgu ≠ kanıt, kanıt çıktıdır; ters yönü koş; öneri ve onay da iddiadır
- [Kullanıcının bildiğini ölçme, sor](feedback_kullanicinin-bildigini-olcme-sor.md) — deneme sonucu/iş gerçeği → sor; teknik değer → ölç; beyanı kaynağıyla yaz
- [Performans önerisi de iddiadır](feedback_performans-onerisi-de-iddiadir.md) — önce maliyet dağılımını ölç, sonra kaldıraç öner; çürürse geri çek
- [Uyarlama verisi açık kalem değil](feedback_uyarlama-verisi-acik-kalem-degil.md) — tablo DEĞERİ iş listesine/hafızaya yazılmaz; o anda söyle, kayda geçirme
- [Ölçüm önkoşullu risk notu](feedback_olcum-onkosullu-risk-notu.md) — "ölçülmeli" şerhi yazınca aynı turda iş listesine kalem; düzeltmeden önce şerhi ara
- [Karar sormadan önce erişilebilirlik](feedback_karar-sormadan-once-erisilebilirlik-olc.md) — ulaşılamaz daldaki bulgu karar sorusu değil; ulaşılamazlığı guard adıyla yaz
- [Kendi işini yeniden sınıflandırma](feedback_kendi-isini-yeniden-siniflandirip-kural-disina-cikma.md) — "küçük / build değil / araç" etiketiyle incelemeyi atlama; etiketi olgu koyar; baskıda tur sayısını kes, incelemeyi değil
- [Muafiyet gerekçesinden geniş olmasın](feedback_muafiyet-gerekcesinden-genis-olmasin.md) — gerekçe alt küme için, muafiyet dosyanın tamamı için → kör nokta; satır/token bazlı daralt, pozitif kontrol koy
- [Sızıntı taramasının uzayı git farkıdır](feedback_sizinti-taramasi-arama-uzayi-git-deltasidir.md) — uzay = `origin/main...HEAD` + `git status`, dosya sayısını yaz; kirli çıktının üreticisini de düzelt
- [Yerel takım CI'nin ikizi değil](feedback_yerel-suit-ci-ikizi-degil.md) — aynı commit Windows'ta yeşil, Linux CI'da kırmızı olabilir; kanıt CI; takımı ritüelle değil diff'e göre koş
- [Paylaşılan modülün desenini yeniden türetme](feedback_paylasilan-modulun-desenini-yeniden-turetme.md) — tek seferlik script'te paylaşılan modülü kullan/yorumunu oku; aynı girdide kör iki katman redundans değil
- [Kabuk heredoc Türkçe/kaçış bozulması](feedback_bash-heredoc-turkce-kacis.md) — heredoc/`python -c` Türkçe ve `\` kaçışını bozabilir; `write` ile yaz, dosyayı yeniden okuyarak doğrula (aXet bash'inde ölçülmedi)
- [Asılı CI koşusu: PR kapat/aç](feedback_github-actions-asili-kosu-pr-kapat-ac.md) — queued + 0 job saatlerce → `run_attempt`/`updated_at` ölç, PR'ı kapatıp hemen aç
- ["Bu ortamda normal" hükmünden önce hata metnini oku](feedback_ortam-normal-hukmu-hata-metnini-oku.md) — "test sisteminde çalışmaz" bir sebep iddiası; kodu/sayacı değil tam hata metnini oku, aynı ortamda başarılı örnek ara
- [`git stash -u` yarım kalabilir](feedback_git-stash-u-yarim-kalabilir.md) — salt-okunur boş dizinde stash yarım kalır, dosya diskten silinir, `pop` koşmaz; HEAD = origin/main ise stash'siz dal aç
- [Paralel oturum aynı çalışma ağacında](feedback_paralel-oturum-ayni-calisma-agaci.md) — commit'siz iş öteki oturumun commit'ine girip "kaybolabilir"; önce reflog + açık PR; uzun iş için worktree
- [İş kuralı sessizce gömülmez](feedback_is-kurali-sessizce-gomulmez.md) — build sırasında koyduğun dışlama/sınırlama kuralı kaynaksızsa ayrı karar maddesi olarak sunulur
- [Verilmiş karar yeniden sorulmaz](feedback_verilmis-karar-yeniden-sorulmaz.md) — onay listesinden önce karar kaydını tara; kararlı kalem "zaten kararlı (K-n)" diye bildirilir
- [Engellenen silmeyi komut olarak verme](feedback_engellenen-silmeyi-komut-olarak-verme.md) — engellenen silme kullanıcıya hazır komut olmaz; `$`'lı yol çift tırnakta boşa açılır (vaka: kök dizin silindi)
- [İş parametresini koda gömme](feedback_is-parametresini-koda-gomme.md) — kullanılan eşik/yüzde ayar tablosunda kalır; kullanılmıyorsa alan + mantık birlikte kalkar
- [Kayıt tarihini ölç](feedback_kayit-tarihini-olc.md) — kayda tarih `date +%F` / `git log`'dan; özetten türetme; `grep -c` satır sayar, geçiş değil
- [Kurulumdan sonra yeni parti sorulur](feedback_kurulumdan-sonra-yeni-parti-sorulur.md) — talimat bitince dur; plandaki sonraki parti öneri olarak sunulur, "evet" beklenir
- [Python yerinde düzenleme bayt kipinde](feedback_python-yerinde-duzenleme-bayt-kipi.md) — `rb`/`wb` + `bytes.replace`; metin kipi CRLF'yi ve tek CR'yi bozar, diff tüm dosyaya yayılır
- [Uygulama testi onayla yazılır](feedback_uygulama-testi-onayla-yazilir.md) — yeni ABAP Unit/karakterizasyon/UI testi için önce maliyet + gerekçeyle sor; mevcut testi koşmak serbest
- [Yeniden inceleme dar kapsam](feedback_yeniden-inceleme-dar-kapsam.md) — düzeltme sonrası inceleme yalnız turun farkı + çağıranlar; yalnız yüksek bulgu yeni tur açar
- [Aralıklı hata avına bütçe](feedback_aralikli-hata-avina-butce.md) — deneme/süre bütçesi + "son ölçüm kararı değiştirdi mi?"; değiştirmiyorsa kes, bilinen kısıt yaz
- [İşaret önermeden önce ara](feedback_isaret-onermeden-once-prior-art.md) — kaynağa konacak yorum/pragma önerisi sınıf iddiasıdır; SAP gidiş-dönüşünde korunuyor mu, önce skill referansında ara
- [Belge incelemesi iki tur](feedback_belge-incelemesi-iki-tur.md) — FS/TS'te kontrol listesi turu + ilk raporu görmeyen senaryo odaklı tur; "0 BLOCKER" ≠ tasarım doğru
- [Kod yorumu kanıt değil, yürütme yolunu oku](feedback_kod-yorumu-kanit-degil.md) — "X'te Y olur" yazmadan/inceleme önerisini kabul etmeden girişten dala erken dönüşleri oku; bayat yorum ayrı kalem
- [Görüş sorulunca kanıtlı öneri](feedback_fikir-sorulunca-kanitli-oneri.md) — kullanıcının beğenisinden bağımsız seçim + ölçümlü gerekçe + gerçek zaaf + karşı seçeneğin kazandığı koşul
- [Belge durum turunda tüm statü ifadeleri](feedback_belge-durum-turunda-tum-statu-ifadeleri.md) — kapak satırı yetmez; gövde statü bloğu, sürüm satırı, başlık metinle aranır; betikte desen başına tam 1 eşleşme
- [Commit öncesi index boş mu](feedback_commit-oncesi-index-bos-mu.md) — adıyla `git add` index'te önceden staged işi dışarıda bırakmaz; `git diff --cached --name-only` önce boş, sonra yalnız senin dosyaların
- [Alt görev doğrulaması işe orantılı](feedback_alt-gorev-dogrulamasi-ise-orantili.md) — brif skill/rol kadansını gerekçesiz ağırlaştırmaz; ağır tur tek eksene daraltılır, süre baştan söylenir

## Referanslar (reference)

(henüz kayıt yok)

---
name: kod-yorumu-kanit-degil
description: Belgeye ya da incelemeye "kod X durumunda Y yapar" yazmadan, bir inceleme önerisini kabul etmeden önce satır içi yorumu değil girişten o dala kadar yürütme yolunu oku
type: feedback
---

Bir dalın ne zaman çalıştığını iddia etmeden önce (belge cümlesi, inceleme önerisini kabul, açık kalem) **girişten o
dala kadar olan yolu** okursun: önceden bir eleme ya da doğrulama var mı, erken `return` var mı. Satır içi yorum kanıt
değildir; kod yorumdan sonra değişmiş olabilir.

**Neden:** Bir belge incelemesi öneri olarak "bozuk varyantta ekran varsayılana döner" dedi; öneri `catch` dalı ve
önündeki yorum ("geçersiz kural → istisna → hata mesajı") okunarak kabul edildi. Oysa geçersiz kural liste okunurken
eleniyor, uygulama da sıfırlamadan önce `return false` yapıyordu; `catch` dalına o yoldan hiç ulaşılmıyordu. Sonuç:
doğru olan 3 kılavuz cümlesi yanlışa çevrildi ve aynı varsayımla 7 kılavuzu "düzeltecek" bir açık kalem açıldı. İkinci,
bağımsız inceleme yakaladı (ekip dersi).
**Nasıl uygulanır:** "X durumunda Y olur" cümlesini yazmadan önce:
1. X'in koda girdiği ilk noktayı bul.
2. Oradan Y'ye kadar her koşulu ve erken dönüşü oku (`grep`, `lsp_references`, `code_graph` ile çağıranları da).
3. Fonksiyonel/teknik belgede aynı davranış yazılıysa çelişki var mı bak; çelişki tek başına alarmdır.
İnceleme önerisi bağlayıcı değildir; ona da aynı ölçüm uygulanır. Bayat yorum gördüysen ayrı açık kalem yaz.
İlgili: [[devredilen-isi-etkiyle-dogrula]] · [[yesil-sinyal-kapsamini-sor]].
Önceki kayıt: yok (yakın: [[yesil-sinyal-kapsamini-sor]] — öneri de iddiadır; yorum ↔ yürütme yolu ekseni yoktu)
Son-doğrulama: 2026-12-15 (ekip dersinden uyarlandı; aXet'te ayrıca ölçülmedi)
Applies-to: tüm projeler · belge (kullanıcı kılavuzu, fonksiyonel/teknik belge) yazımı ve kod incelemesi

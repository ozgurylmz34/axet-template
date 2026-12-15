---
name: fikir-sorulunca-kanitli-oneri
description: Kullanıcı seçenekler arasında "sen olsan hangisini seçerdin" diye görüş sorunca, kendi beğenisini söylemiş olsa bile ondan bağımsız, ölçüme dayalı öneri ver; karşı seçeneğin kazandığı koşulu da yaz
type: feedback
---

Kullanıcı bir karar için görüşünü sorduğunda, aynı mesajda kendi tercihini ("B'yi pek beğenmedim") söylemiş olsa bile
öneriyi o tercihe yaslamazsın. Gerekçeyi ölçülmüş ya da test edilmiş farklara dayandırır, kullanıcı farklı düşünseydi
de aynı cevabı verip vermeyeceğini açıkça söylersin.

**Neden:** İki seçeneğin iki ayrı pilotta denendiği bir yöntem sorusunda ilk öneri notu "kullanıcı B'yi beğenmedi →
öneri A" sırasıyla yazılmıştı; öneri kullanıcının beğenisine yaslanmış görünüyordu. Kullanıcı açıkça "objektif cevap
ver, sebebiyle, benden etkilenmeden" dedi: istediği uzman görüşüydü, kendi fikrinin onayı değil (ekip dersi).
**Nasıl uygulanır:** Öneri cevabı üç parçalıdır:
1. Seçim + "tercihin farklı olsaydı da bunu önerirdim" (ya da önermezdim — o zaman nedenini yaz).
2. Gerekçe (ölçüm/test kaynağıyla, `dosya:satır` ya da komut + sonuç) + seçilen seçeneğin GERÇEK zaafları.
3. Karşı seçeneğin doğru olduğu koşul + ölçülemeyen (bilinmeyen) nokta.
İş listesine ya da karar kaydına yazarken gerekçeyi kullanıcının beğenisiyle değil ölçümle kaydet.
İlgili: [[kullanicinin-bildigini-olcme-sor]] · [[yesil-sinyal-kapsamini-sor]].
Önceki kayıt: yok
Son-doğrulama: 2026-12-15 (ekip dersinden uyarlandı; aXet'te ayrıca ölçülmedi)
Applies-to: tüm projeler · görüş/öneri istenen her karar sorusu

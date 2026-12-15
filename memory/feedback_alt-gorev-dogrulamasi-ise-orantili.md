---
name: alt-gorev-dogrulamasi-ise-orantili
description: Alt göreve (agent) brif yazarken skill/rol bloğunun doğrulama seviyesini gerekçesiz ağırlaştırma (ör. eski↔yeni karşılaştırmalı tam tarayıcı turu); ağır tur gerekiyorsa tek eksene daralt ve süreyi kullanıcıya baştan söyle
type: feedback
---

Brifteki test/doğrulama satırı, ilgili skill'in ya da rol bloğunun verdiği doğrulama seviyesini gerekçesiz ezmez.
Kural yazılıdır (`skills/explore/references/brief-template.md` "DOĞRULAMA KADANSI"); bu kayıt kural varken
uygulanmadığı vakadır ve daraltma yöntemidir.

**Neden:** Bir arayüz düzenlemesinde brif, varsayılan hafif doğrulama yerine "eski ↔ yeni sürüm, iki deneme sunucusu,
gerçek tarayıcı, tüm senaryolar" istedi. Refaktör partisi 42 dk sürdü (önceki benzer partiler 21–28 dk); ayrı refaktör
ve ayrı belge turuyla tek rapor ~2 saati geçti. Kullanıcı "basit bir düzenleme, bu kadar sürmesi normal değil" dedi.
Ağır doğrulama her partiye ve her inceleme turuna çarpan olarak biner; kullanıcı süreyi iş büyüklüğüyle ölçer (ekip dersi).
**Nasıl uygulanır:** Brife doğrulama satırı yazarken:
1. Önce skill/rol bloğunun seviyesini kullan.
2. Ağır tur gerekiyorsa (ör. paylaşılan kütüphane refaktörü) tek eksene daralt (ör. yalnız ağ izi, tek uygulama) ve
   hangi riskin o maliyeti haklı kıldığını brife yaz.
3. Tahmini süreyi kullanıcıya baştan söyle; paylaşılan kodu değiştiren ön refaktör ayrı süre kalemidir.
Kalite ödünü değildir: kanıt derinliği işe orantılanır. İlgili: [[yeniden-inceleme-dar-kapsam]] · [[aralikli-hata-avina-butce]].
Önceki kayıt: bulundu `skills/explore/references/brief-template.md` (DOĞRULAMA KADANSI satırı — kural); bu kayıt vaka + daraltma
Son-doğrulama: 2026-12-15 (ekip dersinden uyarlandı; aXet'te ayrıca ölçülmedi)
Applies-to: tüm projeler · alt göreve (`agent`) test/doğrulama isteyen brifler

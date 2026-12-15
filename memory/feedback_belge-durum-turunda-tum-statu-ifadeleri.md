---
name: belge-durum-turunda-tum-statu-ifadeleri
description: Yayın ya da test onayı sonrası belge (FS/TS/KD, kılavuz) durum güncellemesinde yalnız kapaktaki Durum satırı değil gövdedeki statü blokları, sürüm geçmişi satırları ve bölüm başlıkları da metinle aranır
type: feedback
---

Belge durum turu (yayınlandı, test onaylandı) yalnız kapaktaki `| Durum |` satırını değiştirerek bitmez: gövdedeki
`> **Statü: …**` blokları, sürüm geçmişi satırları ve bölüm başlıklarındaki "yayınlanmadı / testi bekliyor" gibi
ifadeler de **metinle** aranır — tüm ilgili belgelerde.

**Neden:** Bir yayın durum turu kapak satırlarını güncelledi; ama bir fonksiyonel belgenin ve iki teknik belgenin
gövdedeki statü bloklarını, iki teknik belgenin de kapak satırının sondaki parçasını kaçırdı. Aynı belge iki yerde zıt
durum söylüyordu; test listesi hazırlanırken tesadüfen görüldü (ekip dersi).
**Nasıl uygulanır:** Durum turunun son adımı: eski ifadeyi tüm belgelerde ara (`grep -i "yayınlanmadı|testi bekl"`;
Türkçe harf varyantlarını da — çekirdek §2), her eşleşmeyi tek tek değerlendir. Tarihsel kayıt olan eski satır (ör.
başka bir turun karar satırı) bırakılır. Değiştirmeyi betikle yapıyorsan her desen tam 1 eşleşme şartıyla uygulanır;
eşleşme sayısı farklıysa dur, elle bak.
İlgili: [[bayat-sayi-referans]] · [[sifir-sonuc-kanitla-once-kontrol-grubu]].
Önceki kayıt: yok
Son-doğrulama: 2026-12-15 (ekip dersinden uyarlandı; aXet'te ayrıca ölçülmedi)
Applies-to: tüm projeler · belge durum/statü güncellemeleri (FS/TS/KD, kullanıcı kılavuzu, sürüm notu)

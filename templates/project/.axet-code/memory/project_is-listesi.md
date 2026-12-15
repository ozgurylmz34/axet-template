---
name: is-listesi
description: <PROJE_ADI> — tek kanonik iş listesi (aktif işler, ertelenmiş tetikler, arşiv)
type: project
---

# İş listesi — <PROJE_ADI>

> Açık maddenin **tek** yeri burasıdır; `AGENTS.md` "Açık işler" yalnız bu dosyaya işaret eder. Oturum açılışında
> `session_brief.py` "Aktif işler" ve "Ertelenmiş tetikler"i özetler; `%gun-sonu` günceller.
> Madde kapanınca aynı turda "Arşiv"e tarihle taşınır. Kimlik bilgisi yazılmaz.

## Aktif işler
<!-- - <iş> — durum: <…> · sonraki adım: <…> · ayrıntı: <devir notu / paket SESSION_NOTES / SPEC> -->
<!-- Başkasının dönüşünü bekleyen kalemde durum: `bekliyor (<kim>: <ne>)`, ör. `durum: bekliyor (kullanıcı: test sonucu)`
     ya da `durum: bekliyor (müşteri: onay)`; `<kim>` alanına parantez ve iki nokta yazma (etiket tanınmaz).
     `%basla` bu etiketi "Bekleyen" kovasına koyar; etiketsiz kalem "Bizde" sayılır ya da metninden sınıflanır.
     Bir olay olmadan başlanamayan iş buraya değil "Ertelenmiş tetikler"e yazılır. -->

## Ertelenmiş tetikler
<!-- - <tetik: hangi olay ya da iş türü gelince> → <yapılacak iş> (kaynak: <…>, <YYYY-AA-GG>) -->

## Arşiv
<!-- - <YYYY-AA-GG> <iş> — kapandı: <sonuç / yol> -->

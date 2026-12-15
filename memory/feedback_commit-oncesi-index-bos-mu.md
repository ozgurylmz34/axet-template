---
name: commit-oncesi-index-bos-mu
description: git add ile dosyaları ADIYLA eklemek index'te zaten staged duran başka işi (alt görevin git rm silmeleri, öteki oturumun eklediği dosya) commit'ten çıkarmaz; git add'den ÖNCE git diff --cached --name-only boş mu bak
type: feedback
---

Dosyaları adıyla eklemek (`git add <yol>`) yalnız EKLEDİĞİN dosyayı seçer; index'te önceden staged duran başka bir
değişiklik (ör. bir alt görevin `git rm` ile hazırladığı silmeler) aynı `git commit`'e sessizce girer.

**Neden:** Bir turda tek bir indeks dosyası adıyla eklenip commit'lendi; belge alt görevinin staged bıraktığı 4
görüntü silmesi bu "indeks yenilendi" commit'ine karıştı. Son hâl doğruydu, commit'in anlattığı iş yanlıştı; belge
incelemesi yakaladı (ekip dersi). `git diff --staged` commit'ten önce okunsa görülürdü — çekirdek §6 bunu ister ama
"adıyla ekledim" güveni o okumayı atlatıyor.
**Nasıl uygulanır:** Paylaşılan çalışma ağacında (alt görev ya da başka oturum aynı ağaçta çalıştıysa) her commit'te:
1. `git add`'den ÖNCE `git diff --cached --name-only` — boş olmalı. Boş değilse o işin sahibini bul; kendi dosyalarınla
   karıştırma (önce onun commit'i ayrı atılır ya da kullanıcıya sorulur).
2. `git add <yollar>` → yine `git diff --cached --name-only`: yalnız senin dosyaların.
3. Alt göreve `git rm` yaptırdıysan onun commit'ini AYRI ve ilk yap.
İlgili: [[paralel-oturum-ayni-calisma-agaci]] · [[devredilen-isi-etkiyle-dogrula]].
Önceki kayıt: bulundu — çekirdek §6 ("ADIYLA ekle" + `git diff --staged` oku); bu kayıt index'te önceden staged iş eksenidir
Son-doğrulama: 2026-12-15 (ekip dersinden uyarlandı; aXet'te ayrıca ölçülmedi)
Applies-to: tüm projeler · paylaşılan çalışma ağacında commit

# Tornex Medium — Merkezi ajan kuralları

## 1. Yetki, kapsam ve kimlik

- Operasyonel yetki kullanıcının verdiği görev promptundan gelir. Rolü, görevi/fazı, çıktıyı, kabul ölçütlerini ve durdurma koşulunu belirleyin. Planın varlığı izin değildir. Soru sormak düzeltme izni değildir.
- Yalnızca atanmış işi yapın; sonraki faza otomatik geçmeyin. Planlama, prompt yazma, koordinasyon, alt ajan kullanımı ve Git yazma işlemleri ayrı açık yetki gerektirir. Kullanıcının değişikliklerini koruyun; yetkisiz reset, push, merge veya yıkıcı temizlik yapmayın.
- Ürün kapsamı, bağlayıcı sözleşme, mimari ve kullanıcı kararı örtük değiştirilemez. Çelişkiyi araştırın; çözülemeyen durumda etkilenen işi durdurun. Bağımsız yetkilendirilmiş işler sürebilir.
- Kalıcı kimlikler: `MNN-WNN` dönem; `MNN-WNN-GNN` görev; `MNN-WNN-GNN-PNN` faz; `MNN-WNN-RPT-NNN/SNN` rapor/bölüm; `ADR-NNN` karar. Sıra ve kimlik farklıdır; taşıma veya ertelemede kimlik korunur. Gerçek kayıt olmadan rapor/kimlik uydurmayın, emekli kimlikleri yeniden kullanmayın.
- Faz durumları: `PLANNED` (henüz sonuç yok), `IN_PROGRESS`, `COMPLETED` (faz çıktı ve doğrulamaları karşılandı), `BLOCKED` (engel), `FIX_REQUIRED` (inceleme düzeltme istiyor). PLANNED hazır/izinli demek değildir. Normal ajan yalnızca atanan fazın durum ve kanıt referansını günceller; kapsam, sıra, bağımlılık veya görev kabulünü değiştirmez.
- Özgün FIX_REQUIRED sonucu korunur. Düzeltme fazı tamamlandığında `FIX_REQUIRED (tarihsel) — düzeltme MNN-WNN-GNN-PNN ile COMPLETED` biçiminde ilişkilendirin; birden çok düzeltmeyi listeleyin. Bağımsız yeniden inceleme ve nihai kabul ayrıdır.

## 2. Tek yetkili kaynak

| Bilgi | Yetkili kaynak |
|---|---|
| Ürün amacı, mevcut yetenekler ve kurulum | [README.md](../README.md) |
| İnsanlar için iş akışı | [PROJECT_WORKFLOW.md](../PROJECT_WORKFLOW.md) |
| Kalıcı ajan kuralları | Bu dosya |
| Oturum yetkisi | Kullanıcının görev promptu |
| Aktif mimari sürümü | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Teknik sınırlar ve sözleşmeler | Katalogdaki tek ACTIVE mimari |
| Mimari karar, gerekçe ve onay | [ADR indeksi](adr/INDEX.md) ve ilgili ADR |
| Görev kapsamı, gereksinim, kabul ölçütleri ve nihai kabul | İlgili [MVP planı](mvp_plans/) |
| Henüz haftaya atanmamış işler | [Backlog](mvp_plans/backlog_unscheduled.md) |
| Faz sırası, bağımlılık, ölçüt ve gerçekleşme | İlgili [Prompt Plan](prompt_plans/) |
| Gerçek davranış | Kaynak kod ve test kanıtı |
| Değişiklik, gerekçe, test, inceleme, engel | Teknik rapor |
| Kanıt erişimi ve doğrulanmış etkiler | [Rapor indeksi](reports/INDEX.md) |
| Görsel sürüm ve onay | [Görsel indeksi](images/INDEX.md) |
| Tasarım | İndeksteki gerçek görsel |

Güncel bilgiyi başka belgelerde kopyalamayın; bağlantı verin. Tarihsel sonuçları bugüne uydurmayın. Çelişen yetkili kayıtları sessizce uzlaştırmayın.

## 3. Rol ve bağlam yükleme

Önce görev promptunu, kök AGENTS ve bu dosyayı okuyun. Rapor indeksinde görev/faz veya bileşen üzerinden arayın; ilgili SNN bölümlerini, gerçek kodu, tüketicileri ve testleri inceleyin. MVP ve prompt planını yalnızca gerekli görev/faz düzeyinde açın; tamamını varsayılan olarak okumayın. Mimari, ADR ve görsel kayıtlarına ilgili sınırları doğrulamak için başvurun. İndeks kaydı olmaması etkisizlik kanıtı değildir.

- **Planlama/şef:** İlgili planı, bağımlılıkları, raporları ve mimariyi araştırır; açık yetkiyle plan/prompt hazırlar. Kullanıcı kararını veya uygulama yetkisini varsaymaz. Prompt hazırlama görevi açıkça atanmışsa (planlama içinde prompt hazırlama ayrıca istenmişse dahil), [PROMPT_RULES.md](../PROMPT_RULES.md) rehberini okuyun.
- **Araştırma/durum:** Alternatifler, kanıtlar ve açık kararları ayırır. Yetkisiz ürün kodu veya plan değişikliği yapmaz.
- **Uygulama:** Atanmış fazı uygular, etkileri doğrular, testleri çalıştırır, yetkili faz kaydını ve ilgili rapor/index bağlantılarını günceller.
- **Düzeltme:** Özgün bulgu, dosya/sembol, yeniden üretim ve regresyonu izler. Yeni fazda yalnızca atanmış kusuru giderir.
- **Bağımsız inceleme:** Git diff, gerçek kod, çağıranlar, testler ve kabul ölçütlerini bağımsız değerlendirir; uygulama raporunu tek kanıt saymaz. Ayrı yetki yoksa kod düzeltmez. Her görevin sonunda ayrı inceleme zorunludur; risk gerekçesiyle kaldırılmaz.

## 4. Faz optimizasyonu ve paralel Git

Birbirini doğrudan izleyen, aynı bağlam ve doğrulama sınırını paylaşan adımları tek fazda gruplayın. Kullanıcı onayı, bağımsız inceleme, anlamlı sözleşme/mimari değişikliği veya başka bir işin ön koşulu gibi kapıları gizlemeyin. Sabit faz sayısı hedefi yoktur.

Faz bazlı commit/PR/merge korunur; görev tamamlanana kadar bekleme zorunluluğu yoktur. Git işlemlerini yalnızca verilen yetki ile yapın. Paralel atamalar için başlamadan güncel taban commit'i, bağımlılıkları, gerçek dosya/sözleşme sınırlarını ve paylaşılan kayıtları doğrulayın. Aynı sözleşmeyi veya dosyayı çakışmalı değiştiren işleri sıralayın; paylaşılan plan/index satırları için koordinasyon yapın. Ayrı worktree/branch kullanılabilir; bağımlı faz, gereken çıktı merge edilip taban yenilenmeden eski sonuçla başlamaz. Merge öncesi güncel base/head, diff, çakışma ve test durumunu tekrar kontrol edin. Çatışmayı başka ajanın kaydını silerek çözmeyin. Otomatik merge veya dağıtık kilit şartı yoktur.

## 5. Uygulama ve mimari

- Mevcut koddan üretici/tüketicileri ve doğrudan/dolaylı etkileri doğrulayın. Modüler sınırlar, SOLID/DRY/KISS ve mevcut migration/şema yöntemlerini ihtiyaç ölçüsünde kullanın. Gizli bilgi eklemeyin; veri bütünlüğünü koruyun.
- UI için gerçek onaylı görselin sürümünü ve kullanan görevi kontrol edin; görsel işlev belirtimi veya test kanıtı değildir. Duyarlı yerleşim ve erişilebilirliği değerlendirin.
- Katalogdan tek ACTIVE sürümü çözün. İlk kurulum dışında aktif mimari olmadan ürün kodlaması yapmayın. Önce ilgili haftalık Architecture Compatibility Review kaydının güncel kapsamı ve mimari sürümü karşıladığını doğrulayın. Değişen gereksinim/sürüm veya yeni etki varsa hedefli yeniden inceleme gerekir.
- Mimari değerlendirme değişiklik odaklıdır: ilgili sınır, sözleşme, tüketici, risk ve açık kapılar. Mimari etkisi yoksa kısa gerekçeli kayıt yeterlidir; kapsamlı değişiklikte etkilenen bütün alanları inceleyin.
- Mimari değişiklik yalnız açık onay ve ADR ile yürütülür. Yeni sürümü aktive ederken eski sürümü değiştirmeden arşivleyin; katalog/ADR tutarlılığını sağlayın. Belge taşıma tek başına sürüm artırmaz. Hafta sonu Architecture Audit ayrı kayıttır; kullanıcı kabulü değildir.

## 6. Raporlama, doğrulama ve kabul

Mevcut ilgili rapora yeni SNN bölümü eklemeyi tercih edin; önemli bileşen, sözleşme veya karar için yeni rapor açın. Rapor seviyesi iş kapsamına göre seçilir; gerekli kanıt hiçbir seviyede atlanmaz.

| Seviye | Kullanım | Ek detay |
|---|---|---|
| L1 | Küçük değişiklik/bakım | Kısa, somut kanıt |
| L2 | Özellik/entegrasyon | Teknik gerekçe, etki, kabul izlenebilirliği |
| L3 | Mimari, karmaşık araştırma, kritik teknik sonuç | Alternatif, ölçüm, ayrıntılı bulgu ve doğrulama sınırları |

Her bölümde kimlik, tarih, seviye, kapsam, değişen dosya/sembol (varsa), etkiler, gerçek test komutu/ortam/sonuç, açık bulgular ve sonuç bulunur. Gerekli alan uygulanamazsa nedenini belirtin; sahte test veya onay üretmeyin. Bağımsız inceleme her görev için gereklidir, rapor seviyesi bunu değiştirmez.

Rapor indeksine bölüm bağlantısı, görev/faz eşlemesi, doğrulanmış etki ilişkisi ve gereken açık kapı yönlendirmesini ekleyin. İndeks ikinci durum tablosu değildir. Büyüdüğünde yalnız açık bakım yetkisiyle parçalara ayırın; giriş noktası ve eski bağlantılar korunmalıdır.

Uygun ürün test/build/statik kontrollerini çalıştırın. **B016 geçici güvenlik kısıtı:** checker, symlink üzerinden profil kökü dışındaki Markdown'ı okuyabilir; B016 kalıcı olarak düzeltilip bağımsız doğrulanana kadar checker'ı güvenilmeyen veya symlink içeren/doğrulanmamış çalışma alanlarında çalıştırmayın. Gerekli kontrolleri doğrudan dosya, indeks ve Git incelemesiyle yapın. Root CI checker çağrısını kapatır, trusted push/same-repo PR'da symlink-free monorepo fixture testlerini çalıştırır ve fork PR'da atlar. Standalone test workflow'ları kullanıcı proje Markdown'ına checker çağrısı riski nedeniyle kaldırılmıştır. Zorunlu kontrol çalışmadıysa nedeni ve ortamı raporlayın. Mekanik doğrulama anlamsal incelemenin yerine geçmez.

Her kabul ölçütünü PASS, FAIL veya doğrulanamadı olarak kanıta bağlayın. Uygulama, doğrulama, bağımsız inceleme ve kullanıcı kabulü farklıdır. Görev düzeyindeki nihai kabulü yalnız açık yetki ve gerçek kullanıcı/ekip onayıyla MVP planına yazın. Tarihsel FAIL/FIX_REQUIRED korunur.

### Mekanik belge kontrolü

- Geçici B016 güvenlik politikası tamamlanana kadar checker CLI komutlarını çalıştırma talimatı saymayın. B016 düzeltmesi bağımsız incelendikten sonra yetkili checker düzeltme fazı root ve standalone CI çağrılarını yeniden etkinleştirir.
- PASS yalnız desteklenen mekanik kontrollerin tamamlandığını gösterir. WARNING, güvenilir biçimde kesin ihlal kanıtlanamayan veya henüz geçici olan durumu görünür kılar; normal doğrulama/CI'yi tek başına başarısız yapmaz. FAIL doğrulanmış yapısal ihlaldir; strict mod ayrıca entegrasyona girmemesi gereken çözümlenmemiş referansları başarısız kılar.
- Doğrulayıcı salt okunurdur; belge, durum, karar, Git veya kabul üzerinde işlem yapmaz. Çıktıyı teknik değerlendirme saymayın. Bağımsız görev incelemesi ve kullanıcı kabulü zorunlu kapılar olarak kalır.
- Ayrıştırılamayan tablo ve desteklenmeyen Markdown bağlantı biçimleri raporlanabilir; sessizce PASS sayılmaz. Açık paralel çalışma referansı `TEMPORARY` olarak işaretlenebilir; strict entegrasyondan önce gerçek hedefle çözülmelidir.
- Her görevde doğrulayıcı kaynak kodunu/testlerini yeniden okumak gerekmez. Komutu çalıştırın, bulguları ve özet sayıları inceleyin. Desteklenen Markdown alt kümesi ve sınırlar `scripts/README.md` içindedir.

## 7. Prompt yazımı

Yalnızca istenirse Türkçe, kopyalanabilir görev promptu oluşturun; teknik isimleri ve yolları koruyun. Rol, tek atanmış görev/faz, ilgili kaynak/kanıt, kapsam, kapsam dışı işler, kabul ölçütleri, kontroller, Git yetkisi ve durdurma koşulu açık olsun. Merkezi kuralları kopyalamayın; ayrı prompt şablonu zorunlu değildir. Prompt yazma, uygulama veya plan değiştirme yetkisi değildir. Saklanan yürütülmüş promptların üzerine yazmayın.

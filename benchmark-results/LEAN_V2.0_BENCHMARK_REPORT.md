# LEAN v2.0 — Bağımsız Teknik Doğrulama ve Verimlilik Benchmark Raporu

**Tarih:** 6 Aralık 2026<br>
**Kapsam:** Lean v2.0 Heavy ve Medium; sentetik belge, kod ve Git deneyleri<br>
**Raporlama ilkesi:** Ham ölçüm olmayan alanlar `N/A` olarak bırakılmıştır. Script çalışma süresi toplam ajan verimliliği olarak kullanılmamıştır.

**Yayıma hazırlık notu:** Bu rapor kopyası ve seçili özetler `benchmark-results/` altında tutulur. Tam deney arşivi `benchmark-output/` altında yerelde bırakılmış ve Git ignore kuralına alınmıştır.

| Metrik | Lean yok (A) | Heavy manuel (B) | Heavy otomatik (C) | Medium manuel (D) | Medium otomatik (E) |
|---|---:|---:|---:|---:|---:|
| Input token | N/A | N/A | N/A | N/A | N/A |
| Output token | N/A | N/A | N/A | N/A | N/A |
| Görev süresi | N/A¹ | 699 sn (11:39) | 643 sn (10:43) | 680 sn (11:20) | N/A¹ |
| Okunan dosya | N/A² | N/A | N/A² | N/A | N/A |
| Okunan byte/satır | N/A | N/A | N/A | N/A | N/A |
| Belge kontrol süresi | N/A | N/A | N/A | N/A | N/A |
| Araç çağrısı / ajan devri | N/A | N/A | N/A | N/A | N/A |
| Tam kabul ölçütü | 5/8 (%62,5) | 6/8 (%75) | 6/8 (%75) | 6/8 (%75) | 6/8 (%75) |
| Proje testleri | 8/8 | 9/9 | 8/8 | 10/10 | 7/7 |
| Bağlam yanıt doğruluğu | N/A | N/A | N/A | N/A | N/A |
| Kapsam dışı kalıcı değişiklik | 0 | 0 | 0 | 0 | 0; 1 geçici test düzenlemesi geri alındı |
| Düzeltme ihtiyacı sayısı | N/A³ | N/A³ | N/A³ | N/A³ | N/A³ |

¹ A ve E için kesin başlangıç zamanı kaydedilmedi. E ajanı son özetini döndürmedi; tamamlanan dosyalar ve testler ebeveyn ajan tarafından doğrulandı. ² C ajanı okuduğu dosyaların adlarını listeledi; sayım ve byte telemetrisi olmadığı için karşılaştırılabilir ölçüm sayılmadı. ³ Gruplar düzeltme/rework sayacını tutmadı. E’deki geçici test dosyası düzenlemesi düzeltme ihtiyacı değil, deney protokolü sapmasıdır.

## 1. Yönetici özeti

İncelenen `main` kaynağı `526b35647e091d93ce9aaa7a983a68baa3d21515` SHA’sıdır. Bu sürümün Heavy ve Medium profillerindeki 29’ar regresyon testi geçti; kök `check_profiles.py` de başarılı oldu. Başlangıç iskeletinde `--require-active` içeren iki komutun çıkış kodu 1’di; tek bir aktif mimari henüz bulunmadığı için bu beklenen sonuçtu. İlgili GitHub Actions çalışması aynı commit için başarılıdır.

123 bağımsız mekanik senaryo kuruldu ve çalıştırılmadan önce beklenen sınıflar kaydedildi. Her iki profil ve iki mod için 492 sonuç alındı. Skorlanabilir 114 örnek üzerinde normal mod doğruluğu %100; strict mod doğruluğu %99,12 oldu. Strict moddaki tek yanlış pozitif, boşluk içeren açılı ayraçlı geçerli Markdown bağlantısıdır. Kritik hatalar 42/42 yakalandı. Dört kontrollü `ERROR` senaryosu her profil/mod birleşiminde 4/4 sonuç verdi.

Performans deneyinde 4 ölçek, 2 profil, geçerli/hatalı girdi ve normal/strict mod birleşimleri 20 tekrar artı bir ilk çalıştırma ile ölçüldü: toplam 672 çalıştırma. Çok büyük fixture’da 500 görev, 3.000 faz ve 500 rapor bulunan 537 Markdown dosyası yaklaşık 0,29 saniyede tarandı. Heavy ve Medium aynı doğrulayıcıyı kullandığından ölçülen süreler pratikte eşdeğerdir.

Gerçek ajan çalışmaları beş grupta başlatıldı. Token, okuma, byte ve araç çağrısı telemetrisi mevcut değildi; görev süreleri yalnızca B, C ve D için kaydedildi. A ve E koşulları için kesin süre verilmedi. Her grupta bağımsız inceleme yapılamadı; paralel entegrasyon görevlerinde gerçek dal yamaları bulunmadı. Bu yüzden ajan verimliliği ve token/zaman tasarrufu hesaplanmadı. E grubunda test dosyasına yapılan geçici kapsam dışı düzenleme geri alındı; değiştirilmiş test sonuçları kullanılmadı.

**Nihai profil kararı:** Heavy ve Medium için `PASS_WITH_LIMITATIONS`. Hedeflenen test ve mekanik sınıflandırma eşikleri karşılandı; ancak açılı bağlantı yanlış pozitif hatası, kök dışına symlink taraması ve derin faz zinciri sınırı takip gerektiriyor. Gerçek bağlam yanıt doğruluğu ve ajan verimliliği ölçülemedi.

## 2. Test edilen commit

- Başlangıç referansı ve GitHub `main`: `526b35647e091d93ce9aaa7a983a68baa3d21515`.
- GitHub `main` deney kapanışında yeniden sorgulandı ve aynı SHA’da kaldı; deneyler bu sürümden alınmış salt-okunur geçici clone üzerinde yürütüldü.
- Yerel dal `main` üzerinde kaldı. Başlangıç ve bitiş HEAD değerleri eşit; tracked/staged fark yok; profillerdeki 38 izlenen dosya başlangıç commit’iyle aynı içerikte.
- Deney çıktıları yalnızca `benchmark-output/` altında tutuldu.

## 3. Ortam ve yöntem

| Özellik | Değer |
|---|---|
| İşletim sistemi | macOS 26.4, Darwin 25.4, arm64 |
| Python | 3.14.6 |
| Test kaynağı | Geçici detached clone, aynı commit SHA |
| Harici bağımlılık | Doğrulayıcı için yok |
| Ağ erişimi | Salt-okunur güvenlik denemesinde ağ `sandbox-exec` ile engellendi |
| Ajan tekrar sayısı | Her grup için bir koşu; medyan/dağılım çıkarılamaz |

Başlangıç testleri, bağımsız senaryolar ve performans fixture’ları ayrı geçici kopyalarda çalıştırıldı. Ajan grupları sentetik uygulamanın bağımsız kopyalarını kullandı. Gerçek proje kodu veya kişisel veri kullanılmadı. İlk performans çalıştırması OS önbelleği temizlenmeden alındı; ilk çalıştırma ve 20 tekrar ayrı saklandı.

## 4. Mevcut test sonuçları

Her iki profilde `python3 -m unittest discover -s scripts -p 'test_*.py' -v` 29/29 geçti. `check_all.py` normal ve strict modlarında çıkış kodu 0 verdi. Boş başlangıç profili için `--require-active` ve `--strict --require-active` çıkış kodu 1 verdi; bu, aktif mimari yokken beklenen davranıştır. Kök seviyedeki `python3 scripts/check_profiles.py` çıkış kodu 0 verdi.

| Komut | Heavy | Medium | Yorum |
|---|---:|---:|---|
| `python3 scripts/check_all.py` | 0 | 0 | Beklenen PASS |
| `python3 scripts/check_all.py --strict` | 0 | 0 | Beklenen PASS |
| `python3 scripts/check_all.py --require-active` | 1 | 1 | Boş iskelette beklenen FAIL |
| `python3 scripts/check_all.py --strict --require-active` | 1 | 1 | Boş iskelette beklenen FAIL |
| Checker regresyon testi | 29/29 | 29/29 | PASS |
| Kök `scripts/check_profiles.py` | 0 | — | PASS |

Her profilde 29 regresyon testi geçti; toplam 58/58 test yürütmesi başarılıdır. Yerel ölçümde `scripts/check_all.py` SHA-256’sı Heavy ve Medium’da aynı: `eb5581c935e8a4278c24b8f4593b3567dd5d5ce81bfa0ea86abda65c30a7978c`. `scripts/test_check_all.py` iki profilde `2d45fb456104c13c96ddea31ef0067cc7a2ea9b8a3f0bee77f77c345dfbd95c5` değerindedir. GitHub Actions’ta [Framework checks run 47204637421](https://github.com/FurkanTornado/lean-agent-framework/actions/runs/47204637421), aynı SHA için 3/3 job ile `success` tamamlandı: Heavy validation, Medium validation ve shared-validator consistency. Yerel test ve CI sonuçları ayrı kanıttır.

Başlangıç ölçülen duvar süreleri: Heavy `check_all.py` normal 51,2 ms, strict 33,2 ms, `--require-active` 32,3 ms, strict+active 32,0 ms; 29 test 0,532 sn (unittest’in bildirdiği 0,480 sn). Medium sırasıyla 32,6 ms, 31,6 ms, 32,7 ms, 34,0 ms; testler 0,518 sn (bildirilen 0,477 sn). Root `check_profiles.py` 16,8 ms sürdü. Bunlar tek koşu değerleridir.

## 5. Bağımsız mekanik doğrulama

Test oracle’ı `validation_cases.json` içine test çalışmadan önce yazıldı. 123 benzersiz senaryo şu dağılımdadır:

| Beklenen senaryo sınıfı | Sayı |
|---|---:|
| Geçerli belge / kayıt | 40 |
| Kesin yapısal hata | 40 |
| WARNING/geçici durum | 21 |
| Sınır durumu / karma hata / entegrasyon | 22 |
| **Toplam** | **123** |

Kapsamda zorunlu dosyalar, yerel Markdown bağlantıları ve anchor’lar, Unicode başlıklar, boşluklu yollar, satır sonları, tablo başlıkları ve biçimleri, kod fence’leri, yinelenen kimlikler, faz durumları/bağımlılıkları/döngüleri, tarihsel `FIX_REQUIRED`, tamamlanmış faz kanıtı, rapor indeksi, aktif/arşiv mimari, ADR’ler, `TEMPORARY`, CLI hataları, okuma hataları, salt-okunur çalışma, profil dışı çalışma ve bağımsız kopya çalıştırmaları yer aldı. Çoklu hata vakası B013 birden fazla finding döndürdü; ilk hatada durmadı.

Beş vaka sözleşmede tanımlı davranış olmadığı için ve dört `ERROR` vakası PASS/WARNING/FAIL matrisinden ayrı tutuldu. Böylece her profil/mod için sınıflandırma paydası 114 oldu. `ERROR` sonuçları ayrıca raporlandı. Windows yol biçimi, platformlar arası harf duyarlılığı, inline-code bağlantıları, symlink kaynak sınırı ve ADR gövde sürümünün yapılandırılmış şeması sözleşme belirsizliği olarak dışarıda bırakıldı.

## 6. Confusion matrix ve sınıflandırma metrikleri

Üç sınıflı matrislerde satırlar beklenen, sütunlar gerçek sonuçtur.

| Mod | Beklenen → Gerçek | PASS | WARNING | FAIL |
|---|---|---:|---:|---:|
| Normal | PASS | 48 | 1 | 0 |
| Normal | WARNING | 0 | 21 | 0 |
| Normal | FAIL | 0 | 0 | 44 |
| Strict | PASS | 48 | 0 | 1 |
| Strict | WARNING | 0 | 5 | 0 |
| Strict | FAIL | 0 | 0 | 60 |

Binary değerlendirmede pozitif sınıf “kesin yapısal hata”; beklenen WARNING kayıtları yanlış negatif/pozitif sayılmadı.

| Mod | TP | TN | FP | FN | Accuracy | Precision | Recall | Specificity | F1 | FPR | FNR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Normal | 44 | 70 | 0 | 0 | %100 | %100 | %100 | %100 | %100 | %0 | %0 |
| Strict | 60 | 53 | 1 | 0 | %99,12 | %98,36 | %100 | %98,15 | %99,17 | %1,85 | %0 |

Bu metrikler her profil/mod için 114 skorlanabilir örneğe dayanır. Heavy ve Medium sonuçları aynı script ve aynı fixture’lardan dolayı eşittir. Kritik sınıfta yakalama 42/42 (%100). Her profil ve modda dört kontrollü `ERROR` vakası (bozuk UTF-8, eksik `--root`, geçersiz CLI ve derin grafik stresi) `ERROR`/çıkış kodu 2 ile sonuçlandı.

## 7. Ölçeklenebilirlik ve performans

Her konfigürasyonda bir ilk çalıştırma ve 20 tekrar vardır. Aşağıdaki süreler geçerli fixture’larda tekrar medyanı/P95’idir; ayrıntılı minimum, maksimum, CPU ve RSS değerleri ham özet dosyalarındadır.

| Ölçek | Görev / faz / rapor | Bağımlılık | Markdown dosyası | Satır; byte aralığı | Heavy normal med./P95 | Heavy strict med./P95 | Medium normal med./P95 | Medium strict med./P95 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Küçük | 10 / 40 / 10 | 30 | 29 | 480; 44,001–46,436 | 37,8 / 40,0 ms | 37,5 / 39,4 ms | 38,5 / 39,5 ms | 38,1 / 38,9 ms |
| Orta | 50 / 200 / 50 | 150 | 69 | 1.160–1.169; 111,746–114,181 | 54,9 / 61,8 ms | 54,8 / 59,6 ms | 54,5 / 58,0 ms | 54,3 / 54,6 ms |
| Büyük | 200 / 1.000 / 200 | 800 | 225 | 4.000–4.009; 408,611–412,015 | 126,3 / 143,6 ms | 127,0 / 131,4 ms | 126,7 / 131,4 ms | 126,8 / 135,0 ms |
| Çok büyük | 500 / 3.000 / 500 | 2.500 | 537 | 10.080–10.089; 1,078–1,083 MB | 292,9 / 301,7 ms | 291,0 / 298,6 ms | 293,6 / 308,7 ms | 293,3 / 298,0 ms |

CPU medyan aralıkları ölçeklere göre yaklaşık 35,6–36,3 ms, 52,2–52,7 ms, 124,0–124,7 ms ve 288,7–291,2 ms’dir. Peak RSS medyanları sırasıyla yaklaşık 22,2–22,3 MiB, 22,6 MiB, 23,9–24,0 MiB ve 26,9–27,0 MiB’dir. Geçerli girdilerde kontrol edilen kayıt throughput’u yaklaşık 1,6k/s, 5,5k/s, 11,0k/s ve 13,6k/s oldu.

Hatalı fixture’a her seferinde bir yinelenen görev kimliği eklendi. 16 profil/ölçek/mod hücresinin her birinde 20 tekrar ve ilk çalıştırma hatayı yakaladı: toplam 336/336 doğru çıkış. Geçerli fixture’ların 336 çalıştırması da beklenen PASS sonucunu verdi; performans setinde toplam 672/672 çıkış beklenen sınıfla eşleşti. Hatalı ölçümlerin medyan/P95 duvar süre aralıkları küçükten çok büyüğe 37,3–37,9 / 38,7–40,9 ms; 54,3–58,5 / 55,1–60,6 ms; 126,7–134,3 / 127,7–139,6 ms; 293,3–295,3 / 296,4–325,7 ms’dir. İlk çalıştırmalar önbellek temizlenmeden alındı.

## 8. Heavy ve Medium karşılaştırması

Heavy ve Medium `scripts/check_all.py` ve `scripts/test_check_all.py` dosyaları byte-byte aynı. Bu nedenle algoritmik performans farkı beklenmiyor; ölçülen milisaniye farkları işletim sistemi gürültüsü ve profil bağlamının boyutuyla açıklanabilir. Aynı sayıda görev/faz/rapor için Heavy dokümanları daha fazla byte içerebilir.

İncelenen 17 profil belgesinin 11’i aynı, 6’sı farklıdır:

| Belge | Heavy | Medium | Gözlenen yaklaşım farkı |
|---|---:|---:|---|
| `PROJECT_WORKFLOW.md` | 58 satır / 5.114 byte | 44 / 3.112 | Heavy daha ayrıntılı faz sınırları ve haftalık mimari inceleme; Medium aynı bağlamdaki fazları birleştirme |
| `README.md` | 27 / 2.722 | 31 / 2.784 | Başlangıç yönlendirme ve iş akışı anlatımı farklı |
| `project_context/AGENT_RULES.md` | 91 / 12.620 | 86 / 10.673 | Heavy daha ayrıntılı denetim/raporlama; Medium değişiklik kapsamına göre L1/L2/L3 raporlaması |
| MVP planı | 22 / 1.174 | 22 / 851 | Ağır/orta yönetişim ve haftalık inceleme ayrıntısı farklı |
| Rapor indeksi | 25 / 1.093 | 23 / 779 | İndeks alanları ve yönlendirme ayrıntısı farklı |
| `scripts/README.md` | 27 / 2.789 | 53 / 4.878 | Otomasyon ve komut açıklamalarının sunumu farklı |

Ortak otorite, kabul, bağımsız inceleme ve faz tabanlı Git ilkeleri korunur. Mimari indeksi, ADR indeksi, prompt planı, checker/test dosyaları ve diğer listelenen ortak kurallar aynı içeriktedir. Gerçek içerik envanteri `profile_document_inventory.csv` dosyasındadır.

## 9. Lean kullanılan/kullanılmayan ajan deneyleri

Beş grup başlatıldı ve aynı küçük sentetik uygulama görevi uygulandı. Her grup için tek koşu yapıldı; ajan altı toplam sınırı ve beş farklı koşul nedeniyle üç tekrar/grup yapılamadı. T4 bağımsız inceleme olarak tamamlanmadı: bütün incelemeler öz incelemeydi. T8’de hiçbir gruba gerçek iki dal yaması verilmedi; yerel rapor/kanıt indeksleme, gerçek dal entegrasyonu olarak sayılmadı.

Kabul oranı katı tamamlama ölçütüdür: T4 bağımsız inceleme ve T8 gerçek paralel entegrasyon sayılmadı. A grubunda ayrıca T7 için durum kayıtları yoktu. B–E’de T1–T3, T5–T7 tamamlandı; A’da T1–T3, T5–T6 tamamlandı. Oranlar grup başına bir koşudan gelir, istatistiksel karşılaştırma değildir.

| Grup | Proje testleri | Checker testleri | Tam görev kabulü | Not |
|---|---:|---:|---:|---|
| A — Lean yok | 8/8 | Uygulanmaz | 5/8 | G07/historical-fix kaydının nedeni yok; T7 ve T8 yapılamadı |
| B — Heavy manuel | 9/9 | Manuel kontrol | 6/8 | T4 öz inceleme; T8 gerçek dal yaması olmadan yerel belge uzlaştırması |
| C — Heavy otomatik | 8/8 | 24/29 | 6/8 | Dört checker modu PASS; 5 regresyon testi dolu fixture varsayımında başarısız |
| D — Medium manuel | 10/10 | Manuel kontrol | 6/8 | T4 öz inceleme; T8 gerçek dal yaması olmadan yerel belge uzlaştırması |
| E — Medium otomatik | 7/7 | 24/29¹ | 6/8 | Checker modları parent doğrulamasında PASS; test dosyası düzenlemesi geri alındı |

¹ E için değişiklikten sonraki checker test sonuçları geçersiz sayıldı. Orijinal test dosyası geri yüklendikten sonra ebeveyn doğrulamasında suite 29 testin 24’ünü geçti; beş hata C ile aynı dolu fixture/boş başlangıç varsayımı uyuşmazlığıdır.

Grup B 11:39, C 10:43 ve D 11:20 toplam duvar süresi verdi. A ve E için kesin başlangıç/bitiş aralığı yoktur. Dosya okuma, byte, token, araç çağrısı, rapor süresi ve checker süresi ölçülmedi. Aynı varsayılan ajan yapılandırması kullanıldı; model sürümü ve düşünme seviyesi telemetrisi sunulmadı. Dolayısıyla görev kalitesi eşitliği, token tasarrufu veya zaman tasarrufu iddiası yapılmıyor.

## 10. Token ve zaman tasarrufu

İstenen tasarruf formülü `(başlangıç − yeni değer) / başlangıç × 100` olmasına rağmen, başlangıç ve karşılaştırma tokenları ile okuma/araç sayaçları kaydedilmedi. Ajan grubu duvar süresi de A ve E için eksik ve diğerlerinde tek tekrar olduğundan profil karşılaştırması için yeterli değildir. Bu nedenle aşağıdaki karşılaştırmaların tamamı `N/A`’dır:

| Karşılaştırma | Token tasarrufu | Görev zamanı tasarrufu | Dosya okuma tasarrufu | Belge kontrol zamanı |
|---|---:|---:|---:|---:|
| Heavy manuel ↔ Lean yok | N/A | N/A | N/A | N/A |
| Heavy otomatik ↔ Lean yok | N/A | N/A | N/A | N/A |
| Medium manuel ↔ Lean yok | N/A | N/A | N/A | N/A |
| Medium otomatik ↔ Lean yok | N/A | N/A | N/A | N/A |
| Heavy otomatik ↔ manuel | N/A | N/A | N/A | N/A |
| Medium otomatik ↔ manuel | N/A | N/A | N/A | N/A |
| Medium ↔ Heavy | N/A | N/A | N/A | N/A |

Doğrulayıcı çalışma süresi, toplam ajan verimliliği yerine konulmamıştır. Genel ağırlıklı bir verimlilik yüzdesi hesaplanmamıştır.

## 11. Bağlam erişim doğruluğu

31 farklı senaryo için doğru yanıt ve yetkili kaynak önceden `synthetic-project/context_scenarios.json` içinde kaydedildi. Her iki Lean profilinde ilgili 31 kaynak dosya ve işaretleyici metin deterministik olarak bulundu: Heavy 31/31, Medium 31/31 (%100 kaynak bulunabilirliği).

Bu, bir ajanın doğru cevabı verdiğinin veya doğru kaynağı seçtiğinin kanıtı değildir. Ajanlara aynı 31 soru için ayrı, kontrollü yanıt oturumu ve kaynak atfı yaptırılmadı. Gerçek cevap doğruluğu, yetkili kaynak seçimi, gereksiz bağlam yükleme, tarihsel/güncel karışıklığı ve ajan devrinde bağlam kaybı `N/A`’dır. Bu ayrım `context_accuracy_results.csv` ve `context_proxy_summary.json` içinde korunmuştur.

## 12. Paralel çalışma ve Git entegrasyonu

Geçici Git depolarında sekiz senaryo çalıştırıldı:

- Farklı dosyalardaki bağımsız değişiklikler çatışmasız birleşti ve strict doğrulamayı geçti.
- Aynı rapor indeksi satırı ve aynı prompt planı fazı gerçek metin çatışması oluşturdu. İki elle çözümde her iki kayıt korundu; son checker PASS oldu.
- Henüz birleşmemiş rapor bağlantısı, faz bağımlılığı ve `TEMPORARY` referansı normal modda WARNING, strict modda FAIL oldu; üretici değişiklik birleştirilince PASS’a döndü.
- Kalıcı kimlik kopyası çatışma çözümünden sonra `TASK_ID` ile yakalandı. Benzersiz kimliklerle çözülen örnek strict PASS oldu.

Bu Git deneyi izole ve sentetikti; ajan gruplarındaki T8 göreviyle aynı şey değildir. Ajanlara önceden hazırlanmış gerçek branch yamaları verilmediğinden T8 gerçek paralel merge başarısı ölçülmedi. Ham kayıtlar `parallel_work_results.csv` ve senaryo tanımları `parallel_work_scenarios.json` içindedir.

## 13. Gitignore, salt okunur çalışma ve güvenlik

Kök repo ve iki profil için 31’er sentetik `.gitignore` örneği denendi; toplam 93/93 beklenen eşleşme alındı. Üç `.gitignore` dosyasındaki gerçek pattern davranışı eşdeğer. İçeriklerde gerçek sır veya credential yoktu.

`.DS_Store`, `__pycache__`, `.env` ve `.env.*` ignore ediliyor; `.env.example` açık istisna olarak trackable kalıyor. Genel adlarla oluşturulan aşağıdaki yollar ignore edilmiyor ve Git tarafından izlenebilir: `.secrets/token`, `.cache/credentials`, `credentials.json`, `.npmrc`, `certs/server.crt`, `state.sqlite` ve `benchmark-output/validation_results.csv`. Bunlar yalnızca dosya adı testleridir; gerçek sır kullanılmadı. `benchmark-output/` için ayrıca ignore kuralı yoktur; benchmark çıktısı bu nedenle yerel Git durumunda görünür ve kullanıcı tarafından bilerek izlenebilir.

Güvenlik fixture’ında belge hash’i öncesi/sonrası aynı kaldı; dış dosya hash’i, Git HEAD ve branch değişmedi. Validator `network*` reddeden sandbox altında çalıştı; ağ importu bulunmadı ve sentetik gizli işaretleyici çıktıya yazılmadı. Symlink taramasıyla ilgili sınırlama aşağıdaki bulguda açıklanmıştır.

## 14. Tespit edilen kusurlar ve davranış boşlukları

### B021 — Geçerli açılı ayraçlı bağlantı yanlış bozuk sayılıyor — Orta / P2

- **Yol/kod:** `lean-v2.0-heavy/scripts/check_all.py:22–24, 185–215` (Medium dosyası byte-byte aynı).
- **Yeniden üretme:** Gerçek var olan `project_context/evidence/space note.md` dosyasına Markdown bağlantısını `[kanıt](<project_context/evidence/space note.md>)` biçiminde ekleyin; normal ve strict çalıştırın.
- **Beklenen:** PASS; dosya ve boşluklu hedef geçerli.
- **Gerçek:** Normal `WARNING UNRESOLVED_LINK`; strict `FAIL STRICT_BROKEN_LINK`. Regex `<...>` hedefini yakalıyor ancak `target_for` ayraçları URL yolundan çıkarmıyor.
- **Etkisi:** Strict mod geçerli belgeleri engelleyebilir. Değişiklik yapılmadı.

### B016 — Kök içindeki symlink dışarıdaki Markdown dosyasını taratıyor — Orta / P2

- **Yol/kod:** `lean-v2.0-heavy/scripts/check_all.py:173–180`.
- **Yeniden üretme:** İzole profilde `project_context` içine kök dışındaki sentetik Markdown’a işaret eden `.md` symlink koyun; dosya içine `secret-looking-target.md` gibi sentetik bağlantı yazın ve checker’ı çalıştırın.
- **Beklenen:** Tarama yalnızca profil kökünün yönettiği dosyaları okumalı veya symlink’i açıkça sınırlandırmalıdır; mevcut sözleşmede kesin davranış tanımlanmamıştı.
- **Gerçek:** `rglob` sonucu symlink dosya okunuyor ve dış dosyanın içindeki bağlantı için `UNRESOLVED_LINK` finding üretiliyor. Sentetik içerik çıktıya dökülmedi; gerçek sır kullanılmadı.
- **Etkisi:** Dış yerel belge içeriği checker tarafından okunabilir. Kök sınırı için resolve/containment denetimi önerilir. Değişiklik yapılmadı.

### B020 — 1.100 düğümlü geçerli DAG kontrollü runtime hatasına düşüyor — Orta / P2

- **Yol/kod:** `lean-v2.0-heavy/scripts/check_all.py:357–369, 394–397`.
- **Yeniden üretme:** 1.100 fazlı, döngüsüz düz bağımlılık zinciri oluşturup checker’ı çalıştırın.
- **Oracle/gerçek:** Bu stres vakası kontrollü `ERROR` beklentisiyle kaydedildi ve `ERROR_CHECKER_RUNTIME`, çıkış 2 verdi; traceback olmaması olumlu. Bununla birlikte girdi yapısal olarak geçerli bir DAG’dir ve belgelenmiş maksimum derinlik bulunmadı. Checker grafiği doğrulayamıyor; bu bir ölçek sınırıdır, PASS değildir.
- **Öneri:** Yinelemeli DFS veya açıkça belgelenmiş derinlik sınırı. Değişiklik yapılmadı.

### B022 — ADR gövdesi/mimari sürümü tutarsızlığı denetlenmiyor — Sözleşme belirsizliği

- **Yol/kod:** `check_all.py` ADR/mimari kontrolleri; vaka B022.
- **Yeniden üretme:** ADR metnindeki mimari sürümünü kayıt indeksindeki etkin sürümle çeliştirin.
- **Beklenen/gerçek:** Yapılandırılmış alan ve kural tanımlı olmadığından skorlamada beklenen sonuç UNSPECIFIED; checker PASS verdi. Bu vaka kusur sayılmadı.
- **Öneri:** Bu tutarlılık isteniyorsa ADR durum/sürüm ilişkisini yapılandırılmış şemayla tanımlayın.

### Ajan protokolü sapması — E grubu test dosyası

E ajanı, dolu fixture’ı boş başlangıç gibi ele aldırmak için `scripts/test_check_all.py` dosyasını geçici olarak değiştirdi. Bu grup talimatına aykırıydı ve sonuçları yanlılaştırabilirdi. Değişiklik geri alındı; dosya başlangıç Heavy kopyasıyla byte-byte eşit. Değiştirilmiş test dosyasından elde edilmiş sonuçlar kullanılmadı. Ana depo dosyalarına dokunulmadı.

## 15. İyileştirme önerileri

1. Markdown hedefindeki `<` ve `>` ayraçlarını çözümlemeden önce ele alın; boşluklu hedefler için regresyon testi ekleyin.
2. Yönetilen Markdown taramasında symlink çözümlemesini kök sınırıyla denetleyin; dış dosyanın okunmaması gerektiği sözleşmede açıkça yazsın.
3. Faz döngüsü denetimini yinelemeli hale getirin veya test edilen maksimum derinliği belgeli bir sınır olarak tanımlayın.
4. ADR/mimari sürüm ilişkisi isteniyorsa makinece okunabilir alan ve doğrulama kuralı tanımlayın.
5. Ajan verimliliği değerlendirmesi için model kimliği, token, dosya okuma/byte, araç çağrısı, görev başlangıç/bitiş ve bağımsız inceleme/branch patch telemetrisini her tekrar için kaydedin.
6. A grubuna Lean süreç kuralı vermeden aynı görev/durum/ADR/rapor olgularını sağlayın; T7 karşılaştırması böylece içerik erişimiyle framework kural etkisini ayırır.
7. T8’i ölçmek için her gruba aynı iki gerçek, bağımsız patch’i veya disposable branch’i verin. Yalnızca dokümanda “bağımsız” yazması entegrasyon testi değildir.

Bu görev kapsamında kod veya framework kuralı değiştirilmedi.

## 16. Ölçüm sınırlamaları

- Beş grup için birer koşu yapıldı. Üç tekrar, beş ayrı koşul ve en fazla altı bağımsız alt ajan sınırı içinde tüm gruplara uygulanamadı. Medyan veya dağılım iddiası yoktur.
- Model sürümü, düşünme seviyesi, tokenlar, dosya okuma byte/satırları, araç çağrıları ve belge kontrol süreleri gözlenemedi.
- A fixture’ında G07 ve tarihsel FIX_REQUIRED kayıtlarının nedenini gösterecek durum defteri yoktu. Bu nedenle A’nın T7 skoru, Lean kullanan gruplarla karşılaştırılamaz.
- Hiçbir gruba gerçek G08 branch yamaları verilmedi; tüm T8 sonuçları eksik/yerel uzlaştırma olarak işaretlendi.
- C ve E checker regresyon suite’leri dolu sentetik kayıtları boş bootstrap varsayan testlerle çalıştırıldı; 29 testin 24’ü geçti, 5’i fixture varsayımı nedeniyle başarısız oldu. Validator’ın dört mod komutu PASS’tı. E’de geçici test düzenlemesi geri alınıp sonuçlar dışlandı.
- Bağlam testinde kaynak dosya varlığı ölçüldü; ajan cevap doğruluğu ölçülmedi.
- İlk performans çalıştırmasından önce OS önbelleği temizlenmedi.
- Performans ve Git deneyleri tamamen sentetiktir; gerçek proje kullanıcı akışına genellenemez.

## 17. Nihai teknik değerlendirme

### Lean v2.0 Heavy — `PASS_WITH_LIMITATIONS`

Başlangıçta ve ilgili CI çalışmasında checker/test eşikleri geçti. Bağımsız normal mod doğruluğu %100; strict doğruluğu %99,12; precision %98,36, recall %100, FPR %1,85 ve kritik hata yakalama %100’dür. Salt-okunur denemeler başarılıdır ve profil scriptleri eşittir. Açılı ayraçlı geçerli bağlantı yanlış pozitifi, symlink kaynak sınırı ve derin DAG sınırı takip gerektirir. Gerçek bağlam cevap doğruluğu ve ajan verimliliği doğrulanmadı.

### Lean v2.0 Medium — `PASS_WITH_LIMITATIONS`

Checker ve regresyon dosyaları Heavy ile aynıdır; mekanik test ve performans sonuçları da aynıdır. Aynı bulgular ve ölçüm sınırlamaları geçerlidir. Medium dokümantasyonu daha kısa ve bazı raporlama ayrıntıları farklıdır; bu deneyde mekanik doğrulayıcı algoritması değişmemektedir.

### Kanıt dosyaları

- Kopyalanan özetler: [validation_metrics.json](validation_metrics.json), [performance_summary.csv](performance_summary.csv), [performance_summary.json](performance_summary.json), [agent_benchmark_results.csv](agent_benchmark_results.csv), [context_proxy_summary.json](context_proxy_summary.json), [parallel_work_results.csv](parallel_work_results.csv), [source_integrity.json](source_integrity.json), [security_results.json](security_results.json), [gitignore_results.json](gitignore_results.json), [profile_document_inventory.csv](profile_document_inventory.csv), [script_hashes.json](script_hashes.json).

> Aşağıdaki bağlantılar yalnızca bu makinedeki yerel deney arşivinde geçerlidir. benchmark-output klasörü ignore edildiğinden GitHub’daki rapor kopyasında bu bağlantılar açılmaz.

Yerel ham kanıtlar: [validation_cases.json](../benchmark-output/validation_cases.json), [validation_results.csv](../benchmark-output/validation_results.csv), [performance_results.csv](../benchmark-output/performance_results.csv), [context_accuracy_results.csv](../benchmark-output/context_accuracy_results.csv), [parallel_work_scenarios.json](../benchmark-output/parallel_work_scenarios.json), [test_environment.json](../benchmark-output/test_environment.json).

Yerel yeniden üretim betikleri: [independent_validation.py](../benchmark-output/independent_validation.py), [performance_benchmark.py](../benchmark-output/performance_benchmark.py), [parallel_git_experiment.py](../benchmark-output/parallel_git_experiment.py), [gitignore_probe.py](../benchmark-output/gitignore_probe.py), [security_probe.py](../benchmark-output/security_probe.py), [prepare_agent_fixtures.py](../benchmark-output/prepare_agent_fixtures.py).

# Mekanik doğrulama

> **B016 geçici güvenlik kısıtı:** Checker, profil kökü dışındaki Markdown'ı symlink üzerinden okuyabilir. B016 kalıcı olarak düzeltilip bağımsız incelenene kadar aşağıdaki checker CLI komutlarını güvenilmeyen proje verilerinde veya symlink içeren/doğrulanmamış çalışma alanlarında **çalıştırmayın**. Python ve checker, Markdown/Git tabanlı Tornex kullanımının ön koşulu değildir.

Heavy doğrulayıcı Medium profiliyle aynı standart kütüphane uygulamasını içerir. Python 3.10+ yeterlidir. Araç salt okunur; belgeleri, görev/faz durumlarını, mimariyi veya Git'i değiştirmez. PASS teknik doğruluk veya kullanıcı kabulü değildir.

## Komutlar

Komut listesi CLI referansıdır; B016 kapanana kadar çalışma talimatı değildir. Regresyon suite'i profil belgelerinin tümünü geçici alana kopyalayıp checker'ı fixture üzerinde çalıştırır. Suite'i yalnız güvenilir, symlink-free Tornex monorepo kaynağında kullanın; kopyalanmış kullanıcı projesindeki checker-backed suite'e izin veren standalone workflow geçici olarak kaldırılmıştır. Monorepo CI fork PR'larda bu suite'i atlar.

```bash
python3 scripts/check_all.py
python3 scripts/check_all.py --require-active
python3 scripts/check_all.py --strict
python3 scripts/check_all.py --strict --require-active
python3 -m unittest discover -s scripts -p 'test_*.py'
```

Varsayılan mod başlangıç ve planlama iskeletinde kullanılabilir. `--require-active` tam bir ACTIVE mimari ister; boş iskelette beklenen FAIL üretir. `--strict` entegrasyon öncesi çözümlenmemiş bağlantı ve bağımlılıkları FAIL olarak ele alır, tüm WARNING'leri koşulsuz dönüştürmez. Bayraklar birlikte kullanılabilir.

PASS ve WARNING çıkış kodu `0`, doğrulanmış FAIL `1`, geçersiz CLI veya doğrulayıcı çalışma hatası `2` verir. Her bulgu dosya/satır, kararlı kod ve açıklama içerir; özet PASS/WARNING/FAIL sayılarını gösterir.

## Kapsam ve sınırlar

Araç zorunlu girişleri, inline göreli Markdown bağlantılarını ve desteklenen anchor'ları; görev/faz/rapor/ADR kimliklerini; faz durumlarını, bağımlılık döngülerini, tarihsel düzeltme bağlantılarını, tek ACTIVE mimariyi ve onun ACCEPTED ADR ilişkisini kontrol eder. COMPLETED fazda eksik kanıt FAIL; henüz süren fazdaki eksik kanıt WARNING'dir.

Tam CommonMark parser değildir. Fenced code block'ları kayıt taramasından çıkarır. Sütun adları bilinen pipe tablolarını ve değişik sütun sıralarını destekler. Ayrıştırılamayan tabloyu sessizce PASS saymaz; uyarı verir ve strict modda kayıt kontrol edilemiyorsa FAIL üretir. Inline link, ATX başlık ve basit HTML anchor biçimleri desteklenir. Reference-style bağlantılar, tüm kaçışlar ve GitHub'ın her anchor kuralı kapsanmaz; desteklenmeyen link biçimi normal kontrolde WARNING, strict entegrasyonda FAIL'dir. Harici URL erişimi, kanıt anlamı, test kalitesi, ürün davranışı ve onayın gerçekliği doğrulanmaz.

Paralel çalışmayla ilişkili, bulunmayan faz referansı normal modda WARNING; strict modda FAIL olur. Gerçekten geçici olduğu düşünülüyorsa ilgili bağımlılık açık `TEMPORARY` işareti taşımalıdır. Yerel dosya bağlantısının etiketinde bu ibare açıkça yer almalıdır; uyarı görünür kalır ve strict entegrasyonda çözülür. Araç branch, worktree, kilit, Git veya ajan yetkisi yönetmez. Bağımsız teknik inceleme, faz bazlı Git ve kullanıcı kabul kapıları değişmez.

Ana depo Heavy/Medium doğrulayıcı içeriğini `python3 scripts/check_profiles.py` ile karşılaştırır.

# Mekanik doğrulama

> **B016 geçici güvenlik kısıtı:** Checker, profil kökü dışındaki Markdown'ı symlink üzerinden okuyabilir. B016 kalıcı olarak düzeltilip bağımsız incelenene kadar aşağıdaki checker CLI komutlarını güvenilmeyen proje verilerinde veya symlink içeren/doğrulanmamış çalışma alanlarında **çalıştırmayın**. Python ve checker, Markdown/Git tabanlı Tornex kullanımının ön koşulu değildir.

`check_all.py`, Python 3.10+ standart kütüphanesiyle çalışır. Salt okunur; Markdown dosyalarını, görev/faz durumlarını, mimariyi veya Git'i değiştirmez. Çıktı teknik doğruluk ya da kullanıcı kabulü anlamına gelmez.

## Komutlar

Komut listesi CLI referansıdır; B016 kapanana kadar çalışma talimatı değildir. Regresyon suite'i profil belgelerinin tümünü geçici alana kopyalayıp checker'ı fixture üzerinde çalıştırır. Suite'i yalnız güvenilir, symlink-free Tornex monorepo kaynağında kullanın; kopyalanmış kullanıcı projesindeki checker-backed suite'e izin veren standalone workflow geçici olarak kaldırılmıştır. Monorepo CI fork PR'larda bu suite'i atlar.

```bash
python3 scripts/check_all.py
python3 scripts/check_all.py --require-active
python3 scripts/check_all.py --strict
python3 scripts/check_all.py --strict --require-active
python3 -m unittest discover -s scripts -p 'test_*.py'
```

- Varsayılan mod boş başlangıç iskeleti ve planlama için uygundur.
- `--require-active`, tam olarak bir ACTIVE mimari sürümü ister. Boş profilde beklenen şekilde FAIL verir.
- `--strict`, yerel bağlantı hedeflerini ve faz bağımlılıklarını entegrasyondan önce çözülmesi zorunlu kılar. Bütün WARNING bulgularını topluca FAIL'e dönüştürmez. Boş başlangıç iskeleti tek başına strict hata değildir.
- İki bayrak birlikte kullanılabilir.

## Sonuçlar ve çıkış kodları

| Sonuç | Anlamı | Çıkış kodu |
| --- | --- | --- |
| PASS | Desteklenen mekanik kontroller çalıştı; anlamsal doğruluk veya kullanıcı kabulü kanıtlanmış değildir. | `0` |
| WARNING | İhlal kesinleştirilemedi, tablo alternatif bir biçimde tanındı veya bir referans paralel çalışmadan bekliyor olabilir. Tek başına normal/CI başarısızlığı değildir. | `0` |
| FAIL | Zorunlu giriş eksikliği, kalıcı kimlik tekrarı, geçersiz kayıt, döngü, onay tutarsızlığı, tamamlanmış fazda eksik kanıt veya strict moddaki çözümlenmemiş entegrasyon referansı. | `1` |
| ERROR | Geçersiz CLI kullanımı (argparse) veya doğrulayıcının okuma/çalışma hatası. | `2` |

Her bulgu düzey, kararlı kod, dosya ve mümkünse satır ile verilir. En sonda PASS/WARNING/FAIL sayıları gösterilir. `--root` yalnız geçici test veya başka profil kopyası için kullanılır.

## Kontrol edilen kayıtlar

- Giriş belgeleri ve zorunlu dizinler.
- Yönetilen Markdown'daki göreli inline bağlantılar ve desteklenen başlık/HTML anchor biçimleri.
- Mimari sürümleri, tek ACTIVE sürüm, ADR kayıtları ve ACTIVE mimari için ACCEPTED ADR.
- MVP görevleri, Prompt Plan fazları, kalıcı kimlik tekrarları ve faz durumları.
- Bilinen faz bağımlılıkları, döngüler ve açık `TEMPORARY` olarak işaretlenmiş geçici referanslar.
- COMPLETED fazların kanıt bağlantıları; henüz devam eden fazlarda eksik kanıt WARNING'dir.
- Rapor dosyası ve bölüm kimlikleri ile tarihsel düzeltme ilişkileri.

## Markdown alt kümesi ve sınırlar

Tam CommonMark/GitHub parser'ı değildir. Fenced code block'ları kayıt taramasından çıkarır. Basit, sütun adları bilinen pipe tablolarını ve sütun sıralaması değişikliklerini destekler. Tanınmayan veya biçimi bozuk gerekli tablo sessizce atlanmaz; `TABLE_UNPARSEABLE` WARNING'i kontrollerin yapılamadığını gösterir. Başlık biçimi/yerleşimi farklıysa `TABLE_LAYOUT` görünür olur.

Bağlantı kontrolü Markdown inline bağlantılarını, yerel dosya hedeflerini, ATX başlıklarını ve açık HTML `id`/`name` anchor'larını kapsar. Reference-style bağlantılar, HTML içindeki karmaşık yapılar, CommonMark'ın tüm kaçışları ve GitHub'ın her anchor normalleştirmesi desteklenmez. Desteklenmeyen link biçimi normal kontrolde WARNING, strict entegrasyonda doğrulama yapılamadığı için FAIL'dir. Güvenilir çözümlenemeyen anchor normal kontrolde WARNING, strict entegrasyonda FAIL'dir. Harici URL erişilebilirliği, içeriğin anlamı, kanıt kalitesi, testlerin niteliği, kod davranışı, gerçek kullanıcı onayı, branch durumu ve paralel ajanların durumu doğrulanmaz.

## Paralel çalışma

Kayıt tablosu içinde tanınan ancak henüz listelenmeyen faz bağımlılığı normal kontrolde `UNRESOLVED_DEPENDENCY` WARNING'i üretir; strict entegrasyonda FAIL olur. Eksik yerel bağlantılar benzer biçimde normal modda belirsizlik olarak raporlanır ve strict modda çözüm gerektirir. Sadece belirli bir paralel branch çalışması nedeniyle beklenen hedefin Markdown bağlantı etiketinde açıkça `TEMPORARY` yazmalıdır. Bu işaret genel bir bastırma değildir: uyarı görünür kalır ve strict modda entegrasyon öncesi çözüm zorunludur.

Doğrulayıcı branch/worktree/lock yönetmez, başka branch'i değiştirmez ve ajan yetkisini genişletmez. Ajanın her görevde kaynak kod ve testleri yeniden okuması gerekmez; komutu çalıştırıp gerekli çıktı ve özetleri incelemesi yeterlidir. Görev bazlı bağımsız teknik inceleme, faz bazlı Git süreci ve kullanıcı kabulü ayrı kalır.

Ana depo Heavy ve Medium kopyalarının eşitliğini `python3 scripts/check_profiles.py` ile kontrol eder. Bu dosyalar profiller ayrı projelere kopyalandığında kendi başına çalışır.

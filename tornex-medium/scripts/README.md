# Mekanik doğrulama

Checker ve regresyon suite'i isteğe bağlıdır; Markdown/Git tabanlı Tornex kullanımı için Python gerekmez. Checker yalnız seçilen profil kökü altındaki düzenli Markdown dosyalarını denetler ve incelenen yollardaki symlink veya desteklenmeyen dosya türlerinde fail-closed davranır.

`check_all.py`, Python 3.10+ standart kütüphanesiyle çalışır. Salt okunur; Markdown dosyalarını, görev/faz durumlarını, mimariyi veya Git'i değiştirmez. Çıktı teknik doğruluk ya da kullanıcı kabulü anlamına gelmez.

## Komutlar

Komut listesi checker CLI referansıdır. Regresyon testlerinin çoğu sentetik fixture'ları geçici dizinde oluşturur. Tek monorepo entegrasyon testi, kaynak profilleri geçici alana kopyalamadan önce üç profil ağacını ve kök `scripts/` dizinini symlink açısından denetler. Root CI, bu suite'i üç profilde trusted push ve aynı-repository PR'larında çalıştırır; fork PR'ları profil işini atlar. Ayrı standalone profile workflow'u yapılandırılmamıştır.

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
- Mimari sürümleri, tek ACTIVE sürüm, ADR kayıtları, `ARCHITECTURE.md` ile `adr/INDEX.md` arasındaki ADR belge bağlantısı tutarlılığı ve ACTIVE mimari için ACCEPTED ADR. Serbest metinli ADR gövdelerindeki sürüm ifadeleri yeni metadata şeması tanımlanmadığından mekanik kapsam dışındadır ve bağımsız teknik incelemede değerlendirilir.
- MVP görevleri, Prompt Plan fazları, kalıcı kimlik tekrarları ve faz durumları.
- Bilinen faz bağımlılıkları, derin DAG'ları özyinelemesiz işleyen döngü kontrolü ve açık `TEMPORARY` olarak işaretlenmiş geçici referanslar.
- COMPLETED fazların kanıt bağlantıları; henüz devam eden fazlarda eksik kanıt WARNING'dir.
- `project_context/reports/` altındaki (doğrudan veya izinli alt dizinlerdeki; yeni hiyerarşi şeması eklenmeden) rapor dosyalarında `MNN-WNN-RPT-NNN` kimlik ve rapor içi `SNN` bölüm tekilliği ile tarihsel düzeltme ilişkileri.

## Markdown alt kümesi ve sınırlar

Tam CommonMark/GitHub parser'ı değildir. Fenced code block'ları kayıt taramasından çıkarır. Basit, sütun adları bilinen pipe tablolarını ve sütun sıralaması değişikliklerini destekler. Tanınmayan veya biçimi bozuk gerekli tablo sessizce atlanmaz; `TABLE_UNPARSEABLE` WARNING'i kontrollerin yapılamadığını gösterir. Başlık biçimi/yerleşimi farklıysa `TABLE_LAYOUT` görünür olur.

Bağlantı kontrolü Markdown inline bağlantılarını, yerel dosya hedeflerini, ATX başlıklarını ve açık HTML `id`/`name` anchor'larını kapsar. Reference-style bağlantılar, HTML içindeki karmaşık yapılar, CommonMark'ın tüm kaçışları ve GitHub'ın her anchor normalleştirmesi desteklenmez. Desteklenmeyen link biçimi normal kontrolde WARNING, strict entegrasyonda doğrulama yapılamadığı için FAIL'dir. Güvenilir çözümlenemeyen anchor normal kontrolde WARNING, strict entegrasyonda FAIL'dir. Harici URL erişilebilirliği, içeriğin anlamı, kanıt kalitesi, testlerin niteliği, kod davranışı, gerçek kullanıcı onayı, branch durumu ve paralel ajanların durumu doğrulanmaz.

## Paralel çalışma

Kayıt tablosu içinde tanınan ancak henüz listelenmeyen faz bağımlılığı normal kontrolde `UNRESOLVED_DEPENDENCY` WARNING'i üretir; strict entegrasyonda FAIL olur. Eksik yerel bağlantılar benzer biçimde normal modda belirsizlik olarak raporlanır ve strict modda çözüm gerektirir. Sadece belirli bir paralel branch çalışması nedeniyle beklenen hedefin Markdown bağlantı etiketinde açıkça `TEMPORARY` yazmalıdır. Bu işaret genel bir bastırma değildir: uyarı görünür kalır ve strict modda entegrasyon öncesi çözüm zorunludur.

Doğrulayıcı branch/worktree/lock yönetmez, başka branch'i değiştirmez ve ajan yetkisini genişletmez. Ajanın her görevde kaynak kod ve testleri yeniden okuması gerekmez; komutu çalıştırıp gerekli çıktı ve özetleri incelemesi yeterlidir. Görev bazlı bağımsız teknik inceleme, faz bazlı Git süreci ve kullanıcı kabulü ayrı kalır.

Ana depo Heavy, Medium ve Light kopyalarının eşitliğini `python3 scripts/check_profiles.py` ile kontrol eder. Bu dosyalar profiller ayrı projelere kopyalandığında kendi başına çalışır; Light profili `scripts/` olmadan scriptsiz olarak da kullanılabilir.

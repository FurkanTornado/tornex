# Tornex Heavy

Teknoloji bağımsız, Markdown tabanlı ajan yönetimi ve teknik hafıza iskeleti. Karmaşık, çok bileşenli ve yüksek izlenebilirlik gerektiren geliştirme süreçlerinde görev yetkisini, karar geçmişini, bağımsız incelemeyi ve doğrulama kanıtını korur.

| Profil | Kullanım | Durum |
|---|---|---|
| Tornex Heavy | Ayrıntılı araştırma, mühendislik, sözleşme ve mimari denetim | Bu paket |
| Tornex Medium | MVP ve standart yazılım geliştirme | Ayrı profil |
| Tornex Light | Küçük, odaklı işler | Kabul edilmiş bağımsız profil |

Profil sürümü uygulamanın teknik mimari sürümünden bağımsızdır. Bu paket gerçek görev, teknik karar, onay, mimari veya ürün kaynak kodu içermez.

## Başlangıç

1. İskeleti yeni deponun köküne kopyalayın. Mevcut depoda dosyaları incelemeden üzerine yazmayın.
2. Ürün amacı, mevcut yetenekler, kapsam, teknoloji ve gerçek kurulum/test komutlarını README'de tanımlayın. İskelet tanıtımını gerektiğinde insan rehberine taşıyın.
3. İlk onaylı teknik mimariyi ve ADR kaydını oluşturun; [mimari kataloğunu](project_context/ARCHITECTURE.md) güncelleyin. Boş katalog yalnızca başlangıç planlaması içindir.
4. [İlk MVP planını](project_context/mvp_plans/m01_w01_mvp_plan.md) ve [faz planını](project_context/prompt_plans/m01_w01_prompt_plan.md) gerçek kapsam ve kabul ölçütleriyle doldurun.
5. [Çalışma rehberini](PROJECT_WORKFLOW.md) okuyun. Ajanların giriş noktası [AGENTS.md](AGENTS.md), bağlayıcı kuralları [AGENT_RULES.md](project_context/AGENT_RULES.md) dosyasıdır.
6. Planlama, uygulama, inceleme, raporlama ve kabul için açık görev ataması yapın. Git erişimi, test komutları, ortam ve CI ayarları uygulanacak depoda ayrıca belirlenir.
7. Profilin Markdown/Git kullanımı Python veya checker gerektirmez. İsteğe bağlı ortak checker, seçilen profil kökü içindeki kayıtları denetler; komutları ve sınırları [script rehberinde](scripts/README.md) açıklanır.

## Heavy profili

Ayrıntılı ve gerektiğinde ayrı araştırma, karar, uygulama, entegrasyon ve inceleme fazları; tam teknik raporlar; haftalık mimari uyumluluk ve kapanış denetimi. Tek yetkili kaynak, rol bazlı seçici bağlam yükleme, görev sonu bağımsız inceleme, faz bazlı PR/merge ve kontrollü paralel çalışma korunur. Ayrı prompt şablonu, otomatik görev atama veya dağıtık kilit sistemi gerekmez.

Bu profil standart kütüphane checker'ı ve geçici fixture kullanan regresyon testleri içerir; Python veya checker profilin Markdown/Git kullanımının ön koşulu değildir. Root CI, symlink içermeyen kaynak kontrolünden sonra Heavy, Medium ve Light için regresyon suite'ini ve normal/strict checker komutlarını trusted push ve aynı-repository PR'larında çalıştırır. Fork PR'ları profil işini atlar. Ayrı standalone profile workflow'u yapılandırılmamıştır. Ayrıntılar [script rehberindedir](scripts/README.md).

## İsteğe bağlı Context Sync

Bağlam senkronizasyonu profilin zorunlu parçası değildir. Kurulum seçilirse kalıcı projeye özel araçlar proje kökündeki `.context-sync/` içinde tutulur; bu klasör ürün Git deposu, paketler ve senkronizasyon kapsamı dışında bırakılır. Ortak kurulum, güvenlik ve işletim sistemi zamanlayıcı standardı için [Tornex Context Sync rehberine](https://github.com/FurkanTornado/tornex/blob/main/docs/CONTEXT_SYNC.md) bakın. Kurulum ve yayın ayrı kullanıcı yetkisi gerektirir.

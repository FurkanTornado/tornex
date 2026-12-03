# Lean v2.0 Heavy

Teknoloji bağımsız, Markdown tabanlı ajan yönetimi ve teknik hafıza iskeleti. Karmaşık, çok bileşenli ve yüksek izlenebilirlik gerektiren geliştirme süreçlerinde görev yetkisini, karar geçmişini, bağımsız incelemeyi ve doğrulama kanıtını korur.

| Profil | Kullanım | Durum |
|---|---|---|
| Lean v2.0 Heavy | Ayrıntılı araştırma, mühendislik, sözleşme ve mimari denetim | Bu paket |
| Lean v2.0 Medium | MVP ve standart yazılım geliştirme | Ayrı profil |
| Lean v2.0 Light | Küçük kapsamlı, hızlı işler | Gelecekte tasarlanacak |

Profil sürümü uygulamanın teknik mimari sürümünden bağımsızdır. Bu paket gerçek görev, teknik karar, onay, mimari veya ürün kaynak kodu içermez.

## Başlangıç

1. İskeleti yeni deponun köküne kopyalayın. Mevcut depoda dosyaları incelemeden üzerine yazmayın.
2. Ürün amacı, mevcut yetenekler, kapsam, teknoloji ve gerçek kurulum/test komutlarını README'de tanımlayın. İskelet tanıtımını gerektiğinde insan rehberine taşıyın.
3. İlk onaylı teknik mimariyi ve ADR kaydını oluşturun; [mimari kataloğunu](project_context/ARCHITECTURE.md) güncelleyin. Boş katalog yalnızca başlangıç planlaması içindir.
4. [İlk MVP planını](project_context/mvp_plans/m01_w01_mvp_plan.md) ve [faz planını](project_context/prompt_plans/m01_w01_prompt_plan.md) gerçek kapsam ve kabul ölçütleriyle doldurun.
5. [Çalışma rehberini](PROJECT_WORKFLOW.md) okuyun. Ajanların giriş noktası [AGENTS.md](AGENTS.md), bağlayıcı kuralları [AGENT_RULES.md](project_context/AGENT_RULES.md) dosyasıdır.
6. Planlama, uygulama, inceleme, raporlama ve kabul için açık görev ataması yapın. Git erişimi, test komutları, ortam ve CI ayarları uygulanacak depoda ayrıca belirlenir.
7. Belge değişikliklerinde `python3 scripts/check_all.py` çalıştırın. Uygulama aşamasında `--require-active`, entegrasyon öncesinde `--strict` ekleyin.

## Heavy profili

Ayrıntılı ve gerektiğinde ayrı araştırma, karar, uygulama, entegrasyon ve inceleme fazları; tam teknik raporlar; haftalık mimari uyumluluk ve kapanış denetimi. Tek yetkili kaynak, rol bazlı seçici bağlam yükleme, görev sonu bağımsız inceleme, faz bazlı PR/merge ve kontrollü paralel çalışma korunur. Ayrı prompt şablonu, otomatik görev atama veya dağıtık kilit sistemi gerekmez.

Bu profil standart kütüphane ile çalışan salt okunur mekanik belge doğrulayıcı ve bağımsız kullanılabilir CI içerir. Doğrulama yapısal kontrolleri raporlar; gerçek test, bağımsız teknik inceleme veya kullanıcı kabulünün yerine geçmez. Ayrıntılar [script rehberindedir](scripts/README.md).

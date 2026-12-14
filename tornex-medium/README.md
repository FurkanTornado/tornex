# Tornex Medium

Teknoloji bağımsız, Markdown tabanlı ajan yönetimi ve teknik hafıza iskeleti. Amaç: çalışan yazılımı hızlı teslim etmek; görev yetkisini, bağımsız incelemeyi ve kanıt zincirini kaybetmemek.

| Profil | Kullanım | Durum |
|---|---|---|
| Tornex Heavy | Karmaşık mühendislik, ayrıntılı araştırma ve denetim | Ayrıntılı geliştirme profili |
| Tornex Medium | MVP ve standart yazılım projeleri | Bu paket |
| Tornex Light | Küçük, odaklı işler | Kabul edilmiş bağımsız profil |

Profil sürümü ile uygulamanın mimari sürümü farklıdır. Bu paket bir uygulama mimarisi veya ürün kararı içermez.

## Başlangıç

1. Bu iskeleti yeni deponun köküne kopyalayın; mevcut depoda dosyaları incelemeden üzerine yazmayın.
2. Projenin kendi README'sinde amacı, MVP sınırı, teknoloji ve gerçek kurulum/test komutlarını tanımlayın. Bu iskelet tanıtımını gerektiğinde ayrı bir insan rehberine taşıyın.
3. İlk teknik mimariyi ve kullanıcı onayını ADR ile kaydedin; [mimari kataloğunu](project_context/ARCHITECTURE.md) güncelleyin. Başlangıçta aktif mimari yoktur; ürün kodlaması yetkilendirilmeden önce tek ACTIVE sürüm bulunmalıdır.
4. [İlk MVP planını](project_context/mvp_plans/m01_w01_mvp_plan.md) ve [faz planını](project_context/prompt_plans/m01_w01_prompt_plan.md) gerçek kapsamla doldurun. Boş satırlar örnek görev veya onay değildir.
5. [Çalışma rehberini](PROJECT_WORKFLOW.md) kullanın; ajanlar [AGENTS.md](AGENTS.md) üzerinden başlar.
6. Profilin Markdown/Git kullanımı Python veya checker gerektirmez. İsteğe bağlı ortak checker, seçilen profil kökü içindeki kayıtları denetler; komutları ve sınırları [script rehberinde](scripts/README.md) açıklanır.

Root GitHub Actions, symlink içermeyen kaynak kontrolünden sonra Heavy, Medium ve Light için fixture tabanlı regresyon suite'ini ve normal/strict checker komutlarını trusted push ve aynı-repository PR'larında çalıştırır; fork PR'ları profil işini atlar. Ayrı standalone profile workflow'u yapılandırılmamıştır. Ürün testleri, branch protection ve merge yetkisi her projede ayrıca belirlenir.

## Kapsam

- Görev bazlı bağımsız teknik inceleme, faz bazlı PR/merge ve kontrollü paralel çalışma korunur.
- Fazlar anlamlı iş paketlerine ayrılır. Raporlama L1/L2/L3 seviyelerinde yapılır.
- Mimari incelemeler değişiklik odaklıdır. İndeks başlangıçta tek dosyadır; büyürse yönlendirmeler korunarak bölünebilir.
- Ayrı prompt şablonları, otomatik görev atama, vektör hafızası veya dağıtık kilit sistemi yoktur.

Mekanik doğrulayıcı anlamsal doğruluğu, kaynak kodun davranışını veya kullanıcı onayının gerçekliğini kanıtlamaz. Ayrıntılar [script rehberinde](scripts/README.md).

## İsteğe bağlı Context Sync

Bağlam senkronizasyonu profilin zorunlu parçası değildir. Kurulum seçilirse kalıcı projeye özel araçlar proje kökündeki `.context-sync/` içinde tutulur; bu klasör ürün Git deposu, paketler ve senkronizasyon kapsamı dışında bırakılır. Ortak kurulum, güvenlik ve işletim sistemi zamanlayıcı standardı için [Tornex Context Sync rehberine](https://github.com/FurkanTornado/tornex/blob/main/docs/CONTEXT_SYNC.md) bakın. Kurulum ve yayın ayrı kullanıcı yetkisi gerektirir.

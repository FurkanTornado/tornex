# Tornex Medium

Teknoloji bağımsız, Markdown tabanlı ajan yönetimi ve teknik hafıza iskeleti. Amaç: çalışan yazılımı hızlı teslim etmek; görev yetkisini, bağımsız incelemeyi ve kanıt zincirini kaybetmemek.

| Profil | Kullanım | Durum |
|---|---|---|
| Tornex Heavy | Karmaşık mühendislik, ayrıntılı araştırma ve denetim | Ayrıntılı geliştirme profili |
| Tornex Medium | MVP ve standart yazılım projeleri | Bu paket |
| Tornex Light | Küçük, odaklı işler | Ayrı profil var; bağımsız inceleme/kabul bekliyor |

Profil sürümü ile uygulamanın mimari sürümü farklıdır. Bu paket bir uygulama mimarisi veya ürün kararı içermez.

## Başlangıç

1. Bu iskeleti yeni deponun köküne kopyalayın; mevcut depoda dosyaları incelemeden üzerine yazmayın.
2. Projenin kendi README'sinde amacı, MVP sınırı, teknoloji ve gerçek kurulum/test komutlarını tanımlayın. Bu iskelet tanıtımını gerektiğinde ayrı bir insan rehberine taşıyın.
3. İlk teknik mimariyi ve kullanıcı onayını ADR ile kaydedin; [mimari kataloğunu](project_context/ARCHITECTURE.md) güncelleyin. Başlangıçta aktif mimari yoktur; ürün kodlaması yetkilendirilmeden önce tek ACTIVE sürüm bulunmalıdır.
4. [İlk MVP planını](project_context/mvp_plans/m01_w01_mvp_plan.md) ve [faz planını](project_context/prompt_plans/m01_w01_prompt_plan.md) gerçek kapsamla doldurun. Boş satırlar örnek görev veya onay değildir.
5. [Çalışma rehberini](PROJECT_WORKFLOW.md) kullanın; ajanlar [AGENTS.md](AGENTS.md) üzerinden başlar.
6. **B016 geçici güvenlik kısıtı:** Checker profil kökü dışındaki Markdown'ı symlink üzerinden okuyabilir. B016 giderilip bağımsız incelenene kadar `scripts/check_all.py` komutlarını güvenilmeyen proje verilerinde veya symlink içeren/doğrulanmamış çalışma alanlarında çalıştırmayın. Gerekli kontrolleri doğrudan dosya ve Git incelemesiyle yapın. Profilin Markdown/Git kullanımı Python veya checker gerektirmez.

Root GitHub Actions, B016 açıkken checker'ı çalıştırmaz. Checker kullanan regresyon suite'ini yalnız trusted, symlink-free Tornex monorepo kaynağında çalıştırın; testler profil girdilerini geçici fixture'lara kopyalar. Trusted push ve aynı repository PR'larında önce symlink içermeyen Heavy/Medium kaynak ağaçlarını doğrular, ardından fixture regresyonlarını yürütür; fork PR'ları bu testleri atlar. Suite'i kopyalanmış standalone projede çalıştırmayın; checker o projenin Markdown'ını tarayabilir. Standalone workflow geçici olarak kaldırılmıştır. B016 düzeltmesi ve bağımsız onayından sonra root/standalone checker CI çağrıları yetkili düzeltme fazında yeniden etkinleştirilmelidir. Ürün testleri, branch protection ve merge yetkisi her projede ayrıca belirlenir.

## Kapsam

- Görev bazlı bağımsız teknik inceleme, faz bazlı PR/merge ve kontrollü paralel çalışma korunur.
- Fazlar anlamlı iş paketlerine ayrılır. Raporlama L1/L2/L3 seviyelerinde yapılır.
- Mimari incelemeler değişiklik odaklıdır. İndeks başlangıçta tek dosyadır; büyürse yönlendirmeler korunarak bölünebilir.
- Ayrı prompt şablonları, otomatik görev atama, vektör hafızası veya dağıtık kilit sistemi yoktur.

Mekanik doğrulayıcı anlamsal doğruluğu, kaynak kodun davranışını veya kullanıcı onayının gerçekliğini kanıtlamaz. Ayrıntılar [script rehberinde](scripts/README.md).

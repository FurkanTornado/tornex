# Lean v2.0 Medium

Teknoloji bağımsız, Markdown tabanlı ajan yönetimi ve teknik hafıza iskeleti. Amaç: çalışan yazılımı hızlı teslim etmek; görev yetkisini, bağımsız incelemeyi ve kanıt zincirini kaybetmemek.

| Profil | Kullanım | Durum |
|---|---|---|
| Lean v2.0 Heavy | Karmaşık mühendislik, ayrıntılı araştırma ve denetim | Ayrıntılı geliştirme profili |
| Lean v2.0 Medium | MVP ve standart yazılım projeleri | Bu paket |
| Lean v2.0 Light | Çok hızlı, küçük kapsamlı işler | Gelecekte tasarlanacak |

Profil sürümü ile uygulamanın mimari sürümü farklıdır. Bu paket bir uygulama mimarisi veya ürün kararı içermez.

## Başlangıç

1. Bu iskeleti yeni deponun köküne kopyalayın; mevcut depoda dosyaları incelemeden üzerine yazmayın.
2. Projenin kendi README'sinde amacı, MVP sınırı, teknoloji ve gerçek kurulum/test komutlarını tanımlayın. Bu iskelet tanıtımını gerektiğinde ayrı bir insan rehberine taşıyın.
3. İlk teknik mimariyi ve kullanıcı onayını ADR ile kaydedin; [mimari kataloğunu](project_context/ARCHITECTURE.md) güncelleyin. Başlangıçta aktif mimari yoktur; ürün kodlaması yetkilendirilmeden önce tek ACTIVE sürüm bulunmalıdır.
4. [İlk MVP planını](project_context/mvp_plans/m01_w01_mvp_plan.md) ve [faz planını](project_context/prompt_plans/m01_w01_prompt_plan.md) gerçek kapsamla doldurun. Boş satırlar örnek görev veya onay değildir.
5. [Çalışma rehberini](PROJECT_WORKFLOW.md) kullanın; ajanlar [AGENTS.md](AGENTS.md) üzerinden başlar.
6. Python 3.10+ ile `python3 scripts/check_all.py`, ürün geliştirmeye geçerken `--require-active`, entegrasyon öncesinde `--strict` ve `python3 -m unittest discover -s scripts -p 'test_*.py'` çalıştırın. Windows'ta gerekirse `py -3` kullanın.

GitHub Actions, push ve PR sırasında strict mekanik kontrolleri ve regresyon testlerini çalıştırır. WARNING görünürdür fakat tek başına işi başarısız kılmaz. Ürün testleri, branch protection, Git erişimi ve birleştirme yetkisi her projede ayrıca belirlenir. İş akışı otomatik merge yapmaz.

## Kapsam

- Görev bazlı bağımsız teknik inceleme, faz bazlı PR/merge ve kontrollü paralel çalışma korunur.
- Fazlar anlamlı iş paketlerine ayrılır. Raporlama L1/L2/L3 seviyelerinde yapılır.
- Mimari incelemeler değişiklik odaklıdır. İndeks başlangıçta tek dosyadır; büyürse yönlendirmeler korunarak bölünebilir.
- Ayrı prompt şablonları, otomatik görev atama, vektör hafızası veya dağıtık kilit sistemi yoktur.

Mekanik doğrulayıcı anlamsal doğruluğu, kaynak kodun davranışını veya kullanıcı onayının gerçekliğini kanıtlamaz. Ayrıntılar [script rehberinde](scripts/README.md).

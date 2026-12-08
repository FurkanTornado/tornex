# Tornex Medium — İnsanlar için çalışma rehberi

Bağlayıcı ajan kuralları [AGENT_RULES.md](project_context/AGENT_RULES.md) içindedir. Bu rehber ayrı yetki kaynağı değildir.

## Yapı

```text
AGENTS.md
README.md
PROJECT_WORKFLOW.md
project_context/
  AGENT_RULES.md
  ARCHITECTURE.md
  architecture/archive/
  adr/INDEX.md
  mvp_plans/
  prompt_plans/
  post_mvp_plans/
  reports/INDEX.md
  images/INDEX.md
scripts/
.github/workflows/
```

Ürün kaynak dizinleri seçilen teknolojiye göre eklenir. Araştırma, referans ve kanıt dosyaları ihtiyaç halinde açılır; zorunlu boş klasörler üretilmez. Ayrı prompt şablonu/arşivi zorunlu değildir.

## İş akışı

1. Kullanıcı ve planlama ajanı haftalık MVP kapsamını, görevleri, kabul ölçütlerini ve bağımlılıkları belirler. Fazları karar, doğrulama veya bağımlılık sınırlarına göre ayırır.
2. Haftalık Architecture Compatibility Review, aktif mimari ve değişen gereksinimleri kontrol eder. Engeller yalnızca etkilenen işi durdurur.
3. Kullanıcı açık görev/faz promptu verir. İşçi ajan ilgili kanıt ve kodu yükler, atanmış işi yapar, test ve raporlarını günceller.
4. Yetki verilmişse faz için commit/push/PR oluşturulur. Bağımlı ajanlar gerekli çıktı merge edildikten ve güncel commit doğrulandıktan sonra başlar. Bağımsız işler doğrulanmış sınırlarla paralel ilerleyebilir.
5. Her görevin sonunda bağımsız teknik inceleme zorunludur. Düzeltmeler yeni fazlarda yürütülür ve yeniden incelenir. Nihai kabul MVP planına gerçek kullanıcı/ekip kararı ile kaydedilir.
6. Hafta sonu Architecture Audit, değişiklikler, etkilenen mimari sınırlar ve açık konuları inceler. Otomatik olarak yeni sürüm veya sonraki hafta oluşturmaz.

Kimliklerin, durumların, rapor seviyelerinin ve bilgi sahipliğinin tanımı merkezi ajan kurallarındadır. [Rapor indeksi](project_context/reports/INDEX.md) teknik kanıtı buldurur; durum tablosu değildir.

## Medium ile Heavy arasındaki fark

Medium, Heavy'nin tek yetkili kaynak ve inceleme kapılarını korur. Daha geniş ama yönetilebilir fazlar, orantılı raporlar, mekanik doğrulama ve değişiklik odaklı mimari inceleme ile tekrarı azaltır. Görev bazlı inceleme ve mevcut faz bazlı Git akışı değiştirilmez. Light ayrı ve daha kısa bir profil olarak geliştirilmiştir; bağımsız inceleme ve ürün kabulü beklenir.

## Mekanik belge doğrulama

**B016 geçici güvenlik kısıtı:** Checker profil kökü dışındaki Markdown'ı symlink üzerinden okuyabilir. B016 giderilip bağımsız doğrulanana kadar `scripts/check_all.py` komutlarını güvenilmeyen veya symlink içeren/doğrulanmamış çalışma alanlarında çalıştırmayın. Gerekli doğrulamayı doğrudan dosya ve Git incelemesiyle yapın. Root CI checker çalıştırmaz; trusted push/aynı-repository PR'da symlink-free Heavy/Medium kaynak kontrolünden sonra fixture testleri çalıştırır, fork PR'ı atlar. Standalone workflow'lar kullanıcı proje Markdown'ını testlerin checker ile tarama riski nedeniyle geçici olarak kaldırılmıştır. B016 fix ve bağımsız onayından sonra root/standalone checker CI yetkili düzeltme fazında geri yüklenmelidir. Komutun sınırları [script rehberinde](scripts/README.md) açıklanır.

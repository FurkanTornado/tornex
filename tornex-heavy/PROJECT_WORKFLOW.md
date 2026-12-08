# Tornex Heavy — İnsanlar için çalışma rehberi

Bu belge insanlara yönelik açıklamadır. Bağlayıcı ajan kuralları [AGENT_RULES.md](project_context/AGENT_RULES.md) içindedir; ürün amacı ve kurulum README'de bulunur.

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
  README.md
  check_all.py
  test_check_all.py
.github/workflows/
```

Ürün kaynak dizinleri seçilen teknolojiye göre eklenir. Araştırma, referans ve kanıt dosyaları ihtiyaç halinde açılır. Ayrı prompt arşivi zorunlu değildir; kullanıcı tanımlamadan açılmaz.

## Bilgi sahipliği

Her bilgi türünün tek yetkili kaynağı vardır. MVP planı haftalık kapsamı ve görev kabulünü; prompt planı faz gerçekleşmesini; raporlar teknik kanıtı; rapor indeksi kanıta erişimi; mimari kataloğu aktif sürümü; ADR karar gerekçesi ve onayı; görsel indeksi tasarım sürümü ve onayını tutar. Operasyonel yetki yalnızca açık kullanıcı promptundan gelir. Tam liste merkezi kurallardadır.

## İş akışı

1. Ekip haftalık MVP kapsamını, kapsam dışı işleri, görev kimliklerini ve kabul ölçütlerini belirler. Prompt planı fazları, bağımlılıkları, sıra ve kanıt referanslarını tanımlar. Karar, araştırma, uygulama, entegrasyon ve inceleme sınırlarını ihtiyaç oldukça ayrı tutun.
2. Architecture Compatibility Review haftalık gereksinimleri, aktif mimariyi, teknik sınırları, sözleşmeleri, etkilenen bileşenleri, mevcut kararları ve engelleri değerlendirir. Gerekli karar/onay gelmeden etkilenen üretim işi başlamaz.
3. Kullanıcı/şef açık yetki ile belirli bir faz promptu hazırlar. Uygulama ajanı merkezi kuralları ve ilgili rapor, kod ve testleri inceler; planların tamamını varsayılan olarak okumaz.
4. Ajan yalnızca atanan işi uygular, etki analizi ve uygun kontrolleri yürütür. İlgili rapora ayrıntılı kanıt ekler, indeksi ve kendi faz kaydını günceller.
5. Yetkili faz commit/push/PR işlemi tamamlanır. Birleştirme öncesi güncel taban, kapsam, çakışma ve test durumu kontrol edilir. Bağımlı faz gereken çıktı merge edildikten ve yeni taban doğrulandıktan sonra başlar. Bağımsız işler doğrulanmış dosya/sözleşme sınırlarıyla paralel ilerleyebilir.
6. Her görev sonunda ayrı bağımsız teknik inceleme yapılır. İnceleme gerçek kod, diff, çağıranlar, tüketiciler, kabul ölçütleri ve test kanıtını inceler. Bulgular ayrı fix fazıyla düzeltilir; yeniden inceleme ve kullanıcı kabulü ayrıdır.
7. Hafta sonu Architecture Audit gerçek uygulama ve planlanan mimariyi, sözleşme/bağımlılık sınırlarını, güvenlik, veri bütünlüğü, test kanıtları ve kayıt tutarlılığını değerlendirir. Açık kapılar ve öneriler kaydedilir. Otomatik mimari sürümü artışı veya sonraki hafta başlangıcı yapılmaz.

## Kimlik ve raporlar

Kalıcı görev ve faz kimlikleri, rapor/bölüm kimlikleri ve ADR biçimleri merkezi kurallardadır. Sıra ile kimlik ayrıdır; görev taşınırsa kimliği değişmez. Raporlar gerçek değişiklikleri ve teknik kanıtı ayrıntılı kaydeder. Aynı teknik konuya ilişkin sonraki işler mevcut rapora yeni bölümler olarak eklenir. Geçmiş başarısızlıklar korunur; düzeltme ve yeniden inceleme yeni kayıtlarla izlenir. Rapor indeksi ikinci bir durum tablosu değildir.

## Mimari ve tasarım

Yalnızca katalogdaki tek ACTIVE teknik mimari bağlayıcıdır. Değişiklik için gerçek onay, ADR ve sürüm geçişi gerekir. Önceki sürüm içeriği değiştirilmeden arşivlenir. Onaylı tasarım dosyaları da sürümlenir; görsel tasarım davranış sözleşmesi veya test kanıtı değildir.

## Medium ile farkı

Heavy ayrıntılı faz ve teknik kanıt yapısını ve kapsamlı haftalık mimari değerlendirmeyi esas alır. Medium aynı yetki ve kabul kapılarıyla daha geniş iş paketleri, L1/L2/L3 raporlama ve değişiklik odaklı mimari denetim sunar. Standart mekanik doğrulama, görev bazlı bağımsız inceleme ve faz bazlı Git iş akışı iki profilde ortaktır. Light ayrı ve daha kısa bir profil olarak geliştirilmiştir; bağımsız inceleme ve ürün kabulü beklenir.

## Mekanik belge doğrulama

**B016 geçici güvenlik kısıtı:** Checker profil kökü dışındaki Markdown'ı symlink üzerinden okuyabilir. B016 giderilip bağımsız doğrulanana kadar `scripts/check_all.py` komutlarını güvenilmeyen veya symlink içeren/doğrulanmamış çalışma alanlarında çalıştırmayın. Gerekli doğrulamayı doğrudan dosya ve Git incelemesiyle yapın. Root CI checker çalıştırmaz; trusted push/aynı-repository PR'da symlink-free Heavy/Medium kaynak kontrolünden sonra fixture testleri çalıştırır, fork PR'ı atlar. Standalone workflow'lar kullanıcı proje Markdown'ını testlerin checker ile tarama riski nedeniyle geçici olarak kaldırılmıştır. B016 fix ve bağımsız onayından sonra root/standalone checker CI yetkili düzeltme fazında geri yüklenmelidir. Komutun sınırları [scripts/README.md](scripts/README.md) içindedir.

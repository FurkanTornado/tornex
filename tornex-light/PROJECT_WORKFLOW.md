# Tornex Light — Çalışma rehberi

Bağlayıcı kurallar [project_context/AGENT_RULES.md](project_context/AGENT_RULES.md) içindedir. Bu rehber yetki kaynağı değildir.

## Kısa iş akışı

1. Kullanıcı görev ve kapsamı, kabul ölçütlerini ve durdurma koşulunu belirler. İzin yalnız promptta verilen iş içindir.
2. Ajan `AGENTS.md`, merkezi kurallar, ürün README'si ve ilgili iş akışını okur; rapor indeksinden ilgili tarihsel kanıtı bulur. Gerçek kodu, testleri, görev/faz planını, aktif mimariyi ve etkilenen ADR'leri dar kapsamda inceleyin.
3. Planı ve gerekirse Architecture Compatibility Review kaydını oluşturun. Bir aktif mimari yoksa veya değişiklik onaylı mimariyle çelişiyorsa etkilenen ürün işini durdurun; kullanıcı kararı/ADR gelmeden yeni sözleşme varsaymayın.
4. Yalnız atanmış kapsamı uygulayın. Geçici fixture ve proje testleri kullanın; gerçek proje veya kaynak şablonunu deney için değiştirmeyin. Gerçek komut, ortam ve sonucu rapora yazın.
5. Uygulayıcıdan farklı kişi diff'i, gerçek davranışı, çağıranları, kabul kanıtını ve açık bulguları inceler. FIX_REQUIRED varsa ayrı düzeltme ve yeniden inceleme gerekir.
6. Commit, push, PR ve merge yalnız promptta açıkça yetkilendirildiyse yapılır. Güncel taban, baş, diff, çakışma ve gerekli kontrolleri merge öncesi doğrulayın.
7. Kullanıcı/ekip kabulünü teknik incelemeden ayrı kaydedin. Kabul edilmemiş işi veya sonraki fazı tamamlanmış gibi göstermeyin.

## İlk kullanım

- Kapsamı, gerçek repository kurulumunu ve mevcut testleri README'de belirtin.
- MVP planında görev kapsamı, ölçülebilir kabul ölçütleri ve haftalık mimari inceleme sonucunu tutun. Prompt planında yalnız faz, bağımlılık, durum ve kanıt bağlantılarını tutun.
- Mimari kataloğunda yalnız mevcut onaylı sürümleri gösterin. Henüz karar yoksa katalog boş kalabilir; ürün kodu için bir ACTIVE mimari gerekir.
- Raporlarda yalnız doğrulanmış teknik kanıtı yazın. Rapor indeksi kanıta erişim sağlar; görev durumunun ikinci kaynağı değildir.

## Devir özeti

Devirde görev/faz kimliği ve durumu, son doğrulanmış base/head SHA, değişen yollar, gerçek kontroller, açık bulgular ve sonraki yetkili adım belirtilir. Kimliği veya kullanıcı kararını yeniden üretmeyin.

# Tornex Light — Merkezi ajan kuralları

## Yetki ve kimlik

- Yalnız kullanıcının açık promptuyla verilen görev/fazı yürütün. Plan, soru, önceki kabul veya başka ajanın işi ek yetki vermez. Belirsiz kapsamı etkileyen işi durdurun; kullanıcı dosyalarını koruyun.
- Kullanıcı/ekip planı ve promptu; gerçek izin, kabul ölçütü ve durdurma koşulunu tanımlar. Sonraki faz, kapsam değişikliği, mimari karar, kabul, commit/push/PR/merge ayrı ve açıkça yetkilendirilmiş olmalıdır.
- Kalıcı kimlikler `MNN-WNN`, `MNN-WNN-GNN`, `MNN-WNN-GNN-PNN`, `MNN-WNN-RPT-NNN/SNN` ve `ADR-NNN` biçimindedir. Atanmış kimliği koruyun; uydurmayın veya yeniden kullanmayın. `PLANNED`, `IN_PROGRESS`, `COMPLETED`, `BLOCKED` ve `FIX_REQUIRED` anlamlarını değiştirmeyin. Tarihsel bulguyu silmeyin; düzeltmeyi ayrı kanıtla bağlayın.
- Yalnız atandığınız fazın durumunu ve kanıt bağlantısını güncelleyin. Görev kapsamını, bağımlılığını, sırasını veya görev kabulini değiştirmeyin.

## Tek yetkili kaynaklar

| Bilgi | Kaynak |
|---|---|
| Proje amacı ve kurulum | [README.md](../README.md) |
| İnsan iş akışı | [PROJECT_WORKFLOW.md](../PROJECT_WORKFLOW.md) |
| Oturum yetkisi | Kullanıcının promptu |
| Aktif mimari | [ARCHITECTURE.md](ARCHITECTURE.md) ve tek ACTIVE mimari belgesi |
| Karar gerekçesi/onayı | [ADR indeksi](adr/INDEX.md) ve ilgili ADR |
| Görev kapsamı/kabulü | İlgili MVP planı |
| Faz/sıra/kanıt | İlgili prompt planı |
| Gerçek davranış | Kaynak kod ve proje testleri |
| Teknik değişiklik ve doğrulama | Rapor bölümü |
| Kanıta erişim/etkiler | [Rapor indeksi](reports/INDEX.md) |
| Onaylı görsel | [Görsel indeksi](images/INDEX.md) ve işaret edilen dosya |

İlgili rapor bölümünü, kodu, tüketicileri ve testleri arayın; görev planının tamamını varsayılan olarak yüklemeyin. Kayda rastlanmaması, etkisizlik kanıtı değildir.

## Mimari ve iş yürütme

- Kodlamadan önce katalogdaki tek ACTIVE mimariyi çözün ve haftalık Architecture Compatibility Review kapsamının görevi karşıladığını kontrol edin. İlk kurulumda katalog boş olabilir; ürün kodundan önce gerçek onayla mimari/ADR kapısı kurulmalıdır.
- Mimari değişikliği kullanıcı kararı ve ADR gerektirir. Tek yetkili kaydı güncelleyin; tarihsel kararı sessizce değiştirmeyin.
- Anlamlı işleri görev ve faz olarak ayırın. Faz bağımlılığı, gözlenebilir çıktıyla kapanır. FIX_REQUIRED bulgusu ayrı düzeltme ve uygulayıcıdan farklı yeniden inceleme gerektirir.
- Geçici, bağımsız fixture kullanın. Kaynak şablonunu veya kullanıcının gerçek projesini test için değiştirmeyin. Kullanıcıya ait plan, rapor, ADR ve gizli veriyi ürüne kopyalamayın.

## Rapor, inceleme ve kabul

Rapor bölümünde görev/faz ve `RPT/SNN` kimliği, tarih, seviye, kapsam, değişen yollar/semboller, etki, kabul ölçütü başına kanıt, test komutu/ortam/sonuç, açık bulgu ve sonuç bulunur. Uygulanmayan alanın nedenini belirtin. İlgili rapor bölümünü indekse bağlayın.

Her görev sonunda farklı kişi gerçek diff'i, davranışı, tüketicileri, testleri ve ölçütleri bağımsız inceler. Uygulama raporu review yerine geçmez. Teknik inceleme, kullanıcı/ekip kabulü ve ürünün aktif kullanıma alınması farklı kararlardır.

Görev kabulini yalnız gerçek kullanıcı/ekip kararıyla MVP planına yazın; teknik review bunu vermez. Bu şablon ve örnekler kabul kaydı değildir.

## Güvenli doğrulama ve Git

- Bu profil Markdown/Git ile çalışır; Python/checker/servis zorunlu değildir. İsteğe bağlı `scripts/check_light.py` standart kütüphaneyi kullanır, ağ erişmez, dosya yazmaz ve `.git/` ile `.tornex-dev/` dizinlerini taramaz. Taradığı kökteki symlink'leri içerik okumadan önce reddeder; içerik erişimini kök dizin tanıtıcısına göreli ve symlink takip etmeyen açılışlarla sınırlar. Güvenilmeyen veya symlink içeren çalışma alanında çalıştırmayın.
- Çalıştırılmayan test, build veya kontrol PASS değildir. Çalışma alanındaki her symlink'i ve güven sınırını kontrol etmeden checker kullanan Heavy/Medium testlerini başlatmayın.
- Commit, push, PR ve merge yalnız açık yetki ile; başlamadan repo, base ve çalışma ağacını doğrulayın. PR öncesi güncel base/head/diff, gerekli GitHub kontrolleri ve çakışmaları kontrol edin. Bağımlı faz güncel çıktı merge edilmeden başlamaz.
- `.tornex-dev/` proje/repo içinde yerelse yerel bellek olarak Git dışı tutulur. Bu profildeki boş şablonlar gerçek plan veya onay sayılmaz.

## Prompt hazırlama

Prompt hazırlama görevi açıkça atanmışsa (planlama içinde prompt hazırlama ayrıca istenmişse dahil), [PROMPT_RULES.md](../PROMPT_RULES.md) rehberini okuyun. Bu rehber normal uygulama, inceleme veya araştırma görevlerinin başlangıç okuma setine eklenmez.

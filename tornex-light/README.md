# Tornex Light

Markdown ve Git ile çalışan, düşük başlangıç yüküne sahip ajan geliştirme profili. Ajan runtime'ı veya proje kodu değildir.

> **Durum:** Tornex Light, ürün kabulü tamamlanmış bağımsız bir profildir. Kurulum mevcut proje kurallarını veya teknik hafızayı kendiliğinden değiştirmez.

## Kurulum

1. Bu klasörün içeriğini yeni veya mevcut proje repository'sine kopyalayın. Mevcut dosyaları incelemeden üzerine yazmayın.
2. Proje README'sini, gerçek kapsamı ve kurulum/test komutlarını anlatacak şekilde düzenleyin.
3. [MVP planı](project_context/mvp_plans/mvp_plan_template.md) ve [prompt planı](project_context/prompt_plans/prompt_plan_template.md) içindeki örnek alanları gerçek görev/kimliklerle doldurun. Boş şablon görev veya yetki değildir.
4. Ürün kodundan önce tek ACTIVE mimariyi ve gerekiyorsa kullanıcı onaylı ADR'yi kaydedin.
5. [İş akışını](PROJECT_WORKFLOW.md) ve görev promptunun sınırlarını izleyin.

Light'ın normal Markdown/Git akışı Python, checker, servis, veritabanı, model, ağ erişimi veya üçüncü taraf paket gerektirmez. İsteğe bağlı standart kütüphane checker'ı [scripts/](scripts/README.md) altındadır ve Light'ın gerekli iş akışının parçası değildir. Checker dosyaları değiştirmez; yalnız güvenilir, symlink içermeyen bir çalışma alanında çalıştırılmalı ve seçilen tarama kökünün dışındaki içeriğe erişmemelidir.

## İçerik

- `AGENTS.md` ve `project_context/AGENT_RULES.md`: ajan girişi ve bağlayıcı süreç sınırları.
- `PROJECT_WORKFLOW.md`: kurulumdan inceleme ve kabule kadar insan/ajan akışı.
- `scripts/`: Markdown/Git akışından bağımsız, isteğe bağlı checker ve sentetik testleri.
- `project_context/`: başlangıç mimari kataloğu, ADR indeksi, asgari MVP/prompt planı, rapor indeksi ve rapor şablonu.

Şablonlar başlangıç iskeletidir. Projeye ait görev, mimari, ADR, rapor veya kullanıcı kararı içermez. Lisans seçilmeden dağıtım lisansı varsaymayın.

## İsteğe bağlı Context Sync

Bağlam senkronizasyonu profilin zorunlu parçası değildir. Kurulum seçilirse kalıcı projeye özel araçlar proje kökündeki `.context-sync/` içinde tutulur; bu klasör ürün Git deposu, paketler ve senkronizasyon kapsamı dışında bırakılır. Ortak kurulum, güvenlik ve işletim sistemi zamanlayıcı standardı için [Tornex Context Sync rehberine](https://github.com/FurkanTornado/tornex/blob/main/docs/CONTEXT_SYNC.md) bakın. Kurulum ve yayın ayrı kullanıcı yetkisi gerektirir.

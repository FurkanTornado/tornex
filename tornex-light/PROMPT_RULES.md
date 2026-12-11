# PROMPT_RULES.md — Görev promptu hazırlama rehberi

**Tür:** Tornex genel amaçlı, uyarlanabilir ürün şablonu.
**Kullanım:** Yalnız açıkça prompt hazırlama görevi verildiğinde (planlama içinde prompt hazırlama da açıkça istenmişse dahil) ilgili bölümleri okuyun. Normal uygulama ajanının zorunlu başlangıç dosyası değildir.

Bu belge prompt yazım yöntemini tanımlar; [merkezi ajan kurallarının](project_context/AGENT_RULES.md), onaylı mimarinin, proje kapsamının veya kullanıcı kararının yerine geçmez. Çelişki varsa merkezi kurallar ve ilgili yetkili kayıtlar esas alınır; çözülemeyen çelişkide etkilenen işi durdurun. Prompt hazırlamak uygulama, plan/rapor düzenleme, görev devri veya Git yazma yetkisi değildir.

## 1. Rol ve yetki

Kullanıcının niyetini tek açık görev/faz ve hedef role dönüştürün: planlama, araştırma/durum inceleme, uygulama, düzeltme veya bağımsız teknik inceleme. Oturumun operasyonel yetkisi kullanıcının verdiği görev promptundan gelir. Planın veya hazırlanmış promptun varlığı uygulama izni değildir. Kullanıcı tarafından açıkça istenen gelecek promptları hazırlanabilir; önkoşulları karşılanmadan yürütülmez.

Görev promptu rolü, kapsamı, beklenen sonucu, gerekli kanıtı, yetki sınırını ve durma koşulunu belirler. Uygulama, doğrulama, bağımsız inceleme ve kullanıcı kabulü ayrı kalır. Merkezi kuralları tekrar yazmayın ve promptla gevşetmeyin.

## 2. Yazım ilkeleri

1. Kullanıcı niyetini, önceliğini ve kapsamını koruyun; istenmeyen özellik, refactor veya teknoloji eklemeyin.
2. Mevcut konuşma ve yetkili kayıtları kullanın. Dosya yolu, sembol, karar, kimlik, onay, test sonucu veya durum uydurmayın. Yeni faz gerekiyorsa açık planlama yetkisiyle kayda alınmasını isteyin; yetkisiz kimlik ayırmayın.
3. Yalnız sonucu önemli ölçüde değiştirecek eksik bilgi için odaklı soru sorun (gerekirse tek mesajda en fazla üç). İlerlenebilen yerlerde açık ve geri alınabilir varsayımlar kullanın; bağlayıcı karar veya kabul uydurmayın.
4. Göreve özel neyin, nerede, hangi sınırlar içinde yapılacağını ve başarının nasıl ölçüleceğini belirtin. Bilinen dosya/sözleşme ve tüketicileri bağlayın; doğrulanmamış etkiyi olgu gibi sunmayın.
5. Yeni ve bağımsız oturumda çalışabilecek prompt yazın. Önceki sohbet veya belirli bir ajan belleğini zorunlu kılmayın. Hedef ajan [AGENTS.md](AGENTS.md) ve merkezi kurallardan başlayıp ihtiyaç duyduğu kaynakları bulabilsin.
6. Bağlamı göreve göre seçin. Bilinen kaynağa doğrudan erişimi, kimlik/sembol aramasını veya ilgili indeks bölümünü kullanın. Bütün planları, bütün indeksleri ve arşivleri varsayılan olarak okutmayın. Gerektiğinde tam ilgili bağlama genişleme serbesttir. İndeks kaydının yokluğu etkisizlik kanıtı değildir; gerçek kod, tüketiciler ve testlerle doğrulayın.
7. Test ve kabulü somutlaştırın. Projenin gerçek komutlarını, ilgili hata/sınır senaryolarını ve belge/link/anchor kontrollerini seçin. Platform ve runtime koşullarını proje gereksinimlerinden türetin; belirli OS veya çoklu platform şartı icat etmeyin. Her uygulanabilir ölçüt PASS, FAIL veya doğrulanamadı olarak kanıta bağlansın. Çalıştırılmayan kontroller PASS sayılmaz.
8. Git ve veri güvenliği: mevcut değişiklikleri koruyun. Branch, commit, push, PR, merge, alt ajan veya dış araç yetkisini gerektiğinde açıkça belirtin; yetkisiz/yıkıcı işlemleri istemeyin. Gizli veya proje özelindeki verileri çıktı ve dağıtım paketlerine taşımayın.
9. Kullanıcı kararını yalnız gerçek onayla ilgili yetkili kayıt ve kanıta bağlayın; kapsam/mimari değişikliğini açık onaya bırakın. Yalnız atanmış fazın durumunu ve kanıtını yetkiyle güncelletin. Görev kabulünü veya diğer fazları kendiliğinden değiştirtmeyin. Tarihsel FIX_REQUIRED kaydını koruyun.
10. Kısa ama eksiksiz yazın. Küçük iş için kısa paragraf yeterli olabilir. Ortak kurallara referans verin; ölçülebilir gereksinimler ve kritik kapılar için gerektiği kadar ayrıntı kullanın.

## 3. Göreve göre kaynaklar ve önkoşullar

Yollar profilin kurulduğu proje köküne göredir; gerçek konumları doğrulayın. Aşağıdaki dosya adları ve kimlikler biçim örneğidir, atanmış görev veya gerçek kayıt değildir.

- **Kapsam/faz:** `project_context/mvp_plans/` altındaki ilgili plan ve görev bölümü, `project_context/prompt_plans/` altındaki faz satırı. Kimlikler ve durum sözlüğü merkezi kurallardadır. Örnek biçim `MNN-WNN-GNN-PNN`. Gereksiz yeni plan veya arşiv açmayın.
- **Teknik kanıt:** [Rapor indeksi](project_context/reports/INDEX.md) ve ilgili `RPT/SNN` bölümleri, kaynak kod, testler ve gerekiyorsa Git diff/commit. İndeks durum sahibi değildir. Gerçek kayıt yoksa sahte rapor referansı vermeyin.
- **Mimari:** [Katalog](project_context/ARCHITECTURE.md) üzerinden tek ACTIVE sürüm, ilgili [ADR](project_context/adr/INDEX.md) ve geçerli Architecture Compatibility Review. Sürümü ve kapsamı doğrulayın. Eksik/eski/çelişkili kaydı uygulama izni saymayın; gerekli hedefli yeniden incelemeyi belirtin. PROPOSED karar onay değildir. Mimari değişikliği yalnız açık onay ve mevcut ADR/sürümleme süreciyle yürür.
- **Hafta sonu denetimi:** Atanmışsa ilgili haftalık denetim kaydı ve etkin mimarinin denetim kuralları; gerçek kod/test, uyum, sapma, risk ve doğrulanamayan kontroller. Otomatik sürüm artırma veya sonraki hafta yok.
- **Tasarım (gerekiyorsa):** [Görsel indeksi](project_context/images/INDEX.md), gerçek göreli yol, tür/sürüm, sahip ve tüketen görev, onay durumu/kanıtı. Uygulama için yalnız onaylı referans. Taslak tasarım/inceleme girdisidir. Görsel, kapsam, işlev şartnamesi veya test kanıtı değildir. Yeni tasarımın hedefini gerçek dosya gibi sunmayın; onaylı sürümü üzerine yazmayın.
- **Paralel Git:** Gereken taban commit, merge edilmiş öncül, dosya/sözleşme sahipliği ve ortak kayıt sınırlarını doğrulatın. Bağımlı iş önkoşulu bekler; ayrı yetkili bağımsız iş sürebilir. Merge yetkisi varsayılmaz.

**Birden fazla prompt:** Kullanıcı birden fazla görev için prompt istediğinde, bağımsız ve çakışmayan tam görevleri/fazları ayrı sohbetlerde paralel; bağımlı veya ortak yazma alanı bulunan görevleri/fazları sıralı/kuyruk olarak önerin. Sırf paralellik için fazı keyfî parçalara bölmeyin. Her prompt kendi rol, görev/faz, açık yetki ve durdurma koşulunu korur. Gerekli inceleme, kullanıcı onayı, merge ve güncel taban doğrulaması tamamlanmadan bağımlı prompt yürütülmez. Kuyruk yeni yetki vermez; önkoşul karşılanmazsa durulur. Bağımsız incelemeyi uygulayıcıdan ayrı bir inceleme ajanına/oturumuna verin; uygulayıcının kendi kontrolü bağımsız inceleme değildir. Kullanıcı kabulü ayrı kalır. Ajan, model, sağlayıcı, harness veya düşünme seviyesi seçimini zorunlu hale getirmeyin.

Profilin Heavy/Medium/Light için belirlediği faz ayrıntısı, raporlama seviyesi ve mimari değerlendirme yöntemini merkezi kurallardan uygulayın. Bu rehber üç profilin ortak sözleşmesini değiştirmez.

## 4. Varsayılan prompt yapısı

Yalnız gerekli başlıkları kullanın. Köşeli yer tutucuları gerçek, doğrulanmış bilgilerle değiştirin veya ilgili kaynağa yönlendirin.

```markdown
# [Görev/faz kimliği] — [Başlık]
**Rol:** [tek hedef rol]

## Görev
[İstenen sonuç ve yetkilendirilmiş kapsam]

## Bağlam ve önkoşullar
- AGENTS.md ve project_context/AGENT_RULES.md
- [İlgili plan/faz, rapor bölümü, aktif mimari/ADR, tasarım — gerektiğinde]
- [Gerekli başlangıç durumu, bağımlılık, bilinen varsayımlar]

## Beklentiler ve sınırlar
[Göreve özgü davranış, etki, kapsam dışı işler, durdurma koşulları]

## Kabul ve doğrulama
[Ölçülebilir kriterler, gerçek proje kontrolleri, kanıt ve doğrulama sınırları]

## Kayıt, Git ve teslim
[Yetkili kayıtlar, açık Git/alt ajan yetkisi, sonuç özeti, açık kapılar; dur ve sonraki faza geçme]
```

## 5. Role özgü ekler

| Rol | Promptta gereken ek bilgiler |
|---|---|
| Planlama/prompt hazırlama | Kapsam, gerçek bağımlılıklar, faz/karar kapıları; plan değişikliği ancak açık yetkiyle. Kodlama yok. |
| Araştırma/durum | Özgün soru/bulgu, mevcut kanıt, alternatifler, doğrulanmış/varsayılmış bilgi ve açık kararlar. Değişiklik yok; rapor ancak açıkça istenirse. |
| Uygulama | Kabul ölçütleri, ilgili sözleşme, etki, gerçek testler, yetkili faz ve rapor kaydı. |
| Düzeltme | Özgün bulgu kimliği ve rapor bölümü, yeniden üretim, dar düzeltme, regresyon. Tarihsel bulgu korunur; bağımsız yeniden inceleme ayrı. |
| Bağımsız inceleme | Gerçek diff/taban, ilgili ölçütler ve mevcut kanıt. Kod, tüketiciler ve testleri bağımsız doğrula; bulguları önem, dosya/sembol ve senaryoyla belirt. Ayrı yetki yoksa düzeltme yapma. |

İnceleme önerisi: doğrulanmış düzeltme gereksinimi FIX_REQUIRED; gerekli kanıt/ortam eksikliği BLOCKED; uygulanabilir ölçütler karşılandığında ilgili inceleme fazı COMPLETED. Birden fazla durum varsa bulguları ve engelleri ayrı bildir, nihai durum için merkezi sözlüğü kullan. Kullanıcı kabulü ayrı kalır.

## 6. Teslim ve saklama

- Kullanıcının dilinde, proje dil tercihi varsa ona uygun, istenen her görev için doğrudan kopyalanabilir tek nihai prompt verin. Birden fazla prompt için gerektiğinde yürütme sırası, paralellik ve başlangıç koşullarını promptların dışında belirtin. Kod, teknik ad ve dosya yollarını özgün yazın.
- Promptları ancak açık istekle ve belirtilen hedefe kaydedin. Yeni arşiv dizini zorunlu değildir. Saklanan yürütülmüş promptu değiştirmeyin. Dosya adı için `[faz-kimliği]-implementation.md`, `-review.md`, `-fix.md` veya `-research.md` gibi tür eki kullanılabilir; yeni yürütme için kayıtlı yeni faz kimliği gerekir.
- Haftalık uyumluluk/denetim promptları saklanacaksa proje kuralına uygun ad ve tekrarlar için ayrı sürüm kullanın; eski kayıtları koruyun.
- Erişilemeyen kaynağı veya ölçülmeyen sonucu doğrulanmış göstermeyin. Başka işi başlatmadan durun.

**İlke:** Kullanıcı niyeti → yeterli bağlam → tek görev/rol → kontrollü etki → ölçülebilir kabul.

# Afet Rehberi

**İnsanlık yararına evrensel bir kamu hizmeti:** tamamen ücretsiz, reklamsız ve kişisel veri toplamayan bir rehber. Hafif arayüzü eski ve düşük donanımlı cihazları yormamayı, temel içeriği de internet olmadan sunmayı amaçlar.

**GitHub About description:** Ücretsiz ve reklamsız, veri toplamayan, çevrimdışı çalışabilen 10 dilli afet hazırlığı ve güvenli temel ilk yardım rehberi.

**Topics:** `disaster-preparedness` `first-aid` `offline` `pwa` `multilingual` `emergency` `github-pages`

- **Canlı site:** https://syl-programming-language.github.io/afet-rehberi/
- **Hazırlayan:** Mustafa SOYLU
- **Lisans:** MIT License

## Proje hakkında

Afet Rehberi, OLED siyahı temalı ve harici font, kütüphane, CSS, JavaScript veya görsel dosyası kullanmayan tek HTML sayfasıdır. Arayüz, stiller, rehber metinleri, çizimler ve araçlar [`index.html`](./index.html) içindedir; dosya indirilip ağ bağlantısı olmadan açılabilir. İsteğe bağlı PWA kurulumu ve ilk ziyaret sonrası çevrimdışı önbellek [`manifest.json`](./manifest.json) ve [`sw.js`](./sw.js) kullanır.

Türkçe, İngilizce, Arapça (RTL), İspanyolca, Portekizce, Rusça, Çince, Almanca, Fransızca ve Japonca arayüz ve rehber içerikleri bulunur. Arama; konu kategorileri ve yaş grubu filtreleriyle kullanılabilir. Destekleyen tarayıcılarda mikrofonla arama, yalnızca kullanıcı düğmeye dokunduğunda başlar.

Doğal afetler, mağara veya kapalı alanda mahsur kalma, ormanda veya açık denizde kaybolma, araç ve ev kazaları, aşırı sıcak/soğuk, 12–14 yaş güvenliği, depresyon/panik, çatışma ve patlama, kişisel güvenlik, kaçırılma/alıkonulma, cinsel taciz ve şantaj, stalker tehditleri, dijital tehditler ve temel ilk yardım; SOS sinyali, CPR ritmi, nefes egzersizi ve afet çantası listesi yer alır. Risk kartları kırmızı (acil), sarı (dikkat) ve yeşil (güvenli adım) olarak önceliklendirilebilir. Mikrofonla konuşma tanıma tarayıcı hizmetince cihaz dışında işlenebilir.

Ormanda kaybolma rehberi acil hatla iletişimi ve konum paylaşımını, telefon pilini korumayı ve görünür sinyal vermeyi kapsar. Bilinmeyen yabani bitki/mantar yenmemesi; ıslak ot yakarak duman çıkarılmaması ve ateşin yalnızca izinli, gerçekten güvenli koşullarda sınırlandırılması özellikle belirtilir.

Mağara, orman, açık deniz, aşırı sıcak/soğuk, kaza, dağ ve izolasyon kartlarında acil hattı/konumu bildirme, kurtarıcılarla iletişim, bulunduğun yerin tehlikesini değerlendirme, pil ve enerjiyi koruma, sinyal verme ve tehlikeli kurtarma girişimlerinden kaçınma adımları ilgili senaryoya göre genişletilmiştir. Mağara yönergeleri ayrıca alev kullanmama ve su/ hava/ kaya değişikliklerini bildirmeyi vurgular.

Enkaz düdüğünde “Sesli imdat + SOS” modu, seçili dilde kısa yardım çağrısını cihazın konuşma senteziyle aralıklı olarak okurken SOS tonunu da çalar. Bu özellik tarayıcı ve cihazda ilgili dilin ses desteğinin bulunmasına bağlıdır; bazı cihazlarda konuşma sentezi çevrimdışı çalışmayabilir veya cihazın konuşma motoru çevrimiçi hizmet kullanabilir. Site ses kaydetmez; destek yoksa SOS tonu çalışmaya devam eder.

Alarm, enkaz düdüğü ve CPR ritmi için 0–200% uygulama ses seviyesi ayarı vardır ve tercih cihazda saklanır. Tarayıcı ve işletim sistemi ses sınırları uygulamanın kontrolü dışındadır; gerektiğinde cihazın medya sesini de yükselt. Yüksek ses ve kulaklık kullanımı işitmeye zarar verebilir.

Telefon ve masaüstü tarayıcılarından PWA “Kur” düğmesini veya tarayıcının “Ana ekrana ekle” seçeneğini kullanarak uygulamayı doğrudan cihazına ekleyebilirsin. Kişisel acil notlar ve alarm yalnızca bu cihazın yerel depolamasında tutulur; alarm bildirimleri tarayıcı açıkken çalışır ve bildirim izni gerektirir. Alarmı bir kez, üç kez, aralıksız veya 1/2/5/10 dakika olarak ayarlayabilirsin.

## Gizlilik ve güvenlik

Site analiz, reklam, izleme çerezi veya sunucuya gönderilen form kullanmaz. Dil seçimi ve afet çantası işaretleri yalnızca cihazın `localStorage` alanında tutulur. Tarayıcıların ses tanıma sağlayıcıları kendi işleme yöntemlerini kullanabilir; bu site bu sağlayıcıların veri işleme biçimini denetleyemez.

İçerik genel eğitim içindir; profesyonel eğitim, acil sağlık hizmeti veya yerel yetkililerin yönlendirmesinin yerini tutmaz. Acil numaralar ve öneriler bölgeye göre değişebilir. Mümkün olduğunda yerel acil servisi ara, operatörün talimatlarını izle ve tehlikeli alana girme. Cihazın ses/ekran sinyalleri kurtarıcıları uyaracağını garanti etmez.

## Geliştirme ve doğrulama

Yerleşik doğrulamaları çalıştır:

```sh
python3 tests/validate.py
```

Test; HTML yapısını, harici varlık kullanılmamasını, JavaScript sözdizimini (Node.js varsa), dil verilerini, güvenlik/gizlilik metinlerini, metaveriyi ve PWA dosyalarını denetler. GitHub Pages dağıtımı, `main` dalına gönderimlerde [`.github/workflows/pages.yml`](./.github/workflows/pages.yml) ile yapılandırılmıştır.

# AI Günlüğü (Geliştirme Günlüğü)

Bu günlük, envanter ve talep takip sistemi projesinin geliştirilme aşamalarında yapay zeka asistanı (Antigravity AI / Gemini 3.5 Flash) ile yapılan iş birliğini, planlama süreçlerini, karşılaşılan teknik engelleri ve çözümlerini şeffaf bir şekilde belgelemek amacıyla tutulmuştur.

---

## Oturum 1 — 25.06.2026 — 11:13 - 11:20

### Hedef
Proje gereksinimlerinin analiz edilmesi, dizin yapısının planlanması ve veritabanı şemasının tasarlanması.

### Kullandığım AI Modeli ve Mod
- Model: Gemini 3.5 Flash
- Mod: Plan / Execution Mode
- Görünüm: Editor / Manager

### Verdiğim Prompt
"Bütünleme projesi kapsamında Flask ile Envanter ve Talep Takip Sistemi geliştirmem gerekiyor. Gerekli veritabanı modellerini ve aralarındaki ilişkileri tasarla. İlişkiler Department -> User, Category -> InventoryItem, User -> InventoryRequest, InventoryItem -> InventoryRequest, InventoryRequest -> RequestLog şeklinde olmalı."

### Ajanın Önerdiği Plan
- SQLchemy modellerinin ve veritabanı tablolarının tanımlanması.
- Uygulama başlangıcı için `.gitignore`, `.env.example` ve `requirements.txt` dosyalarının oluşturulması.
- SQLite veritabanı kullanımı.

### Planda Sorguladığım Noktalar
- AI, `RequestLog` tablosundaki `changed_by` ilişkisini atlamıştı. Ben, durum değişimini gerçekleştiren kullanıcının da `User` tablosuyla ilişkili olması gerektiğini belirterek şemaya `changed_by = db.Column(db.Integer, db.ForeignKey('users.id'))` alanını eklettim.

### Üretilen Kodda Müdahale Ettiğim Yerler
- `app/models.py` dosyasında `RequestLog` modeline `modifier` ilişkisi ve `changed_by` alanı eklendi.

### Karşılaştığım Hata
- Bulunmamaktadır.

### Çözüm
- İlgili ilişkiler `models.py` içerisinde el ile düzeltildi.

### Öğrendiğim Teknik Nokta
- Bir modelde aynı hedef tabloya birden fazla foreign key ve ilişki tanımlanırken, SQLAlchemy'de circular reference oluşmasını önlemek amacıyla `back_populates` ve `foreign_keys` tanımlamalarının önemi.

---

## Oturum 2 — 25.06.2026 — 11:20 - 11:30

### Hedef
Flask Application Factory (`create_app`) mimarisinin kurulması, Blueprints yapısının yapılandırılması ve Kimlik Doğrulama (`auth`) akışlarının tamamlanması.

### Kullandığım AI Modeli ve Mod
- Model: Gemini 3.5 Flash
- Mod: Execution Mode
- Görünüm: Editor / Manager

### Verdiğim Prompt
"Flask 3.x ve Application Factory desenine uygun bir `__init__.py` oluştur. `auth`, `main`, `inventory`, `requests`, `admin` ve `api` blueprintlerini kaydet. Ayrıca Flask-Login, Flask-WTF CSRF korumasını entegre et. Giriş ve kayıt formları ile rotalarını kodla."

### Ajanın Önerdiği Plan
- `app/extensions.py` dosyası ile eklentileri (db, migrate, login_manager, csrf) ayırmak.
- `app/__init__.py` içinde `create_app` fonksiyonu tanımlanıp tüm blueprintlerin tescillenmesi.
- `app/auth/forms.py` ve `app/auth/routes.py` ile kullanıcı kayıt/giriş işlemlerinin tamamlanması.

### Planda Sorguladığım Noktalar
- Ajan, eklenti nesnelerini doğrudan `app/__init__.py` içinde oluşturuyordu. Bu durum blueprintlerde dairesel içe aktarma (circular import) hatasına yol açacağı için eklentileri `app/extensions.py` dosyasına taşımayı önerdim ve uygulattım.

### Üretilen Kodda Müdahale Ettiğim Yerler
- `app/extensions.py` oluşturuldu.
- `app/__init__.py` içeriği eklentileri bu dosyadan alacak şekilde güncellendi.
- `app/auth/routes.py` dosyasında departman verisi veritabanında henüz mevcut değilse kayıt formunun çökmemesi için `-1` değerine sahip varsayılan departman mantığı eklendi.

### Karşılaştığım Hata
- `app/__init__.py` dosyasında `datetime` kütüphanesinin import edilmemiş olmasından kaynaklı NameError alındı.

### Çözüm
- `app/__init__.py` dosyasına `from datetime import datetime, timezone` satırı eklendi.

### Öğrendiğim Teknik Nokta
- Flask projelerinde circular import hatalarından kaçınmak için uzantıları (extensions) tek bir bağımsız modülde tanımlayıp, factory içinde `init_app` ile başlatma yöntemi.

---

## Oturum 3 — 25.06.2026 — 11:30 - 11:45

### Hedef
Envanter listeleme, filtreleme, arama, talep oluşturma ve talep onay/red/teslim süreçlerinin iş kurallarına uygun şekilde yazılması.

### Kullandığım AI Modeli ve Mod
- Model: Gemini 3.5 Flash
- Mod: Plan / Execution Mode
- Görünüm: Editor / Manager

### Verdiğim Prompt
"Envanter listesinde filtreleme, sayfalama ve arama ekle. Talep akışında iş kurallarını uygula: Stok yetersizse onaylama engellensin, talep miktarının stoktan fazlalığı durumunda talep oluştururken sadece uyarı versin ancak engellemesin. Onay aşamasında stok düşülsün. Reddedilirken yönetici notu zorunlu olsun."

### Ajanın Önerdiği Plan
- `app/inventory/routes.py` ve `app/requests/routes.py` dosyalarında gerekli route ve formların oluşturulması.
- `RequestLog` tablosuna her durum değişiminde log yazan `log_status_change` yardımcı fonksiyonunun yazılması.

### Planda Sorguladığım Noktalar
- Ajan, talebin doğrudan `pending` durumundan `delivered` durumuna geçebileceği bir akış yazmıştı. Ben bunun teknik şartnamedeki "Onaylanmamış talep doğrudan teslim edilemez" iş kuralına aykırı olduğunu belirterek, `deliver` rotasına `if req.status != 'approved': abort/error` kontrolü eklettim.

### Üretilen Kodda Müdahale Ettiğim Yerler
- `app/requests/routes.py` dosyasındaki `deliver` fonksiyonuna durum kontrolü eklendi.
- `app/requests/routes.py` dosyasındaki `reject` rotasına WTForms validation'ı eklenerek yönetici notu zorunlu tutuldu.

### Karşılaştığım Hata
- Bulunmamaktadır.

### Çözüm
- Tasarım aşamasında önlem alındığı için hata ile karşılaşılmadı.

### Öğrendiğim Teknik Nokta
- İş akışlarında durum makinesi (state machine) mantığı uygulayarak geçişlerin (pending -> approved -> delivered) route seviyesinde sıkı bir şekilde kısıtlanması.

---

## Oturum 4 — 25.06.2026 — 11:45 - 11:55

### Hedef
Pytest test paketinin yazılması ve 8 temel test senaryosunun doğrulanması.

### Kullandığım AI Modeli ve Mod
- Model: Gemini 3.5 Flash
- Mod: Execution Mode
- Görünüm: Editor / Manager

### Verdiğim Prompt
"Proje için pytest kullanarak tests/ klasöründe testler yaz. Şu 8 testi içermeli: kullanıcı kayıt testi, şifre hash testi, giriş testi, yetkisiz erişim testi (RBAC), ürün oluşturma, talep oluşturma, stok yetersizse onayın engellenmesi testi, log testi."

### Ajanın Önerdiği Plan
- `tests/conftest.py` dosyası ile bellek içi (in-memory) SQLite veritabanı kurulması ve test istemcisi (client) oluşturulması.
- `tests/test_app.py` dosyasında 8 test fonksiyonunun yazılması.

### Planda Sorguladığım Noktalar
- Ajan, test ortamında da CSRF doğrulamasını açık bırakmıştı. Bu durum testlerin post isteklerinde CSRF token eksikliği nedeniyle `400 Bad Request` vermesine neden olacaktı. Test konfigürasyonuna `WTF_CSRF_ENABLED: False` seçeneğinin eklenmesini sağladım.

### Üretilen Kodda Müdahale Ettiğim Yerler
- `tests/conftest.py` içinde `WTF_CSRF_ENABLED` ayarı kapatıldı.

### Karşılaştığım Hata
- `pytest -v` komutu çalıştırıldığında `ModuleNotFoundError: No module named 'app'` hatası alındı.

### Çözüm
- Python'ın çalışma dizinini PYTHONPATH'e eklemesi için komut `python -m pytest -v` olarak güncellendi ve testler başarıyla çalıştırıldı.

### Öğrendiğim Teknik Nokta
- Test ortamlarında CSRF korumasını devre dışı bırakarak form bazlı post isteklerinin birim testler ile kolayca simüle edilmesi ve python modül çalıştırma bayrağının (`-m`) import yollarına etkisi.

---

## Oturum 5 — 25.06.2026 — 11:55 - 12:10

### Hedef
Docker entegrasyonunun tamamlanması ve uygulamanın tarayıcı alt ajanı ile görsel testlerinin yapılması.

### Kullandığım AI Modeli ve Mod
- Model: Gemini 3.5 Flash
- Mod: Plan / Execution Mode
- Görünüm: Editor / Manager

### Verdiğim Prompt
"Sistem için Dockerfile ve docker-compose.yml dosyalarını yaz. docker-compose başlatıldığında veritabanı migrasyonları otomatik çalışsın ve seed verileri eklensin. Ardından tarayıcı üzerinden uygulamayı test et."

### Ajanın Önerdiği Plan
- `Dockerfile` ve `docker-compose.yml` dosyalarının yazılması.
- docker-compose startup komutuna `flask db upgrade && flask seed-db` zincirinin eklenmesi.
- Tarayıcı alt ajanı ile `localhost:5000` üzerinde giriş, talep ve onay akışlarının görsel testi.

### Planda Sorguladığım Noktalar
- Ajan başlangıçta stokta olmayan (`quantity=0`) bir ürün için onay akışını deneyecekti. Ben stokta olmayan ürünün onaylanamayacağını hatırlatarak, ajanın önce ürünün stoğunu düzenleme sayfası üzerinden `10` yapmasını, ardından talep edip onaylaması gerektiğini bildirdim.

### Üretilen Kodda Müdahale Ettiğim Yerler
- Docker Compose komut zinciri güncellendi.
- Ajanın test senaryosuna stok güncelleme adımı eklendi.

### Karşılaştığım Hata
- Başlangıçta test edilen ürünün stoğu `0` olduğu için talep onaylama adımı başarısız oldu.

### Çözüm
- Ürünün stoğu arayüzden düzenlenerek stoğu yükseltildi ve talep başarıyla onaylanarak stok düşümü doğrulandı.

### Öğrendiğim Teknik Nokta
- Docker Compose ile başlatılan Python uygulamalarında, veritabanının hazır olmasını ve migrasyonların doğru sıralamayla yapılmasını sağlayan startup komut zincirlerinin tasarlanması.

---

## Kanıtlar ve Ekran Görüntüleri

Projenin test edilmesi sırasında tarayıcı alt ajanı tarafından otomatik olarak kaydedilen adımların kayıtları aşağıdadır:

1. **Dashboard Ekranı (İstatistikler)**:
   ![Dashboard Stats](file:///C:/Users/msi/.gemini/antigravity-ide/brain/ef38a334-e1ec-4390-8eaa-2937ee47f114/.system_generated/click_feedback/click_feedback_1782376538136.png)
   *Giriş yapıldıktan sonra sistemdeki 4 ürün, 0 talep ve 2 kritik stok bilgisinin dashboard paneline yansıması.*

2. **Ürün Detay Ekranı**:
   ![Product Details](file:///C:/Users/msi/.gemini/antigravity-ide/brain/ef38a334-e1ec-4390-8eaa-2937ee47f114/.system_generated/click_feedback/click_feedback_1782376545852.png)
   *A4 Kağıdı ürününe ait mevcut stok, konum ve açıklama detaylarının gösterildiği ekran.*

3. **Ürün Stok Düzenleme Ekranı**:
   ![Stock Edited](file:///C:/Users/msi/.gemini/antigravity-ide/brain/ef38a334-e1ec-4390-8eaa-2937ee47f114/.system_generated/click_feedback/click_feedback_1782376629204.png)
   *Stok yetersiz onay engelini aşmak için A4 Kağıdı stoğunun 10'a güncellenme anı.*

4. **Talep Detay ve Onay Ekranı**:
   ![Request Approved](file:///C:/Users/msi/.gemini/antigravity-ide/brain/ef38a334-e1ec-4390-8eaa-2937ee47f114/.system_generated/click_feedback/click_feedback_1782376666079.png)
   *Talebin onaylanmasının ardından durumunun "Onaylandı" olması ve stok miktarının 10'dan 8'e düşmesi.*

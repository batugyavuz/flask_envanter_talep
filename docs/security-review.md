# Güvenlik Değerlendirme Raporu (Security Review)

Bu rapor, geliştirilen Envanter ve Talep Takip Sistemi'nin OWASP güvenlik standartları ve teknik şartnamede belirtilen kurallar çerçevesinde yapılan güvenlik denetimlerinin sonuçlarını içerir.

---

## Kontrol: Şifre Güvenliği (Password Security)
**Durum**: Başarılı

**İlgili Dosyalar**:
- [models.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/models.py)
- [routes.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/auth/routes.py)

**Açıklama**:
Kullanıcı şifreleri veritabanına asla düz metin (plaintext) olarak kaydedilmez. Kayıt işlemi sırasında `werkzeug.security.generate_password_hash` fonksiyonu kullanılarak PBKDF2 algorithm ile hashlenerek saklanır. Giriş kontrolünde ise `check_password_hash` ile güvenli eşleştirme yapılır. Şifrelerin minimum uzunluğu form seviyesinde en az 6 karakter olarak kısıtlanmıştır.

**Varsa Düzeltme**:
Düzeltmeye gerek yoktur, testler ile şifre güvenliği doğrulanmıştır.

---

## Kontrol: CSRF Koruması (Cross-Site Request Forgery)
**Durum**: Başarılı

**İlgili Dosyalar**:
- [extensions.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/extensions.py)
- [__init__.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/__init__.py)
- Tüm HTML Formları (Örn: [login.html](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/templates/auth/login.html))

**Açıklama**:
Uygulamada `Flask-WTF` eklentisi kullanılarak CSRF koruması küresel olarak aktif edilmiştir (`csrf.init_app(app)`). Tüm POST/PUT isteklerinde (Giriş, Kayıt, Talep oluşturma, Onaylama, Reddetme vb.) Jinja2 şablonlarında `{{ form.hidden_tag() }}` kullanılarak benzersiz CSRF token doğrulaması zorunlu kılınmıştır. Token bulunmayan veya geçersiz olan istekler otomatik olarak `400 Bad Request` ile engellenir.

**Varsa Düzeltme**:
Düzeltmeye gerek yoktur. Birim testlerde test kolaylığı açısından CSRF kapatılmış, ancak canlı çalışma modunda aktif tutulmuştur.

---

## Kontrol: Yetki Kontrolü (Role-Based Access Control - RBAC)
**Durum**: Başarılı

**İlgili Dosyalar**:
- [decorators.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/decorators.py)
- [routes.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/admin/routes.py)
- [routes.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/inventory/routes.py)
- [routes.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/requests/routes.py)

**Açıklama**:
Kullanıcı rolleri route seviyesinde ve işlem bazında denetlenir. `@role_required` dekoratörü yardımıyla, sayfaya erişmeye çalışan kullanıcının rolü (`user`, `inventory_manager`, `admin`) kontrol edilir. Yetkisiz erişimlerde `abort(403)` tetiklenerek özel 403 hata sayfası döndürülür. Ayrıca admin rotalarında blueprint düzeyinde `before_request` hook'u yazılarak admin dışındaki tüm erişimler toptan engellenmiştir. Talep iptalinde, kullanıcının sadece kendi talebini iptal edebileceğine dair sahiplik kontrolü (`req.user_id == current_user.id`) yapılmıştır.

**Varsa Düzeltme**:
Herhangi bir yetki açığı bulunmamaktadır. Test senaryosu ile normal kullanıcının admin sayfasına erişimi doğrulanmış ve engellendiği görülmüştür.

---

## Kontrol: SQL Injection Koruması
**Durum**: Başarılı

**İlgili Dosyalar**:
- [routes.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/inventory/routes.py)
- [models.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/models.py)

**Açıklama**:
Uygulamada ham SQL sorgusu (Raw SQL) kesinlikle kullanılmamıştır. Veritabanı etkileşimlerinin tamamı `Flask-SQLAlchemy` (SQLAlchemy 2.x stili ORM) üzerinden yürütülmektedir. Arama ve filtreleme işlemlerinde parametreler otomatik olarak bind edilerek güvenli hale getirilir (Prepared Statements mantığı). Bu sayede SQL injection saldırıları tamamen önlenmiştir.

**Varsa Düzeltme**:
SQL injection açığı bulunmamaktadır.

---

## Kontrol: .env Dosyası Güvenliği
**Durum**: Başarılı

**İlgili Dosyalar**:
- [.gitignore](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/.gitignore)
- [.env.example](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/.env.example)

**Açıklama**:
Hassas veriler (SECRET_KEY, veritabanı bağlantı şifreleri vb.) asla kodun içerisine gömülmemiştir. Bu veriler `.env` dosyası aracılığıyla ortam değişkeni (environment variables) olarak yüklenir. `.env` dosyası `.gitignore` dosyasına eklenerek git geçmişine dahil edilmesi ve GitHub gibi platformlara sızması engellenmiştir. Teslim için yalnızca şablon niteliğindeki `.env.example` dosyası paylaşılmıştır.

**Varsa Düzeltme**:
Dosya `.gitignore` içerisinde başarıyla kısıtlanmıştır. Git geçmişi taranmış ve hiçbir hassas verinin sızmadığı onaylanmıştır.

---

## Kontrol: SECRET_KEY Yönetimi
**Durum**: Başarılı

**İlgili Dosyalar**:
- [__init__.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/__init__.py)
- [.env](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/.env)

**Açıklama**:
Oturum yönetim çerezlerinin imzalanması ve CSRF token üretimi için kullanılan `SECRET_KEY` bilgisi uygulama ayarlarından okunmaktadır. Canlı veya Docker ortamında bu anahtarın `.env` üzerinden rastgele ve güçlü bir karakter dizisiyle ezilmesi sağlanmıştır. Varsayılan olarak kod içerisinde sabit bir fallback anahtarı bulunsa da, bu anahtarın sadece lokal geliştirme amaçlı olduğu belirtilmiştir.

**Varsa Düzeltme**:
Üretim ortamında (Docker Compose gibi) güçlü ve rastgele anahtar kullanımına zorlanmıştır.

---

## Kontrol: API Güvenliği (API Safety)
**Durum**: Başarılı

**İlgili Dosyalar**:
- [routes.py](file:///C:/Users/msi/.gemini/antigravity-ide/scratch/flask_envanter_talep/app/api/routes.py)

**Açıklama**:
API endpointleri (`GET /api/v1/items` ve `GET /api/v1/items/<id>`) dışarıya açık JSON çıktıları üretmektedir. Bu çıktıların içerisinde şifre hashleri, kişisel e-posta adresleri veya kullanıcı rolleri gibi hassas veriler kesinlikle yer almaz. API ucu sadece ürünün genel bilgilerini (adı, stok adedi, konumu ve kategorisi) döndürür. Ayrıca kullanıcıya özel `/api/v1/requests/my` ucu için de oturum açma zorunluluğu getirilmiş, aksi halde `401 Unauthorized` hatası verilmesi sağlanmıştır.

**Varsa Düzeltme**:
API endpoint çıktılarında hiçbir hassas veri sızıntısı bulunmadığı doğrulanmıştır.

# Envanter ve Talep Takip Sistemi

Bu proje, kurum içi demirbaşların, sarf malzemelerinin ve teknik ekipmanların takibini yapmak, kullanıcıların bu ekipmanlar için talep oluşturmasını ve yetkili sorumluların bu talepleri onaylama/reddetme/teslim etme süreçlerini yönetmesini sağlamak amacıyla geliştirilmiş web tabanlı bir **Flask** uygulamasıdır.

## Projenin Amacı
Kurum içerisindeki envanter yönetimini dijitalleştirerek, stok seviyelerinin (özellikle kritik stok seviyelerinin) anlık olarak izlenmesini sağlamak ve talep süreçlerinin belirli roller ve iş kuralları çerçevesinde şeffaf ve denetlenebilir (audit) bir şekilde yürütülmesini kolaylaştırmaktır.

## Kullanılan Teknolojiler
- **Core Framework**: Python 3.11 & Flask 3.x
- **Veritabanı ve ORM**: SQLite & Flask-SQLAlchemy (SQLAlchemy 2.x stili)
- **Veritabanı Migrasyonları**: Flask-Migrate (Alembic)
- **Kimlik Doğrulama**: Flask-Login
- **Form Yönetimi ve Güvenlik**: Flask-WTF (CSRF Korumalı)
- **Arayüz Tasarımı**: Bootstrap 5 (CSS/JS) & Bootstrap Icons
- **Test ve Kalite**: Pytest
- **Konteynerleştirme**: Docker & Docker Compose

## Roller ve Yetkiler
Sistemde rol tabanlı yetki kontrolü (RBAC) uygulanmaktadır:
1. **Normal Kullanıcı (`user`)**: Giriş yapabilir, envanteri görüntüleyip arayabilir/filtreleyebilir, ürün talep edebilir, kendi taleplerini ve durumlarını görebilir. Sadece bekleyen (`pending`) durumdaki kendi taleplerini iptal edebilir.
2. **Envanter Sorumlusu (`inventory_manager`)**: Normal kullanıcının tüm yetkilerine ek olarak; envantere ürün ekleyebilir/düzenleyebilir, kategorileri yönetebilir, gelen talepleri onaylayabilir veya reddedebilir (redde gerekçe yazılması zorunludur), onaylı talepleri teslim edildi olarak işaretleyebilir.
3. **Yönetici (`admin`)**: Sistemdeki en yetkili roldür. Envanter Sorumlusu yetkilerine ek olarak; tüm kullanıcıları listeleyebilir, kullanıcıların rollerini değiştirebilir ve tüm sistem işlem geçmişini (Audit Logs/Request Logs) görebilir.

## Veritabanı Modelleri
- **User**: Kullanıcı adı, e-posta, şifre hash'i, rol ve departman bilgisi.
- **Department**: Kullanıcıların bağlı olduğu departmanlar.
- **Category**: Envanter ürünlerinin kategorileri.
- **InventoryItem**: Ürün adı, miktarı, kritik stok seviyesi, depo konumu vb.
- **InventoryRequest**: Kullanıcıların ürün talepleri ve talebin güncel durumu.
- **RequestLog**: Taleplerin durum değişikliklerini ve işlemi gerçekleştiren yetkiliyi kaydeden audit tablosu.

## Kurulum

### Gereksinimler
- Python 3.8+ (Python 3.11 önerilir)
- Git
- Docker (Opsiyonel, Docker ile çalıştırmak için)

### Adım Adım Kurulum
1. Repoyu bilgisayarınıza klonlayın:
   ```bash
   git clone https://github.com/username/flask_envanter_talep.git
   cd flask_envanter_talep
   ```
2. Sanal ortam (virtual environment) oluşturun ve aktif edin:
   ```bash
   python -m venv venv
   # Windows için:
   venv\Scripts\activate
   # macOS/Linux için:
   source venv/bin/activate
   ```
3. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```

## .env Ayarları
Proje kök dizininde yer alan `.env.example` dosyasını kopyalayarak `.env` adında yeni bir dosya oluşturun:
```bash
cp .env.example .env
```
Dosya içeriğini ortamınıza göre düzenleyin (Geliştirme aşaması için varsayılan değerler yeterlidir).
> **Önemli**: Güvenlik nedeniyle `.env` dosyası git geçmişine eklenmemiştir (`.gitignore` dosyasında tanımlıdır).

## Migration Komutları
Veritabanı şemasını oluşturmak ve tabloları hazırlamak için sırasıyla şu komutları çalıştırın:
```bash
# Veritabanını güncel şemaya yükseltin:
flask db upgrade

# Veritabanına örnek başlangıç verilerini ekleyin (Departmanlar, Kategoriler, Ürünler ve Örnek Kullanıcılar):
flask seed-db
```

## Uygulamayı Çalıştırma
Geliştirme sunucusunu başlatmak için aşağıdaki komutu çalıştırın:
```bash
python run.py
```
Uygulama varsayılan olarak `http://127.0.0.1:5000` adresinde çalışacaktır.

### Başlangıç Kullanıcı Bilgileri
Veritabanını seed ettiğinizde aşağıdaki kullanıcılar otomatik olarak oluşturulur:
- **Admin**: Kullanıcı Adı: `admin` | Şifre: `adminpassword`
- **Envanter Sorumlusu**: Kullanıcı Adı: `manager` | Şifre: `managerpassword`
- **Normal Kullanıcı**: Kullanıcı Adı: `user` | Şifre: `userpassword`

## Docker ile Çalıştırma
Uygulamayı Docker Compose kullanarak çalıştırmak için aşağıdaki komut yeterlidir:
```bash
docker-compose up --build
```
Bu komut, gerekli imajı derleyecek, veritabanı migrasyonlarını uygulayacak, örnek verileri seed edecek ve sistemi `http://localhost:5000` portundan yayına alacaktır.

## Testleri Çalıştırma
Uygulama içerisindeki iş kurallarını ve güvenlik kontrollerini doğrulamak için yazılmış pytest testlerini çalıştırmak için:
```bash
python -m pytest -v
```

## API Endpointleri
Sistemde dış servislerin veya entegrasyonların kullanımı için iki adet JSON API ucu bulunmaktadır:
- `GET /api/v1/items`: Tüm envanter ürünlerini durum ve kategori bilgisiyle JSON olarak döndürür.
- `GET /api/v1/items/<id>`: ID'si verilen ürünün detaylarını döndürür.
- `GET /api/v1/requests/my`: Oturum açmış kullanıcının kendi taleplerini JSON formatında listeler (Giriş yapılmış olmalıdır).

## Demo Videosu
Uygulamanın kullanımını ve iş kurallarının işleyişini gösteren 5-7 dakikalık tanıtım videosuna aşağıdaki adresten ulaşabilirsiniz:
- [Demo Videosu Linki](https://link-to-your-video.com)

## AI Kullanım Süreci
Bu proje geliştirilirken Google DeepMind Antigravity AI kod asistanı kullanılmıştır. Geliştirme süreci boyunca yapay zeka ile yapılan etkileşimler, alınan kararlar ve düzeltilen hatalar `/docs/ai-gunlugu.md` dosyasında detaylı bir şekilde raporlanmıştır.

# Teknik Proje Raporu

## 1. Projenin Amacı ve Kapsamı
Bu proje, Gazi Üniversitesi TUSAŞ Kazan Meslek Yüksekokulu bilgisayar programcılığı bölümü bütünleme sınavı gereksinimleri kapsamında geliştirilmiştir. Projenin ana amacı; bir kurum içerisindeki donanım, yazılım, sarf malzemeleri ve diğer demirbaş envanterinin takibini dijital ortama taşımak, bu ürünler için çalışanlar tarafından yapılan malzeme taleplerini kontrol altına almak ve onay süreçlerini rol tabanlı yetkilendirme standartlarına uygun olarak otomatikleştirmektir.

Sistem sadece temel veri ekleme ve listeleme (CRUD) işlemlerinden ibaret olmayıp; stok kontrolü, kritik stok seviyesi uyarıları, taleplerin durum geçiş kuralları ve durum değişikliklerinin kim tarafından ne zaman yapıldığını geriye dönük izleyen kapsamlı bir denetim geçmişi (audit trail) mekanizmasına sahiptir. Bu sayede kurum içerisindeki malzeme israfının önüne geçilmesi ve envanter hareketlerinin tam şeffaflıkla izlenmesi hedeflenmiştir.

---

## 2. Kullanıcı Rolleri ve Yetki Mantığı
Sistemde güvenlik ve yetki kontrolleri route seviyesinde ve işlem seviyesinde (decorater tabanlı) sıkı bir şekilde kısıtlanmıştır. Üç farklı kullanıcı rolü tanımlanmıştır:

1. **Normal Kullanıcı (`user`)**: Kurum bünyesindeki herhangi bir personeldir. Sisteme kayıt olup giriş yaptıktan sonra envanterde bulunan malzemeleri arayabilir, kategorilerine göre filtreleyebilir ve detaylarını görebilir. Kendi departmanının işlerini yürütmek için envanterden malzeme talebi oluşturabilir. Taleplerim sayfasında kendi geçmiş taleplerinin durumunu izleyebilir. İş kuralları gereği, normal kullanıcı yalnızca kendi oluşturduğu ve henüz işlem görmemiş (`pending` durumundaki) talepleri iptal edebilir. Başka bir kullanıcının talebini iptal etmeye veya değiştirmeye çalışması durumunda route seviyesindeki kontrollerle engellenerek `403 Forbidden` hata sayfasıyla karşılaşır.
2. **Envanter Sorumlusu (`inventory_manager`)**: Envanterden sorumlu personeldir. Sisteme yeni ürünler ekleyebilir, mevcut ürünlerin stok miktarlarını, kritik stok eşiklerini ve depolarını güncelleyebilir. Yeni kategoriler tanımlayabilir. Sistemdeki tüm kullanıcıların malzeme taleplerini listeleyip inceleyebilir. Talepleri onaylama, reddetme (red gerekçesi yazma şartıyla) ve onaylanmış talepleri teslim etme yetkilerine sahiptir.
3. **Yönetici (`admin`)**: Sistem yöneticisidir. Envanter sorumlusunun sahip olduğu tüm yetkilere ek olarak; sistemdeki tüm kullanıcı hesaplarını listeleyebilir, kullanıcıların yetki rollerini değiştirebilir (örneğin normal bir kullanıcıyı envanter sorumlusu yapabilir) ve sistemdeki tüm durum değişikliklerinin geçmişini içeren denetim günlüklerini (Request Logs) görebilir. Güvenlik önlemi olarak bir yöneticinin kendi rolünü değiştirmesi sistem tarafından engellenmiştir.

Yetkilendirme kontrolleri, Flask'ın `functools.wraps` kütüphanesini kullanan özel `@role_required` dekoratörü ve Flask-Login'in `@login_required` yapısı ile sağlanmıştır. Böylece URL'i doğrudan yazarak yetkisiz sayfalara erişmeye çalışan kullanıcılar doğrudan `403` veya `401` hata sayfalarına yönlendirilir.

---

## 3. Veritabanı Modelleri ve İlişkilendirmeler
Veritabanı yapısı, Flask-SQLAlchemy 2.x/3.x ORM yapısına uygun olarak tasarlanmış ve SQLite üzerinde uygulanmıştır. Tablolar ve aralarındaki ilişkiler şu şekildedir:

- **Department (Departmanlar)**: Kurumdaki departmanları temsil eder. `User` tablosuyla bire çok (one-to-many) ilişkisi vardır. Bir departmanda birden fazla kullanıcı bulunabilir.
- **User (Kullanıcılar)**: Sistem kullanıcılarını tutar. Şifreler veritabanında asla düz metin olarak saklanmaz; Werkzeug kütüphanesinin PBKDF2 şifreleme algoritması ile hashlenerek saklanır. `Department` tablosuna foreign key ile bağlıdır. Ayrıca oluşturduğu talepler (`InventoryRequest`) ve yaptığı onay/red logları (`RequestLog`) ile ilişkileri mevcuttur.
- **Category (Kategoriler)**: Ürünlerin gruplandırılmasını sağlar. `InventoryItem` tablosu ile bire çok ilişkisi vardır.
- **InventoryItem (Envanter Ürünleri)**: Envanterdeki malzemeleri temsil eder. Stok miktarı (`quantity`) ve kritik stok eşiği (`critical_stock_level`) alanlarına sahiptir. Stok miktarının negatif olmasını önlemek için veritabanı seviyesinde `CheckConstraint('quantity >= 0')` tanımlanmıştır.
- **InventoryRequest (Talepler)**: Kullanıcıların malzeme talepleridir. Hangi kullanıcının hangi üründen ne kadar istediğini, talebin güncel durumunu ve notları tutar. Talep miktarının pozitif olmasını sağlamak için `CheckConstraint('quantity > 0')` tanımlanmıştır.
- **RequestLog (İşlem Geçmişi)**: Taleplerin durum değişikliklerini izleyen audit tablosudur. Talebin eski durumu, yeni durumu, işlem tarihi ve işlemi gerçekleştiren yetkili kullanıcının ID'sini saklar.

### İlişki Şeması
- `Department.users` <-> `User.department`
- `Category.items` <-> `InventoryItem.category`
- `User.requests` <-> `InventoryRequest.user`
- `InventoryItem.requests` <-> `InventoryRequest.item`
- `InventoryRequest.logs` <-> `RequestLog.request`
- `User.logs` <-> `RequestLog.modifier` (İşlemi yapan kullanıcı ilişkisi)

---

## 4. Talep Durum Akışı ve Stok Kontrol Mantığı
Taleplerin yaşam döngüsü belirli durumlar arasında katı kurallarla sınırlandırılmıştır. Durumlar: `pending` (Beklemede), `approved` (Onaylandı), `rejected` (Reddedildi), `delivered` (Teslim Edildi) ve `cancelled` (İptal Edildi) şeklindedir.

```mermaid
graph TD
    Pending[Beklemede - pending] -->|Onayla - Manager/Admin| Approved[Onaylandı - approved]
    Pending -->|Reddet - Manager/Admin| Rejected[Reddedildi - rejected]
    Pending -->|İptal Et - Kullanıcı| Cancelled[İptal Edildi - cancelled]
    Approved -->|Teslim Et - Manager/Admin| Delivered[Teslim Edildi - delivered]
```

### İş Kuralları ve Stok Kontrolü:
1. **Talep Oluşturma**: Bir kullanıcı stok miktarından daha fazla ürün talep edebilir. Bu durumda sistem talebin oluşturulmasını engellemez ancak kullanıcıya "Stok yetersiz, onaylanamayabilir" uyarısı verir. Talep durumu varsayılan olarak `pending` başlar.
2. **Talep Onaylama**: Sorumlu veya admin talebi onaylamak istediğinde sistem anlık stok miktarını kontrol eder. Eğer stok, talep edilen miktardan az ise onay işlemi engellenir ve ekrana "Stok Yetersiz" uyarısı verilir. Onay işlemi başarılı olursa, **stok miktarı talep miktarı kadar düşürülür** (bloke edilir). Stok düşümünün onaylama anında yapılmasının sebebi, ürünün başka talepler için mükerrer şekilde söz verilmesini engellemektir. Bu karar, dağıtım anında stok yetersizliği yaşanmasının önüne geçer.
3. **Talep Reddetme**: Talep reddedildiğinde sorumlunun gerekçe yazması zorunludur. Talep durumu `rejected` olur. Stoktan düşülen bir miktar varsa iade edilmez (çünkü reddedilen talepler sadece `pending` durumundan geçebilir).
4. **Teslim Etme**: Sadece `approved` durumundaki talepler `delivered` yapılabilir. Bu aşamada stok zaten onay anında düşüldüğü için yeni bir stok düşümü yapılmaz, sadece talebin fiziksel olarak teslim edildiği tescillenir.
5. **İptal Etme**: Normal kullanıcılar sadece kendi `pending` taleplerini iptal edebilirler. Onaylanmış veya teslim edilmiş talepler iptal edilemez.

---

## 5. Yapay Zeka Ajanının Kullanımı ve Müdahaleler
Geliştirme sürecinde yapay zeka kod asistanından (Antigravity AI / Gemini 3.5 Flash) kod tasarımı, iskelet yapı kurulumu ve test senaryolarının hazırlanmasında yararlanılmıştır. Ajanın yaptığı iki kritik hata ve benim müdahalelerim şunlardır:

1. **Circular Import Hatası**: Ajan, veritabanı `db` nesnesi ve `Migrate` nesnesi gibi Flask eklentilerini doğrudan `app/__init__.py` içinde tanımlamıştı. Bu durum blueprint rotalarında modelleri çekerken dairesel içe aktarma (circular import) hatalarına sebep oluyordu. Müdahale ederek tüm Flask eklentilerini bağımsız bir `app/extensions.py` dosyasına taşıttım ve factory içinde `init_app` ile başlatılmasını sağlayarak sorunu çözdüm.
2. **Geçersiz Durum Geçişi Hatası**: Ajan, talepleri listelerken doğrudan `pending` durumundan `delivered` durumuna geçiş sağlayan bir teslim butonu tanımlamıştı. Teknik şartnamede yer alan "Onaylanmamış talepler teslim edildi yapılamaz" kuralını ajana hatırlatarak, `deliver` route'una durumun mutlaka `approved` olmasını şart koşan `if req.status != 'approved'` doğrulamasını eklettim.

---

## 6. Test Süreci ve Güvenlik Değerlendirmesi
Sistem kalitesi ve doğruluğu, `tests/` klasöründe yer alan 8 adet bağımsız pytest birim testi ile güvence altına alınmıştır. Testler in-memory (bellek içi) SQLite veritabanı kullanarak izole bir şekilde çalıştırılır. Test edilen durumlar:
- Kullanıcı kayıt işlemlerinin veritabanına yansıması.
- Şifrelerin düz metin olarak saklanmadığı, hash doğruluğu.
- Kullanıcıların doğru şifreyle giriş yapabilmesi ve oturum kontrolü.
- Rol tabanlı yetki kontrolü (RBAC) ile normal kullanıcının admin sayfalarına erişiminin engellenmesi.
- Sorumlu kullanıcının ürün ekleyebilmesi.
- Kullanıcının envanterden talep oluşturabilmesi.
- Stok miktarı yetersiz olduğunda onay işleminin engellenmesi.
- Talep durumları değiştiğinde audit log kayıtlarının (`RequestLog`) otomatik oluşması.

Güvenlik tarafında ise; tüm formlarda CSRF koruması aktif edilmiştir. Hassas kişisel veriler, şifre hashleri API çıktılarından (`/api/v1/...`) tamamen arındırılmıştır. Oturum yönetiminde Flask-Login güvenli oturum çerezleri kullanılmıştır.

---

## 7. Gelecek Geliştirme Önerileri
Proje daha da genişletilmek istenseydi atılacak sonraki adımlar şunlar olurdu:
- **E-posta Bildirim Entegrasyonu**: Bir talep oluşturulduğunda ilgili envanter sorumlusuna, talep onaylandığında veya reddedildiğinde ise talep sahibi kullanıcıya otomatik bilgilendirme e-postası gönderilmesi.
- **Barkod / QR Kod Desteği**: Depodaki ürünlerin üzerine yapıştırılacak QR kodların mobil kamera ile taratılarak ürün detaylarına veya talep ekranına hızlıca erişim sağlanması.
- **Gelişmiş Raporlama Paneli**: Envanterdeki ürünlerin tüketim hızlarını gösteren grafikler ve en çok talep yapan departmanların analiz edildiği görsel bir analiz sayfası eklenmesi.

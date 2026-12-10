# Kaplumbik TikTok

TikTok topluluğunu yönetmek için hazırlanmış, mobil uyumlu ve yalnızca yönetici girişine açık web paneli.

## Özellikler

- Yönetici girişi
- Üye ekleme ve silme
- Günlük katılım / seri kaydı
- Üye ve günlük katılım istatistikleri
- Etkinlik takvimi
- Krem ve adaçayı yeşili arayüz

## Önemli platform notu

Bu proje TikTok grup sohbetine doğrudan bağlanmaz; mesajları okuyamaz ve gruba otomatik mesaj/komut gönderemez. Mevcut sürümde üye ve günlük katılım kayıtları yönetici tarafından panelden tutulur. TikTok hesabının şifresini, oturum çerezlerini veya özel erişim yöntemlerini kullanarak otomasyon yapılmaz.

## Yerelde çalıştırma

Python 3.10 veya üzeri gerekir.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell'de sanal ortamı etkinleştirmek için:

```powershell
.venv\\Scripts\\Activate.ps1
```

Önce ortam değişkenlerini ayarla:

```bash
SECRET_KEY=uzun-rastgele-bir-deger
ADMIN_USERNAME=admin
ADMIN_PASSWORD=guclu-bir-sifre
```

Ardından:

```bash
python app.py
```

Panel: http://127.0.0.1:5000

## Render dağıtımı

1. Render'da **New + → Web Service** seç.
2. GitHub'daki `kaplumbiktiktok` deposunu bağla.
3. Runtime: **Python**.
4. Build Command: `pip install -r requirements.txt`.
5. Start Command: `gunicorn app:app`.
6. Environment bölümünde `SECRET_KEY`, `ADMIN_USERNAME` ve `ADMIN_PASSWORD` değerlerini tanımla.
7. `COOKIE_SECURE=1` ayarla (HTTPS üzerinde).
8. Kalıcı SQLite verisi için Render'ın kalıcı diskini bağla ve `DATABASE_PATH` değerini disk içindeki bir dosya yoluna ayarla.

**Güvenlik:** Gerçek şifreleri veya anahtarları GitHub dosyalarına yazma. Varsayılan SECRET_KEY yalnızca yerel geliştirme içindir; dağıtımdan önce mutlaka değiştir.

## Teknoloji

- Python / Flask
- SQLite
- HTML / CSS
- Gunicorn


## Kişiye özel cevap motoru

Kişi eşleştirmeleri `config/personality_replies.json` dosyasında tutulur. Platformdan bağımsız cevap motoru `bot/reply_engine.py` içindedir. Bir mesajda botun `@kullanıcıadı` etiketi ve tanınan kişi adı/rumuzu varsa cevap metnini döndürür.

Testleri çalıştırmak için:

```bash
python -m unittest discover -s tests
```

Bu yalnızca mesajı işleyen kural motorudur. TikTok grup sohbetinden mesaj alma veya TikTok'a cevap gönderme bağlantısı değildir. Hesap açıldıktan sonra da grup sohbeti için TikTok'un izin verdiği resmî bir entegrasyonun mevcut olup olmadığı ayrıca doğrulanmalıdır.

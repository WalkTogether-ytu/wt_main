# 🚶‍♂️ WalkTogether

> **Birlikte yürümek, birlikte büyümek!**

WalkTogether, insanları bir araya getiren, sosyal yürüyüş etkinlikleri düzenlemenizi ve katılmanızı sağlayan modern bir web platformudur.

---

## 📖 Proje Hakkında

WalkTogether, Yıldız Teknik Üniversitesi öğrencileri tarafından geliştirilen bir sosyal etkinlik platformudur. Kullanıcılar yürüyüş etkinlikleri oluşturabilir, etkinliklere katılabilir, rotalar planlayabilir ve topluluk içinde etkileşimde bulunabilir.

### ✨ Özellikler

- 🎯 **Etkinlik Yönetimi**: Yürüyüş etkinlikleri oluşturma ve katılma
- 🗺️ **Rota Planlama**: Harita entegrasyonu ile rota belirleme
- 👥 **Sosyal Etkileşim**: Kullanıcı profilleri ve rozet sistemi
- 🏆 **Başarı Rozetleri**: Kullanıcılar için motivasyon artırıcı rozet sistemi
- 👨‍💼 **Admin Paneli**: Etkinlik ve kullanıcı yönetimi için gelişmiş admin paneli
- 📊 **Dashboard**: Kişiselleştirilmiş kullanıcı paneli

---

## 🛠️ Teknolojiler

- **Backend**: Flask (Python)
- **Veritabanı**: PostgreSQL
- **Frontend**: HTML, CSS, JavaScript
- **Harita**: Leaflet.js / OpenStreetMap

---

## 📁 Proje Yapısı

```
WalkTogether/
├── app.py                 # Ana uygulama dosyası
├── db.py                  # Veritabanı bağlantı ayarları
├── requirements.txt       # Python bağımlılıkları
├── routes/                # URL yönlendirmeleri
│   ├── main.py           # Ana sayfa ve genel rotalar
│   ├── auth.py           # Kullanıcı girişi ve kayıt
│   ├── events.py         # Etkinlik yönetimi
│   ├── admin.py          # Admin panel rotaları
│   └── social.py         # Sosyal etkileşim rotaları
├── templates/            # HTML şablonları
│   ├── landing.html      # Giriş sayfası
│   ├── dashboard.html    # Kullanıcı paneli
│   ├── create_event.html # Etkinlik oluşturma
│   ├── admin_panel.html  # Admin paneli
│   └── admin_create_route.html
└── static/               # CSS, JS ve görseller
    └── uploads/badges/   # Rozet görselleri
```

---

## 🚀 Kurulum

### Gereksinimler

- Python 3.8+
- PostgreSQL

### Adımlar

1. **Depoyu klonlayın**
   ```bash
   git clone https://github.com/WalkTogether-ytu/WalkTogether.git
   cd WalkTogether
   ```

2. **Sanal ortam oluşturun**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Bağımlılıkları yükleyin**
   ```bash
   pip install -r requirements.txt
   ```

4. **Veritabanını yapılandırın**
   - PostgreSQL veritabanı oluşturun
   - `db.py` dosyasındaki bağlantı ayarlarını düzenleyin

5. **Uygulamayı başlatın**
   ```bash
   python app.py
   ```

6. **Tarayıcınızda açın**
   ```
   http://localhost:5000
   ```

---

## 👥 Katkıda Bulunma

Katkılarınızı bekliyoruz! Lütfen şu adımları izleyin:

1. Bu depoyu fork edin
2. Yeni bir branch oluşturun (`git checkout -b feature/yeniOzellik`)
3. Değişikliklerinizi commit edin (`git commit -am 'Yeni özellik eklendi'`)
4. Branch'inizi push edin (`git push origin feature/yeniOzellik`)
5. Pull Request oluşturun

---

## 📝 Lisans

Bu proje MIT lisansı altında lisanslanmıştır.

---

## 📧 İletişim

- **Organizasyon**: [WalkTogether-ytu](https://github.com/WalkTogether-ytu)
- **Yıldız Teknik Üniversitesi**

---

<div align="center">
  
**⭐ Projeyi beğendiyseniz yıldız vermeyi unutmayın! ⭐**

Made with ❤️ by YTU Students

</div>

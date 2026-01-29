# 🌟 Stars Shop Bot - Professional Version

Telegram Stars sotish uchun professional bot tizimi.

## ✨ Asosiy Funksiyalar

### 👤 Foydalanuvchi
- ⭐ Profil/Post uchun Stars sotib olish
- 🎁 Gift sotib olish (15 xil)
- 👑 VIP obuna (chegirmalar bilan)
- 💰 Ichki balans tizimi
- 🔗 Referal tizimi (faqat O'zbek/Rus)
- 📞 Admin bilan aloqa (Ticket)
- 📋 Buyurtmalar tarixi
- 💳 2 xil to'lov: Bot hisobi yoki Karta

### 👨‍💼 Admin
- 🧾 Buyurtmalarni boshqarish
- 💰 Foydalanuvchi balansini boshqarish
- 👑 VIP berish/bekor qilish
- 📊 Real-time statistika
- 📨 Broadcast (Hammaga/VIP)
- 💬 Support ticketlar
- ⚙️ Sozlamalar (narxlar, chegirmalar)

## 🏗️ Arxitektura

```
project/
├── config.py              # Konfiguratsiya
├── database.py            # Database layer
├── utils.py               # Yordamchi funksiyalar
├── keyboards.py           # Klaviaturalar
├── services/
│   ├── order_service.py   # Buyurtma logikasi
│   ├── vip_service.py     # VIP logikasi
│   └── referral_service.py # Referal logikasi
├── handlers/
│   ├── user_handlers.py   # Foydalanuvchi
│   └── admin_handlers.py  # Admin
├── main.py                # Entry point
├── .env                   # Environment vars
├── requirements.txt       # Dependencies
└── README.md              # Bu fayl
```

## 🚀 O'rnatish

### 1. Repository clone qilish
```bash
git clone <repository_url>
cd stars_shop_bot
```

### 2. Virtual environment yaratish
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Dependencies o'rnatish
```bash
pip install -r requirements.txt
```

### 4. Environment variables sozlash
```bash
# .env.example dan .env yaratish
cp .env.example .env

# .env faylini tahrirlash
nano .env
```

`.env` faylidagi qiymatlarni to'ldiring:
```env
BOT_TOKEN=your_bot_token_here
ADMIN_ID=your_telegram_id
CARD_NUMBER=9860 1606 4118 3316
CARD_OWNER=Ism Familiya
```

### 5. Botni ishga tushirish
```bash
python main.py
```

## 📊 Database Strukturasi

### Users
- `user_id` - Telegram ID
- `username` - Username
- `full_name` - To'liq ism
- `balance` - Ichki balans (Stars)
- `is_vip` - VIP status
- `vip_expires_at` - VIP tugash vaqti
- `referral_code` - Referal kod
- `referred_by` - Kim taklif qilgan
- `total_earned_stars` - Jami topgan bonus

### Orders
- `id` - Order ID
- `user_id` - Foydalanuvchi
- `type` - profile/post/gift/vip/balance
- `amount` - Miqdor
- `price_per_star` - Narx
- `discount_percent` - Chegirma %
- `total_sum` - Jami summa
- `payment_method` - balance/card
- `status` - pending/paid/confirmed/cancelled
- `proof_msg_id` - Chek message ID

### Transactions
- `id` - Transaction ID
- `user_id` - Foydalanuvchi
- `type` - referral_bonus/purchase/admin_add
- `amount` - Miqdor (+/-)
- `description` - Tavsif
- `order_id` - Bog'liq order

## ⚙️ Sozlamalar

### Narxlar
- **Stars narxi**: 1 Stars = 1,000 so'm (sozlanadi)
- **Minimal Stars**: 50 (sozlanadi)
- **VIP chegirma**: 20% (sozlanadi)

### VIP Paketlar
| Muddat | Narx |
|--------|------|
| 1 oy | 50,000 so'm |
| 3 oy | 120,000 so'm |
| 6 oy | 200,000 so'm |
| 1 yil | 350,000 so'm |

### Gift Narxlari
| Gift | Narx |
|------|------|
| 🧸 Ayiq | 15 Stars |
| 💝 Yurak | 15 Stars |
| 🎄 Archa | 50 Stars |
| 🎁 Quti | 25 Stars |
| 🌹 Gul | 25 Stars |
| ... | ... |

### Referal Tizimi
- ✅ Faqat **O'zbek/Rus** foydalanuvchilar
- ✅ Bonus faqat **birinchi buyurtma**da
- ✅ Bonus: **5%** (sozlanadi)
- ❌ Ro'yxatdan o'tganda bonus **YO'Q**

## 🔧 Admin Buyruqlar

### Buyurtmalar
```bash
/confirm <order_id>              # Tasdiqlash
/reject <order_id> <sabab>       # Rad etish
```

### Foydalanuvchi
```bash
/addstars <user_id> <amount>     # Stars berish
/deductstars <user_id> <amount>  # Stars yechish
/vipgrant <user_id> <days>       # VIP berish
/viprevoke <user_id>             # VIP bekor qilish
```

### Statistika
```bash
/stats                           # Umumiy statistika
/broadcast                       # Xabar yuborish
```

### Support
```bash
/reply <ticket_id> <javob>       # Ticketga javob
```

## 🔐 Xavfsizlik

### Environment Variables
- ✅ Token va Admin ID `.env` da
- ✅ `.env` `.gitignore` da
- ✅ Hech qachon commit qilmang

### Database
- ✅ SQLite local faylda
- ✅ Backup muntazam oling
- ✅ Parametrlashtirilgan queries (SQL injection himoyasi)

### Input Validation
- ✅ Barcha inputlar tekshiriladi
- ✅ Min/Max limitlar
- ✅ Type checking

## 📈 Monitoring

### Loglar
- `bot.log` faylida barcha eventlar
- Xato darajalari: INFO, WARNING, ERROR
- Har bir buyurtma loglangan

### Statistika
- Real-time dashboard admin panelda
- Kunlik/Haftalik hisobotlar
- User activity tracking

## 🆘 Muammolarni Hal Qilish

### Bot ishlamayapti
```bash
# Loglarni tekshiring
tail -f bot.log

# Token to'g'riligini tekshiring
echo $BOT_TOKEN

# Internetni tekshiring
ping telegram.org
```

### Database xatosi
```bash
# Database backup
cp stars_shop.db stars_shop.db.backup

# Qayta init
rm stars_shop.db
python main.py
```

### Module topilmadi
```bash
# Dependencies qayta o'rnatish
pip install -r requirements.txt --force-reinstall
```

## 📞 Qo'llab-quvvatlash

Muammo yoki savol bo'lsa:
1. Loglarni tekshiring (`bot.log`)
2. Issue oching GitHub da
3. Telegram: @your_support_channel

## 📝 Changelog

### v1.0.0 (2025-01-16)
- ✅ Modulli arxitektura
- ✅ VIP tizimi
- ✅ Referal (O'zbek/Rus)
- ✅ Bekor qilish (pul qaytarish)
- ✅ Admin panel
- ✅ Support tickets
- ✅ Professional logging

## 📜 License

MIT License - O'zingiz uchun erkin foydalaning!

## 👨‍💻 Muallif

Yaratuvchi: Professional Bot Developer
Sana: 2025

---

**⭐ Agar foydali bo'lsa, star bering!**
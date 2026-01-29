"""
Stars Shop Bot - Konfiguratsiya
"""
import os
from typing import Dict, Any
import json

class Config:
    """Asosiy konfiguratsiya"""
    
    # Bot sozlamalari
    BOT_TOKEN = os.getenv('BOT_TOKEN', '8428287396:AAFoOQEbA8uteR8h1yZeHX_P9S19DxfmVNY')
    ADMIN_ID = int(os.getenv('ADMIN_ID', '7003178192'))
    
    # To'lov ma'lumotlari
    CARD_NUMBER = os.getenv('CARD_NUMBER', '9860160641183316')
    CARD_OWNER = os.getenv('CARD_OWNER', 'Toshboltayev ILHOMBEK')
    
    # Database
    DB_PATH = os.getenv('DB_PATH', 'stars_shop.db')
    
    # Rate limiting
    MAX_BROADCAST_PER_SECOND = 30
    MAX_REFERRALS_PER_DAY = 50
    
    # Cache TTL (seconds)
    CACHE_TTL = 300  # 5 daqiqa
    
    # Logging
    LOG_FILE = 'bot.log'
    LOG_LEVEL = 'INFO'
    
    @classmethod
    def validate(cls) -> bool:
        """Konfiguratsiyani tekshirish"""
        if not cls.BOT_TOKEN:
            raise ValueError("BOT_TOKEN  O'qilmadi!")
        if not cls.ADMIN_ID:
            raise ValueError("ADMIN_ID O'qilmadi!")
        return True


class Constants:
    """O'zgarmas qiymatlar"""
    
    # Order statuslar
    ORDER_STATUS = {
        'PENDING': 'pending',
        'PAID': 'paid',
        'CONFIRMED': 'confirmed',
        'CANCELLED': 'cancelled'
    }
    
    # Transaction turlari
    TRANSACTION_TYPES = {
        'REFERRAL_BONUS': 'referral_bonus',
        'PURCHASE': 'purchase',
        'ADMIN_ADD': 'admin_add',
        'ADMIN_DEDUCT': 'admin_deduct',
        'VIP_PURCHASE': 'vip_purchase'
    }
    
    # Order turlari
    ORDER_TYPES = {
        'PROFILE': 'profile',
        'POST': 'post',
        'GIFT': 'gift',
        'VIP': 'vip',
        'BALANCE': 'balance'
    }
    
    # Payment metodlari
    PAYMENT_METHODS = {
        'BALANCE': 'balance',
        'CARD': 'card'
    }
    
    # VIP muddatlari (kunlarda)
    VIP_DURATIONS = {
        '1_month': 30,
        '3_months': 90,
        '6_months': 180,
        '1_year': 365
    }
    
    # Support ticket statuslari
    TICKET_STATUS = {
        'OPEN': 'open',
        'ANSWERED': 'answered',
        'CLOSED': 'closed'
    }
    
    # Emoji
    EMOJI = {
        'star': '⭐',
        'vip': '👑',
        'gift': '🎁',
        'money': '💰',
        'card': '💳',
        'check': '✅',
        'cross': '❌',
        'warning': '⚠️',
        'info': 'ℹ️',
        'link': '🔗',
        'profile': '👤',
        'admin': '👨‍💼',
        'support': '💬',
        'stats': '📊'
    }


class DefaultSettings:
    """Standart sozlamalar"""
    
    # Asosiy narxlar
    STAR_PRICE = 1000  # 1 Stars = 1000 so'm
    MIN_STARS = 50
    POST_MIN = 50
    
    # VIP sozlamalari
    VIP_DISCOUNT = 20  # Foiz
    VIP_PRICES = {
        '1_month': 50000,
        '3_months': 120000,
        '6_months': 200000,
        '1_year': 350000
    }
    
    # Referal sozlamalari
    REFERRAL_BONUS_REGISTRATION = 10  # Stars
    REFERRAL_BONUS_FIRST_ORDER = 5    # Foiz
    REFERRAL_BONUS_EVERY_ORDER = 2    # Foiz
    
    # Gift narxlari (Stars)
    GIFT_PRICES = {
        'tree': 50,
        'heart': 15,
        'bear': 50,
        'box': 25,
        'rose': 25,
        'cake': 50,
        'bouquet': 50,
        'rocket': 50,
        'trophy': 100,
        'ring': 100,
        'diamond': 100,
        'champagne': 50
    }
    
    # Gift nomlari
    GIFT_NAMES = {
        'tree': '🎄 Yangi Yil Archasi',
        'heart': '💝 Sevgi Yurak',
        'bear': '🧸 Sevimli Ayiq',
        'box': '🎁 Sirli Quti',
        'rose': '🌹 Qizil Gul',
        'cake': '🎂 Tug\'ilgan kun Torti',
        'bouquet': '💐 Gul Bog\'lam',
        'rocket': '🚀 Kosmik Raketa',
        'trophy': '🏆 G\'olib Kubogi',
        'ring': '💍 Olmos Uzuk',
        'diamond': '💎 Qimmatbaho Olmos',
        'champagne': '🍾 Shampan Shishasi'
    }
    
    # Bonus sozlamalari
    BONUS_SETTINGS = {
        'registration': 0,           # Ro'yxatdan o'tganda
        'first_order': 0,            # Birinchi buyurtma
        'vip_monthly_bonus': 50,     # VIP uchun oylik bonus
        'birthday_bonus': 100        # Tug'ilgan kun bonusi
    }
    
    # Boshqa
    FORCE_SUBSCRIPTION = False
    CHANNEL_ID = None


class Messages:
    """Standart xabarlar"""
    
    WELCOME = """🌟 Stars Shop botiga xush kelibsiz!

📌 **Xizmatlar:**
• ⭐ Profil uchun Stars
• 📝 Post uchun Stars
• 🎁 Turli xil giftlar
• 👑 VIP obuna

💎 **Narx:** 1 Stars = {star_price:,} so'm
{subscription_text}

👇 Quyidagi tugmalardan foydalaning:"""

    VIP_INFO = """👑 **VIP OBUNA AFZALLIKLARI**

✨ VIP a'zo bo'lib, quyidagilardan bahramand bo'ling:

🎯 **CHEGIRMALAR:**
• {discount}% chegirma barcha xaridlarda
• Maxsus VIP narxlar

🎁 **BONUSLAR:**
• Oylik bonus Stars
• Tug'ilgan kun bonusi
• Maxsus takliflar

⚡ **USTUVORLIK:**
• Tezkor qo'llab-quvvatlash
• Birinchi bo'lib yangi funksiyalar

📅 **NARXLAR:**
"""

    REFERRAL_INFO = """🔗 **REFERAL TIZIMI**

Do'stlaringizni taklif qiling va bonus Stars oling!

💰 **BONUSLAR:**
• Ro'yxatdan o'tsa: {reg_bonus} ⭐
• Birinchi xarid: {first_order}% bonus
• Har xarid: {every_order}% bonus

📊 **SIZNING STATISTIKANGIZ:**
• Taklif qilganlar: {invited} ta
• Jami topilgan: {total_earned} ⭐

🔗 **Sizning linkingiz:**
{referral_link}

📤 [Linkni ulashish] tugmasini bosing!"""

    HOW_IT_WORKS = f"""📖 **QANDAY ISHLAYDI:**

1️⃣ **Buyurtma berish:**
   • Mahsulot turini tanlang
   • Miqdorni kiriting
   • Narx ko'rsatiladi

2️⃣ **To'lov:**
   • Bot hisobi (balans)
   • Karta orqali (chek yuklash)

3️⃣ **Tasdiqlash:**
   • Admin tekshiradi
   • Mahsulot yetkaziladi

⏳ **Jarayon:** 5-30 daqiqa
🔒 **Kafolat:** 100% xavfsiz"""

    ADMIN_HELP = """⚙️ **ADMIN PANEL**

📋 **MAVJUD BUYRUQLAR:**

**Buyurtmalar:**
/confirm <order_id> - Tasdiqlash
/reject <order_id> <sabab> - Rad etish

**Foydalanuvchi:**
/addstars <user_id> <amount> - Stars berish
/deductstars <user_id> <amount> - Yechish
/vipgrant <user_id> <days> - VIP berish
/viprevoke <user_id> - VIP bekor qilish

**Statistika:**
/stats - Umumiy statistika
/users - Foydalanuvchilar
/orders - Buyurtmalar

**Boshqa:**
/broadcast - Xabar yuborish
/settings - Sozlamalar"""
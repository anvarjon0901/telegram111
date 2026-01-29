"""
Stars Shop Bot - Utility Functions
Markdown xatosi tuzatilgan versiya
"""
from datetime import datetime
from typing import Optional, Callable, Any
from functools import wraps
import logging
import time
from config import Config, Constants

logger = logging.getLogger(__name__)


# ============ FORMATTING ============

def format_time(timestamp: int) -> str:
    """Timestamp ni formatlash"""
    try:
        return datetime.fromtimestamp(timestamp).strftime("%d.%m.%Y %H:%M")
    except:
        return "Noma'lum"


def format_date(timestamp: int) -> str:
    """Faqat sana"""
    try:
        return datetime.fromtimestamp(timestamp).strftime("%d.%m.%Y")
    except:
        return "Noma'lum"


def format_money(amount: int) -> str:
    """Pulni formatlash"""
    return f"{amount:,}".replace(",", " ")


def format_stars(amount: int) -> str:
    """Stars formati"""
    return f"{amount} {Constants.EMOJI['star']}"


def format_duration(seconds: int) -> str:
    """Vaqt oralig'ini formatlash"""
    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60
    
    if days > 0:
        return f"{days} kun"
    elif hours > 0:
        return f"{hours} soat"
    else:
        return f"{minutes} daqiqa"


def get_username(user) -> str:
    """Foydalanuvchi nomini olish"""
    if hasattr(user, 'username') and user.username:
        return f"@{user.username}"
    elif hasattr(user, 'full_name'):
        return user.full_name or "Foydalanuvchi"
    return "Foydalanuvchi"


def escape_markdown(text: str) -> str:
    """Markdown maxsus belgilarini escape qilish"""
    if not text:
        return ""
    # Telegram Markdown maxsus belgilari
    special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in special_chars:
        text = str(text).replace(char, f'\\{char}')
    return text


# ============ VALIDATION ============

def validate_amount(amount: str, min_val: int = 1, max_val: int = 100000) -> Optional[int]:
    """Miqdorni tekshirish"""
    try:
        num = int(amount.strip())
        if min_val <= num <= max_val:
            return num
        return None
    except:
        return None


def validate_user_id(user_id: str) -> Optional[int]:
    """User ID tekshirish"""
    try:
        uid = int(user_id.strip())
        if uid > 0:
            return uid
        return None
    except:
        return None


def validate_percent(percent: str) -> Optional[int]:
    """Foiz tekshirish"""
    try:
        p = int(percent.strip())
        if 0 <= p <= 100:
            return p
        return None
    except:
        return None


# ============ CALCULATIONS ============

def calculate_price(amount: int, star_price: int, 
                   discount_percent: int = 0) -> dict:
    """Narxni hisoblash"""
    base_price = amount * star_price
    discount_amount = int(base_price * discount_percent / 100)
    final_price = base_price - discount_amount
    
    return {
        'base': base_price,
        'discount': discount_amount,
        'final': final_price,
        'discount_percent': discount_percent
    }


def calculate_referral_bonus(order_amount: int, bonus_percent: int) -> int:
    """Referal bonusini hisoblash"""
    return int(order_amount * bonus_percent / 100)


def calculate_vip_expiry(current_time: int, duration_days: int) -> int:
    """VIP tugash vaqtini hisoblash"""
    return current_time + (duration_days * 86400)


def is_vip_active(user_data: dict) -> bool:
    """VIP faolligini tekshirish"""
    if not user_data.get('is_vip'):
        return False
    
    vip_expires = user_data.get('vip_expires_at', 0)
    return vip_expires > int(time.time())


def get_vip_days_left(user_data: dict) -> int:
    """VIP qolgan kunlar"""
    if not is_vip_active(user_data):
        return 0
    
    vip_expires = user_data.get('vip_expires_at', 0)
    seconds_left = vip_expires - int(time.time())
    return max(0, seconds_left // 86400)


# ============ DECORATORS ============

def admin_only(func: Callable) -> Callable:
    """Faqat admin uchun"""
    @wraps(func)
    def wrapper(message, *args, **kwargs):
        if message.from_user.id != Config.ADMIN_ID:
            return
        return func(message, *args, **kwargs)
    return wrapper


def log_action(action_name: str):
    """Actionni loglash"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger.info(f"Action: {action_name}")
            try:
                result = func(*args, **kwargs)
                logger.info(f"Action {action_name} - SUCCESS")
                return result
            except Exception as e:
                logger.error(f"Action {action_name} - ERROR: {e}")
                raise
        return wrapper
    return decorator


def rate_limit(max_calls: int, period: int):
    """Rate limiting decorator"""
    calls = {}
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(message, *args, **kwargs):
            user_id = message.from_user.id
            current_time = time.time()
            
            # Clean old calls
            if user_id in calls:
                calls[user_id] = [t for t in calls[user_id] if current_time - t < period]
            
            # Check limit
            if user_id in calls and len(calls[user_id]) >= max_calls:
                return None
            
            # Add call
            if user_id not in calls:
                calls[user_id] = []
            calls[user_id].append(current_time)
            
            return func(message, *args, **kwargs)
        return wrapper
    return decorator


# ============ TEXT HELPERS ============

def truncate_text(text: str, max_length: int = 100) -> str:
    """Matnni qisqartirish"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def build_progress_bar(current: int, total: int, length: int = 10) -> str:
    """Progress bar yaratish"""
    if total == 0:
        return "▱" * length
    
    filled = int((current / total) * length)
    return "▰" * filled + "▱" * (length - filled)


# ============ DATA HELPERS ============

def chunk_list(lst: list, chunk_size: int) -> list:
    """Listni bo'laklarga bo'lish"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def generate_order_text(order: dict, user_data: dict = None) -> str:
    """Buyurtma matnini yaratish - MARKDOWN XATOSIZ"""
    from config import DefaultSettings
    
    order_type_names = {
        'profile': 'Profil uchun Stars',
        'post': 'Post uchun Stars',
        'gift': 'Gift',
        'vip': 'VIP Obuna',
        'balance': 'Balans to\'ldirish'
    }
    
    status_emoji = {
        'pending': '⏳',
        'paid': '💸',
        'confirmed': '✅',
        'cancelled': '❌'
    }
    
    # MUHIM: Markdown belgisiz text
    text = f"Buyurtma #{order['id']}\n\n"
    
    # Type and details
    order_type = order_type_names.get(order['type'], order['type'])
    text += f"Turi: {order_type}\n"
    
    if order['type'] == 'gift' and order['detail']:
        gift_name = DefaultSettings.GIFT_NAMES.get(order['detail'], 'Gift')
        text += f"Gift: {gift_name}\n"
    
    # Amount
    if order['type'] != 'vip':
        text += f"Miqdor: {order['amount']} Stars\n"
    
    # Price
    text += f"Narx: {format_money(order['price_per_star'])} so'm/Stars\n"
    
    if order['discount_percent'] > 0:
        text += f"Chegirma: {order['discount_percent']}%\n"
    
    text += f"Jami: {format_money(order['total_sum'])} so'm\n\n"
    
    # Status
    status_text = {
        'pending': 'Kutilmoqda',
        'paid': 'To\'langan',
        'confirmed': 'Tasdiqlangan',
        'cancelled': 'Bekor qilingan'
    }
    
    emoji = status_emoji.get(order['status'], '❓')
    text += f"{emoji} Status: {status_text.get(order['status'], order['status'])}\n"
    
    # Dates
    text += f"Yaratilgan: {format_time(order['created_at'])}\n"
    
    if order['confirmed_at']:
        text += f"Tasdiqlangan: {format_time(order['confirmed_at'])}\n"
    
    # Payment method
    payment_text = 'Bot hisobi' if order['payment_method'] == 'balance' else 'Karta'
    text += f"To\'lov: {payment_text}\n"
    
    # Admin note
    if order.get('admin_note'):
        text += f"\nIzoh: {order['admin_note']}\n"
    
    return text


def generate_user_profile_text(user_data: dict, settings: dict) -> str:
    """Foydalanuvchi profil matnini yaratish - MARKDOWN XATOSIZ"""
    text = f"PROFIL\n\n"
    
    # Basic info
    text += f"ID: {user_data['user_id']}\n"
    
    if user_data['username']:
        text += f"Username: @{user_data['username']}\n"
    
    text += f"Ism: {user_data['full_name']}\n\n"
    
    # Balance
    text += f"Balans: {user_data['balance']} Stars\n"
    
    # VIP status
    if is_vip_active(user_data):
        days_left = get_vip_days_left(user_data)
        text += f"Status: VIP ({days_left} kun qoldi)\n"
        text += f"Chegirma: {settings['vip_discount']}%\n"
    else:
        text += f"Status: Oddiy\n"
    
    # Referral
    text += f"\nReferal:\n"
    text += f"- Taklif qilganlar: {user_data.get('total_referrals', 0)} ta\n"
    text += f"- Jami topilgan: {user_data['total_earned_stars']} Stars\n"
    
    # Registration date
    text += f"\nRo\'yxatdan o\'tgan: {format_time(user_data['created_at'])}\n"
    
    return text


def generate_stats_text(stats: dict, settings: dict) -> str:
    """Statistika matnini yaratish - MARKDOWN XATOSIZ"""
    text = "UMUMIY STATISTIKA\n\n"
    
    # Users
    text += "Foydalanuvchilar:\n"
    text += f"- Jami: {stats.get('total_users', 0)}\n"
    text += f"- VIP: {stats.get('vip_users', 0)}\n"
    
    if stats.get('total_users', 0) > 0:
        vip_percent = (stats.get('vip_users', 0) / stats.get('total_users', 1)) * 100
        text += f"- VIP foiz: {vip_percent:.1f}%\n"
    
    text += "\n"
    
    # Orders
    text += "Buyurtmalar:\n"
    text += f"- Jami: {stats.get('total_orders', 0)}\n"
    text += f"- Kutilmoqda: {stats.get('pending_orders', 0)}\n"
    text += f"- To\'langan: {stats.get('paid_orders', 0)}\n"
    text += f"- Tasdiqlangan: {stats.get('confirmed_orders', 0)}\n\n"
    
    # Revenue
    text += "Daromad:\n"
    text += f"- Jami: {format_money(stats.get('total_revenue', 0))} so'm\n\n"
    
    # Support
    text += "Qo\'llab-quvvatlash:\n"
    text += f"- Ochiq ticketlar: {stats.get('open_tickets', 0)}\n\n"
    
    # Settings
    text += "Sozlamalar:\n"
    text += f"- Stars narxi: {format_money(settings.get('star_price', 0))} so'm\n"
    text += f"- VIP chegirma: {settings.get('vip_discount', 0)}%\n"
    
    return text


# ============ REFERRAL HELPERS ============

def generate_referral_link(bot_username: str, referral_code: str) -> str:
    """Referal link yaratish"""
    return f"https://t.me/{bot_username}?start={referral_code}"


def parse_referral_code(start_payload: str) -> Optional[str]:
    """Start parametridan referal kodni ajratish"""
    if start_payload and start_payload.startswith('ref_'):
        return start_payload
    return None


# ============ ORDER HELPERS ============

def get_order_type_name(order_type: str) -> str:
    """Buyurtma turi nomini olish"""
    names = {
        'profile': 'Profil Stars',
        'post': 'Post Stars',
        'gift': 'Gift',
        'vip': 'VIP Obuna',
        'balance': 'Balans'
    }
    return names.get(order_type, order_type)


def get_payment_method_name(payment_method: str) -> str:
    """To'lov usuli nomini olish"""
    names = {
        'balance': 'Bot hisobi',
        'card': 'Karta orqali'
    }
    return names.get(payment_method, payment_method)


# ============ ERROR MESSAGES ============

ERROR_MESSAGES = {
    'not_number': '❗ Iltimos, faqat raqam kiriting!',
    'invalid_amount': '❗ Noto\'g\'ri miqdor!',
    'insufficient_balance': '❗ Balansingizda yetarli Stars yo\'q!',
    'min_amount': '❗ Minimal miqdor: {min_val}',
    'max_amount': '❗ Maksimal miqdor: {max_val}',
    'order_not_found': '❗ Buyurtma topilmadi!',
    'user_not_found': '❗ Foydalanuvchi topilmadi!',
    'invalid_status': '❗ Noto\'g\'ri status!',
    'already_processed': '❗ Bu buyurtma allaqachon ishlov berilgan!',
    'system_error': '❗ Tizim xatosi! Iltimos, keyinroq urinib ko\'ring.',
    'no_active_order': '❗ Sizda faol buyurtma yo\'q!',
    'rate_limit': '❗ Juda ko\'p so\'rov! Iltimos, kutib turing.'
}


def get_error_message(error_key: str, **kwargs) -> str:
    """Error xabarini olish"""
    message = ERROR_MESSAGES.get(error_key, ERROR_MESSAGES['system_error'])
    return message.format(**kwargs)


# ============ SUCCESS MESSAGES ============

SUCCESS_MESSAGES = {
    'order_created': '✅ Buyurtma yaratildi! ID: #{order_id}',
    'payment_received': '✅ To\'lov qabul qilindi! Tekshiruv kutilmoqda...',
    'order_confirmed': '✅ Buyurtmangiz tasdiqlandi!',
    'balance_added': '✅ Balansingiz to\'ldirildi!',
    'vip_activated': '👑 VIP status faollashtirildi!',
    'settings_updated': '✅ Sozlamalar yangilandi!',
    'message_sent': '✅ Xabar yuborildi!'
}


def get_success_message(success_key: str, **kwargs) -> str:
    """Success xabarini olish"""
    message = SUCCESS_MESSAGES.get(success_key, '✅ Muvaffaqiyatli!')
    return message.format(**kwargs)
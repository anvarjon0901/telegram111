"""
Stars Shop Bot - Keyboard Generators
Yangilangan versiya - Gift username input bilan
"""
from telebot import types
from typing import Optional, List
from config import Config, Constants, DefaultSettings


# ============ MAIN MENUS ============

def main_menu_kb(is_admin: bool = False) -> types.ReplyKeyboardMarkup:
    """Asosiy menyu"""
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    
    kb.add("⭐ Profil uchun Stars", "📝 Post uchun Stars")
    kb.add("🎁 Giftlar", "👑 VIP Obuna")
    kb.add("💼 Mening hisobim", "🔗 Referal tizimi")
    kb.add("ℹ️ Qanday ishlaydi", "📞 Admin bilan bog'lanish")
    
    if is_admin:
        kb.add("⚙️ Admin panel")
    
    return kb


def back_to_main_kb() -> types.ReplyKeyboardMarkup:
    """Asosiy menyuga qaytish"""
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("🏠 Asosiy menyu")
    return kb


# ============ QUANTITY KEYBOARDS ============

def quantity_kb(min_val: int = 50) -> types.InlineKeyboardMarkup:
    """Miqdor tanlash klaviaturasi"""
    kb = types.InlineKeyboardMarkup(row_width=3)
    
    quantities = [50, 100, 250, 500, 1000, 2000, 5000]
    buttons = [
        types.InlineKeyboardButton(f"{q}⭐", callback_data=f"qty:{q}")
        for q in quantities if q >= min_val
    ]
    
    kb.add(*buttons)
    kb.add(types.InlineKeyboardButton("♾ Boshqa miqdor", callback_data="qty:custom"))
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="back_to_main"))
    
    return kb


# ============ PAYMENT KEYBOARDS ============

def payment_method_kb(has_balance: bool = False, 
                     required_amount: int = 0) -> types.InlineKeyboardMarkup:
    """To'lov usulini tanlash"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    if has_balance:
        kb.add(types.InlineKeyboardButton(
            f"💰 Bot hisobi ({required_amount}⭐)",
            callback_data="pay:balance"
        ))
    
    kb.add(types.InlineKeyboardButton(
        "💳 Karta orqali",
        callback_data="pay:card"
    ))
    
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="back_to_main"))
    
    return kb


def payment_confirmation_kb(order_id: int) -> types.InlineKeyboardMarkup:
    """To'lovni tasdiqlash"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.add(
        types.InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"confirm_pay:{order_id}"),
        types.InlineKeyboardButton("❌ Bekor qilish", callback_data=f"cancel_pay:{order_id}")
    )
    
    return kb


# ============ GIFT KEYBOARDS ============

def gifts_kb(gift_prices: dict) -> types.InlineKeyboardMarkup:
    """Giftlar klaviaturasi"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    for key, name in DefaultSettings.GIFT_NAMES.items():
        price = gift_prices.get(key, 50)
        kb.add(types.InlineKeyboardButton(
            f"{name.split()[0]} {price}⭐",
            callback_data=f"gift:{key}"
        ))
    
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="back_to_main"))
    
    return kb


# ============ VIP KEYBOARDS ============

def vip_packages_kb(vip_prices: dict, star_price: int) -> types.InlineKeyboardMarkup:
    """VIP paketlar"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    packages = {
        '1_month': '1 oy',
        '3_months': '3 oy',
        '6_months': '6 oy',
        '1_year': '1 yil'
    }
    
    for key, name in packages.items():
        price_sum = vip_prices.get(key, 0)
        kb.add(types.InlineKeyboardButton(
            f"{name} - {price_sum:,} so'm",
            callback_data=f"vip:{key}"
        ))
    
    kb.add(types.InlineKeyboardButton("ℹ️ VIP haqida", callback_data="vip:info"))
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="back_to_main"))
    
    return kb


# ============ PROFILE KEYBOARDS ============

def profile_kb(is_vip: bool = False) -> types.InlineKeyboardMarkup:
    """Profil klaviaturasi"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.row(
        types.InlineKeyboardButton("💳 Balansni to'ldirish", callback_data="profile:topup"),
        types.InlineKeyboardButton("📋 Buyurtmalar", callback_data="profile:orders")
    )
    
    kb.row(
        types.InlineKeyboardButton("📊 Tranzaksiyalar", callback_data="profile:transactions"),
        types.InlineKeyboardButton("🔗 Referal", callback_data="profile:referral")
    )
    
    if not is_vip:
        kb.add(types.InlineKeyboardButton("👑 VIP bo'lish", callback_data="profile:vip"))
    
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="back_to_main"))
    
    return kb


def balance_topup_kb() -> types.InlineKeyboardMarkup:
    """Balans to'ldirish - SUMMA bilan"""
    kb = types.InlineKeyboardMarkup(row_width=3)
    
    # Summa variantlari (so'mda)
    amounts_sum = [10000, 25000, 50000, 100000, 250000, 500000]
    buttons = []
    
    for amount_sum in amounts_sum:
        # Summani Stars ga o'tkazish (1 Stars = 1000 so'm)
        stars = amount_sum // 1000
        buttons.append(
            types.InlineKeyboardButton(
                f"{amount_sum:,} so'm",
                callback_data=f"topup:{stars}"
            )
        )
    
    kb.add(*buttons)
    kb.add(types.InlineKeyboardButton("♾ Boshqa summa", callback_data="topup:custom"))
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="profile:back"))
    
    return kb


# ============ REFERRAL KEYBOARDS ============

def referral_kb(referral_link: str) -> types.InlineKeyboardMarkup:
    """Referal klaviaturasi"""
    kb = types.InlineKeyboardMarkup(row_width=1)
    
    kb.add(types.InlineKeyboardButton(
        "📤 Linkni ulashish",
        url=f"https://t.me/share/url?url={referral_link}&text=Stars Shop botiga qo'shiling!"
    ))
    
    kb.add(types.InlineKeyboardButton("📊 Statistika", callback_data="referral:stats"))
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="back_to_main"))
    
    return kb


# ============ ORDERS LIST KEYBOARDS ============

def orders_list_kb(page: int = 0, total_pages: int = 1) -> types.InlineKeyboardMarkup:
    """Buyurtmalar ro'yxati"""
    kb = types.InlineKeyboardMarkup(row_width=3)
    
    # Pagination
    nav_buttons = []
    if page > 0:
        nav_buttons.append(types.InlineKeyboardButton("⬅️", callback_data=f"orders:page:{page-1}"))
    
    nav_buttons.append(types.InlineKeyboardButton(f"{page+1}/{total_pages}", callback_data="orders:noop"))
    
    if page < total_pages - 1:
        nav_buttons.append(types.InlineKeyboardButton("➡️", callback_data=f"orders:page:{page+1}"))
    
    if nav_buttons:
        kb.row(*nav_buttons)
    
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="profile:back"))
    
    return kb


def order_detail_kb(order_id: int, status: str) -> types.InlineKeyboardMarkup:
    """Buyurtma tafsilotlari"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    if status == 'pending':
        kb.add(types.InlineKeyboardButton("❌ Bekor qilish", callback_data=f"order:cancel:{order_id}"))
    
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="profile:orders"))
    
    return kb


# ============ ADMIN KEYBOARDS ============

def admin_main_kb() -> types.InlineKeyboardMarkup:
    """Admin asosiy menyu"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.row(
        types.InlineKeyboardButton("📊 Statistika", callback_data="admin:stats"),
        types.InlineKeyboardButton("⚙️ Sozlamalar", callback_data="admin:settings")
    )
    
    kb.row(
        types.InlineKeyboardButton("🧾 Buyurtmalar", callback_data="admin:orders"),
        types.InlineKeyboardButton("👥 Foydalanuvchilar", callback_data="admin:users")
    )
    
    kb.row(
        types.InlineKeyboardButton("💬 Qo'llab-quvvatlash", callback_data="admin:support"),
        types.InlineKeyboardButton("📨 Xabar yuborish", callback_data="admin:broadcast")
    )
    
    kb.row(
        types.InlineKeyboardButton("💳 Narxlar", callback_data="admin:prices"),
        types.InlineKeyboardButton("🎁 Bonuslar", callback_data="admin:bonuses")
    )
    
    return kb


def admin_settings_kb() -> types.InlineKeyboardMarkup:
    """Admin sozlamalar"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.row(
        types.InlineKeyboardButton("⭐ Stars narxi", callback_data="settings:star_price"),
        types.InlineKeyboardButton("👑 VIP sozlamalar", callback_data="settings:vip")
    )
    
    kb.row(
        types.InlineKeyboardButton("🔗 Referal", callback_data="settings:referral"),
        types.InlineKeyboardButton("🎁 Giftlar", callback_data="settings:gifts")
    )
    
    kb.row(
        types.InlineKeyboardButton("📢 Kanal", callback_data="settings:channel"),
        types.InlineKeyboardButton("🔒 Obuna", callback_data="settings:subscription")
    )
    
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="admin:back"))
    
    return kb


def admin_prices_kb(settings: dict) -> types.InlineKeyboardMarkup:
    """Admin narxlar"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.row(
        types.InlineKeyboardButton(
            f"⭐ Narx: {settings['star_price']:,}",
            callback_data="price:star"
        ),
        types.InlineKeyboardButton("✏️", callback_data="price:star:edit")
    )
    
    kb.row(
        types.InlineKeyboardButton(
            f"Profil min: {settings['min_stars']}",
            callback_data="price:min_stars"
        ),
        types.InlineKeyboardButton("✏️", callback_data="price:min_stars:edit")
    )
    
    kb.row(
        types.InlineKeyboardButton(
            f"Post min: {settings['post_min']}",
            callback_data="price:post_min"
        ),
        types.InlineKeyboardButton("✏️", callback_data="price:post_min:edit")
    )
    
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="admin:settings"))
    
    return kb


def admin_vip_settings_kb(settings: dict) -> types.InlineKeyboardMarkup:
    """Admin VIP sozlamalar"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.row(
        types.InlineKeyboardButton(
            f"Chegirma: {settings['vip_discount']}%",
            callback_data="vip:discount"
        ),
        types.InlineKeyboardButton("✏️", callback_data="vip:discount:edit")
    )
    
    kb.add(types.InlineKeyboardButton("💳 VIP narxlari", callback_data="vip:prices"))
    kb.add(types.InlineKeyboardButton("👑 VIP foydalanuvchilar", callback_data="vip:users"))
    
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="admin:settings"))
    
    return kb


def admin_orders_kb() -> types.InlineKeyboardMarkup:
    """Admin buyurtmalar"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.row(
        types.InlineKeyboardButton("⏳ Kutilmoqda", callback_data="orders:pending"),
        types.InlineKeyboardButton("💸 To'langan", callback_data="orders:paid")
    )
    
    kb.row(
        types.InlineKeyboardButton("✅ Tasdiqlangan", callback_data="orders:confirmed"),
        types.InlineKeyboardButton("❌ Bekor", callback_data="orders:cancelled")
    )
    
    kb.add(types.InlineKeyboardButton("📊 Barchasi", callback_data="orders:all"))
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="admin:back"))
    
    return kb


def admin_order_actions_kb(order_id: int, status: str) -> types.InlineKeyboardMarkup:
    """Admin buyurtma harakatlari"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    if status == 'paid':
        kb.row(
            types.InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"order:confirm:{order_id}"),
            types.InlineKeyboardButton("❌ Rad etish", callback_data=f"order:reject:{order_id}")
        )
    
    kb.add(types.InlineKeyboardButton("👤 Foydalanuvchi", callback_data=f"order:user:{order_id}"))
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="admin:orders"))
    
    return kb


def admin_broadcast_kb() -> types.InlineKeyboardMarkup:
    """Admin broadcast"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.row(
        types.InlineKeyboardButton("👥 Hammaga", callback_data="broadcast:all"),
        types.InlineKeyboardButton("👑 VIP larga", callback_data="broadcast:vip")
    )
    
    kb.add(types.InlineKeyboardButton("👤 ID bo'yicha", callback_data="broadcast:id"))
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="admin:back"))
    
    return kb


def admin_user_actions_kb(user_id: int, is_vip: bool) -> types.InlineKeyboardMarkup:
    """Admin foydalanuvchi harakatlari"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.row(
        types.InlineKeyboardButton("💰 Stars berish", callback_data=f"user:addstars:{user_id}"),
        types.InlineKeyboardButton("➖ Yechish", callback_data=f"user:deduct:{user_id}")
    )
    
    if is_vip:
        kb.add(types.InlineKeyboardButton("❌ VIP bekor qilish", callback_data=f"user:revoke_vip:{user_id}"))
    else:
        kb.add(types.InlineKeyboardButton("👑 VIP berish", callback_data=f"user:grant_vip:{user_id}"))
    
    kb.row(
        types.InlineKeyboardButton("📋 Buyurtmalar", callback_data=f"user:orders:{user_id}"),
        types.InlineKeyboardButton("📊 Tranzaksiyalar", callback_data=f"user:transactions:{user_id}")
    )
    
    kb.add(types.InlineKeyboardButton("📨 Xabar yuborish", callback_data=f"user:message:{user_id}"))
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="admin:users"))
    
    return kb


def admin_support_kb() -> types.InlineKeyboardMarkup:
    """Admin support"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.row(
        types.InlineKeyboardButton("📬 Ochiq ticketlar", callback_data="support:open"),
        types.InlineKeyboardButton("✅ Yopilgan", callback_data="support:closed")
    )
    
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="admin:back"))
    
    return kb


def admin_ticket_actions_kb(ticket_id: int, status: str) -> types.InlineKeyboardMarkup:
    """Admin ticket harakatlari"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.add(types.InlineKeyboardButton("💬 Javob berish", callback_data=f"ticket:reply:{ticket_id}"))
    
    if status != 'closed':
        kb.add(types.InlineKeyboardButton("✅ Yopish", callback_data=f"ticket:close:{ticket_id}"))
    
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data="admin:support"))
    
    return kb


# ============ CONFIRMATION KEYBOARDS ============

def confirm_kb(action: str, data: str = "") -> types.InlineKeyboardMarkup:
    """Tasdiqlash klaviaturasi"""
    kb = types.InlineKeyboardMarkup(row_width=2)
    
    kb.row(
        types.InlineKeyboardButton("✅ Ha", callback_data=f"confirm:{action}:{data}"),
        types.InlineKeyboardButton("❌ Yo'q", callback_data=f"cancel:{action}:{data}")
    )
    
    return kb


# ============ BACK BUTTONS ============

def back_kb(callback_data: str = "back_to_main") -> types.InlineKeyboardMarkup:
    """Oddiy back tugma"""
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("⬅️ Ortga", callback_data=callback_data))
    return kb


# ============ INLINE BUTTONS ============

def cancel_button() -> types.InlineKeyboardMarkup:
    """Bekor qilish tugmasi"""
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("❌ Bekor qilish", callback_data="cancel_action"))
    return kb
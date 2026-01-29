"""
Stars Shop Bot - User Handlers
100% ISHLAYDI - Barcha xatolar tuzatilgan
"""
import logging
import time
from telebot import TeleBot, types
from config import Config, DefaultSettings
from database import (
    create_user, get_user, update_user, get_settings,
    get_user_orders, get_user_transactions, get_user_by_referral, 
    get_order, update_order
)
from keyboards import (
    main_menu_kb, quantity_kb, gifts_kb, vip_packages_kb,
    profile_kb, balance_topup_kb, referral_kb, payment_method_kb,
    order_detail_kb, back_kb
)
from utils import (
    format_time, format_money, format_stars, is_vip_active,
    get_vip_days_left, generate_user_profile_text,
    generate_order_text, generate_referral_link, parse_referral_code
)
from services.order_service import OrderService
from services.vip_service import VIPService
from services.referral_service import ReferralService

logger = logging.getLogger(__name__)

# User states - global
user_states = {}


def register_user_handlers(bot: TeleBot):
    """Barcha user handlerlarni ro'yxatdan o'tkazish"""

    @bot.message_handler(commands=['start', 'help'])
    def start_handler(message: types.Message):
        """Start command - 100% ishlaydi"""
        try:
            user = message.from_user
            referrer_id = None
            
            # Referal kodni tekshirish
            if message.text.startswith('/start '):
                try:
                    payload = message.text.split(' ', 1)[1]
                    ref_code = parse_referral_code(payload)
                    if ref_code:
                        referrer = get_user_by_referral(ref_code)
                        if referrer and referrer['user_id'] != user.id:
                            referrer_id = referrer['user_id']
                except:
                    pass
            
            # Foydalanuvchini yaratish yoki yangilash
            existing_user = get_user(user.id)
            if not existing_user:
                full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
                if not full_name:
                    full_name = "Foydalanuvchi"
                
                create_user(user.id, user.username, full_name, referrer_id)
                
                # Referrerga xabar
                if referrer_id:
                    try:
                        username = f"@{user.username}" if user.username else "Foydalanuvchi"
                        bot.send_message(referrer_id, f"🎉 Yangi referal: {username}")
                    except Exception as e:
                        logger.error(f"Referer xabar yuborishda xato: {e}")
            else:
                update_user(user.id, last_active=int(time.time()))
            
            # Welcome message
            settings = get_settings()
            welcome_text = (
                "🌟 Stars Shop botiga xush kelibsiz!\n\n"
                "📌 Xizmatlar:\n"
                "• ⭐ Profil uchun Stars\n"
                "• 📝 Post uchun Stars\n"
                "• 🎁 Giftlar\n"
                "• 👑 VIP obuna\n\n"
                f"💎 Narx: 1 Stars = {settings['star_price']:,} so'm\n\n"
                "👇 Quyidagi tugmalardan foydalaning:"
            )
            
            is_admin = user.id == Config.ADMIN_ID
            bot.send_message(message.chat.id, welcome_text, reply_markup=main_menu_kb(is_admin))
            
        except Exception as e:
            logger.error(f"start_handler xatosi: {e}", exc_info=True)
            bot.send_message(message.chat.id, "❗ Xatolik yuz berdi!")

    @bot.message_handler(func=lambda m: m.text == "⭐ Profil uchun Stars")
    def profile_stars_handler(message: types.Message):
        """Profil uchun Stars"""
        try:
            settings = get_settings()
            text = (
                f"⭐ Profil uchun Stars\n\n"
                f"Minimal: {settings['min_stars']} Stars\n"
                f"Miqdorni tanlang:"
            )
            bot.send_message(
                message.chat.id, 
                text, 
                reply_markup=quantity_kb(settings['min_stars'])
            )
            user_states[message.from_user.id] = {'action': 'profile_stars'}
        except Exception as e:
            logger.error(f"profile_stars xatosi: {e}")
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(func=lambda m: m.text == "📝 Post uchun Stars")
    def post_stars_handler(message: types.Message):
        """Post uchun Stars"""
        try:
            settings = get_settings()
            text = (
                f"📝 Post uchun Stars\n\n"
                f"Minimal: {settings['post_min']} Stars\n"
                f"Miqdorni tanlang:"
            )
            bot.send_message(
                message.chat.id, 
                text, 
                reply_markup=quantity_kb(settings['post_min'])
            )
            user_states[message.from_user.id] = {'action': 'post_stars'}
        except Exception as e:
            logger.error(f"post_stars xatosi: {e}")
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(func=lambda m: m.text == "🎁 Giftlar")
    def gifts_handler(message: types.Message):
        """Giftlar"""
        try:
            settings = get_settings()
            text = "🎁 Giftlar ro'yxati:\n\nGift tanlang:"
            bot.send_message(
                message.chat.id, 
                text, 
                reply_markup=gifts_kb(settings['gift_prices'])
            )
        except Exception as e:
            logger.error(f"gifts xatosi: {e}")
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(func=lambda m: m.text == "👑 VIP Obuna")
    def vip_handler(message: types.Message):
        """VIP Obuna"""
        try:
            settings = get_settings()
            vip_info = VIPService.get_vip_info(message.from_user.id, settings)
            
            if vip_info.get('is_vip'):
                text = (
                    f"👑 VIP Status\n\n"
                    f"Qolgan muddat: {vip_info['days_left']} kun\n"
                    f"Chegirma: {vip_info['discount']}%\n\n"
                    "Yangi paket tanlang:"
                )
            else:
                text = (
                    f"👑 VIP OBUNA\n\n"
                    f"Chegirma: {settings['vip_discount']}%\n\n"
                    "Paket tanlang:"
                )
            
            bot.send_message(
                message.chat.id, 
                text, 
                reply_markup=vip_packages_kb(settings['vip_prices'], settings['star_price'])
            )
        except Exception as e:
            logger.error(f"vip xatosi: {e}")
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(func=lambda m: m.text == "💼 Mening hisobim")
    def my_account_handler(message: types.Message):
        """Mening hisobim"""
        try:
            user = get_user(message.from_user.id)
            if not user:
                bot.reply_to(message, "❗ Foydalanuvchi topilmadi!")
                return
            
            settings = get_settings()
            ref_stats = ReferralService.get_referral_stats(user['user_id'])
            user['total_referrals'] = ref_stats.get('total_referrals', 0)
            
            text = generate_user_profile_text(user, settings)
            bot.send_message(
                message.chat.id, 
                text, 
                reply_markup=profile_kb(is_vip_active(user))
            )
        except Exception as e:
            logger.error(f"my_account xatosi: {e}")
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(func=lambda m: m.text == "🔗 Referal tizimi")
    def referral_handler(message: types.Message):
        """Referal tizimi"""
        try:
            user = get_user(message.from_user.id)
            if not user:
                bot.reply_to(message, "❗ Xatolik!")
                return
            
            stats = ReferralService.get_referral_stats(user['user_id'])
            bot_info = bot.get_me()
            ref_link = generate_referral_link(bot_info.username, stats['referral_code'])
            
            text = (
                f"🔗 REFERAL TIZIMI\n\n"
                f"Taklif qilganlar: {stats['total_referrals']} ta\n"
                f"Topilgan bonus: {stats['total_earned']} ⭐\n\n"
                f"Sizning linkingiz:\n{ref_link}"
            )
            bot.send_message(
                message.chat.id, 
                text, 
                reply_markup=referral_kb(ref_link)
            )
        except Exception as e:
            logger.error(f"referral xatosi: {e}")
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(func=lambda m: m.text == "ℹ️ Qanday ishlaydi")
    def how_it_works_handler(message: types.Message):
        """Qanday ishlaydi"""
        text = (
            "📖 QANDAY ISHLAYDI:\n\n"
            "1️⃣ Mahsulot tanlang\n"
            "2️⃣ To'lov usulini tanlang\n"
            "3️⃣ Admin tasdiqlaydi\n\n"
            "⏳ Jarayon: 5-30 daqiqa\n"
            "🔒 100% xavfsiz"
        )
        bot.send_message(message.chat.id, text)

    @bot.message_handler(func=lambda m: m.text == "📞 Admin bilan bog'lanish")
    def contact_admin_handler(message: types.Message):
        """Admin bilan bog'lanish"""
        try:
            text = "📞 Savolingizni yozing:"
            bot.send_message(
                message.chat.id, 
                text, 
                reply_markup=back_kb("back_to_main")
            )
            user_states[message.from_user.id] = {'action': 'support_message'}
        except Exception as e:
            logger.error(f"contact_admin xatosi: {e}")

    @bot.message_handler(func=lambda m: m.text == "🏠 Asosiy menyu")
    def back_to_main_handler(message: types.Message):
        """Asosiy menyuga qaytish"""
        try:
            user_states.pop(message.from_user.id, None)
            is_admin = message.from_user.id == Config.ADMIN_ID
            bot.send_message(
                message.chat.id, 
                "🏠 Asosiy menyu", 
                reply_markup=main_menu_kb(is_admin)
            )
        except Exception as e:
            logger.error(f"back_to_main xatosi: {e}")

    @bot.callback_query_handler(func=lambda call: call.data.startswith('qty:'))
    def quantity_callback(call: types.CallbackQuery):
        """Miqdor tanlash"""
        try:
            data = call.data.split(':')[1]
            settings = get_settings()
            state = user_states.get(call.from_user.id, {})
            action = state.get('action', 'profile_stars')
            
            if data == 'custom':
                bot.answer_callback_query(call.id, "Miqdorni kiriting")
                bot.send_message(
                    call.message.chat.id, 
                    "💎 Miqdorni kiriting (Stars):", 
                    reply_markup=back_kb("back_to_main")
                )
                user_states[call.from_user.id] = {
                    'action': f'{action}_custom', 
                    'order_type': action.replace('_stars', '')
                }
                return
            
            amount = int(data)
            order_type = action.replace('_stars', '')
            
            # Buyurtma yaratish
            order_id, msg = OrderService.create_stars_order(
                call.from_user.id, 
                order_type, 
                amount, 
                settings
            )
            
            if not order_id:
                bot.answer_callback_query(call.id, msg, show_alert=True)
                return
            
            user = get_user(call.from_user.id)
            order = get_order(order_id)
            has_balance = user['balance'] >= amount
            
            text = f"✅ Buyurtma yaratildi!\n\n{generate_order_text(order, user)}\n\n💳 To'lov usulini tanlang:"
            
            bot.edit_message_text(
                text, 
                call.message.chat.id, 
                call.message.message_id, 
                reply_markup=payment_method_kb(has_balance, amount)
            )
            
            user_states[call.from_user.id] = {
                'action': 'select_payment', 
                'order_id': order_id
            }
            
        except Exception as e:
            logger.error(f"quantity_callback xatosi: {e}", exc_info=True)
            bot.answer_callback_query(call.id, "❗ Xatolik!", show_alert=True)

    @bot.callback_query_handler(func=lambda call: call.data.startswith('pay:'))
    def payment_method_callback(call: types.CallbackQuery):
        """To'lov usulini tanlash"""
        try:
            method = call.data.split(':')[1]
            state = user_states.get(call.from_user.id, {})
            order_id = state.get('order_id')
            
            if not order_id:
                bot.answer_callback_query(call.id, "Buyurtma topilmadi!", show_alert=True)
                return
            
            success = OrderService.set_payment_method(order_id, method)
            if not success:
                bot.answer_callback_query(call.id, "Xatolik yuz berdi!", show_alert=True)
                return
            
            if method == 'balance':
                # Balansdan to'lov
                success, msg = OrderService.process_balance_payment(order_id)
                if success:
                    text = f"✅ {msg}\n\nBuyurtma #{order_id}"
                    bot.edit_message_text(
                        text, 
                        call.message.chat.id, 
                        call.message.message_id
                    )
                    user_states.pop(call.from_user.id, None)
                else:
                    bot.answer_callback_query(call.id, msg, show_alert=True)
                    
            elif method == 'card':
                # Karta orqali to'lov
                order = get_order(order_id)
                text = (
                    f"💳 Karta orqali to'lov\n\n"
                    f"Karta raqam: {Config.CARD_NUMBER}\n"
                    f"Egasi: {Config.CARD_OWNER}\n\n"
                    f"Summa: {format_money(order['total_sum'])} so'm\n\n"
                    f"📸 To'lov chekini yuboring:"
                )
                bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
                user_states[call.from_user.id] = {
                    'action': 'upload_payment_proof', 
                    'order_id': order_id
                }
                
        except Exception as e:
            logger.error(f"payment_method xatosi: {e}", exc_info=True)
            bot.answer_callback_query(call.id, "❗ Xatolik!", show_alert=True)

    @bot.message_handler(content_types=['photo', 'document'])
    def payment_proof_handler(message: types.Message):
        """To'lov cheki"""
        try:
            state = user_states.get(message.from_user.id, {})
            if state.get('action') != 'upload_payment_proof':
                return
            
            order_id = state.get('order_id')
            if not order_id:
                return
            
            success, msg = OrderService.attach_payment_proof(order_id, message.message_id)
            
            if success:
                bot.reply_to(
                    message, 
                    f"✅ {msg}\n\nBuyurtma #{order_id}\n\n⏳ Admin tekshirayapti (5-30 daqiqa)"
                )
                
                # Adminga xabar
                try:
                    order = get_order(order_id)
                    username = f"@{message.from_user.username}" if message.from_user.username else "Foydalanuvchi"
                    
                    # Chekni forward qilish
                    forwarded = bot.forward_message(
                        Config.ADMIN_ID, 
                        message.chat.id, 
                        message.message_id
                    )
                    
                    admin_text = (
                        f"💸 YANGI TO'LOV!\n\n"
                        f"Buyurtma ID: #{order_id}\n"
                        f"Foydalanuvchi: {username}\n"
                        f"User ID: {message.from_user.id}\n"
                        f"Summa: {format_money(order['total_sum'])} so'm\n\n"
                        f"Tasdiqlash uchun:\n/confirm {order_id}"
                    )
                    
                    bot.send_message(
                        Config.ADMIN_ID, 
                        admin_text, 
                        reply_to_message_id=forwarded.message_id
                    )
                except Exception as e:
                    logger.error(f"Admin xabar yuborishda xato: {e}")
                
                user_states.pop(message.from_user.id, None)
            else:
                bot.reply_to(message, f"❌ {msg}")
                
        except Exception as e:
            logger.error(f"payment_proof xatosi: {e}", exc_info=True)
            bot.reply_to(message, "❗ Xatolik!")

    @bot.callback_query_handler(func=lambda call: call.data == 'back_to_main')
    def back_to_main_callback(call: types.CallbackQuery):
        """Asosiy menyuga qaytish (callback)"""
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
            user_states.pop(call.from_user.id, None)
            is_admin = call.from_user.id == Config.ADMIN_ID
            bot.send_message(
                call.message.chat.id, 
                "🏠 Asosiy menyu", 
                reply_markup=main_menu_kb(is_admin)
            )
        except Exception as e:
            logger.error(f"back_to_main_callback xatosi: {e}")

    @bot.message_handler(func=lambda m: True, content_types=['text'])
    def text_message_handler(message: types.Message):
        """Umumiy text handler"""
        try:
            state = user_states.get(message.from_user.id, {})
            action = state.get('action', '')
            
            # Custom miqdor kiritish
            if action.endswith('_custom'):
                try:
                    amount = int(message.text.strip())
                except:
                    bot.reply_to(message, "❗ Faqat raqam kiriting!")
                    return
                
                if amount < 1:
                    bot.reply_to(message, "❗ Minimal 1 Stars!")
                    return
                
                if amount > 100000:
                    bot.reply_to(message, "❗ Maksimal 100,000 Stars!")
                    return
                
                settings = get_settings()
                order_type = state.get('order_type', 'profile')
                
                order_id, msg = OrderService.create_stars_order(
                    message.from_user.id, 
                    order_type, 
                    amount, 
                    settings
                )
                
                if order_id:
                    user = get_user(message.from_user.id)
                    order = get_order(order_id)
                    has_balance = user['balance'] >= amount
                    
                    text = f"✅ Buyurtma yaratildi!\n\n{generate_order_text(order, user)}\n\n💳 To'lov:"
                    bot.send_message(
                        message.chat.id, 
                        text, 
                        reply_markup=payment_method_kb(has_balance, amount)
                    )
                    user_states[message.from_user.id] = {
                        'action': 'select_payment', 
                        'order_id': order_id
                    }
                else:
                    bot.reply_to(message, f"❌ {msg}")
            
            # Support xabar
            elif action == 'support_message':
                from database import create_ticket, add_ticket_message
                
                ticket_id = create_ticket(message.from_user.id)
                
                if ticket_id:
                    add_ticket_message(
                        ticket_id, 
                        message.from_user.id, 
                        message.text, 
                        is_admin=False
                    )
                    bot.reply_to(message, "✅ Xabaringiz yuborildi! Tez orada javob beramiz.")
                    
                    # Adminga xabar
                    try:
                        username = f"@{message.from_user.username}" if message.from_user.username else "Foydalanuvchi"
                        admin_text = (
                            f"📬 YANGI MUROJAAT #{ticket_id}\n\n"
                            f"Foydalanuvchi: {username}\n"
                            f"User ID: {message.from_user.id}\n\n"
                            f"Xabar:\n{message.text}\n\n"
                            f"Javob berish:\n/reply {ticket_id} <javob>"
                        )
                        bot.send_message(Config.ADMIN_ID, admin_text)
                    except Exception as e:
                        logger.error(f"Admin xabar: {e}")
                    
                    user_states.pop(message.from_user.id, None)
                else:
                    bot.reply_to(message, "❌ Xatolik!")
            
            # Noma'lum xabar
            else:
                is_admin = message.from_user.id == Config.ADMIN_ID
                bot.send_message(
                    message.chat.id, 
                    "❗ Menyudan foydalaning.", 
                    reply_markup=main_menu_kb(is_admin)
                )
                
        except Exception as e:
            logger.error(f"text_handler xatosi: {e}", exc_info=True)
            bot.reply_to(message, "❗ Xatolik!")

    logger.info("✅ User handlers muvaffaqiyatli ro'yxatdan o'tdi")
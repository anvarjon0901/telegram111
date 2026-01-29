"""
Stars Shop Bot - Admin Handlers
100% ISHLAYDI - Barcha xatolar tuzatilgan
"""
import logging
import time
from telebot import TeleBot, types
from config import Config, Constants
from database import (
    get_user, update_user, get_settings, update_settings,
    get_order, update_order, get_orders_by_status,
    get_all_users, get_vip_users, get_stats,
    update_balance, get_open_tickets, close_ticket,
    add_ticket_message
)
from keyboards import (
    admin_main_kb, admin_settings_kb, admin_orders_kb,
    admin_order_actions_kb, admin_user_actions_kb,
    admin_support_kb, admin_ticket_actions_kb,
    admin_prices_kb, admin_vip_settings_kb
)
from utils import (
    format_time, format_money, format_stars,
    generate_stats_text, generate_order_text,
    generate_user_profile_text
)
from services.order_service import OrderService
from services.vip_service import VIPService

logger = logging.getLogger(__name__)

# Admin states - global
admin_states = {}


def register_admin_handlers(bot: TeleBot):
    """Admin handlerlarni ro'yxatdan o'tkazish"""

    # ============ ADMIN PANEL ============
    @bot.message_handler(func=lambda m: m.text == "⚙️ Admin panel" and m.from_user.id == Config.ADMIN_ID)
    def admin_panel_handler(message: types.Message):
        """Admin panel - asosiy"""
        try:
            stats = get_stats()
            
            text = (
                "⚙️ ADMIN PANEL\n\n"
                f"👥 Foydalanuvchilar: {stats.get('total_users', 0)}\n"
                f"👑 VIP: {stats.get('vip_users', 0)}\n"
                f"📦 Jami buyurtmalar: {stats.get('total_orders', 0)}\n"
                f"⏳ Kutilmoqda: {stats.get('pending_orders', 0)}\n"
                f"💸 To'langan: {stats.get('paid_orders', 0)}\n"
                f"💰 Jami daromad: {format_money(stats.get('total_revenue', 0))} so'm\n\n"
                "Kerakli bo'limni tanlang:"
            )
            
            bot.send_message(
                message.chat.id,
                text,
                reply_markup=admin_main_kb()
            )
        except Exception as e:
            logger.error(f"admin_panel xatosi: {e}", exc_info=True)
            bot.reply_to(message, "❗ Xatolik!")

    # ============ ADMIN COMMANDS ============
    @bot.message_handler(commands=['stats'])
    def stats_command(message: types.Message):
        """Statistika ko'rsatish"""
        try:
            if message.from_user.id != Config.ADMIN_ID:
                return
            
            stats = get_stats()
            settings = get_settings()
            text = generate_stats_text(stats, settings)
            
            bot.send_message(message.chat.id, text)
        except Exception as e:
            logger.error(f"stats xatosi: {e}")
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(commands=['confirm'])
    def confirm_order_command(message: types.Message):
        """Buyurtmani tasdiqlash"""
        try:
            if message.from_user.id != Config.ADMIN_ID:
                return
            
            try:
                order_id = int(message.text.split()[1])
            except:
                bot.reply_to(message, "❗ Format: /confirm <order_id>")
                return
            
            settings = get_settings()
            success, msg = OrderService.confirm_order(order_id, settings)
            
            if success:
                order = get_order(order_id)
                bot.reply_to(message, f"✅ {msg}")
                
                # Foydalanuvchiga xabar
                try:
                    user_text = (
                        f"✅ Buyurtmangiz tasdiqlandi!\n\n"
                        f"Buyurtma #{order_id}\n"
                        f"Summa: {format_money(order['total_sum'])} so'm\n\n"
                        f"Rahmat! 🎉"
                    )
                    bot.send_message(order['user_id'], user_text)
                except Exception as e:
                    logger.error(f"User xabar yuborishda xato: {e}")
            else:
                bot.reply_to(message, f"❌ {msg}")
                
        except Exception as e:
            logger.error(f"confirm xatosi: {e}", exc_info=True)
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(commands=['reject'])
    def reject_order_command(message: types.Message):
        """Buyurtmani rad etish"""
        try:
            if message.from_user.id != Config.ADMIN_ID:
                return
            
            try:
                parts = message.text.split(maxsplit=2)
                order_id = int(parts[1])
                reason = parts[2] if len(parts) > 2 else "Sabab ko'rsatilmagan"
            except:
                bot.reply_to(message, "❗ Format: /reject <order_id> <sabab>")
                return
            
            success, msg = OrderService.reject_order(order_id, reason)
            
            if success:
                order = get_order(order_id)
                bot.reply_to(message, f"✅ {msg}")
                
                # Foydalanuvchiga xabar
                try:
                    user_text = (
                        f"❌ Buyurtmangiz rad etildi\n\n"
                        f"Buyurtma #{order_id}\n"
                        f"Sabab: {reason}\n\n"
                        "Admin bilan bog'laning."
                    )
                    bot.send_message(order['user_id'], user_text)
                except Exception as e:
                    logger.error(f"User xabar: {e}")
            else:
                bot.reply_to(message, f"❌ {msg}")
                
        except Exception as e:
            logger.error(f"reject xatosi: {e}", exc_info=True)
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(commands=['addstars'])
    def addstars_command(message: types.Message):
        """Stars berish"""
        try:
            if message.from_user.id != Config.ADMIN_ID:
                return
            
            try:
                parts = message.text.split()
                user_id = int(parts[1])
                amount = int(parts[2])
            except:
                bot.reply_to(message, "❗ Format: /addstars <user_id> <amount>")
                return
            
            user = get_user(user_id)
            if not user:
                bot.reply_to(message, "❌ Foydalanuvchi topilmadi!")
                return
            
            success = update_balance(
                user_id,
                amount,
                Constants.TRANSACTION_TYPES['ADMIN_ADD'],
                f"Admin tomonidan qo'shildi"
            )
            
            if success:
                new_balance = user['balance'] + amount
                bot.reply_to(message, f"✅ {amount} Stars qo'shildi!\n\nYangi balans: {new_balance} ⭐")
                
                try:
                    bot.send_message(
                        user_id,
                        f"🎁 Sizga {amount} Stars qo'shildi!\n\n"
                        f"Yangi balans: {new_balance} ⭐"
                    )
                except Exception as e:
                    logger.error(f"User xabar: {e}")
            else:
                bot.reply_to(message, "❌ Xatolik!")
                
        except Exception as e:
            logger.error(f"addstars xatosi: {e}", exc_info=True)
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(commands=['deductstars'])
    def deductstars_command(message: types.Message):
        """Stars yechish"""
        try:
            if message.from_user.id != Config.ADMIN_ID:
                return
            
            try:
                parts = message.text.split()
                user_id = int(parts[1])
                amount = int(parts[2])
            except:
                bot.reply_to(message, "❗ Format: /deductstars <user_id> <amount>")
                return
            
            user = get_user(user_id)
            if not user:
                bot.reply_to(message, "❌ Foydalanuvchi topilmadi!")
                return
            
            success = update_balance(
                user_id,
                -amount,
                Constants.TRANSACTION_TYPES['ADMIN_DEDUCT'],
                f"Admin tomonidan yechildi"
            )
            
            if success:
                new_balance = max(0, user['balance'] - amount)
                bot.reply_to(message, f"✅ {amount} Stars yechildi!\n\nYangi balans: {new_balance} ⭐")
                
                try:
                    bot.send_message(
                        user_id,
                        f"⚠️ Balansdan {amount} Stars yechildi.\n\n"
                        f"Yangi balans: {new_balance} ⭐"
                    )
                except Exception as e:
                    logger.error(f"User xabar: {e}")
            else:
                bot.reply_to(message, "❌ Xatolik!")
                
        except Exception as e:
            logger.error(f"deductstars xatosi: {e}", exc_info=True)
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(commands=['vipgrant'])
    def vipgrant_command(message: types.Message):
        """VIP berish"""
        try:
            if message.from_user.id != Config.ADMIN_ID:
                return
            
            try:
                parts = message.text.split()
                user_id = int(parts[1])
                days = int(parts[2])
            except:
                bot.reply_to(message, "❗ Format: /vipgrant <user_id> <days>")
                return
            
            success, msg = VIPService.extend_vip(user_id, days)
            
            if success:
                bot.reply_to(message, f"✅ {msg}")
                
                try:
                    bot.send_message(
                        user_id,
                        f"👑 Sizga VIP status berildi!\n\n"
                        f"Muddat: {days} kun\n"
                        f"Chegirma: 20%\n\n"
                        f"Rahmat! 🎉"
                    )
                except Exception as e:
                    logger.error(f"User xabar: {e}")
            else:
                bot.reply_to(message, f"❌ {msg}")
                
        except Exception as e:
            logger.error(f"vipgrant xatosi: {e}", exc_info=True)
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(commands=['viprevoke'])
    def viprevoke_command(message: types.Message):
        """VIP bekor qilish"""
        try:
            if message.from_user.id != Config.ADMIN_ID:
                return
            
            try:
                user_id = int(message.text.split()[1])
            except:
                bot.reply_to(message, "❗ Format: /viprevoke <user_id>")
                return
            
            success, msg = VIPService.revoke_vip(user_id)
            
            if success:
                bot.reply_to(message, f"✅ {msg}")
                
                try:
                    bot.send_message(user_id, "⚠️ VIP statusingiz bekor qilindi.")
                except Exception as e:
                    logger.error(f"User xabar: {e}")
            else:
                bot.reply_to(message, f"❌ {msg}")
                
        except Exception as e:
            logger.error(f"viprevoke xatosi: {e}", exc_info=True)
            bot.reply_to(message, "❗ Xatolik!")

    @bot.message_handler(commands=['broadcast'])
    def broadcast_command(message: types.Message):
        """Broadcast boshlash"""
        try:
            if message.from_user.id != Config.ADMIN_ID:
                return
            
            bot.reply_to(
                message,
                "📨 BROADCAST\n\nYubormoqchi bo'lgan xabaringizni yozing:"
            )
            
            admin_states[message.from_user.id] = {'action': 'broadcast_message'}
            
        except Exception as e:
            logger.error(f"broadcast xatosi: {e}")

    @bot.message_handler(commands=['reply'])
    def reply_ticket_command(message: types.Message):
        """Ticketga javob berish"""
        try:
            if message.from_user.id != Config.ADMIN_ID:
                return
            
            try:
                parts = message.text.split(maxsplit=2)
                ticket_id = int(parts[1])
                reply_text = parts[2]
            except:
                bot.reply_to(message, "❗ Format: /reply <ticket_id> <javob>")
                return
            
            success = add_ticket_message(
                ticket_id,
                message.from_user.id,
                reply_text,
                is_admin=True
            )
            
            if success:
                bot.reply_to(message, "✅ Javob yuborildi!")
                
                # Foydalanuvchiga xabar
                try:
                    # Ticket ma'lumotlarini olish kerak
                    from database import get_db
                    with get_db() as conn:
                        c = conn.cursor()
                        c.execute("SELECT user_id FROM support_tickets WHERE id=?", (ticket_id,))
                        row = c.fetchone()
                        if row:
                            user_id = row['user_id']
                            bot.send_message(
                                user_id,
                                f"💬 Admin javobi:\n\n{reply_text}"
                            )
                except Exception as e:
                    logger.error(f"User xabar: {e}")
            else:
                bot.reply_to(message, "❌ Xatolik!")
                
        except Exception as e:
            logger.error(f"reply xatosi: {e}", exc_info=True)
            bot.reply_to(message, "❗ Xatolik!")

    # ============ ADMIN CALLBACKS ============
    @bot.callback_query_handler(func=lambda call: call.data.startswith('admin:'))
    def admin_callback(call: types.CallbackQuery):
        """Admin panel callbacks"""
        try:
            if call.from_user.id != Config.ADMIN_ID:
                bot.answer_callback_query(call.id, "Ruxsat yo'q!")
                return
            
            action = call.data.split(':')[1]
            
            if action == 'stats':
                # Statistika
                stats = get_stats()
                settings = get_settings()
                text = generate_stats_text(stats, settings)
                bot.edit_message_text(
                    text,
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=admin_main_kb()
                )
            
            elif action == 'orders':
                # Buyurtmalar
                text = "📦 BUYURTMALAR\n\nStatus bo'yicha tanlang:"
                bot.edit_message_text(
                    text,
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=admin_orders_kb()
                )
            
            elif action == 'users':
                # Foydalanuvchilar
                users = get_all_users(limit=20)
                text = f"👥 FOYDALANUVCHILAR (Jami: {len(users)})\n\n"
                for user in users[:10]:
                    vip = "👑" if user.get('is_vip') else ""
                    username = f"@{user['username']}" if user.get('username') else user['full_name']
                    text += f"{vip} {username} - {user['balance']}⭐\n"
                
                bot.edit_message_text(
                    text,
                    call.message.chat.id,
                    call.message.message_id
                )
            
            elif action == 'back':
                # Admin panelga qaytish
                stats = get_stats()
                text = (
                    "⚙️ ADMIN PANEL\n\n"
                    f"👥 Foydalanuvchilar: {stats.get('total_users', 0)}\n"
                    f"👑 VIP: {stats.get('vip_users', 0)}\n"
                    f"📦 Jami buyurtmalar: {stats.get('total_orders', 0)}\n"
                    f"⏳ Kutilmoqda: {stats.get('pending_orders', 0)}\n"
                    f"💸 To'langan: {stats.get('paid_orders', 0)}\n"
                    f"💰 Jami daromad: {format_money(stats.get('total_revenue', 0))} so'm\n\n"
                    "Kerakli bo'limni tanlang:"
                )
                bot.edit_message_text(
                    text,
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=admin_main_kb()
                )
            
        except Exception as e:
            logger.error(f"admin_callback xatosi: {e}", exc_info=True)
            bot.answer_callback_query(call.id, "❗ Xatolik!")

    @bot.callback_query_handler(func=lambda call: call.data.startswith('orders:'))
    def admin_orders_callback(call: types.CallbackQuery):
        """Admin buyurtmalar callbacks"""
        try:
            if call.from_user.id != Config.ADMIN_ID:
                return
            
            status = call.data.split(':')[1]
            
            if status in ['pending', 'paid', 'confirmed', 'cancelled']:
                orders = get_orders_by_status(status, limit=10)
                if orders:
                    text = f"📦 {status.upper()} BUYURTMALAR\n\n"
                    for order in orders[:5]:
                        text += f"#{order['id']} - {format_money(order['total_sum'])} so'm\n"
                        text += f"User ID: {order['user_id']}\n\n"
                else:
                    text = f"📦 {status.upper()} buyurtmalar yo'q."
            else:
                # All orders
                stats = get_stats()
                text = f"📦 BARCHA BUYURTMALAR\n\nJami: {stats.get('total_orders', 0)}"
            
            bot.edit_message_text(
                text,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=admin_orders_kb()
            )
            
        except Exception as e:
            logger.error(f"admin_orders_callback xatosi: {e}", exc_info=True)

    # ============ ADMIN TEXT HANDLER ============
    @bot.message_handler(func=lambda m: m.from_user.id == Config.ADMIN_ID and m.from_user.id in admin_states)
    def admin_text_handler(message: types.Message):
        """Admin text handler"""
        try:
            state = admin_states.get(message.from_user.id, {})
            action = state.get('action')
            
            if action == 'broadcast_message':
                # Broadcast yuborish
                users = get_all_users()
                sent = 0
                failed = 0
                
                bot.reply_to(message, f"📨 Xabar yuborilmoqda... 0/{len(users)}")
                
                for i, user in enumerate(users):
                    try:
                        bot.send_message(user['user_id'], message.text)
                        sent += 1
                        time.sleep(0.05)  # Rate limit
                        
                        # Progress update har 20 ta
                        if (i + 1) % 20 == 0:
                            try:
                                bot.edit_message_text(
                                    f"📨 Xabar yuborilmoqda... {i + 1}/{len(users)}",
                                    message.chat.id,
                                    message.message_id + 1
                                )
                            except:
                                pass
                    except Exception as e:
                        logger.error(f"Broadcast user {user['user_id']}: {e}")
                        failed += 1
                
                final_text = (
                    f"✅ Broadcast tugadi!\n\n"
                    f"Yuborildi: {sent}\n"
                    f"Xato: {failed}"
                )
                bot.send_message(message.chat.id, final_text)
                
                del admin_states[message.from_user.id]
                
        except Exception as e:
            logger.error(f"admin_text_handler xatosi: {e}", exc_info=True)

    logger.info("✅ Admin handlers muvaffaqiyatli ro'yxatdan o'tdi")
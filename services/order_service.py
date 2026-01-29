"""
Stars Shop Bot - Order Service
"""
import logging
from typing import Optional, Dict, Any, Tuple
from config import Constants
from database import (
    create_order, get_order, update_order, 
    update_balance, get_user, update_user
)
from utils import calculate_price, is_vip_active
import time

logger = logging.getLogger(__name__)


class OrderService:
    """Buyurtmalar bilan ishlash"""
    
    @staticmethod
    def create_stars_order(user_id: int, order_type: str, amount: int,
                          settings: dict) -> Tuple[Optional[int], str]:
        """
        Stars buyurtmasi yaratish
        Returns: (order_id, message)
        """
        try:
            # Foydalanuvchini tekshirish
            user = get_user(user_id)
            if not user:
                return None, "Foydalanuvchi topilmadi!"
            
            # Minimal miqdorni tekshirish
            min_amount = settings['min_stars'] if order_type == 'profile' else settings['post_min']
            if amount < min_amount:
                return None, f"Minimal miqdor: {min_amount} Stars"
            
            # Narxni hisoblash (VIP chegirma)
            discount = settings['vip_discount'] if is_vip_active(user) else 0
            price_info = calculate_price(amount, settings['star_price'], discount)
            
            # Buyurtma yaratish
            order_id = create_order(
                user_id=user_id,
                order_type=order_type,
                amount=amount,
                detail=None,
                price_per_star=settings['star_price'],
                discount_percent=discount,
                total_sum=price_info['final'],
                payment_method='pending'  # Keyinroq tanlanadi
            )
            
            if not order_id:
                return None, "Buyurtma yaratishda xato!"
            
            return order_id, "Buyurtma yaratildi!"
            
        except Exception as e:
            logger.error(f"create_stars_order xatosi: {e}")
            return None, "Tizim xatosi!"
    
    
    @staticmethod
    def create_gift_order(user_id: int, gift_key: str, 
                         settings: dict) -> Tuple[Optional[int], str]:
        """
        Gift buyurtmasi yaratish
        """
        try:
            user = get_user(user_id)
            if not user:
                return None, "Foydalanuvchi topilmadi!"
            
            # Gift narxini olish
            gift_prices = settings.get('gift_prices', {})
            amount = gift_prices.get(gift_key, 50)
            
            # Narxni hisoblash
            discount = settings['vip_discount'] if is_vip_active(user) else 0
            price_info = calculate_price(amount, settings['star_price'], discount)
            
            # Buyurtma yaratish
            order_id = create_order(
                user_id=user_id,
                order_type='gift',
                amount=amount,
                detail=gift_key,
                price_per_star=settings['star_price'],
                discount_percent=discount,
                total_sum=price_info['final'],
                payment_method='pending'
            )
            
            if not order_id:
                return None, "Buyurtma yaratishda xato!"
            
            return order_id, "Gift buyurtmasi yaratildi!"
            
        except Exception as e:
            logger.error(f"create_gift_order xatosi: {e}")
            return None, "Tizim xatosi!"
    
    
    @staticmethod
    def create_vip_order(user_id: int, duration_key: str,
                        settings: dict) -> Tuple[Optional[int], str]:
        """
        VIP buyurtmasi yaratish
        """
        try:
            user = get_user(user_id)
            if not user:
                return None, "Foydalanuvchi topilmadi!"
            
            # VIP narxini olish
            vip_prices = settings.get('vip_prices', {})
            total_sum = vip_prices.get(duration_key, 0)
            
            if total_sum == 0:
                return None, "Narx topilmadi!"
            
            # VIP da chegirma yo'q
            order_id = create_order(
                user_id=user_id,
                order_type='vip',
                amount=1,
                detail=duration_key,
                price_per_star=total_sum,
                discount_percent=0,
                total_sum=total_sum,
                payment_method='pending'
            )
            
            if not order_id:
                return None, "Buyurtma yaratishda xato!"
            
            return order_id, "VIP buyurtmasi yaratildi!"
            
        except Exception as e:
            logger.error(f"create_vip_order xatosi: {e}")
            return None, "Tizim xatosi!"
    
    
    @staticmethod
    def create_balance_topup_order(user_id: int, amount: int,
                                   settings: dict) -> Tuple[Optional[int], str]:
        """
        Balans to'ldirish buyurtmasi
        """
        try:
            user = get_user(user_id)
            if not user:
                return None, "Foydalanuvchi topilmadi!"
            
            # Minimal 1000 so'm
            if amount < 1:
                return None, "Minimal 1 Stars (1,000 so'm)"
            
            # Narxni hisoblash (VIP chegirma yo'q)
            total_sum = amount * settings['star_price']
            
            order_id = create_order(
                user_id=user_id,
                order_type='balance',
                amount=amount,
                detail=None,
                price_per_star=settings['star_price'],
                discount_percent=0,
                total_sum=total_sum,
                payment_method='pending'
            )
            
            if not order_id:
                return None, "Buyurtma yaratishda xato!"
            
            return order_id, "Balans to'ldirish buyurtmasi yaratildi!"
            
        except Exception as e:
            logger.error(f"create_balance_topup_order xatosi: {e}")
            return None, "Tizim xatosi!"
    
    
    @staticmethod
    def set_payment_method(order_id: int, payment_method: str) -> bool:
        """To'lov usulini belgilash"""
        try:
            order = get_order(order_id)
            if not order or order['status'] != 'pending':
                return False
            
            # Agar balans orqali bo'lsa, tekshirish
            if payment_method == 'balance':
                user = get_user(order['user_id'])
                if not user:
                    return False
                
                # Yetarlimi?
                required_stars = order['amount'] if order['type'] != 'vip' else 0
                if order['type'] == 'balance':
                    required_stars = order['amount']
                
                # VIP uchun to'g'ridan sum
                if order['type'] == 'vip':
                    # VIP faqat karta orqali
                    return False
                
                if user['balance'] < required_stars:
                    return False
            
            # Update payment method
            return update_order(order_id, payment_method=payment_method)
            
        except Exception as e:
            logger.error(f"set_payment_method xatosi: {e}")
            return False
    
    
    @staticmethod
    def process_balance_payment(order_id: int) -> Tuple[bool, str]:
        """
        Balansdan to'lov
        """
        try:
            order = get_order(order_id)
            if not order:
                return False, "Buyurtma topilmadi!"
            
            if order['payment_method'] != 'balance':
                return False, "To'lov usuli balans emas!"
            
            if order['status'] != 'pending':
                return False, "Buyurtma allaqachon ishlov berilgan!"
            
            user = get_user(order['user_id'])
            if not user:
                return False, "Foydalanuvchi topilmadi!"
            
            # Amount ni tekshirish
            required = order['amount']
            if order['type'] == 'balance':
                required = order['amount']
            
            if user['balance'] < required:
                return False, "Balansda yetarli Stars yo'q!"
            
            # Balansdan yechish
            success = update_balance(
                user_id=order['user_id'],
                amount=-required,
                transaction_type=Constants.TRANSACTION_TYPES['PURCHASE'],
                description=f"Buyurtma #{order_id}",
                order_id=order_id
            )
            
            if not success:
                return False, "Balansdan yechishda xato!"
            
            # Statusni o'zgartirish
            update_order(order_id, status='confirmed', confirmed_at=int(time.time()))
            
            # Agar balance topup bo'lsa, Stars qo'shish
            if order['type'] == 'balance':
                update_balance(
                    user_id=order['user_id'],
                    amount=order['amount'],
                    transaction_type=Constants.TRANSACTION_TYPES['PURCHASE'],
                    description=f"Balans to'ldirildi #{order_id}",
                    order_id=order_id
                )
            
            return True, "To'lov muvaffaqiyatli!"
            
        except Exception as e:
            logger.error(f"process_balance_payment xatosi: {e}")
            return False, "Tizim xatosi!"
    
    
    @staticmethod
    def attach_payment_proof(order_id: int, message_id: int) -> Tuple[bool, str]:
        """
        To'lov chekini biriktirish
        """
        try:
            order = get_order(order_id)
            if not order:
                return False, "Buyurtma topilmadi!"
            
            if order['status'] != 'pending':
                return False, "Buyurtma allaqachon ishlov berilgan!"
            
            # Chekni saqlash va statusni paid ga o'zgartirish
            success = update_order(
                order_id,
                proof_msg_id=message_id,
                status='paid'
            )
            
            if success:
                return True, "Chek qabul qilindi! Admin tekshiradi."
            return False, "Xatolik yuz berdi!"
            
        except Exception as e:
            logger.error(f"attach_payment_proof xatosi: {e}")
            return False, "Tizim xatosi!"
    
    
    @staticmethod
    def confirm_order(order_id: int, settings: dict) -> Tuple[bool, str]:
        """
        Buyurtmani tasdiqlash (Admin)
        """
        try:
            order = get_order(order_id)
            if not order:
                return False, "Buyurtma topilmadi!"
            
            if order['status'] == 'confirmed':
                return False, "Buyurtma allaqachon tasdiqlangan!"
            
            if order['status'] != 'paid':
                return False, "Buyurtma to'lanmagan!"
            
            # Statusni o'zgartirish
            update_order(order_id, status='confirmed', confirmed_at=int(time.time()))
            
            # Buyurtma turiga qarab harakatlar
            if order['type'] in ['profile', 'post']:
                # Stars berish shart emas, foydalanuvchi link oladi
                pass
            
            elif order['type'] == 'gift':
                # Gift yuborish (admin qo'lda)
                pass
            
            elif order['type'] == 'vip':
                # VIP berish
                from services.vip_service import VIPService
                VIPService.grant_vip(order['user_id'], order['detail'], settings)
            
            elif order['type'] == 'balance':
                # Balansga qo'shish
                update_balance(
                    user_id=order['user_id'],
                    amount=order['amount'],
                    transaction_type=Constants.TRANSACTION_TYPES['PURCHASE'],
                    description=f"Balans to'ldirildi #{order_id}",
                    order_id=order_id
                )
            
            # Referal bonusini berish
            from services.referral_service import ReferralService
            ReferralService.process_order_bonus(order, settings)
            
            return True, "Buyurtma tasdiqlandi!"
            
        except Exception as e:
            logger.error(f"confirm_order xatosi: {e}")
            return False, "Tizim xatosi!"
    
    
    @staticmethod
    def reject_order(order_id: int, reason: str) -> Tuple[bool, str]:
        """
        Buyurtmani rad etish (Admin)
        """
        try:
            order = get_order(order_id)
            if not order:
                return False, "Buyurtma topilmadi!"
            
            if order['status'] in ['confirmed', 'cancelled']:
                return False, "Buyurtmani rad etib bo'lmaydi!"
            
            # Statusni o'zgartirish
            update_order(
                order_id,
                status='cancelled',
                admin_note=reason
            )
            
            return True, "Buyurtma rad etildi!"
            
        except Exception as e:
            logger.error(f"reject_order xatosi: {e}")
            return False, "Tizim xatosi!"
    
    
    @staticmethod
    def cancel_order(order_id: int, user_id: int) -> Tuple[bool, str]:
        """
        Buyurtmani bekor qilish (Foydalanuvchi)
        Pul virtual hisobga qaytadi
        """
        try:
            order = get_order(order_id)
            if not order:
                return False, "Buyurtma topilmadi!"
            
            # Faqat o'z buyurtmasini bekor qilishi mumkin
            if order['user_id'] != user_id:
                return False, "Ruxsat yo'q!"
            
            # Faqat pending yoki paid holatida bekor qilish mumkin
            if order['status'] not in ['pending', 'paid']:
                return False, "Bu buyurtmani bekor qilib bo'lmaydi!"
            
            # Statusni o'zgartirish
            update_order(order_id, status='cancelled', admin_note='Foydalanuvchi bekor qildi')
            
            # Agar balansdan to'langan bo'lsa, qaytarish
            if order['payment_method'] == 'balance' and order['status'] == 'paid':
                # Balansga qaytarish
                update_balance(
                    user_id=user_id,
                    amount=order['amount'],
                    transaction_type=Constants.TRANSACTION_TYPES['ADMIN_ADD'],
                    description=f"Buyurtma #{order_id} bekor qilindi",
                    order_id=order_id
                )
                return True, "Buyurtma bekor qilindi! Pul virtual hisobingizga qaytarildi."
            
            # Agar chek yuklangan bo'lsa
            elif order['payment_method'] == 'card' and order['status'] == 'paid':
                # Stars ga aylantirib berish
                stars_amount = order['total_sum'] // order['price_per_star']
                update_balance(
                    user_id=user_id,
                    amount=stars_amount,
                    transaction_type=Constants.TRANSACTION_TYPES['ADMIN_ADD'],
                    description=f"Buyurtma #{order_id} bekor qilindi (chek qaytarildi)",
                    order_id=order_id
                )
                return True, f"Buyurtma bekor qilindi! {stars_amount} Stars virtual hisobingizga qaytarildi."
            
            return True, "Buyurtma bekor qilindi!"
            
        except Exception as e:
            logger.error(f"cancel_order xatosi: {e}")
            return False, "Tizim xatosi!"
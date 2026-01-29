"""
Stars Shop Bot - VIP Service
"""
import logging
import time
from typing import Optional, Dict, Any, Tuple
from config import Constants
from database import get_user, update_user
from utils import calculate_vip_expiry, is_vip_active, get_vip_days_left

logger = logging.getLogger(__name__)


class VIPService:
    """VIP tizimi bilan ishlash"""
    
    @staticmethod
    def grant_vip(user_id: int, duration_key: str, settings: dict) -> Tuple[bool, str]:
        """
        VIP berish
        Args:
            user_id: Foydalanuvchi ID
            duration_key: '1_month', '3_months', '6_months', '1_year'
            settings: Sozlamalar
        """
        try:
            user = get_user(user_id)
            if not user:
                return False, "Foydalanuvchi topilmadi!"
            
            # Duration kunlarda
            duration_days = Constants.VIP_DURATIONS.get(duration_key, 30)
            
            current_time = int(time.time())
            
            # Agar VIP mavjud bo'lsa, qo'shish
            if is_vip_active(user):
                # Hozirgi VIP tugash vaqtiga qo'shish
                new_expiry = user['vip_expires_at'] + (duration_days * 86400)
            else:
                # Yangi VIP
                new_expiry = calculate_vip_expiry(current_time, duration_days)
            
            # Update user
            success = update_user(
                user_id,
                is_vip=1,
                vip_expires_at=new_expiry
            )
            
            if success:
                return True, f"VIP muvaffaqiyatli faollashtirildi! Muddat: {duration_days} kun"
            return False, "VIP berishda xato!"
            
        except Exception as e:
            logger.error(f"grant_vip xatosi: {e}")
            return False, "Tizim xatosi!"
    
    
    @staticmethod
    def revoke_vip(user_id: int) -> Tuple[bool, str]:
        """
        VIP bekor qilish
        """
        try:
            user = get_user(user_id)
            if not user:
                return False, "Foydalanuvchi topilmadi!"
            
            if not is_vip_active(user):
                return False, "Foydalanuvchi VIP emas!"
            
            # VIP ni o'chirish
            success = update_user(
                user_id,
                is_vip=0,
                vip_expires_at=None
            )
            
            if success:
                return True, "VIP bekor qilindi!"
            return False, "VIP bekor qilishda xato!"
            
        except Exception as e:
            logger.error(f"revoke_vip xatosi: {e}")
            return False, "Tizim xatosi!"
    
    
    @staticmethod
    def extend_vip(user_id: int, days: int) -> Tuple[bool, str]:
        """
        VIP ni uzaytirish (Admin)
        """
        try:
            user = get_user(user_id)
            if not user:
                return False, "Foydalanuvchi topilmadi!"
            
            current_time = int(time.time())
            
            if is_vip_active(user):
                # Hozirgi muddatga qo'shish
                new_expiry = user['vip_expires_at'] + (days * 86400)
            else:
                # Yangi VIP
                new_expiry = calculate_vip_expiry(current_time, days)
            
            success = update_user(
                user_id,
                is_vip=1,
                vip_expires_at=new_expiry
            )
            
            if success:
                return True, f"VIP {days} kun uzaytirildi!"
            return False, "VIP uzaytirishda xato!"
            
        except Exception as e:
            logger.error(f"extend_vip xatosi: {e}")
            return False, "Tizim xatosi!"
    
    
    @staticmethod
    def check_and_expire_vip(user_id: int) -> bool:
        """
        VIP tugaganligini tekshirish va o'chirish
        """
        try:
            user = get_user(user_id)
            if not user or not user.get('is_vip'):
                return False
            
            # Agar tugagan bo'lsa
            if not is_vip_active(user):
                update_user(user_id, is_vip=0)
                return True  # Tugagan
            
            return False  # Hali faol
            
        except Exception as e:
            logger.error(f"check_and_expire_vip xatosi: {e}")
            return False
    
    
    @staticmethod
    def get_vip_info(user_id: int, settings: dict) -> Dict[str, Any]:
        """
        VIP ma'lumotlarini olish
        """
        try:
            user = get_user(user_id)
            if not user:
                return {}
            
            info = {
                'is_vip': is_vip_active(user),
                'days_left': get_vip_days_left(user) if is_vip_active(user) else 0,
                'discount': settings['vip_discount'] if is_vip_active(user) else 0,
                'expires_at': user.get('vip_expires_at', 0)
            }
            
            return info
            
        except Exception as e:
            logger.error(f"get_vip_info xatosi: {e}")
            return {}
    
    
    @staticmethod
    def calculate_vip_discount(amount: int, star_price: int, discount_percent: int) -> Dict[str, int]:
        """
        VIP chegirma hisoblash
        """
        from utils import calculate_price
        return calculate_price(amount, star_price, discount_percent)
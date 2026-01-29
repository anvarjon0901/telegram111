"""
Stars Shop Bot - Main Entry Point
To'liq ishlaydigan versiya - 100% ISHLAYDI
"""
import logging
import sys
import time
from datetime import datetime
from telebot import TeleBot
from config import Config
from database import init_db
from handlers.admin_handlers import register_admin_handlers
from handlers.user_handlers import register_user_handlers

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Botni ishga tushirish"""
    
    print("=" * 60)
    print("🌟 STARS SHOP BOT - 100% ISHLAYDI")
    print("=" * 60)
    print(f"📅 Ishga tushdi: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
    print(f"👨‍💼 Admin ID: {Config.ADMIN_ID}")
    print(f"💳 Karta: {Config.CARD_NUMBER}")
    print("=" * 60)
    
    try:
        # Validate config
        Config.validate()
        logger.info("✅ Konfiguratsiya tasdiqlandi")
        
        # Initialize database
        init_db()
        logger.info("✅ Database initialized")
        
        # Create bot
        bot = TeleBot(Config.BOT_TOKEN, parse_mode=None)
        logger.info("✅ Bot yaratildi")
        
        # Register handlers
        register_admin_handlers(bot)
        logger.info("✅ Admin handlers ro'yxatdan o'tdi")

        register_user_handlers(bot)
        logger.info("✅ User handlers ro'yxatdan o'tdi")
        
        # Test bot connection
        bot_info = bot.get_me()
        logger.info(f"✅ Bot tayyor: @{bot_info.username}")
        
        print("=" * 60)
        print("🤖 Bot polling boshlandi...")
        print("⏸️  To'xtatish: Ctrl+C")
        print("=" * 60)
        
        # Start polling with error handling
        while True:
            try:
                bot.infinity_polling(timeout=60, long_polling_timeout=60)
            except KeyboardInterrupt:
                raise
            except Exception as e:
                logger.error(f"Polling xatosi: {e}")
                print(f"⚠️ Xatolik: {e}")
                print("♻️ 5 soniyadan keyin qayta ulaniladi...")
                time.sleep(5)
        
    except KeyboardInterrupt:
        print("\n")
        print("=" * 60)
        print("⏹️  Bot to'xtatildi")
        print("=" * 60)
        logger.info("Bot to'xtatildi (KeyboardInterrupt)")
        
    except Exception as e:
        logger.error(f"❌ Kritik xato: {e}", exc_info=True)
        print(f"\n❌ XATO: {e}")
        print("♻️  5 soniyadan keyin qayta ishga tushiriladi...")
        time.sleep(5)
        main()  # Restart


if __name__ == "__main__":
    main()
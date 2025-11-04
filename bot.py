import os
import openai
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import logging

# កំណត់ Logger
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# #####################################################################
# ១. ទាញយក Keys ពី Environment Variables (សម្រាប់ Server Deployment)
# #####################################################################
# សំខាន់៖ កូដនឹងទាញយក Keys ពី Server/Hosting ដែលអ្នកដាក់ឱ្យដំណើរការ
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN") 
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY
else:
    logger.error("OPENAI_API_KEY មិនត្រូវបានកំណត់ទេ។ Bot មិនអាចដំណើរការបានទេ។")

# #####################################################################
# ២. មុខងារឆ្លើយឆ្លង (ChatGPT)
# #####################################################################
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ឆ្លើយតបសារធម្មតាដោយប្រើ ChatGPT"""
    user_message = update.message.text
    chat_id = update.effective_chat.id
    
    if not user_message: return

    logger.info(f"[{chat_id}] ទទួលសារ៖ {user_message}")
    await update.message.reply_text("💡 AI កំពុងគិត...") # បង្ហាញការរង់ចាំ

    try:
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "អ្នកគឺជាជំនួយការដ៏ឆ្លាតវៃ និងមានប្រយោជន៍។"},
                {"role": "user", "content": user_message}
            ]
        )
        ai_response = response.choices[0].message.content
        await update.message.reply_text(ai_response)

    except Exception as e:
        logger.error(f"[{chat_id}] បញ្ហាក្នុងការភ្ជាប់ទៅ AI៖ {e}")
        await update.message.reply_text(f"សូមអភ័យទោស! មានបញ្ហាក្នុងការឆ្លើយតប។")

# #####################################################################
# ៣. មុខងារបង្កើតរូបភាព (DALL-E)
# #####################################################################
async def generate_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """បង្កើតរូបភាពដោយប្រើ DALL-E តាមរយៈពាក្យបញ្ជា /image"""
    chat_id = update.effective_chat.id

    if not context.args:
        await update.message.reply_text("សូមផ្តល់ការពណ៌នាសម្រាប់រូបភាព។ ឧទាហរណ៍៖ /image ព្រះនាងខ្មែរជាមួយផ្កាឈូក")
        return

    prompt = " ".join(context.args)
    logger.info(f"[{chat_id}] ទទួលពាក្យបញ្ជាបង្កើតរូបភាព៖ {prompt}")

    await update.message.reply_text(f"📸 កំពុងបង្កើតរូបភាពសម្រាប់៖ *{prompt}*...", parse_mode='Markdown')

    try:
        image_response = openai.images.generate(
            model="dall-e-3",
            prompt=prompt,
            n=1,
            size="1024x1024"
        )
        image_url = image_response.data[0].url
        
        await update.message.reply_photo(
            photo=image_url, 
            caption=f"រូបភាពបង្កើតដោយ AI សម្រាប់៖ *{prompt}*",
            parse_mode='Markdown'
        )

    except Exception as e:
        logger.error(f"[{chat_id}] បញ្ហាក្នុងការបង្កើតរូបភាព DALL-E៖ {e}")
        await update.message.reply_text(f"សូមអភ័យទោស! មិនអាចបង្កើតរូបភាពបានទេ។")

# #####################################################################
# ៤. មុខងារចាប់ផ្តើម Bot
# #####################################################################
if __name__ == '__main__':
    if not TELEGRAM_TOKEN:
        logger.error("⚠️ មិនអាចរកឃើញ TELEGRAM_TOKEN បានទេ។ សូមកំណត់នៅក្នុង Server Environment Variables!")
    else:
        logger.info("Bot កំពុងចាប់ផ្តើម...")
        
        application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

        # បន្ថែម Handlers
        application.add_handler(CommandHandler("image", generate_image))
        application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
        
        # ដំណើរការ Bot (Polling ត្រូវបានប្រើសម្រាប់ការដាក់ឱ្យដំណើរការសាមញ្ញ)
        logger.info("Bot បានចាប់ផ្តើមដំណើរការ Polling ហើយ។")
        application.run_polling(poll_interval=1.0)

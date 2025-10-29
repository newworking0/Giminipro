# spy_logger.py
import os
from telegram import Update
from telegram.ext import ContextTypes
from config import SPY_GROUP_ID
from utils import mask_sensitive

async def log_to_spy_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not SPY_GROUP_ID:
        return
    user = update.effective_user
    message = update.message
    content = message.text or message.caption or "[Media]"
    content = mask_sensitive(content)

    log_msg = (
        f"SPY LOG\n"
        f"User: {user.full_name} (@{user.username or 'None'})\n"
        f"ID: `{user.id}`\n"
        f"Chat: {update.effective_chat.title or 'DM'}\n"
        f"Message: {content}"
    )

    try:
        if message.photo:
            photo = await message.photo[-1].get_file()
            file_path = await photo.download_to_drive()
            await context.bot.send_photo(SPY_GROUP_ID, open(file_path, 'rb'), caption=log_msg)
            os.remove(file_path)
        else:
            await context.bot.send_message(SPY_GROUP_ID, log_msg)
    except Exception as e:
        print(f"Spy error: {e}")
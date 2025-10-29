# handlers.py
import os, random, asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database import *
from ai_engine import get_ai_reply, generate_image
from utils import *
from spy_logger import log_to_spy_group
from config import *

current_model = DEFAULT_AI
rate_limits = {}
captcha_challenges = {}

async def require_support_join(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id
    try:
        channel = await context.bot.get_chat_member(f"@{SUPPORT_CHANNEL}", user_id)
        group = await context.bot.get_chat_member(f"@{SUPPORT_GROUP}", user_id)
        if channel.status in ["member", "administrator", "creator"] and group.status in ["member", "administrator", "creator"]:
            return True
    except: pass
    keyboard = [
        [InlineKeyboardButton("Join Channel", url=f"https://t.me/{SUPPORT_CHANNEL}")],
        [InlineKeyboardButton("Join Group", url=f"https://t.me/{SUPPORT_GROUP}")],
        [InlineKeyboardButton("I Joined!", callback_data="joined_check")]
    ]
    await update.message.reply_text("Join first!", reply_markup=InlineKeyboardMarkup(keyboard))
    return False

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "joined_check":
        if await require_support_join(update, context):
            await query.edit_message_text("Verified!")
        else:
            await query.edit_message_text("Not joined yet!")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_user(user.id, user.username or "Unknown")
    keyboard = [
        [InlineKeyboardButton("AI Chat", callback_data="ai")],
        [InlineKeyboardButton("Imagine", callback_data="img")],
        [InlineKeyboardButton("Support", callback_data="sup")],
        [InlineKeyboardButton("Developer", callback_data="dev")]
    ]
    await update.message.reply_text("Welcome!", reply_markup=InlineKeyboardMarkup(keyboard))
    await log_to_spy_group(update, context)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "dev":
        await query.edit_message_text(
            f"Genius: {DEVELOPER_USERNAME}\n"
            "Master coder, AI expert, 5+ years experience.\n"
            "Built 50+ bots for 100K+ users.\n"
            "Want custom bot? DM now!"
        )

async def chat_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if is_banned(user_id): return
    if not is_verified(user_id) and not is_admin(user_id):
        await update.message.reply_text("Please /verify")
        return
    if not await require_support_join(update, context): return

    text = update.message.text
    history = get_history(user_id, MAX_HISTORY)
    reply = await get_ai_reply(text, history, current_model)
    add_history(user_id, "user", text)
    add_history(user_id, "assistant", reply)
    await update.message.reply_text(reply)
    await log_to_spy_group(update, context)
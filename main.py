from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import json
import asyncio
import os

TOKEN = os.environ["TELEGRAM_TOKEN"]
OWNER_ID = 317644239

DATA_FILE = "data.json"

# ---------- DATA ----------
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {"admins": [], "messages": [], "rule": ""}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

data = load_data()

# ---------- CHECKS ----------
def is_admin(user_id):
    return user_id == OWNER_ID or user_id in data["admins"]

def is_owner(user_id):
    return user_id == OWNER_ID

# ---------- COMMANDS ----------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Бот працює. Використовуйте команди для керування.")

async def go(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    for msg in data["messages"]:
        await update.effective_chat.send_message(msg)
        await asyncio.sleep(1)

async def addm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    text = " ".join(context.args)
    if text:
        data["messages"].append(text)
        save_data(data)
        await update.message.reply_text("Додано")

async def delm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    try:
        idx = int(context.args[0])
        removed = data["messages"].pop(idx)
        save_data(data)
        await update.message.reply_text(f"Видалено: {removed}")
    except:
        await update.message.reply_text("Помилка")

async def editm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    try:
        idx = int(context.args[0])
        new_text = " ".join(context.args[1:])
        data["messages"][idx] = new_text
        save_data(data)
        await update.message.reply_text("Оновлено")
    except:
        await update.message.reply_text("Помилка")

async def addadm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        return
    user_id = int(context.args[0])
    if user_id not in data["admins"]:
        data["admins"].append(user_id)
        save_data(data)
        await update.message.reply_text("Адмін доданий")

async def deladm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        return
    user_id = int(context.args[0])
    if user_id in data["admins"]:
        data["admins"].remove(user_id)
        save_data(data)
        await update.message.reply_text("Адмін видалений")

async def rule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    if context.args:
        data["rule"] = " ".join(context.args)
        save_data(data)
        await update.message.reply_text("Правило оновлено")
    else:
        await update.message.reply_text(data["rule"])

async def listm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    if not data["messages"]:
        await update.message.reply_text("Список порожній")
        return
    text = ""
    for i, msg in enumerate(data["messages"]):
        text += f"{i}: {msg}\n\n"
    await update.message.reply_text(text)

# ---------- START ----------
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("go", go))
app.add_handler(CommandHandler("addm", addm))
app.add_handler(CommandHandler("delm", delm))
app.add_handler(CommandHandler("editm", editm))
app.add_handler(CommandHandler("addadm", addadm))
app.add_handler(CommandHandler("deladm", deladm))
app.add_handler(CommandHandler("rule", rule))
app.add_handler(CommandHandler("listm", listm))

app.run_polling()

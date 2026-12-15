import os
import threading
import json
from datetime import datetime, timedelta
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from telegram.ext import BusinessConnectionHandler, BusinessMessagesHandler

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8737553272"))
GROUP_VIP_ID = int(os.getenv("GROUP_VIP_ID", "-1002176820843"))
CLABE = "014470140190434923"
BENEFICIARIO = "Michelle Heras"
BANCO = "Santander"
【entity-OXXO¦canonical_name=OXXO】 = "4915669550533218"
DATA_FILE = "vip_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {"users": {}, "history": []}

def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error guardando: {e}", flush=True)

data = load_data()

app = Flask(__name__)
@app.route("/")
def home():
    return "Bot VIP activo"

def run_flask():
    port = int(os.getenv("PORT", "10000"))
    print(f"Render usando puerto {port}", flush=True)
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)

def keep_alive():
    t = threading.Thread(target=run_flask, daemon=True)
    t.start()

def texto_bienvenida():
    return "Holaa amor 💖 Bienvenida a Mich VIP 💖\n\n¿Ya quieres entrar al VIP? 🔥\n\nEscribe:\n• Pagar - para ver los datos de pago\n• Ya pagué - si ya hiciste tu pago\n• Ayuda - si tienes una duda"

def texto_pago():
    return f"💖 Para entrar al VIP 💖\n\n🏦 Transferencia:\nBanco: {BANCO}\nBeneficiario: {BENEFICIARIO}\nCLABE:"

async def on_business_connection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        conn = update.business_connection
        print(f"BUSINESS CONNECTION: {conn.id} habilitada={conn.is_enabled}", flush=True)
    except Exception as e:
        print(f"Error business_connection: {e}", flush=True)

async def on_business_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        msg = update.business_message
        if not msg:
            return
        chat_id = msg.chat_id
        user_id = msg.from_user.id if msg.from_user else chat_id
        text = (msg.text or "").strip()
        print(f"BUSINESS MSG RECIBIDO de {user_id}: {text}", flush=True)
        if user_id == ADMIN_ID:
            return
        low = text.lower()
        data["history"].append({"user_id": str(user_id), "text": text, "fecha": datetime.now().isoformat()})
        if len(data["history"]) > 500:
            data["history"] = data["history"][-500:]
        save_data(data)
        if low in ["hola", "holaa", "hello", "buenas", "/start", "start"]:
            await context.bot.send_message(chat_id=chat_id, text=texto_bienvenida())
            return
        if "pagar" in low or "pago" in low or "precio" in low or "cuanto" in low or "cuánto" in low:
            await context.bot.send_message(chat_id=chat_id, text=texto_pago())
            await context.bot.send_message(chat_id=chat_id, text=f"<code>{CLABE}</code>", parse_mode="HTML")
            await context.bot.send_message(chat_id=chat_id, text=f"💳 OXXO:\n<code>{OXXO}</code>", parse_mode="HTML")
            await context.bot.send_message(chat_id=chat_id, text="Manda tu comprobante con foto aquí mismo y te verificamos, amor 💖\nEscribe: Ya pagué")
            return
        if "ya pag" in low:
            await context.bot.send_message(chat_id=chat_id, text="Perfecto amor 💖 Mándame foto de tu comprobante aquí mismo para verificarte.")
            return
        if "ayuda" in low or "duda" in low or "info" in low:
            await context.bot.send_message(chat_id=chat_id, text="Dime amor, ¿qué quieres saber? Escribe Pagar para ver los datos, o Ya pagué si ya pagaste 💖")
            return
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("ENTRAR A LA CONVERSACIÓN", callback_data=f"entrar_{user_id}")]])
        try:
            await context.bot.send_message(chat_id=ADMIN_ID, text=f"PREGUNTA NO CONTEMPLADA\n\nDe: {user_id}\nMensaje: {text}", reply_markup=kb)
        except Exception as e:
            print(f"No se pudo avisar a admin: {e}", flush=True)
        await context.bot.send_message(chat_id=chat_id, text="Amor, esa dudita te la responde Mich en persona en un ratito 💖 Mientras, si quieres entrar al VIP escribe Pagar.")
    except Exception as e:
        print(f"Error business_message: {e}", flush=True)

async def on_business_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        msg = update.business_message
        if not msg or not msg.photo:
            return
        chat_id = msg.chat_id
        user_id = msg.from_user.id if msg.from_user else chat_id
        print(f"COMPROBANTE FOTO de {user_id}", flush=True)
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ AGREGAR AL VIP", callback_data=f"agregar_{user_id}")], [InlineKeyboardButton("❌ RECHAZAR", callback_data=f"rechazar_{user_id}")]])
        await context.bot.send_message(chat_id=ADMIN_ID, text=f"📸 COMPROBANTE NUEVO\n\nDe: {user_id}\nRevisa la foto en la cuenta de Mich y agrégalo con el botón.", reply_markup=kb)
        await context.bot.send_message(chat_id=chat_id, text="Ya recibí tu comprobante amor 💖 Lo estamos verificando, en un ratito te confirmamos.")
    except Exception as e:
        print(f"Error foto: {e}", flush=True)

async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        q = update.callback_query
        await q.answer()
        d = q.data
        if d.startswith("entrar_"):
            await q.edit_message_text("Ok, entra tú a la conversación desde la cuenta de Mich 💖")
            return
        if d.startswith("agregar_"):
            uid = d.split("_")[1]
            data["users"][uid] = {"vip": True, "fecha": datetime.now().isoformat(), "vencimiento": (datetime.now() + timedelta(days=30)).isoformat()}
            save_data(data)
            await q.edit_message_text(f"Usuario {uid} agregado al VIP por 30 días ✅")
            try:
                await context.bot.send_message(chat_id=int(uid), text="Listo amor 💖 Ya estás en el VIP por 30 días. Bienvenida 🔥")
            except:
                pass
            return
        if d.startswith("rechazar_"):
            await q.edit_message_text("Comprobante rechazado.")
            return
    except Exception as e:
        print(f"Error callback: {e}", flush=True)

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bot VIP activo ✅\nEste bot contesta en la cuenta de Mich (Business).\n/agregar ID\n/ver ID\n/quitar ID\n/historial")

async def cmd_agregar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    if not context.args:
        await update.message.reply_text("Uso: /agregar ID")
        return
    uid = context.args[0]
    data["users"][uid] = {"vip": True, "fecha": datetime.now().isoformat(), "vencimiento": (datetime.now() + timedelta(days=30)).isoformat()}
    save_data(data)
    await update.message.reply_text(f"{uid} agregado al VIP 30 días ✅")

async def cmd_ver(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    if not context.args:
        await update.message.reply_text("Uso: /ver ID")
        return
    uid = context.args[0]
    u = data["users"].get(uid)
    await update.message.reply_text(f"{uid}: {u}" if u else "No está en VIP")

async def cmd_quitar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    if not context.args:
        await update.message.reply_text("Uso: /quitar ID")
        return
    uid = context.args[0]
    data["users"].pop(uid, None)
    save_data(data)
    await update.message.reply_text(f"{uid} quitado del VIP")

async def cmd_historial(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    h = data["history"][-10:]
    if not h:
        await update.message.reply_text("Sin historial aún")
        return
    txt = "\n\n".join([f"{x.get('user_id')}: {x.get('text')}" for x in h])
    await update.message.reply_text(f"Últimos 10:\n\n{txt}")

def main():
    if not BOT_TOKEN:
        print("ERROR: Falta BOT_TOKEN en Environment", flush=True)
        return
    keep_alive()
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(BusinessConnectionHandler(on_business_connection))
    application.add_handler(BusinessMessagesHandler(on_business_message, filters.TEXT & ~filters.COMMAND))
    application.add_handler(BusinessMessagesHandler(on_business_photo, filters.PHOTO))
    application.add_handler(CallbackQueryHandler(on_callback))
    application.add_handler(CommandHandler("start", cmd_start))
    application.add_handler(CommandHandler("agregar", cmd_agregar))
    application.add_handler(CommandHandler("ver", cmd_ver))
    application.add_handler(CommandHandler("quitar", cmd_quitar))
    application.add_handler(CommandHandler("historial", cmd_historial))
    print("Bot VIP Asistente con HISTORIAL, VENCIMIENTOS y ANTI-BUCLE iniciado", flush=True)
    application.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=False)

if __name__ == "__main__":
    main()

import os
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
import yt_dlp

TOKEN = os.environ.get("TOKEN", "8704620135:AAHnWDHuKCxQKhxDr9clw91EgfJsAEpwCAI")
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def is_valid_url(text):
    return any(x in text for x in ["youtube.com", "youtu.be", "instagram.com"])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Salom! YouTube yoki Instagram havolasini yuboring.")

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    chat_id = update.effective_chat.id
    if not is_valid_url(url):
        await update.message.reply_text("Faqat YouTube yoki Instagram havolasi yuboring!")
        return
    msg = await update.message.reply_text("Yuklanmoqda...")
    try:
        video_path = f"{DOWNLOAD_DIR}/{chat_id}_video.mp4"
        with yt_dlp.YoutubeDL({
            'format': 'best[ext=mp4]/best',
            'outtmpl': video_path,
            'quiet': True
        }) as ydl:
            ydl.download([url])
        await msg.edit_text("Video yuborilmoqda...")
        with open(video_path, 'rb') as vf:
            await context.bot.send_video(
                chat_id=chat_id,
                video=vf,
                supports_streaming=True,
                read_timeout=120,
                write_timeout=120,
                connect_timeout=120
            )
        audio_path = f"{DOWNLOAD_DIR}/{chat_id}_audio"
        with yt_dlp.YoutubeDL({
            'format': 'bestaudio/best',
            'outtmpl': audio_path,
            'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}],
            'quiet': True
        }) as ydl:
            ydl.download([url])
        await msg.edit_text("Musiqa yuborilmoqda...")
        with open(f"{audio_path}.mp3", 'rb') as af:
            await context.bot.send_audio(
                chat_id=chat_id,
                audio=af,
                read_timeout=120,
                write_timeout=120,
                connect_timeout=120
            )
        await msg.edit_text("Tayyor!")
    except Exception as e:
        await msg.edit_text(f"Xatolik: {str(e)}")
    finally:
        for f in os.listdir(DOWNLOAD_DIR):
            if f.startswith(str(chat_id)):
                try:
                    os.remove(f"{DOWNLOAD_DIR}/{f}")
                except:
                    pass

app = ApplicationBuilder().token(TOKEN).read_timeout(120).write_timeout(120).connect_timeout(120).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
print("Bot ishga tushdi!")
app.run_polling()

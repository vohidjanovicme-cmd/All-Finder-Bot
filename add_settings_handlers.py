from pathlib import Path

file = Path("main.py")
text = file.read_text(encoding="utf-8")

handlers = '''

# =========================
# SETTINGS HANDLERS
# =========================

@dp.callback_query(F.data == "video_quality")
async def video_quality_handler(callback: CallbackQuery):
    await callback.answer("🎥 Video sifati: 360p • 480p • 720p • 1080p • 2K • 4K", show_alert=True)

@dp.callback_query(F.data == "notifications")
async def notifications_handler(callback: CallbackQuery):
    await callback.answer("🔔 Bildirishnomalar sozlamalari tez orada qo'shiladi.", show_alert=True)

@dp.callback_query(F.data == "statistics")
async def statistics_handler(callback: CallbackQuery):
    await callback.answer("📊 Statistika bo'limi tez orada qo'shiladi.", show_alert=True)

@dp.callback_query(F.data == "help")
async def help_handler(callback: CallbackQuery):
    await callback.answer("❓ Yordam bo'limi tez orada qo'shiladi.", show_alert=True)

@dp.callback_query(F.data == "about_bot")
async def about_bot_handler(callback: CallbackQuery):
    await callback.answer("ℹ️ All Finder Bot\\nVersiya: 1.0", show_alert=True)

'''

marker = "async def main():"

if handlers not in text:
    text = text.replace(marker, handlers + "\n" + marker)
    file.write_text(text, encoding="utf-8")
    print("✅ Settings handlerlari qo'shildi.")
else:
    print("ℹ️ Handlerlar allaqachon mavjud.")

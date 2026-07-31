import asyncio
import os
import sqlite3
def init_video_cache():
    conn = sqlite3.connect("music_cache.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS video_cache (
            video_key TEXT PRIMARY KEY,
            file_id TEXT NOT NULL,
            title TEXT,
            uploader TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_video_cache(video_key, file_id, title, uploader):
    conn = sqlite3.connect("music_cache.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO video_cache
        (video_key, file_id, title, uploader)
        VALUES (?, ?, ?, ?)
    """, (
        video_key,
        file_id,
        title,
        uploader
    ))

    conn.commit()
    conn.close()


def get_video_cache(video_key):
    conn = sqlite3.connect("music_cache.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT file_id, title, uploader
        FROM video_cache
        WHERE video_key = ?
    """, (video_key,))

    result = cursor.fetchone()
    conn.close()

    return result


def init_music_cache():

    conn = sqlite3.connect(
        "music_cache.db"
    )

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS music_cache (
            music_key TEXT PRIMARY KEY,
            file_id TEXT NOT NULL,
            title TEXT,
            artist TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS music_playlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            music_key TEXT NOT NULL,
            file_id TEXT NOT NULL,
            title TEXT,
            artist TEXT,
            UNIQUE(user_id, music_key)
        )
    """)

    conn.commit()
    conn.close()


def get_cached_music(
    music_key
):

    conn = sqlite3.connect(
        "music_cache.db"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT file_id
        FROM music_cache
        WHERE music_key = ?
        """,
        (music_key,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]

    return None


def save_music_cache(
    music_key,
    file_id,
    title,
    artist
):

    conn = sqlite3.connect(
        "music_cache.db"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT OR REPLACE INTO music_cache
        (music_key, file_id, title, artist)
        VALUES (?, ?, ?, ?)
        """,
        (
            music_key,
            file_id,
            title,
            artist
        )
    )

    conn.commit()
    conn.close()
def save_to_playlist(
    user_id,
    music_key,
    file_id,
    title,
    artist
):
    conn = sqlite3.connect(
        "music_cache.db"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT OR IGNORE INTO music_playlist
        (user_id, music_key, file_id, title, artist)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            user_id,
            music_key,
            file_id,
            title,
            artist
        )
    )

    conn.commit()
    conn.close()


def get_user_playlist(
    user_id
):
    conn = sqlite3.connect(
        "music_cache.db"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, music_key, file_id, title, artist
        FROM music_playlist
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user_id,)
    )

    results = cursor.fetchall()

    conn.close()

    return results


def delete_from_playlist(
    user_id,
    music_key
):
    conn = sqlite3.connect(
        "music_cache.db"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM music_playlist
        WHERE user_id = ?
        AND music_key = ?
        """,
        (
            user_id,
            music_key
        )
    )

    conn.commit()
    conn.close()


from aiogram.types import FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
import tempfile
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    MenuButtonCommands,
    BotCommand,
)
from dotenv import load_dotenv



# =========================
# SETTINGS / PLAYLIST TARJIMALARI
# =========================

SETTINGS_TEXTS = {
    "uz": {
        "settings": "⚙️ <b>Sozlamalar</b>\n\nKerakli bo‘limni tanlang:",
        "change_language": "🌐 Tilni o‘zgartirish",
        "music_playlist": "🎵 Musiqa Playlist",
        "video_playlist": "🎬 Video Playlist",
        "help": "❓ Yordam",
        "about": "ℹ️ Bot haqida",
        "back_settings": "⬅️ Sozlamalarga qaytish",
        "choose_language": "🌍 <b>Yangi tilni tanlang:</b>",
        "saved": "✅ Til saqlandi!",
        "playlist": "❤️ <b>Playlist</b>\n\nSaqlangan fayllaringiz turini tanlang:",
        "music_playlist_title": "🎵 <b>Musiqa Playlist</b>",
        "video_playlist_title": "🎬 <b>Video Playlist</b>",
        "playlist_empty": "Playlist hozircha bo‘sh.",
        "delete": "🗑 O‘chirish",
        "back": "⬅️ Orqaga",
        "not_found": "❌ Topilmadi.",
        "help_text": "❓ <b>Yordam</b>\n\nMusiqa nomi yoki artist nomini yuboring. Video havolasini yuborsangiz, bot videoni yuklab beradi.",
        "about_text": "ℹ️ <b>Bot haqida</b>\n\n🤖 All Finder Bot\n\n🎵 Musiqa qidirish va yuklash\n🎬 Video yuklash\n❤️ Playlist bilan ishlash",
    },
    "ru": {
        "settings": "⚙️ <b>Настройки</b>\n\nВыберите нужный раздел:",
        "change_language": "🌐 Изменить язык",
        "music_playlist": "🎵 Музыкальный плейлист",
        "video_playlist": "🎬 Видео плейлист",
        "help": "❓ Помощь",
        "about": "ℹ️ О боте",
        "back_settings": "⬅️ Вернуться в настройки",
        "choose_language": "🌍 <b>Выберите новый язык:</b>",
        "saved": "✅ Язык сохранён!",
        "playlist": "❤️ <b>Плейлист</b>\n\nВыберите тип сохранённых файлов:",
        "music_playlist_title": "🎵 <b>Музыкальный плейлист</b>",
        "video_playlist_title": "🎬 <b>Видео плейлист</b>",
        "playlist_empty": "Плейлист пока пуст.",
        "delete": "🗑 Удалить",
        "back": "⬅️ Назад",
        "not_found": "❌ Не найдено.",
        "help_text": "❓ <b>Помощь</b>\n\nОтправьте название песни или имя исполнителя. Отправьте ссылку на видео, чтобы бот скачал его.",
        "about_text": "ℹ️ <b>О боте</b>\n\n🤖 All Finder Bot\n\n🎵 Поиск и скачивание музыки\n🎬 Скачивание видео\n❤️ Работа с плейлистами",
    },
    "en": {
        "settings": "⚙️ <b>Settings</b>\n\nChoose a section:",
        "change_language": "🌐 Change language",
        "music_playlist": "🎵 Music Playlist",
        "video_playlist": "🎬 Video Playlist",
        "help": "❓ Help",
        "about": "ℹ️ About bot",
        "back_settings": "⬅️ Back to settings",
        "choose_language": "🌍 <b>Choose a new language:</b>",
        "saved": "✅ Language saved!",
        "playlist": "❤️ <b>Playlist</b>\n\nChoose the type of your saved files:",
        "music_playlist_title": "🎵 <b>Music Playlist</b>",
        "video_playlist_title": "🎬 <b>Video Playlist</b>",
        "playlist_empty": "The playlist is currently empty.",
        "delete": "🗑 Delete",
        "back": "⬅️ Back",
        "not_found": "❌ Not found.",
        "help_text": "❓ <b>Help</b>\n\nSend a song title or artist name. Send a video link and the bot will download it.",
        "about_text": "ℹ️ <b>About bot</b>\n\n🤖 All Finder Bot\n\n🎵 Music search and download\n🎬 Video download\n❤️ Playlist management",
    },
    "tr": {
        "settings": "⚙️ <b>Ayarlar</b>\n\nBir bölüm seçin:",
        "change_language": "🌐 Dili değiştir",
        "music_playlist": "🎵 Müzik Listesi",
        "video_playlist": "🎬 Video Listesi",
        "help": "❓ Yardım",
        "about": "ℹ️ Bot hakkında",
        "back_settings": "⬅️ Ayarlara dön",
        "choose_language": "🌍 <b>Yeni dili seçin:</b>",
        "saved": "✅ Dil kaydedildi!",
        "playlist": "❤️ <b>Oynatma Listesi</b>\n\nKayıtlı dosya türünü seçin:",
        "music_playlist_title": "🎵 <b>Müzik Listesi</b>",
        "video_playlist_title": "🎬 <b>Video Listesi</b>",
        "playlist_empty": "Oynatma listesi şu anda boş.",
        "delete": "🗑 Sil",
        "back": "⬅️ Geri",
        "not_found": "❌ Bulunamadı.",
        "help_text": "❓ <b>Yardım</b>\n\nŞarkı adını veya sanatçı adını gönderin. Video bağlantısı gönderirseniz bot videoyu indirir.",
        "about_text": "ℹ️ <b>Bot hakkında</b>\n\n🤖 All Finder Bot\n\n🎵 Müzik arama ve indirme\n🎬 Video indirme\n❤️ Oynatma listesi yönetimi",
    },
}


def settings_text(user_id, key):
    lang = get_user_language(user_id) or "uz"
    if lang not in SETTINGS_TEXTS:
        lang = "uz"
    return SETTINGS_TEXTS[lang].get(key, SETTINGS_TEXTS["uz"].get(key, key))


def settings_keyboard(user_id):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=settings_text(user_id, "change_language"),
                    callback_data="change_language"
                )
            ],
            [
                InlineKeyboardButton(
                    text=settings_text(user_id, "music_playlist"),
                    callback_data="open_music_playlist"
                )
            ],
            [
                InlineKeyboardButton(
                    text=settings_text(user_id, "video_playlist"),
                    callback_data="open_video_playlist"
                )
            ],
            [
                InlineKeyboardButton(
                    text=settings_text(user_id, "help"),
                    callback_data="settings_help"
                )
            ],
            [
                InlineKeyboardButton(
                    text=settings_text(user_id, "about"),
                    callback_data="settings_about"
                )
            ],
        ]
    )


def playlist_keyboard(user_id):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=settings_text(user_id, "music_playlist"),
                    callback_data="open_music_playlist"
                )
            ],
            [
                InlineKeyboardButton(
                    text=settings_text(user_id, "video_playlist"),
                    callback_data="open_video_playlist"
                )
            ],
            [
                InlineKeyboardButton(
                    text=settings_text(user_id, "back_settings"),
                    callback_data="back_to_settings"
                )
            ],
        ]
    )


# =========================
# SOZLAMALAR
# =========================

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN .env faylida topilmadi!")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

DB_NAME = "allfinder.db"


# =========================
# DATABASE
# =========================

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            language TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def get_user_language(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT language FROM users WHERE user_id = ?",
        (user_id,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]

    return None


def save_user_language(user_id, language):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO users (user_id, language)
        VALUES (?, ?)
        ON CONFLICT(user_id)
        DO UPDATE SET language = excluded.language
    """, (user_id, language))

    conn.commit()
    conn.close()


# =========================
# TIL TANLASH
# =========================

def language_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🇺🇿 O'zbek",
                    callback_data="lang_uz"
                ),
                InlineKeyboardButton(
                    text="🇷🇺 Русский",
                    callback_data="lang_ru"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🇬🇧 English",
                    callback_data="lang_en"
                ),
                InlineKeyboardButton(
                    text="🇹🇷 Türkçe",
                    callback_data="lang_tr"
                ),
            ],
        ]
    )


# =========================
# TO'LIQ TAVSIF
# =========================

def full_description(language):

    texts = {

        "uz": """
👋 <b>Assalomu alaykum va All Finder Bot'ga xush kelibsiz!</b>

🤖 <b>All Finder</b> — musiqa va videolarni topish, yuklab olish va saqlash uchun qulay universal bot.

🎥 <b>Video imkoniyatlari:</b>
• YouTube
• Instagram
• TikTok
• Facebook
• Pinterest
• Likee

🎵 <b>Musiqa imkoniyatlari:</b>
• Artist nomi bo'yicha qidirish
• Qo'shiq nomi bo'yicha qidirish
• Video havolasidan musiqa ajratib olish
• Audio yoki video orqali qo'shiqni aniqlash
• Musiqalarni turli natijalar orasidan tanlash

⚡ <b>Qo'shimcha imkoniyatlar:</b>
• Yuqori sifatli video yuklab olish
• Tezkor ishlash
• Musiqa va videolarni Playlist'ga saqlash
• Qulay va sodda interfeys

❤️ Sevimli musiqalaringiz va videolaringizni Playlist orqali saqlab boring.

🚀 Kerakli funksiyani tanlang yoki menga musiqa nomi, artist nomi yoki video havolasini yuboring!
""",

        "ru": """
👋 <b>Здравствуйте и добро пожаловать в All Finder Bot!</b>

🤖 <b>All Finder</b> — удобный универсальный бот для поиска, скачивания и сохранения музыки и видео.

🎥 <b>Возможности видео:</b>
• YouTube
• Instagram
• TikTok
• Facebook
• Pinterest
• Likee

🎵 <b>Возможности музыки:</b>
• Поиск по имени исполнителя
• Поиск по названию песни
• Извлечение музыки из видеоссылки
• Распознавание песни по аудио или видео
• Выбор музыки из результатов поиска

⚡ <b>Дополнительные возможности:</b>
• Скачивание видео в высоком качестве
• Быстрая работа
• Сохранение музыки и видео в Плейлист
• Удобный и простой интерфейс

❤️ Сохраняйте любимую музыку и видео в своем Плейлисте.

🚀 Выберите нужную функцию или отправьте название песни, имя исполнителя или ссылку на видео!
""",

        "en": """
👋 <b>Hello and welcome to All Finder Bot!</b>

🤖 <b>All Finder</b> is a convenient universal bot for finding, downloading and saving music and videos.

🎥 <b>Video features:</b>
• YouTube
• Instagram
• TikTok
• Facebook
• Pinterest
• Likee

🎵 <b>Music features:</b>
• Search by artist name
• Search by song title
• Extract music from a video link
• Identify songs from audio or video
• Choose music from search results

⚡ <b>Additional features:</b>
• High-quality video downloads
• Fast performance
• Save music and videos to your Playlist
• Simple and convenient interface

❤️ Save your favorite music and videos to your Playlist.

🚀 Choose a function or send me a song title, artist name or video link!
""",

        "tr": """
👋 <b>Merhaba ve All Finder Bot'a hoş geldiniz!</b>

🤖 <b>All Finder</b> müzik ve videoları bulmak, indirmek ve kaydetmek için kullanışlı bir bot.

🎥 <b>Video özellikleri:</b>
• YouTube
• Instagram
• TikTok
• Facebook
• Pinterest
• Likee

🎵 <b>Müzik özellikleri:</b>
• Sanatçı adına göre arama
• Şarkı adına göre arama
• Video bağlantısından müzik çıkarma
• Ses veya video ile şarkı tanıma
• Arama sonuçlarından müzik seçme

⚡ <b>Ek özellikler:</b>
• Yüksek kaliteli video indirme
• Hızlı çalışma
• Müzik ve videoları Oynatma Listesine kaydetme
• Kolay ve kullanışlı arayüz

❤️ Favori müzik ve videolarınızı Oynatma Listenize kaydedin.

🚀 Bir özellik seçin veya bana şarkı adını, sanatçı adını ya da video bağlantısını gönderin!
"""
    }

    return texts.get(language, texts["uz"])


# =========================
# MENU BUYRUQLARI
# =========================

def menu_commands(language):

    commands = {

        "uz": [
            BotCommand(command="settings", description="⚙️ Sozlamalar"),
            BotCommand(command="playlist", description="❤️ Playlist"),
            BotCommand(command="help", description="❓ Yordam"),
            BotCommand(command="channel", description="📢 Kanal"),
        ],

        "ru": [
            BotCommand(command="settings", description="⚙️ Настройки"),
            BotCommand(command="playlist", description="❤️ Плейлист"),
            BotCommand(command="help", description="❓ Помощь"),
            BotCommand(command="channel", description="📢 Канал"),
        ],

        "en": [
            BotCommand(command="settings", description="⚙️ Settings"),
            BotCommand(command="playlist", description="❤️ Playlist"),
            BotCommand(command="help", description="❓ Help"),
            BotCommand(command="channel", description="📢 Channel"),
        ],

        "tr": [
            BotCommand(command="settings", description="⚙️ Ayarlar"),
            BotCommand(command="playlist", description="❤️ Oynatma listesi"),
            BotCommand(command="help", description="❓ Yardım"),
            BotCommand(command="channel", description="📢 Kanal"),
        ],
    }

    return commands.get(language, commands["uz"])


async def update_menu(user_id, language):

    await bot.set_my_commands(
        menu_commands(language),
        scope={
            "type": "chat",
            "chat_id": user_id
        }
    )


# =========================
# START
# =========================


# =========================
# BOT MATNLARI / LOCALIZATION
# =========================

BOT_TEXTS = {
    "uz": {
        "ready": "⚡ Tayyor!",
        "music_downloading": "⏳ Musiqa yuklanmoqda...",
        "searching": "🔎 Qidirilmoqda...",
        "video_downloading": "⏳ Video yuklanmoqda...",
        "music_searching": "🎵 Musiqa qidirilmoqda...",
        "music_identifying": "🔍 Musiqa aniqlanmoqda...",
        "not_found": "❌ Hech narsa topilmadi.",
        "video_error": "❌ Videoni yuklashda xatolik yuz berdi.",
        "music_error": "❌ Musiqani yuklashda xatolik yuz berdi.",
        "audio_error": "❌ Audio faylni aniqlashda xatolik yuz berdi.",
        "playlist_saved": "❤️ Playlistga saqlandi.",
        "deleted": "🗑 O'chirildi.",
        "previous": "⬅️ Oldingi",
        "next": "Keyingi ➡️",
        "music": "🎵 Musiqa",
        "video": "🎬 Video",
        "artist": "Ijrochi",
        "song": "Qo'shiq",
        "results": "Natijalar",
    },
    "ru": {
        "ready": "⚡ Готово!",
        "music_downloading": "⏳ Музыка загружается...",
        "searching": "🔎 Поиск...",
        "video_downloading": "⏳ Загрузка видео...",
        "music_searching": "🎵 Поиск музыки...",
        "music_identifying": "🔍 Распознавание музыки...",
        "not_found": "❌ Ничего не найдено.",
        "video_error": "❌ Ошибка при загрузке видео.",
        "music_error": "❌ Ошибка при загрузке музыки.",
        "audio_error": "❌ Ошибка распознавания аудио.",
        "playlist_saved": "❤️ Сохранено в плейлист.",
        "deleted": "🗑 Удалено.",
        "previous": "⬅️ Назад",
        "next": "Далее ➡️",
        "music": "🎵 Музыка",
        "video": "🎬 Видео",
        "artist": "Исполнитель",
        "song": "Песня",
        "results": "Результаты",
    },
    "en": {
        "ready": "⚡ Ready!",
        "music_downloading": "⏳ Music is downloading...",
        "searching": "🔎 Searching...",
        "video_downloading": "⏳ Downloading video...",
        "music_searching": "🎵 Searching for music...",
        "music_identifying": "🔍 Identifying music...",
        "not_found": "❌ Nothing found.",
        "video_error": "❌ Error downloading the video.",
        "music_error": "❌ Error downloading the music.",
        "audio_error": "❌ Error recognizing the audio.",
        "playlist_saved": "❤️ Saved to playlist.",
        "deleted": "🗑 Deleted.",
        "previous": "⬅️ Previous",
        "next": "Next ➡️",
        "music": "🎵 Music",
        "video": "🎬 Video",
        "artist": "Artist",
        "song": "Song",
        "results": "Results",
    },
    "tr": {
        "ready": "⚡ Hazır!",
        "music_downloading": "⏳ Müzik indiriliyor...",
        "searching": "🔎 Aranıyor...",
        "video_downloading": "⏳ Video indiriliyor...",
        "music_searching": "🎵 Müzik aranıyor...",
        "music_identifying": "🔍 Müzik tanınıyor...",
        "not_found": "❌ Hiçbir şey bulunamadı.",
        "video_error": "❌ Video indirilirken hata oluştu.",
        "music_error": "❌ Müzik indirilirken hata oluştu.",
        "audio_error": "❌ Ses tanınırken hata oluştu.",
        "playlist_saved": "❤️ Çalma listesine kaydedildi.",
        "deleted": "🗑 Silindi.",
        "previous": "⬅️ Önceki",
        "next": "Sonraki ➡️",
        "music": "🎵 Müzik",
        "video": "🎬 Video",
        "artist": "Sanatçı",
        "song": "Şarkı",
        "results": "Sonuçlar",
    }
}


def playlist_button_text(user_id, key):
    lang = get_user_language(user_id) or "uz"

    texts = {
        "uz": {
            "save": "❤️ Playlistga saqlash",
            "delete": "🗑 O'chirish",
        },
        "ru": {
            "save": "❤️ Сохранить в плейлист",
            "delete": "🗑 Удалить",
        },
        "en": {
            "save": "❤️ Save to playlist",
            "delete": "🗑 Delete",
        },
        "tr": {
            "save": "❤️ Çalma listesine kaydet",
            "delete": "🗑 Sil",
        },
    }

    return texts.get(lang, texts["uz"]).get(key, key)


def bot_text_from_user(user_id, key):
    try:
        lang = get_user_language(user_id) or "uz"
    except Exception:
        lang = "uz"

    if lang not in BOT_TEXTS:
        lang = "uz"

    return BOT_TEXTS[lang].get(
        key,
        BOT_TEXTS["uz"].get(key, key)
    )


def bot_text(message, key):
    try:
        user_id = message.from_user.id
        lang = get_user_language(user_id)
    except Exception:
        lang = "uz"

    if lang not in BOT_TEXTS:
        lang = "uz"

    return BOT_TEXTS[lang].get(key, BOT_TEXTS["uz"].get(key, key))


@dp.message(CommandStart())
async def start_handler(message: Message):

    user_id = message.from_user.id

    language = get_user_language(user_id)

    # Birinchi marta kirish
    if language is None:

        await message.answer(
            "🌍 <b>Tilni tanlang:</b>\n\n"
            "🇺🇿 O'zbek\n"
            "🇷🇺 Русский\n"
            "🇬🇧 English\n"
            "🇹🇷 Türkçe",
            parse_mode="HTML",
            reply_markup=language_keyboard()
        )

        return

    # Til oldin tanlangan
    await update_menu(user_id, language)

    await message.answer(
        full_description(language),
        parse_mode="HTML"
    )


# =========================
# TIL TANLASH
# =========================

@dp.callback_query(F.data.startswith("lang_"))
async def language_handler(callback: CallbackQuery):

    user_id = callback.from_user.id

    language = callback.data.split("_")[1]

    # Tilni saqlash
    save_user_language(user_id, language)

    # Menu'ni shu tilga moslash
    await update_menu(user_id, language)

    # Til tanlash xabarini o'zgartirish
    await callback.message.edit_text(
        full_description(language),
        parse_mode="HTML"
    )

    await callback.answer("✅ Til saqlandi!")


# =========================
# SOZLAMALAR
# =========================

def settings_back_keyboard(language):
    texts = {
        "uz": "⬅️ Orqaga",
        "ru": "⬅️ Назад",
        "en": "⬅️ Back",
        "tr": "⬅️ Geri"
    }

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=texts.get(language, texts["uz"]),
                    callback_data="settings_back"
                )
            ]
        ]
    )


@dp.message(F.text == "/settings")
async def settings_handler(message: Message):
    user_id = message.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": {
            "title": "⚙️ <b>Sozlamalar</b>\n\nKerakli sozlamani tanlang:",
            "language": "🌐 Tilni o‘zgartirish",
            "quality": "🎬 Video sifati",
            "notifications": "🔔 Bildirishnomalar",
            "stats": "📊 Mening statistikam",
            "about": "🤖 Bot haqida",
        },
        "ru": {
            "title": "⚙️ <b>Настройки</b>\n\nВыберите нужную настройку:",
            "language": "🌐 Изменить язык",
            "quality": "🎬 Качество видео",
            "notifications": "🔔 Уведомления",
            "stats": "📊 Моя статистика",
            "about": "🤖 О боте",
        },
        "en": {
            "title": "⚙️ <b>Settings</b>\n\nChoose a setting:",
            "language": "🌐 Change language",
            "quality": "🎬 Video quality",
            "notifications": "🔔 Notifications",
            "stats": "📊 My statistics",
            "about": "🤖 About the bot",
        },
        "tr": {
            "title": "⚙️ <b>Ayarlar</b>\n\nBir ayar seçin:",
            "language": "🌐 Dili değiştir",
            "quality": "🎬 Video kalitesi",
            "notifications": "🔔 Bildirimler",
            "stats": "📊 İstatistiklerim",
            "about": "🤖 Bot hakkında",
        }
    }

    t = texts.get(language, texts["uz"])

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t["language"],
                    callback_data="change_language"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["quality"],
                    callback_data="settings_video_quality"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["notifications"],
                    callback_data="settings_notifications"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["stats"],
                    callback_data="settings_my_stats"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["about"],
                    callback_data="settings_about"
                )
            ]
        ]
    )

    await message.answer(
        t["title"],
        parse_mode="HTML",
        reply_markup=keyboard
    )


@dp.callback_query(F.data == "settings_back")
async def settings_back_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": {
            "title": "⚙️ <b>Sozlamalar</b>\n\nKerakli sozlamani tanlang:",
            "language": "🌐 Tilni o‘zgartirish",
            "quality": "🎬 Video sifati",
            "notifications": "🔔 Bildirishnomalar",
            "stats": "📊 Mening statistikam",
            "about": "🤖 Bot haqida"
        },
        "ru": {
            "title": "⚙️ <b>Настройки</b>\n\nВыберите нужную настройку:",
            "language": "🌐 Изменить язык",
            "quality": "🎬 Качество видео",
            "notifications": "🔔 Уведомления",
            "stats": "📊 Моя статистика",
            "about": "🤖 О боте"
        },
        "en": {
            "title": "⚙️ <b>Settings</b>\n\nChoose a setting:",
            "language": "🌐 Change language",
            "quality": "🎬 Video quality",
            "notifications": "🔔 Notifications",
            "stats": "📊 My statistics",
            "about": "🤖 About the bot"
        },
        "tr": {
            "title": "⚙️ <b>Ayarlar</b>\n\nBir ayar seçin:",
            "language": "🌐 Dili değiştir",
            "quality": "🎬 Video kalitesi",
            "notifications": "🔔 Bildirimler",
            "stats": "📊 İstatistiklerim",
            "about": "🤖 Bot hakkında"
        }
    }

    t = texts.get(language, texts["uz"])

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t["language"], callback_data="change_language")],
            [InlineKeyboardButton(text=t["quality"], callback_data="settings_video_quality")],
            [InlineKeyboardButton(text=t["notifications"], callback_data="settings_notifications")],
            [InlineKeyboardButton(text=t["stats"], callback_data="settings_my_stats")],
            [InlineKeyboardButton(text=t["about"], callback_data="settings_about")]
        ]
    )

    await callback.message.edit_text(
        t["title"],
        parse_mode="HTML",
        reply_markup=keyboard
    )
    await callback.answer()


@dp.callback_query(F.data == "settings_video_quality")
async def settings_video_quality_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    titles = {
        "uz": "🎬 <b>Video sifatini tanlang:</b>",
        "ru": "🎬 <b>Выберите качество видео:</b>",
        "en": "🎬 <b>Choose video quality:</b>",
        "tr": "🎬 <b>Video kalitesini seçin:</b>"
    }

    qualities = ["144p", "240p", "360p", "480p", "720p", "1080p", "2K", "4K"]

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=q,
                    callback_data=f"video_quality:{q}"
                )
            ]
            for q in qualities
        ] + [
            [
                InlineKeyboardButton(
                    text={
                        "uz": "⬅️ Orqaga",
                        "ru": "⬅️ Назад",
                        "en": "⬅️ Back",
                        "tr": "⬅️ Geri"
                    }.get(language, "⬅️ Orqaga"),
                    callback_data="settings_back"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        titles.get(language, titles["uz"]),
        parse_mode="HTML",
        reply_markup=keyboard
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("video_quality:"))
async def video_quality_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"
    quality = callback.data.split(":")[1]

    texts = {
        "uz": f"✅ Video sifati <b>{quality}</b> qilib o‘rnatildi.",
        "ru": f"✅ Качество видео установлено: <b>{quality}</b>.",
        "en": f"✅ Video quality set to <b>{quality}</b>.",
        "tr": f"✅ Video kalitesi <b>{quality}</b> olarak ayarlandı."
    }

    await callback.answer(
        texts.get(language, texts["uz"]),
        show_alert=True
    )


@dp.callback_query(F.data == "settings_notifications")
async def settings_notifications_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    titles = {
        "uz": "🔔 <b>Bildirishnomalar</b>\n\nHolatni tanlang:",
        "ru": "🔔 <b>Уведомления</b>\n\nВыберите состояние:",
        "en": "🔔 <b>Notifications</b>\n\nChoose a status:",
        "tr": "🔔 <b>Bildirimler</b>\n\nBir durum seçin:"
    }

    buttons = {
        "uz": ("✅ Yoqish", "❌ O‘chirish"),
        "ru": ("✅ Включить", "❌ Выключить"),
        "en": ("✅ Enable", "❌ Disable"),
        "tr": ("✅ Aç", "❌ Kapat")
    }

    on_text, off_text = buttons.get(language, buttons["uz"])

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=on_text,
                    callback_data="notifications_on"
                ),
                InlineKeyboardButton(
                    text=off_text,
                    callback_data="notifications_off"
                )
            ],
            [
                InlineKeyboardButton(
                    text={
                        "uz": "⬅️ Orqaga",
                        "ru": "⬅️ Назад",
                        "en": "⬅️ Back",
                        "tr": "⬅️ Geri"
                    }.get(language, "⬅️ Orqaga"),
                    callback_data="settings_back"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        titles.get(language, titles["uz"]),
        parse_mode="HTML",
        reply_markup=keyboard
    )
    await callback.answer()


@dp.callback_query(F.data.in_({"notifications_on", "notifications_off"}))
async def notifications_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    enabled = callback.data == "notifications_on"

    texts = {
        "uz": "🔔 Bildirishnomalar yoqildi." if enabled else "🔕 Bildirishnomalar o‘chirildi.",
        "ru": "🔔 Уведомления включены." if enabled else "🔕 Уведомления выключены.",
        "en": "🔔 Notifications enabled." if enabled else "🔕 Notifications disabled.",
        "tr": "🔔 Bildirimler açıldı." if enabled else "🔕 Bildirimler kapatıldı."
    }

    await callback.answer(
        texts.get(language, texts["uz"]),
        show_alert=True
    )


@dp.callback_query(F.data == "settings_my_stats")
async def settings_my_stats_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": "📊 <b>Mening statistikam</b>\n\nSizning shaxsiy yuklamalar statistikangiz shu yerda ko‘rsatiladi.",
        "ru": "📊 <b>Моя статистика</b>\n\nЗдесь будет показана ваша личная статистика загрузок.",
        "en": "📊 <b>My statistics</b>\n\nYour personal download statistics will be shown here.",
        "tr": "📊 <b>İstatistiklerim</b>\n\nKişisel indirme istatistikleriniz burada gösterilecektir."
    }

    await callback.message.edit_text(
        texts.get(language, texts["uz"]),
        parse_mode="HTML",
        reply_markup=settings_back_keyboard(language)
    )
    await callback.answer()


@dp.callback_query(F.data == "settings_about")
async def settings_about_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": "🤖 <b>Bot haqida</b>\n\n🎵 Musiqa qidirish va yuklash\n🎬 Video qidirish va yuklash\n🌐 4 xil tilni qo‘llab-quvvatlaydi",
        "ru": "🤖 <b>О боте</b>\n\n🎵 Поиск и загрузка музыки\n🎬 Поиск и загрузка видео\n🌐 Поддержка 4 языков",
        "en": "🤖 <b>About the bot</b>\n\n🎵 Music search and download\n🎬 Video search and download\n🌐 Supports 4 languages",
        "tr": "🤖 <b>Bot hakkında</b>\n\n🎵 Müzik arama ve indirme\n🎬 Video arama ve indirme\n🌐 4 dil desteği"
    }

    await callback.message.edit_text(
        texts.get(language, texts["uz"]),
        parse_mode="HTML",
        reply_markup=settings_back_keyboard(language)
    )
    await callback.answer()


# =========================
# TILNI O'ZGARTIRISH
# =========================

@dp.callback_query(F.data == "change_language")
async def change_language_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": "🌍 <b>Yangi tilni tanlang:</b>",
        "ru": "🌍 <b>Выберите новый язык:</b>",
        "en": "🌍 <b>Select a new language:</b>",
        "tr": "🌍 <b>Yeni dili seçin:</b>"
    }

    await callback.message.edit_text(
        texts.get(language, texts["uz"]),
        parse_mode="HTML",
        reply_markup=language_keyboard()
    )

    await callback.answer()

@dp.callback_query(F.data == "settings_help")
async def settings_help_handler(callback: CallbackQuery):
    user_id = callback.from_user.id

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=settings_text(user_id, "back_settings"),
                    callback_data="back_to_settings"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        settings_text(user_id, "help_text"),
        parse_mode="HTML",
        reply_markup=keyboard
    )

    await callback.answer()


@dp.callback_query(F.data == "settings_about")
async def settings_about_handler(callback: CallbackQuery):
    user_id = callback.from_user.id

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=settings_text(user_id, "back_settings"),
                    callback_data="back_to_settings"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        settings_text(user_id, "about_text"),
        parse_mode="HTML",
        reply_markup=keyboard
    )

    await callback.answer()


@dp.callback_query(F.data == "back_to_settings")
async def back_to_settings_handler(callback: CallbackQuery):
    user_id = callback.from_user.id

    await callback.message.edit_text(
        settings_text(user_id, "settings"),
        parse_mode="HTML",
        reply_markup=settings_keyboard(user_id)
    )

    await callback.answer()


# =========================
# PLAYLIST
# =========================

@dp.message(F.text == "/playlist")
async def playlist_handler(message: Message):

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🎵 Musiqa Playlist",
                    callback_data="open_music_playlist"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🎬 Video Playlist",
                    callback_data="open_video_playlist"
                )
            ]
        ]
    )

    await message.answer(
        "❤️ <b>Playlist</b>\n\n"
        "Saqlangan fayllaringiz turini tanlang:",
        parse_mode="HTML",
        reply_markup=keyboard
    )


@dp.callback_query(
    F.data == "open_music_playlist"
)
async def open_music_playlist_handler(
    callback: CallbackQuery
):

    user_id = callback.from_user.id

    playlist = get_user_playlist(
        user_id
    )

    if not playlist:
        await callback.message.edit_text(
            "🎵 <b>Musiqa Playlist</b>\n\n"
            "Playlist hozircha bo'sh.",
            parse_mode="HTML"
        )
        await callback.answer()
        return

    text = (
        "🎵 <b>Musiqa Playlist</b>\n\n"
    )

    buttons = []

    for i, item in enumerate(
        playlist,
        start=1
    ):

        playlist_id = item[0]
        title = item[3] or "Noma'lum"
        artist = item[4] or "Noma'lum artist"

        text += (
            f"<b>{i}.</b> 🎤 {artist}\n"
            f"🎵 {title}\n\n"
        )

        buttons.append(
            [
                InlineKeyboardButton(
                    text=f"▶️ {i}. {artist} - {title}",
                    callback_data=(
                        f"playlist_play:{playlist_id}"
                    )
                )
            ]
        )

        buttons.append(
            [
                InlineKeyboardButton(
                    text=f"🗑 {i}. O'chirish",
                    callback_data=(
                        f"playlist_delete:{playlist_id}"
                    )
                )
            ]
        )

    buttons.append(
        [
            InlineKeyboardButton(
                text="⬅️ Orqaga",
                callback_data="playlist_back"
            )
        ]
    )

    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=buttons
        )
    )

    await callback.answer()


@dp.callback_query(
    F.data == "open_video_playlist"
)
async def open_video_playlist_handler(
    callback: CallbackQuery
):

    user_id = callback.from_user.id

    playlist = get_video_playlist(
        user_id
    )

    if not playlist:
        await callback.message.edit_text(
            "🎬 <b>Video Playlist</b>\n\n"
            "Playlist hozircha bo'sh.",
            parse_mode="HTML"
        )
        await callback.answer()
        return

    text = (
        "🎬 <b>Video Playlist</b>\n\n"
    )

    buttons = []

    for i, item in enumerate(
        playlist,
        start=1
    ):

        video_id = item[0]
        title = item[3] or "Noma'lum video"
        uploader = item[4] or "Noma'lum"

        text += (
            f"<b>{i}.</b> 🎬 {title}\n"
            f"👤 {uploader}\n\n"
        )

        buttons.append(
            [
                InlineKeyboardButton(
                    text=f"▶️ {i}. {title}",
                    callback_data=(
                        f"video_playlist_play:{video_id}"
                    )
                )
            ]
        )

        buttons.append(
            [
                InlineKeyboardButton(
                    text=f"🗑 {i}. O'chirish",
                    callback_data=(
                        f"video_playlist_delete:{video_id}"
                    )
                )
            ]
        )

    buttons.append(
        [
            InlineKeyboardButton(
                text="⬅️ Orqaga",
                callback_data="playlist_back"
            )
        ]
    )

    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=buttons
        )
    )

    await callback.answer()


@dp.callback_query(
    F.data == "playlist_back"
)
async def playlist_back_handler(
    callback: CallbackQuery
):

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🎵 Musiqa Playlist",
                    callback_data="open_music_playlist"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🎬 Video Playlist",
                    callback_data="open_video_playlist"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        "❤️ <b>Playlist</b>\n\n"
        "Saqlangan fayllaringiz turini tanlang:",
        parse_mode="HTML",
        reply_markup=keyboard
    )

    await callback.answer()


@dp.callback_query(
    F.data.startswith("video_playlist_play:")
)
async def video_playlist_play_handler(
    callback: CallbackQuery
):

    user_id = callback.from_user.id

    video_id = int(
        callback.data.split(":")[1]
    )

    conn = sqlite3.connect(
        "music_cache.db"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT file_id, title, uploader
        FROM video_playlist
        WHERE id = ?
        AND user_id = ?
        """,
        (
            video_id,
            user_id
        )
    )

    result = cursor.fetchone()

    conn.close()

    if not result:
        await callback.answer(
            "❌ Video topilmadi.",
            show_alert=True
        )
        return

    file_id, title, uploader = result

    await callback.message.answer_video(
        video=file_id,
        caption=(
            f"🎬 <b>{title}</b>\n"
            f"👤 {uploader}"
        ),
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=playlist_button_text(user_id, "delete"),
                        callback_data="delete_video"
                    )
                ]
            ]
        )
    )

    await callback.answer(
        "▶️ Video ijro etilmoqda..."
    )


@dp.callback_query(
    F.data.startswith("video_playlist_delete:")
)
async def video_playlist_delete_handler(
    callback: CallbackQuery
):

    user_id = callback.from_user.id

    video_id = int(
        callback.data.split(":")[1]
    )

    delete_video_from_playlist(
        user_id,
        video_id
    )

    try:
        await callback.message.delete()
    except Exception:
        pass

    await callback.answer(
        "🗑 Video Playlistdan o'chirildi."
    )


# =========================
# YORDAM
# =========================

@dp.message(F.text == "/help")
async def help_command_handler(message: Message):
    user_id = message.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": {
            "title": "❓ <b>Yordam</b>\n\nKerakli bo‘limni tanlang:",
            "how": "📖 Botdan qanday foydalanish",
            "update": "🔄 Botni yangilash",
            "admin": "👨‍💻 Adminga murojaat"
        },
        "ru": {
            "title": "❓ <b>Помощь</b>\n\nВыберите нужный раздел:",
            "how": "📖 Как пользоваться ботом",
            "update": "🔄 Обновление бота",
            "admin": "👨‍💻 Связаться с администратором"
        },
        "en": {
            "title": "❓ <b>Help</b>\n\nChoose a section:",
            "how": "📖 How to use the bot",
            "update": "🔄 Bot updates",
            "admin": "👨‍💻 Contact administrator"
        },
        "tr": {
            "title": "❓ <b>Yardım</b>\n\nBir bölüm seçin:",
            "how": "📖 Bot nasıl kullanılır",
            "update": "🔄 Bot güncellemeleri",
            "admin": "👨‍💻 Yöneticiye ulaş"
        }
    }

    t = texts.get(language, texts["uz"])

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t["how"],
                    callback_data="help_how_to_use"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["update"],
                    callback_data="help_updates"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["admin"],
                    url="https://t.me/vokhidjanovic"
                )
            ]
        ]
    )

    await message.answer(
        t["title"],
        parse_mode="HTML",
        reply_markup=keyboard
    )


@dp.callback_query(F.data == "help_how_to_use")
async def help_how_to_use_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": "📖 <b>Botdan qanday foydalanish</b>\n\n"
              "🔎 Musiqa topish uchun qo‘shiq yoki artist nomini yuboring.\n"
              "🔗 Video yoki musiqa havolasini yuboring.\n"
              "🎵 Qidiruv natijasidan kerakli raqamni bosing.\n"
              "❤️ Musiqani playlistga saqlashingiz mumkin.\n"
              "⚙️ Sozlamalar orqali til va boshqa parametrlarni o‘zgartiring.",

        "ru": "📖 <b>Как пользоваться ботом</b>\n\n"
              "🔎 Отправьте название песни или имя исполнителя.\n"
              "🔗 Отправьте ссылку на видео или музыку.\n"
              "🎵 Нажмите номер нужной музыки в результатах поиска.\n"
              "❤️ Сохраняйте музыку в плейлист.\n"
              "⚙️ Изменяйте язык и другие параметры в настройках.",

        "en": "📖 <b>How to use the bot</b>\n\n"
              "🔎 Send a song or artist name to search.\n"
              "🔗 Send a video or music link.\n"
              "🎵 Press the number of the desired music in the search results.\n"
              "❤️ Save music to your playlist.\n"
              "⚙️ Change language and other options in Settings.",

        "tr": "📖 <b>Bot nasıl kullanılır</b>\n\n"
              "🔎 Aramak için şarkı veya sanatçı adını gönderin.\n"
              "🔗 Video veya müzik bağlantısı gönderin.\n"
              "🎵 Arama sonuçlarında istediğiniz müziğin numarasına basın.\n"
              "❤️ Müziği çalma listenize kaydedin.\n"
              "⚙️ Ayarlar bölümünden dili ve diğer seçenekleri değiştirin."
    }

    back = {
        "uz": "⬅️ Orqaga",
        "ru": "⬅️ Назад",
        "en": "⬅️ Back",
        "tr": "⬅️ Geri"
    }

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=back.get(language, back["uz"]),
                    callback_data="help_back"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        texts.get(language, texts["uz"]),
        parse_mode="HTML",
        reply_markup=keyboard
    )
    await callback.answer()


@dp.callback_query(F.data == "help_updates")
async def help_updates_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": "🔄 <b>Botni yangilash</b>\n\n"
              "Botning yangi versiyasi yoki yangi funksiyalari chiqarilganda "
              "yangilanishlar shu bo‘limda ko‘rsatiladi.",

        "ru": "🔄 <b>Обновление бота</b>\n\n"
              "Информация о новых версиях и функциях бота будет показана здесь.",

        "en": "🔄 <b>Bot updates</b>\n\n"
              "Information about new versions and features will be shown here.",

        "tr": "🔄 <b>Bot güncellemeleri</b>\n\n"
              "Yeni sürümler ve özellikler hakkındaki bilgiler burada gösterilecektir."
    }

    back = {
        "uz": "⬅️ Orqaga",
        "ru": "⬅️ Назад",
        "en": "⬅️ Back",
        "tr": "⬅️ Geri"
    }

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=back.get(language, back["uz"]),
                    callback_data="help_back"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        texts.get(language, texts["uz"]),
        parse_mode="HTML",
        reply_markup=keyboard
    )
    await callback.answer()


@dp.callback_query(F.data == "help_back")
async def help_back_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": {
            "title": "❓ <b>Yordam</b>\n\nKerakli bo‘limni tanlang:",
            "how": "📖 Botdan qanday foydalanish",
            "update": "🔄 Botni yangilash",
            "admin": "👨‍💻 Adminga murojaat"
        },
        "ru": {
            "title": "❓ <b>Помощь</b>\n\nВыберите нужный раздел:",
            "how": "📖 Как пользоваться ботом",
            "update": "🔄 Обновление бота",
            "admin": "👨‍💻 Связаться с администратором"
        },
        "en": {
            "title": "❓ <b>Help</b>\n\nChoose a section:",
            "how": "📖 How to use the bot",
            "update": "🔄 Bot updates",
            "admin": "👨‍💻 Contact administrator"
        },
        "tr": {
            "title": "❓ <b>Yardım</b>\n\nBir bölüm seçin:",
            "how": "📖 Bot nasıl kullanılır",
            "update": "🔄 Bot güncellemeleri",
            "admin": "👨‍💻 Yöneticiye ulaş"
        }
    }

    t = texts.get(language, texts["uz"])

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t["how"],
                    callback_data="help_how_to_use"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["update"],
                    callback_data="help_updates"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["admin"],
                    url="https://t.me/vokhidjanovic"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        t["title"],
        parse_mode="HTML",
        reply_markup=keyboard
    )
    await callback.answer()


# =========================
# KANAL
# =========================

@dp.message(F.text == "/channel")
async def channel_handler(message: Message):
    user_id = message.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": {
            "title": "📢 <b>All Finder Bot rasmiy kanali</b>\n\n"
                    "🎉 Rasmiy kanalimizga qo‘shiling!\n\n"
                    "🔄 Botning yangi versiyalari\n"
                    "✨ Yangi funksiyalar\n"
                    "🛠 Muhim yangilanishlar\n"
                    "📢 Muhim e’lonlar\n\n"
                    "Barcha yangiliklar va yangilanishlar rasmiy kanalimizda e’lon qilinadi.",
            "join": "📢 Rasmiy kanalga qo‘shilish",
            "back": "⬅️ Orqaga"
        },
        "ru": {
            "title": "📢 <b>Официальный канал All Finder Bot</b>\n\n"
                    "🎉 Присоединяйтесь к нашему официальному каналу!\n\n"
                    "🔄 Новые версии бота\n"
                    "✨ Новые функции\n"
                    "🛠 Важные обновления\n"
                    "📢 Важные объявления\n\n"
                    "Все новости и обновления будут публиковаться в официальном канале.",
            "join": "📢 Подписаться на официальный канал",
            "back": "⬅️ Назад"
        },
        "en": {
            "title": "📢 <b>Official All Finder Bot Channel</b>\n\n"
                    "🎉 Join our official channel!\n\n"
                    "🔄 New bot versions\n"
                    "✨ New features\n"
                    "🛠 Important updates\n"
                    "📢 Important announcements\n\n"
                    "All news and updates will be published on our official channel.",
            "join": "📢 Join official channel",
            "back": "⬅️ Back"
        },
        "tr": {
            "title": "📢 <b>All Finder Bot Resmi Kanalı</b>\n\n"
                    "🎉 Resmi kanalımıza katılın!\n\n"
                    "🔄 Yeni bot sürümleri\n"
                    "✨ Yeni özellikler\n"
                    "🛠 Önemli güncellemeler\n"
                    "📢 Önemli duyurular\n\n"
                    "Tüm haberler ve güncellemeler resmi kanalımızda paylaşılacaktır.",
            "join": "📢 Resmi kanala katıl",
            "back": "⬅️ Geri"
        }
    }

    t = texts.get(language, texts["uz"])

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t["join"],
                    url="https://t.me/AllFinderBot_News"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["back"],
                    callback_data="channel_back"
                )
            ]
        ]
    )

    await message.answer(
        t["title"],
        parse_mode="HTML",
        reply_markup=keyboard
    )


@dp.callback_query(F.data == "channel_back")
async def channel_back_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    await update_menu(user_id, language)

    await callback.message.delete()
    await callback.answer()


# =========================
# MUSIQA QIDIRISH
# =========================

from music import (
    search_music,
    get_total_pages,
)

# Foydalanuvchilarning qidiruv natijalarini
# vaqtincha xotirada saqlaymiz
music_searches = {}


def music_keyboard(results, page=0, user_id=None):

    builder = InlineKeyboardBuilder()

    if user_id is None:
        language = "uz"
    else:
        language = get_user_language(user_id) or "uz"

    keyboard_texts = {
        "uz": {
            "previous": "⬅️ Oldingi",
            "next": "➡️ Keyingi",
        },
        "ru": {
            "previous": "⬅️ Предыдущая",
            "next": "➡️ Следующая",
        },
        "en": {
            "previous": "⬅️ Previous",
            "next": "➡️ Next",
        },
        "tr": {
            "previous": "⬅️ Önceki",
            "next": "➡️ Sonraki",
        },
    }

    texts = keyboard_texts.get(language, keyboard_texts["uz"])

    start = page * 10
    end = start + 10

    page_results = results[start:end]

    # 1 dan 10 gacha raqamlar
    for i in range(len(page_results)):

        number = start + i + 1

        builder.button(
            text=str(number),
            callback_data=f"music_select:{number}"
        )

    builder.adjust(5)

    # Sahifalar
    navigation = []

    if page > 0:
        navigation.append(
            InlineKeyboardButton(
                text=texts["previous"],
                callback_data=f"music_page:{page - 1}"
            )
        )

    if end < len(results):
        navigation.append(
            InlineKeyboardButton(
                text=texts["next"],
                callback_data=f"music_page:{page + 1}"
            )
        )

    if navigation:
        builder.row(*navigation)

    return builder.as_markup()


def music_results_text(
    results,
    page=0,
    query="",
    user_id=None
):
    start = page * 10
    end = start + 10
    page_results = results[start:end]

    # Foydalanuvchining tanlagan tilini DB orqali olish
    lang = "uz"

    try:
        if user_id is not None:
            lang = get_user_language(user_id) or "uz"
    except Exception as e:
        print(f"Tilni olish xatosi: {e}")
        lang = "uz"

    translations = {
        "uz": {
            "unknown": "Noma'lum",
            "unknown_artist": "Noma'lum artist",
            "page": "Sahifa",
            "choose": "🎵 Kerakli musiqani tanlash uchun pastdagi raqamni bosing."
        },
        "ru": {
            "unknown": "Неизвестно",
            "unknown_artist": "Неизвестный исполнитель",
            "page": "Страница",
            "choose": "🎵 Чтобы выбрать нужную музыку, нажмите номер ниже."
        },
        "en": {
            "unknown": "Unknown",
            "unknown_artist": "Unknown artist",
            "page": "Page",
            "choose": "🎵 To choose the desired music, press the number below."
        },
        "tr": {
            "unknown": "Bilinmiyor",
            "unknown_artist": "Bilinmeyen sanatçı",
            "page": "Sayfa",
            "choose": "🎵 İstediğiniz müziği seçmek için aşağıdaki numaraya basın."
        }
    }

    t = translations.get(
        lang,
        translations["uz"]
    )

    text = f"🔎 <b>{query}</b>\n\n"

    for i, music in enumerate(
        page_results,
        start=start + 1
    ):
        title = music.get(
            "title",
            t["unknown"]
        )

        artist = music.get(
            "artist",
            t["unknown_artist"]
        )

        duration = music.get(
            "duration"
        )

        if duration:
            minutes = int(duration // 60)
            seconds = int(duration % 60)
            duration_text = (
                f" ⏱ {minutes}:{seconds:02d}"
            )
        else:
            duration_text = ""

        text += (
            f"<b>{i}.</b> "
            f"🎤 {artist} — "
            f"🎵 {title}"
            f"{duration_text}\n"
        )

    total_pages = get_total_pages(results)

    text += (
        f"\n📄 {t['page']} "
        f"{page + 1}/{total_pages}\n\n"
        f"{t['choose']}"
    )

    return text


# MATN ORQALI MUSIQA QIDIRISH
# =========================

@dp.message(F.text & ~F.text.startswith("/") & ~F.text.contains("youtube.com") & ~F.text.contains("youtu.be") & ~F.text.contains("tiktok.com") & ~F.text.contains("instagram.com") & ~F.text.contains("facebook.com") & ~F.text.contains("pinterest.com") & ~F.text.contains("likee.video"))
async def music_search_handler(
    message: Message
):

    query = message.text.strip()

    if not query:
        return

    # Video linklarni musiqa qidiruviga yubormaymiz
    if is_video_url(query):
        return

    # Qidiruv jarayoni
    searching_message = await message.answer(
        bot_text(message, "searching")
    )

    try:

        results = await asyncio.to_thread(
            search_music,
            query,
            40
        )

    except Exception as e:

        print(
            f"Qidiruv xatosi: {e}"
        )

        return

    if not results:

        await searching_message.edit_text(
            bot_text(message, "music_not_found")
        )

        return

    user_id = message.from_user.id

    # Natijalarni foydalanuvchi bo'yicha saqlash
    music_searches[user_id] = {
        "query": query,
        "results": results,
    }

    await searching_message.edit_text(
        music_results_text(
            results,
            0,
            query,
            user_id
        ),
        parse_mode="HTML",
        reply_markup=music_keyboard(results, 0, user_id)
    )


# =========================
# KEYINGI / OLDINGI SAHIFA
# =========================

@dp.callback_query(
    F.data.startswith("music_page:")
)
async def music_page_handler(
    callback: CallbackQuery
):

    user_id = callback.from_user.id

    data = music_searches.get(
        user_id
    )

    if not data:

        await callback.answer(
            "❌ Qidiruv natijalari topilmadi.",
            show_alert=True
        )

        return

    page = int(
        callback.data.split(":")[1]
    )

    results = data["results"]
    query = data["query"]

    await callback.message.edit_text(
        music_results_text(
            results,
            page,
            query,
            user_id
        ),
        parse_mode="HTML",
        reply_markup=music_keyboard(results, page, user_id)
    )

    await callback.answer()


# =========================
# MUSIQA TANLASH
# =========================


@dp.callback_query(
    F.data.startswith("music_select:")
)
async def music_select_handler(
    callback: CallbackQuery
):

    user_id = callback.from_user.id

    data = music_searches.get(
        user_id
    )

    if not data:

        await callback.answer(
            "❌ Qidiruv natijalari topilmadi.",
            show_alert=True
        )

        return

    number = int(
        callback.data.split(":")[1]
    )

    results = data["results"]

    if (
        number < 1
        or number > len(results)
    ):

        await callback.answer(
            "❌ Noto'g'ri raqam.",
            show_alert=True
        )

        return

    music = results[
        number - 1
    ]

    title = music.get(
        "title",
        "Noma'lum musiqa"
    )

    artist = music.get(
        "artist",
        "Noma'lum artist"
    )
    music_key = (
        f"{artist.lower()}|"
        f"{title.lower()}"
    )

    cached_file_id = get_cached_music(
        music_key
    )

    if cached_file_id:
        await callback.answer(
            bot_text_from_user(user_id, "ready")
        )

        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=playlist_button_text(user_id, "save"),
                        callback_data=f"save_music:{number}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text=playlist_button_text(user_id, "delete"),
                        callback_data="delete_music"
                    )
                ]
            ]
        )

        await callback.message.answer_audio(
            audio=cached_file_id,
            title=title,
            performer=artist,
            reply_markup=keyboard
        )

        return

    await callback.answer(
        bot_text_from_user(user_id, "music_downloading")
    )

    temp_dir = tempfile.mkdtemp()

    output_template = (
        f"{temp_dir}/%(title)s.%(ext)s"
    )

    ydl_opts = {
        "format": "bestaudio[ext=m4a]/bestaudio/best",
        "outtmpl": output_template,
        "quiet": True,
        "no_warnings": True,
        "retries": 3,
        "fragment_retries": 3,
        "socket_timeout": 15,
        "concurrent_fragment_downloads": 4,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }

    try:

        music_query = (
            f"{artist} {title}"
        )

        youtube_music = {
            "webpage_url": (
                f"ytsearch1:{music_query}"
            ),
            "title": title,
        }

        await asyncio.to_thread(
            download_music,
            youtube_music,
            ydl_opts
        )

        files = os.listdir(
            temp_dir
        )

        audio_file = None

        for file in files:

            if file.endswith(
                ".mp3"
            ):

                audio_file = os.path.join(
                    temp_dir,
                    file
                )

                break

        if not audio_file:

            raise Exception(
                "Audio fayl topilmadi"
            )

        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=playlist_button_text(user_id, "save"),
                        callback_data=(
                            f"save_music:{music_key}"
                        )
                    )
                ],
                [
                    InlineKeyboardButton(
                        text=playlist_button_text(user_id, "delete"),
                        callback_data=(
                            "delete_music"
                        )
                    )
                ]
            ]
        )

        audio = FSInputFile(
            audio_file
        )

        sent_audio = await callback.message.answer_audio(
            audio=audio,
            title=title,
            performer=artist,
            reply_markup=keyboard
        )

        save_music_cache(
            music_key,
            sent_audio.audio.file_id,
            title,
            artist
        )

    except Exception as e:

        print(
            f"Musiqa yuklash xatosi: {e}"
        )

        await callback.answer(
            "❌ Musiqani yuklashda xatolik yuz berdi.",
            show_alert=True
        )

    finally:

        import shutil

        shutil.rmtree(
            temp_dir,
            ignore_errors=True
        )


def download_music(
    music,
    ydl_opts
):

    import yt_dlp

    url = (
        music.get("webpage_url")
        or music.get("url")
    )

    ydl_opts["postprocessors"] = [
        {
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }
    ]

    with yt_dlp.YoutubeDL(
        ydl_opts
    ) as ydl:

        ydl.download(
            [url]
        )


# =========================
# PLAYLISTGA SAQLASH
# =========================

@dp.callback_query(
    F.data.startswith("save_music:")
)
async def save_music_handler(
    callback: CallbackQuery
):

    user_id = callback.from_user.id

    music_key = callback.data.split(":", 1)[1]

    conn = sqlite3.connect(
        "music_cache.db"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT file_id, title, artist
        FROM music_cache
        WHERE music_key = ?
        """,
        (music_key,)
    )

    result = cursor.fetchone()

    conn.close()

    if not result:

        await callback.answer(
            bot_text(message, "music_not_found"),
            show_alert=True
        )

        return

    file_id, title, artist = result

    save_to_playlist(
        user_id,
        music_key,
        file_id,
        title,
        artist
    )

    await callback.answer(
        "❤️ Playlistga saqlandi!"
    )


# =========================
# PLAYLISTDAN MUSIQA OCHISH
# =========================

@dp.callback_query(
    F.data.startswith("playlist_delete:")
)
async def playlist_delete_handler(
    callback: CallbackQuery
):

    user_id = callback.from_user.id

    playlist_id = int(
        callback.data.split(":")[1]
    )

    conn = sqlite3.connect(
        "music_cache.db"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM music_playlist
        WHERE id = ?
        AND user_id = ?
        """,
        (
            playlist_id,
            user_id
        )
    )

    conn.commit()
    conn.close()

    try:
        await callback.message.delete()
    except Exception:
        pass

    await callback.answer(
        "🗑 Playlistdan o'chirildi."
    )


# =========================
# PLAYLISTDAGI MUSIQANI IJRO ETISH
# =========================

@dp.callback_query(
    F.data.startswith("playlist_play:")
)
async def playlist_play_handler(
    callback: CallbackQuery
):

    user_id = callback.from_user.id

    playlist_id = int(
        callback.data.split(":")[1]
    )

    conn = sqlite3.connect(
        "music_cache.db"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT file_id, title, artist
        FROM music_playlist
        WHERE id = ?
        AND user_id = ?
        """,
        (
            playlist_id,
            user_id
        )
    )

    result = cursor.fetchone()

    conn.close()

    if not result:
        await callback.answer(
            bot_text(message, "music_not_found"),
            show_alert=True
        )
        return

    file_id, title, artist = result

    await callback.message.answer_audio(
        audio=file_id,
        title=title,
        performer=artist
    )

    await callback.answer(
        "▶️ Ijro etilmoqda..."
    )


# =========================
# MUSIQANI O'CHIRISH
# =========================

@dp.callback_query(
    F.data == "delete_music"
)
async def delete_music_handler(
    callback: CallbackQuery
):

    try:

        await callback.message.delete()

    except Exception:

        pass

    await callback.answer(
        "🗑 Musiqa o'chirildi."
    )

# =========================
# BOTNI ISHGA TUSHIRISH
# =========================





# =========================
# AUDD MUSIC RECOGNITION
# =========================

AUDD_API_TOKEN = os.getenv("AUDD_API_TOKEN")

async def recognize_music_audd(audio_file):
    if not AUDD_API_TOKEN:
        print("❌ AUDD_API_TOKEN topilmadi!")
        return None

    try:
        import aiohttp

        url = "https://api.audd.io/"

        with open(audio_file, "rb") as audio:
            data = aiohttp.FormData()
            data.add_field("api_token", AUDD_API_TOKEN)
            data.add_field(
                "file",
                audio,
                filename="audio.mp3",
                content_type="audio/mpeg"
            )

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    data=data,
                    timeout=aiohttp.ClientTimeout(total=90)
                ) as response:

                    raw_text = await response.text()

                    print("========== AUDD JAVOBI ==========")
                    print("HTTP:", response.status)
                    print(raw_text)
                    print("=================================")

                    try:
                        result = await response.json(
                            content_type=None
                        )
                    except Exception:
                        return None

        if result.get("status") != "success":
            print("❌ AudD API xatosi:", result)
            return None

        song = result.get("result")

        if not song:
            print("🔍 AudD: qo'shiq topilmadi")
            return None

        print("🎵 AUDD TOPDI:")
        print("Artist:", song.get("artist"))
        print("Title:", song.get("title"))

        return {
            "title": song.get("title", "Noma'lum"),
            "artist": song.get("artist", "Noma'lum"),
            "album": song.get("album", ""),
            "release_date": song.get("release_date", ""),
            "song_link": song.get("song_link", "")
        }

    except Exception as e:
        print(f"❌ AudD recognition xatosi: {type(e).__name__}: {e}")
        return None


async def extract_audio_for_recognition(video_file, audio_file):
    try:
        cmd = [
            "ffmpeg",
            "-y",
            "-i", video_file,
            "-vn",
            "-t", "30",
            "-ac", "1",
            "-ar", "44100",
            "-b:a", "128k",
            audio_file
        ]

        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL
        )

        await process.communicate()

        return process.returncode == 0 and os.path.exists(audio_file)

    except Exception as e:
        print(f"Audio ajratish xatosi: {e}")
        return False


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

@dp.callback_query(F.data == "about_bot")
async def about_bot_handler(callback: CallbackQuery):
    await callback.answer("ℹ️ All Finder Bot\nVersiya: 1.0", show_alert=True)


@dp.callback_query(F.data == "help")
async def help_menu_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": {
            "title": "❓ <b>Yordam</b>\n\nKerakli bo'limni tanlang:",
            "guide": "📖 Botdan foydalanish",
            "update": "🔄 Botni yangilash",
            "admin": "👨‍💻 Adminga murojaat",
            "back": "⬅️ Orqaga"
        },
        "ru": {
            "title": "❓ <b>Помощь</b>\n\nВыберите нужный раздел:",
            "guide": "📖 Как пользоваться ботом",
            "update": "🔄 Обновить бота",
            "admin": "👨‍💻 Связаться с администратором",
            "back": "⬅️ Назад"
        },
        "en": {
            "title": "❓ <b>Help</b>\n\nChoose a section:",
            "guide": "📖 How to use the bot",
            "update": "🔄 Update bot",
            "admin": "👨‍💻 Contact administrator",
            "back": "⬅️ Back"
        },
        "tr": {
            "title": "❓ <b>Yardım</b>\n\nBir bölüm seçin:",
            "guide": "📖 Bot nasıl kullanılır",
            "update": "🔄 Botu güncelle",
            "admin": "👨‍💻 Yöneticiyle iletişime geç",
            "back": "⬅️ Geri"
        }
    }

    t = texts.get(language, texts["uz"])

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t["guide"],
                    callback_data="help_guide"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["update"],
                    callback_data="bot_update"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["admin"],
                    url="https://t.me/vokhidjanovic"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t["back"],
                    callback_data="help_back"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        t["title"],
        parse_mode="HTML",
        reply_markup=keyboard
    )
    await callback.answer()


@dp.callback_query(F.data == "help_guide")
async def help_guide_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": "📖 <b>Botdan foydalanish</b>\n\n"
              "🎵 Musiqa nomi yoki artist nomini yuboring — musiqa qidiring.\n"
              "🔗 Video havolasini yuboring — videoni yuklab oling.\n"
              "🎤 Audio yuboring — musiqa nomini aniqlang.\n"
              "❤️ Kerakli musiqalarni Playlistga saqlang.",
        "ru": "📖 <b>Как пользоваться ботом</b>\n\n"
              "🎵 Отправьте название песни или исполнителя — найдите музыку.\n"
              "🔗 Отправьте ссылку на видео — скачайте видео.\n"
              "🎤 Отправьте аудио — определите музыку.\n"
              "❤️ Сохраняйте музыку в плейлист.",
        "en": "📖 <b>How to use the bot</b>\n\n"
              "🎵 Send a song or artist name — search for music.\n"
              "🔗 Send a video link — download the video.\n"
              "🎤 Send audio — identify the music.\n"
              "❤️ Save music to your playlist.",
        "tr": "📖 <b>Bot nasıl kullanılır</b>\n\n"
              "🎵 Şarkı veya sanatçı adı gönderin — müzik arayın.\n"
              "🔗 Video bağlantısı gönderin — videoyu indirin.\n"
              "🎤 Ses gönderin — müziği tanıyın.\n"
              "❤️ Müziği çalma listenize kaydedin."
    }

    back_text = {
        "uz": "⬅️ Orqaga",
        "ru": "⬅️ Назад",
        "en": "⬅️ Back",
        "tr": "⬅️ Geri"
    }

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=back_text.get(language, back_text["uz"]),
                    callback_data="help"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        texts.get(language, texts["uz"]),
        parse_mode="HTML",
        reply_markup=keyboard
    )
    await callback.answer()


@dp.callback_query(F.data == "bot_update")
async def bot_update_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    texts = {
        "uz": "🔄 <b>Botni yangilash</b>\n\nBu funksiya hozircha sozlanmoqda.",
        "ru": "🔄 <b>Обновление бота</b>\n\nЭта функция пока настраивается.",
        "en": "🔄 <b>Bot Update</b>\n\nThis feature is currently being configured.",
        "tr": "🔄 <b>Bot Güncelleme</b>\n\nBu özellik şu anda yapılandırılıyor."
    }

    await callback.answer(
        texts.get(language, texts["uz"]),
        show_alert=True
    )


@dp.callback_query(F.data == "help_back")
async def help_back_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = get_user_language(user_id) or "uz"

    await update_menu(user_id, language)
    await callback.message.delete()
    await callback.answer()

# Yangi oqim:
# Link -> Video + Audio
# Audio -> AudD -> Musiqa qidirish

@dp.message(F.audio)
async def audio_recognition_handler(message: Message):
    status = await message.answer(
        bot_text(message, "music_identifying")
    )

    temp_dir = tempfile.mkdtemp()

    try:
        audio_path = os.path.join(temp_dir, "input_audio.mp3")

        file = await bot.get_file(message.audio.file_id)

        await bot.download_file(
            file.file_path,
            destination=audio_path
        )

        music_result = await recognize_music_audd(audio_path)

        if not music_result:
            await status.edit_text(
                "❌ Musiqani aniqlab bo'lmadi."
            )
            return

        artist = music_result.get("artist", "Noma'lum")
        title = music_result.get("title", "Noma'lum")

        query = f"{artist} {title}"

        await status.edit_text(
            f"🎵 <b>Musiqa aniqlandi!</b>\n\n"
            f"🎤 <b>Artist:</b> {artist}\n"
            f"🎶 <b>Qo'shiq:</b> {title}\n\n"
            f"🔎 Variantlar qidirilmoqda...",
            parse_mode="HTML"
        )

        results = await asyncio.to_thread(
            search_music,
            query,
            40
        )

        if not results:
            await status.edit_text(
                f"🎵 <b>{artist} — {title}</b>\n\n"
                "❌ Musiqa variantlari topilmadi.",
                parse_mode="HTML"
            )
            return

        user_id = message.from_user.id

        music_searches[user_id] = {
            "query": query,
            "results": results,
        }

        await status.edit_text(
            music_results_text(
                results,
                0,
                query,
                user_id
            ),
            parse_mode="HTML",
            reply_markup=music_keyboard(results, 0, user_id)
        )

    except Exception as e:
        print(f"Audio recognition xatosi: {e}")

        try:
            await status.edit_text(
                bot_text(message, "audio_error")
            )
        except Exception:
            pass

    finally:
        import shutil

        shutil.rmtree(
            temp_dir,
            ignore_errors=True
        )


async def main():

    init_db()

    print("🚀 All Finder Bot ishga tushdi!")

    await dp.start_polling(bot)



# =========================
# VIDEO YUKLASH
# =========================

VIDEO_PLATFORMS = (
    "youtube.com",
    "youtu.be",
    "tiktok.com",
    "instagram.com",
    "facebook.com",
    "fb.watch",
    "pinterest.com",
    "pin.it",
    "likee.video",
)

def is_video_url(text):
    text = text.lower().strip()
    return any(domain in text for domain in VIDEO_PLATFORMS)


@dp.message(F.text)
async def video_download_handler(message: Message):
    print("VIDEO HANDLER:", message.text)

    url = message.text.strip()

    if url.startswith("/"):
        return

    # Pinterest qisqa linkini to'liq Pin URL'ga aylantirish
    if "pin.it/" in url.lower():
        try:
            import subprocess

            result = await asyncio.to_thread(
                subprocess.run,
                [
                    "curl",
                    "-s",
                    "-L",
                    "-o",
                    "/dev/null",
                    "-w",
                    "%{url_effective}",
                    url,
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )

            redirected_url = result.stdout.strip()

            if redirected_url:
                # /sent/?... kabi qo'shimcha parametrlarni olib tashlash
                if "/pin/" in redirected_url:
                    pin_part = redirected_url.split("/pin/", 1)[1]
                    pin_id = pin_part.split("/", 1)[0]
                    url = f"https://www.pinterest.com/pin/{pin_id}/"

        except Exception as e:
            print(f"Pinterest redirect xatosi: {e}")

    if not is_video_url(url):
        return

    status = await message.answer(
        bot_text(message, "video_downloading")
    )

    temp_dir = tempfile.mkdtemp()

    try:
        output_template = f"{temp_dir}/%(title)s.%(ext)s"

        ydl_opts = {
            "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "outtmpl": output_template,
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "merge_output_format": "mp4",
            "cookiefile": "youtube_cookies.txt",
            "retries": 3,
            "fragment_retries": 3,
            "socket_timeout": 30,
        }

        def download_video():
            import yt_dlp

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(
                    url,
                    download=True
                )

                return {
                    "title": info.get(
                        "title",
                        "Noma'lum video"
                    ),
                    "uploader": info.get(
                        "uploader",
                        "Noma'lum"
                    ),
                }

        video_info = await asyncio.to_thread(
            download_video
        )

        video_file = None

        for file in os.listdir(temp_dir):
            if file.endswith(
                (".mp4", ".mkv", ".webm", ".mov")
            ):
                video_file = os.path.join(
                    temp_dir,
                    file
                )
                break

        if not video_file:
            raise Exception(
                "Video fayl topilmadi"
            )

        # =========================
        # VIDEODAN MP3 AJRATISH
        # =========================

        music_file = os.path.join(
            temp_dir,
            "music.mp3"
        )

        ffmpeg_cmd = [
            "ffmpeg",
            "-y",
            "-i",
            video_file,
            "-vn",
            "-ac",
            "2",
            "-ar",
            "44100",
            "-b:a",
            "192k",
            music_file,
        ]

        process = await asyncio.create_subprocess_exec(
            *ffmpeg_cmd,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )

        await process.communicate()

        # =========================
        # VIDEO YUBORISH
        # =========================

        video_keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=playlist_button_text(user_id, "save"),
                        callback_data="save_video"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text=playlist_button_text(user_id, "delete"),
                        callback_data="delete_video"
                    )
                ]
            ]
        )

        await status.delete()

        sent_video = await message.answer_video(
            video=FSInputFile(video_file),
            caption=(
                f"🎬 <b>{video_info['title']}</b>\n"
                f"👤 {video_info['uploader']}"
            ),
            parse_mode="HTML",
            reply_markup=video_keyboard
        )

        print(
            "✅ Video Telegramga yuborildi"
        )

        # =========================
        # MUSIQA / MP3 YUBORISH
        # =========================

        if os.path.exists(music_file):

            music_keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text=playlist_button_text(user_id, "delete"),
                            callback_data="delete_music"
                        )
                    ]
                ]
            )

            await message.answer_audio(
                audio=FSInputFile(music_file),
                title=video_info["title"],
                performer=video_info["uploader"],
                caption="🎵 Videodan ajratilgan musiqa",
                reply_markup=music_keyboard
            )

            print(
                "✅ Videodan musiqa ajratilib Telegramga yuborildi"
            )

        else:
            print(
                "⚠️ Videodan MP3 ajratib bo'lmadi"
            )

    except Exception as e:

        print(
            f"Video yuklash xatosi: {e}"
        )

        try:
            await status.edit_text(
                bot_text(message, "video_error")
            )
        except Exception:
            pass

    finally:

        import shutil

        shutil.rmtree(
            temp_dir,
            ignore_errors=True
        )


# =========================
# VIDEO PLAYLIST
# =========================

def init_video_playlist():
    conn = sqlite3.connect("music_cache.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS video_playlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            video_key TEXT NOT NULL,
            file_id TEXT NOT NULL,
            title TEXT,
            uploader TEXT,
            UNIQUE(user_id, video_key)
        )
    """)

    conn.commit()
    conn.close()


def save_video_to_playlist(
    user_id,
    video_key,
    file_id,
    title,
    uploader
):
    conn = sqlite3.connect("music_cache.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO video_playlist
        (user_id, video_key, file_id, title, uploader)
        VALUES (?, ?, ?, ?, ?)
    """, (
        user_id,
        video_key,
        file_id,
        title,
        uploader
    ))

    conn.commit()
    conn.close()


def get_video_playlist(user_id):
    conn = sqlite3.connect("music_cache.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, video_key, file_id, title, uploader
        FROM video_playlist
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))

    results = cursor.fetchall()

    conn.close()

    return results


def delete_video_from_playlist(
    user_id,
    video_id
):
    conn = sqlite3.connect("music_cache.db")
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM video_playlist
        WHERE id = ?
        AND user_id = ?
    """, (
        video_id,
        user_id
    ))

    conn.commit()
    conn.close()


# =========================
# VIDEO PLAYLISTNI ISHGA TUSHIRISH
# =========================

init_video_playlist()


# =========================
# VIDEO O'CHIRISH
# =========================

@dp.callback_query(
    F.data == "delete_video"
)
async def delete_video_handler(
    callback: CallbackQuery
):

    try:
        await callback.message.delete()
    except Exception:
        pass

    await callback.answer(
        "🗑 Video o'chirildi."
    )


# =========================
# VIDEO PLAYLISTGA SAQLASH
# =========================

@dp.callback_query(
    F.data.startswith("save_video:")
)
async def save_video_handler(
    callback: CallbackQuery
):

    user_id = callback.from_user.id

    video_key = callback.data.split(
        ":", 1
    )[1]

    video = get_video_cache(
        video_key
    )

    if not video:
        await callback.answer(
            "❌ Video ma'lumotlari topilmadi.",
            show_alert=True
        )
        return

    file_id, title, uploader = video

    save_video_to_playlist(
        user_id,
        video_key,
        file_id,
        title,
        uploader
    )

    await callback.answer(
        "❤️ Video Playlistga saqlandi!"
    )

# =========================
# BOTNI ISHGA TUSHIRISH
# =========================

# =========================
# BOTNI ISHGA TUSHIRISH
# =========================


# =========================
# BOTNI ISHGA TUSHIRISH
# =========================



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

@dp.callback_query(F.data == "about_bot")
async def about_bot_handler(callback: CallbackQuery):
    await callback.answer("ℹ️ All Finder Bot\nVersiya: 1.0", show_alert=True)


async def main():
    init_db()
    init_music_cache()

    print("🚀 All Finder Bot ishga tushdi!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

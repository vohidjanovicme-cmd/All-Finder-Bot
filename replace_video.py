from pathlib import Path

p = Path("main.py")
text = p.read_text()

start_marker = '@dp.message(F.text)\nasync def video_download_handler'
end_marker = '# =========================\n# VIDEO PLAYLIST'

start = text.find(start_marker)
end = text.find(end_marker, start)

if start == -1:
    raise SystemExit("❌ Eski video handler topilmadi!")

if end == -1:
    raise SystemExit("❌ VIDEO PLAYLIST bo'limi topilmadi!")

new_handler = r'''@dp.message(F.text)
async def video_download_handler(message: Message):
    print("VIDEO HANDLER:", message.text)

    url = message.text.strip()

    if url.startswith("/"):
        return

    if not is_video_url(url):
        return

    status = await message.answer("⏳ Video yuklanmoqda...")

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
                        text="❤️ Playlistga saqlash",
                        callback_data="save_video"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="🗑 O'chirish",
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
                            text="🗑 O'chirish",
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
                "❌ Videoni yuklashda xatolik yuz berdi."
            )
        except Exception:
            pass

    finally:

        import shutil

        shutil.rmtree(
            temp_dir,
            ignore_errors=True
        )

'''

text = (
    text[:start]
    + new_handler
    + "\n"
    + text[end:]
)

p.write_text(text)

print("✅ Eski video handler almashtirildi!")
print("✅ AudD avtomatik video aniqlash qismi olib tashlandi!")
print("✅ Video + MP3 oqimi qo'shildi!")

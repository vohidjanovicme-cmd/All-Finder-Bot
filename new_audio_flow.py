# Yangi oqim:
# Link -> Video + Audio
# Audio -> AudD -> Musiqa qidirish

@dp.message(F.audio)
async def audio_recognition_handler(message: Message):
    status = await message.answer("🔍 Musiqa aniqlanmoqda...")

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
                query
            ),
            parse_mode="HTML",
            reply_markup=music_keyboard(
                results,
                0
            )
        )

    except Exception as e:
        print(f"Audio recognition xatosi: {e}")

        try:
            await status.edit_text(
                "❌ Audio faylni aniqlashda xatolik yuz berdi."
            )
        except Exception:
            pass

    finally:
        import shutil

        shutil.rmtree(
            temp_dir,
            ignore_errors=True
        )

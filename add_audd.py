from pathlib import Path

p = Path("main.py")
s = p.read_text(encoding="utf-8")

# Kerakli importlarni qo'shish
if "from dotenv import load_dotenv" not in s:
    s = s.replace(
        "import os",
        "import os\nfrom dotenv import load_dotenv",
        1
    )

if "load_dotenv()" not in s:
    s = s.replace(
        "load_dotenv()",
        "load_dotenv()",
        1
    ) if "load_dotenv()" in s else s.replace(
        "import os\nfrom dotenv import load_dotenv",
        "import os\nfrom dotenv import load_dotenv\n\nload_dotenv()",
        1
    )

# AudD funksiya
marker = "# =========================\n# SETTINGS HANDLERS"

code = r'''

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

        data = aiohttp.FormData()
        data.add_field("api_token", AUDD_API_TOKEN)
        data.add_field(
            "file",
            open(audio_file, "rb"),
            filename="audio.mp3",
            content_type="audio/mpeg"
        )

        async with aiohttp.ClientSession() as session:
            async with session.post(url, data=data, timeout=60) as response:
                result = await response.json()

        if result.get("status") != "success":
            print("AudD xatosi:", result)
            return None

        song = result.get("result")

        if not song:
            return None

        return {
            "title": song.get("title", "Noma'lum"),
            "artist": song.get("artist", "Noma'lum"),
            "album": song.get("album", ""),
            "release_date": song.get("release_date", ""),
            "song_link": song.get("song_link", "")
        }

    except Exception as e:
        print(f"AudD recognition xatosi: {e}")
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

'''

if "# AUDD MUSIC RECOGNITION" not in s:
    if marker in s:
        s = s.replace(marker, code + "\n" + marker, 1)
    else:
        raise SystemExit("❌ SETTINGS HANDLERS joyi topilmadi")

p.write_text(s, encoding="utf-8")

print("✅ AudD musiqa aniqlash funksiyalari main.py ga qo'shildi!")
print("💾 Backup: main.py.before_audd")

import yt_dlp
import requests

session = requests.Session()

MAX_RESULTS = 40
PAGE_SIZE = 10


def search_music(query, limit=40):
    """
    Deezer orqali moslashuvchan musiqa qidiradi.

    Misollar:
    - doston ergashev afsus
    - doston afsus
    - sherali jorayev karvon
    - sherali karvon
    - afsus
    - sherali
    """

    try:
        query = " ".join(query.strip().split())

        if not query:
            return []

        # Avval Deezer'ning oddiy qidiruvi
        response = session.get(
            "https://api.deezer.com/search",
            params={
                "q": query,
                "limit": limit
            },
            timeout=10
        )

        response.raise_for_status()
        data = response.json()

        raw_results = data.get("data", [])

        # Agar natija topilsa, ularni moslik bo'yicha saralaymiz
        query_words = [
            word.lower()
            for word in query.split()
            if len(word) >= 2
        ]

        scored_results = []

        for item in raw_results:

            artist_data = item.get(
                "artist",
                {}
            )

            title = item.get(
                "title",
                "Noma'lum musiqa"
            )

            artist = artist_data.get(
                "name",
                "Noma'lum artist"
            )

            title_lower = title.lower()
            artist_lower = artist.lower()

            # Artist + qo'shiq nomini bitta matn qilamiz
            full_text = (
                f"{artist_lower} {title_lower}"
            )

            score = 0

            # Har bir yozilgan so'zga moslik
            for word in query_words:

                if word in artist_lower:
                    score += 5

                if word in title_lower:
                    score += 5

                if word in full_text:
                    score += 1

            # To'liq artist nomi mos kelsa
            if artist_lower in query.lower():
                score += 10

            # To'liq qo'shiq nomi mos kelsa
            if title_lower in query.lower():
                score += 10

            scored_results.append(
                (
                    score,
                    item
                )
            )

        # Eng mos natijalar birinchi chiqadi
        scored_results.sort(
            key=lambda x: x[0],
            reverse=True
        )

        music_results = []

        for score, item in scored_results:

            artist_data = item.get(
                "artist",
                {}
            )

            music_results.append({
                "id": item.get("id"),

                "title": item.get(
                    "title",
                    "Noma'lum musiqa"
                ),

                "artist": artist_data.get(
                    "name",
                    "Noma'lum artist"
                ),

                "webpage_url": item.get(
                    "link"
                ),

                "url": item.get(
                    "preview"
                ),

                "duration": item.get(
                    "duration"
                ),
            })

        return music_results[:limit]

    except Exception as e:

        print(
            f"Deezer qidiruv xatosi: {e}"
        )

        return []

def format_duration(seconds):

    if not seconds:
        return ""

    minutes = int(seconds // 60)

    remaining_seconds = int(
        seconds % 60
    )

    return (
        f"{minutes}:"
        f"{remaining_seconds:02d}"
    )


def get_page(
    results,
    page=0
):

    start = page * PAGE_SIZE

    end = start + PAGE_SIZE

    return results[start:end]


def get_total_pages(results):

    if not results:
        return 0

    return (
        len(results) + PAGE_SIZE - 1
    ) // PAGE_SIZE


def get_numbered_results(
    results,
    page=0
):

    page_results = get_page(
        results,
        page
    )

    start_number = (
        page * PAGE_SIZE
    )

    formatted = []

    for index, music in enumerate(
        page_results,
        start=1
    ):

        number = (
            start_number + index
        )

        duration = format_duration(
            music.get("duration")
        )

        if duration:

            text = (
                f"{number}. "
                f"{music['title']} "
                f"⏱ {duration}"
            )

        else:

            text = (
                f"{number}. "
                f"{music['title']}"
            )

        formatted.append({
            "number": number,
            "text": text,
            "music": music
        })

    return formatted


def get_music_by_number(
    results,
    number
):

    if (
        number < 1
        or number > len(results)
    ):
        return None

    return results[
        number - 1
    ]


# =========================
# TEST
# =========================

if __name__ == "__main__":

    query = input(
        "🎵 Musiqa yoki artist nomini yozing: "
    )

    print(
        "\n🔎 Qidirilmoqda...\n"
    )

    results = search_music(
        query
    )

    if not results:

        print(
            "❌ Musiqa topilmadi."
        )

        exit()

    total_pages = get_total_pages(
        results
    )

    print(
        f"✅ {len(results)} ta natija topildi."
    )

    print(
        f"📄 Jami {total_pages} ta sahifa.\n"
    )

    current_page = 0

    while True:

        page_results = get_numbered_results(
            results,
            current_page
        )

        print(
            "\n" + "=" * 50
        )

        print(
            f"🎵 Sahifa "
            f"{current_page + 1}/"
            f"{total_pages}"
        )

        print(
            "=" * 50
        )

        for item in page_results:

            print(
                item["text"]
            )

        print(
            "\n"
        )

        if current_page < total_pages - 1:

            print(
                "➡️ Keyingi sahifa: n"
            )

        if current_page > 0:

            print(
                "⬅️ Oldingi sahifa: p"
            )

        print(
            "🗑 Chiqish: q"
        )

        choice = input(
            "\nTanlang: "
        ).strip().lower()

        if choice == "q":

            break

        if choice == "n":

            if (
                current_page
                < total_pages - 1
            ):

                current_page += 1

            continue

        if choice == "p":

            if current_page > 0:

                current_page -= 1

            continue

        try:

            number = int(
                choice
            )

        except ValueError:

            print(
                "❌ Noto'g'ri tanlov."
            )

            continue

        music = get_music_by_number(
            results,
            number
        )

        if music is None:

            print(
                "❌ Bunday raqam mavjud emas."
            )

            continue

        print(
            "\n⏳ Yuklanmoqda..."
        )

        print(
            f"🎵 {music['title']}"
        )

        print(
            "\n✅ Musiqa yuklash "
            "funksiyasi keyingi "
            "bosqichda qo'shiladi."
        )

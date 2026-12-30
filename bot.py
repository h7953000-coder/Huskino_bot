import asyncio
import html
import os
from dataclasses import dataclass
from typing import Dict, List

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)


@dataclass(frozen=True)
class MovieItem:
    key: str
    title: str
    year: int
    genre: str
    status: str
    rating: str
    youtube_id: str
    tagline: str
    description: str

    @property
    def watch_url(self) -> str:
        return f"https://youtu.be/{self.youtube_id}?si=fw2n7LLLJ3dD7zsh"

    @property
    def embed_url(self) -> str:
        return f"https://www.youtube.com/embed/{self.youtube_id}?modestbranding=1&rel=0"

    @property
    def iframe_code(self) -> str:
        return (
            f'<iframe width="560" height="315" src="{self.embed_url}" '
            f'title="{html.escape(self.title)}" frameborder="0" '
            f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
            f'allowfullscreen></iframe>'
        )


BOT_ABOUT_FULL = (
    "🎬 <b>HusKino</b> — eng zo‘r kinolar olami!\n\n"
    "Bu botda siz o‘zingiz istagan barcha janrdagi filmlar, yangi premyeralar, "
    "kutilayotgan loyihalar va eng sara kinolarni bir joyda topa olasiz. "
    "Qidirgan kinoingizni tezda toping, ulashing va maroqli tomosha qiling.\n\n"
    "✨ <b>Imkoniyatlar:</b>\n"
    "• Tez kunda chiqadigan blokbasterlar vitrinasi\n"
    "• Janrlar bo‘yicha saralash va tezkor qidiruv\n"
    "• <code>/copy</code> orqali tayyor <code>embed</code> va <code>&lt;iframe&gt;</code> kod olish\n"
    "• Do‘stlarga ulashish uchun qulay kartochkalar"
)

CATALOG: Dict[str, MovieItem] = {
    "avengers5": MovieItem(
        key="avengers5",
        title="Qasoskorlar 5: Qiyomat kuni (Avengers: Doomsday)",
        year=2026,
        genre="Fantastika / Jangari",
        status="TEZ KUNDA",
        rating="Kutilmoqda",
        youtube_id="iNS2MxUxMRw",
        tagline="Doktor Dumga qarshi birlashgan qahramonlar to‘qnashuvi.",
        description=(
            "HusKino vitrinasida kutilayotgan asosiy premyera. "
            "Koinot taqdiri hal bo‘ladigan sahnada yangi ittifoqlar va keskin burilishlar kutilmoqda."
        ),
    ),
    "dune2": MovieItem(
        key="dune2",
        title="Dyuna: Ikkinchi qism",
        year=2024,
        genre="Fantastika",
        status="KATALOGDA",
        rating="8.5/10",
        youtube_id="iNS2MxUxMRw",
        tagline="Arrakis qumlaridagi hokimiyat va qasos yo‘li.",
        description=(
            "Pol Atreydes Chani va fremenlar bilan birlashib, o‘z oilasiga qarshi fitna uyushtirganlarga "
            "qarshi kurashga kirishadi."
        ),
    ),
    "interstellar": MovieItem(
        key="interstellar",
        title="Yulduzlararo (Interstellar)",
        year=2014,
        genre="Drama / Fantastika",
        status="KLASSIKA",
        rating="8.7/10",
        youtube_id="iNS2MxUxMRw",
        tagline="Vaqt va masofadan ustun kelgan insoniyat umidi.",
        description=(
            "Yashashga yaroqli yangi sayyora izlab chuqur kosmosga yo‘l olgan ekipajning "
            "unutilmas ilmiy-dramatik sarguzashti."
        ),
    ),
    "dark_knight": MovieItem(
        key="dark_knight",
        title="Qora ritsar",
        year=2008,
        genre="Jangari / Triller",
        status="KLASSIKA",
        rating="9.0/10",
        youtube_id="iNS2MxUxMRw",
        tagline="Gotem shahrining qonun va tartib sinovi.",
        description=(
            "Betmen, leytenant Gordon va prokuror Dent shaharni jinoyat botqog‘idan "
            "qutqarishga urinadi, biroq Joker barcha qoidalarni buzadi."
        ),
    ),
}

FAVORITES: Dict[int, List[str]] = {}


def main_reply_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔥 Tez kunda"), KeyboardButton(text="🎬 Katalog")],
            [KeyboardButton(text="🔎 Qidiruv"), KeyboardButton(text="📋 /copy kod")],
            [KeyboardButton(text="⭐ Sevimlilar"), KeyboardButton(text="ℹ️ /about")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Kino nomini yozing yoki menyuni tanlang...",
    )


def movie_keyboard(movie: MovieItem, user_id: int) -> InlineKeyboardMarkup:
    is_fav = movie.key in FAVORITES.get(user_id, [])
    fav_text = "💔 Sevimlidan olish" if is_fav else "⭐ Sevimliga qo‘shish"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="▶️ YouTube’da ochish", url=movie.watch_url),
                InlineKeyboardButton(text="📋 Embed / iframe", callback_data=f"copy:{movie.key}"),
            ],
            [
                InlineKeyboardButton(text=fav_text, callback_data=f"fav:{movie.key}"),
                InlineKeyboardButton(text="⬅️ Katalogga", callback_data="menu:catalog"),
            ],
        ]
    )


def catalog_keyboard() -> InlineKeyboardMarkup:
    rows = []
    for item in CATALOG.values():
        badge = "⏳ " if item.status == "TEZ KUNDA" else "🎞 "
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{badge}{item.title} ({item.year})",
                    callback_data=f"movie:{item.key}",
                )
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(text="🎭 Fantastika", callback_data="genre:Fantastika"),
            InlineKeyboardButton(text="⚡ Jangari", callback_data="genre:Jangari"),
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def format_movie_card(movie: MovieItem) -> str:
    return (
        f"🏷 <b>{html.escape(movie.status)}</b>\n"
        f"🎬 <b>{html.escape(movie.title)}</b> ({movie.year})\n"
        f"🎭 Janr: {html.escape(movie.genre)} | ⭐️ Reyting: {html.escape(movie.rating)}\n\n"
        f"<i>{html.escape(movie.tagline)}</i>\n"
        f"{html.escape(movie.description)}"
    )


dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    name = html.escape(message.from_user.first_name if message.from_user else "do‘st")
    text = (
        f"Assalomu alaykum, <b>{name}</b>!\n\n"
        "<b>HusKino</b> botiga xush kelibsiz — zo‘r kinolar, hamma kinolar shu yerda.\n"
        "Quyidagi menyudan <b>Tez kunda</b> bo‘limini oching, katalogdan film tanlang "
        "yoki <code>/copy</code> orqali tayyor kodni oling."
    )
    await message.answer(text, reply_markup=main_reply_keyboard())
    await send_movie(message, CATALOG["avengers5"])


@dp.message(Command("about"))
@dp.message(F.text == "ℹ️ /about")
async def cmd_about(message: Message) -> None:
    await message.answer(BOT_ABOUT_FULL, reply_markup=main_reply_keyboard())


@dp.message(Command("copy"))
@dp.message(F.text == "📋 /copy kod")
async def cmd_copy(message: Message) -> None:
    movie = CATALOG["avengers5"]
    text = (
        f"📋 <b>HusKino — {html.escape(movie.title)}</b>\n\n"
        f"<b>Embed URL:</b>\n<code>{html.escape(movie.embed_url)}</code>\n\n"
        f"<b>HTML iframe:</b>\n<code>{html.escape(movie.iframe_code)}</code>\n\n"
        f"<b>Qisqa matn:</b>\n<code>TEZ KUNDA | {html.escape(movie.title)} — HusKino</code>"
    )
    await message.answer(text, disable_web_page_preview=True)


@dp.message(F.text == "🔥 Tez kunda")
async def cmd_soon(message: Message) -> None:
    await send_movie(message, CATALOG["avengers5"])


@dp.message(F.text == "🎬 Katalog")
async def cmd_catalog(message: Message) -> None:
    await message.answer("🎬 <b>HusKino katalogi:</b>", reply_markup=catalog_keyboard())


@dp.message(F.text == "⭐ Sevimlilar")
async def cmd_favorites(message: Message) -> None:
    user_id = message.from_user.id if message.from_user else 0
    keys = FAVORITES.get(user_id, [])
    if not keys:
        await message.answer("⭐ Sevimlilar ro‘yxatingiz hali bo‘sh. Katalogdan film tanlab saqlang.")
        return

    buttons = [
        [InlineKeyboardButton(text=f"🎬 {CATALOG[k].title}", callback_data=f"movie:{k}")]
        for k in keys
        if k in CATALOG
    ]
    await message.answer(
        "⭐ <b>Sizning sevimli kinolaringiz:</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
    )


@dp.message(F.text == "🔎 Qidiruv")
async def cmd_search_hint(message: Message) -> None:
    await message.answer("🔎 Qidirmoqchi bo‘lgan kino nomi yoki janrini yozing (masalan: <i>Qasoskorlar</i> yoki <i>Dyuna</i>).")


@dp.message(F.text & ~F.text.startswith("/"))
async def search_movies(message: Message) -> None:
    query = (message.text or "").strip().lower()
    matches = [
        m
        for m in CATALOG.values()
        if query in m.title.lower() or query in m.genre.lower() or query in m.status.lower()
    ]
    if not matches:
        await message.answer(
            "😕 Bu so‘rov bo‘yicha kino topilmadi. Katalogdan ko‘rib chiqing:",
            reply_markup=catalog_keyboard(),
        )
        return

    if len(matches) == 1:
        await send_movie(message, matches[0])
        return

    buttons = [
        [InlineKeyboardButton(text=f"🎬 {m.title} ({m.year})", callback_data=f"movie:{m.key}")]
        for m in matches
    ]
    await message.answer(
        f"🔎 Topilgan natijalar (<b>{len(matches)}</b>):",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
    )


@dp.callback_query(F.data == "menu:catalog")
async def cb_catalog(callback: CallbackQuery) -> None:
    if callback.message:
        await callback.message.answer("🎬 <b>HusKino katalogi:</b>", reply_markup=catalog_keyboard())
    await callback.answer()


@dp.callback_query(F.data.startswith("genre:"))
async def cb_genre(callback: CallbackQuery) -> None:
    genre = callback.data.split(":", 1)[1].lower()
    matches = [m for m in CATALOG.values() if genre in m.genre.lower()]
    buttons = [
        [InlineKeyboardButton(text=f"🎬 {m.title} ({m.year})", callback_data=f"movie:{m.key}")]
        for m in matches
    ]
    if callback.message:
        await callback.message.answer(
            f"🎭 <b>{html.escape(genre.capitalize())}</b> janridagi filmlar:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
        )
    await callback.answer()


@dp.callback_query(F.data.startswith("movie:"))
async def cb_movie(callback: CallbackQuery) -> None:
    key = callback.data.split(":", 1)[1]
    movie = CATALOG.get(key)
    if movie and callback.message:
        await send_movie(callback.message, movie, user_id=callback.from_user.id)
    await callback.answer()


@dp.callback_query(F.data.startswith("copy:"))
async def cb_copy(callback: CallbackQuery) -> None:
    key = callback.data.split(":", 1)[1]
    movie = CATALOG.get(key, CATALOG["avengers5"])
    if callback.message:
        await callback.message.answer(
            f"📋 <b>{html.escape(movie.title)}</b>\n\n"
            f"<b>Embed:</b>\n<code>{html.escape(movie.embed_url)}</code>\n\n"
            f"<b>iframe:</b>\n<code>{html.escape(movie.iframe_code)}</code>",
            disable_web_page_preview=True,
        )
    await callback.answer("Kod tayyor!")


@dp.callback_query(F.data.startswith("fav:"))
async def cb_fav(callback: CallbackQuery) -> None:
    key = callback.data.split(":", 1)[1]
    user_id = callback.from_user.id
    user_favs = FAVORITES.setdefault(user_id, [])
    if key in user_favs:
        user_favs.remove(key)
        notice = "Sevimlilardan olindi"
    else:
        user_favs.append(key)
        notice = "Sevimlilarga qo‘shildi"

    movie = CATALOG.get(key)
    if movie and callback.message:
        await callback.message.edit_reply_markup(reply_markup=movie_keyboard(movie, user_id))
    await callback.answer(notice)


async def send_movie(message: Message, movie: MovieItem, user_id: int | None = None) -> None:
    uid = user_id if user_id is not None else (message.from_user.id if message.from_user else 0)
    await message.answer(
        format_movie_card(movie),
        reply_markup=movie_keyboard(movie, uid),
    )


async def main() -> None:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN muhit o‘zgaruvchisi topilmadi. Export qiling yoki hostingda kiriting.")

    bot = Bot(
        token=token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

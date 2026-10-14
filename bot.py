import asyncio
import logging

import aiohttp
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

TELEGRAM_TOKEN = "8585222970:AAFJ-VBb29pWSOXduKRM4wFF7idzyAsgzYI"
UNSPLASH_CLIENT_ID = "xgcp4ZpLwikw2CbDI9rhx8ZOWMFJ9jL9IlivRdqKwyo"

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я бот поиска изображений.\n"
        "Формат команды: /search <фраза> <количество>\n"
        "Например: /search cat 5"
    )


@dp.message(Command("search"))
async def cmd_search(message: Message):
    parts = message.text.split()
    if len(parts) < 3:
        await message.answer("Формат: /search <фраза> <количество>. Например: /search cat 5")
        return
    try:
        count = int(parts[-1])
    except ValueError:
        await message.answer("Число должно быть целым, например: /search cat 5")
        return
    query = " ".join(parts[1:-1]).lower()
    if count <= 0 or count > 30:
        await message.answer("Укажите число от 1 до 30.")
        return

    await message.answer(f"Ищу {count} изображений по запросу «{query}»…")

    url = "https://api.unsplash.com/search/photos"
    params = {"query": query, "per_page": count}
    headers = {"Authorization": f"Client-ID {UNSPLASH_CLIENT_ID}"}

    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params, headers=headers) as resp:
            if resp.status != 200:
                await message.answer(f"Ошибка Unsplash (код {resp.status}). Попробуй позже.")
                return
            data = await resp.json()

    results = data.get("results", [])
    if not results:
        await message.answer("По этому запросу ничего не нашлось. Попробуй другую фразу.")
        return

    await message.answer(f"Нашёл {len(results)} изображений, отправляю подборку…")
    for photo in results:
        photo_url = photo["urls"]["regular"]
        try:
            await message.answer_photo(photo_url, caption=f"Автор фото: {photo['user']['name']}")
        except Exception:
            await message.answer(f"Не удалось отправить фото, вот ссылка: {photo_url}")


async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

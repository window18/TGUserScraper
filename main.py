import asyncio
import os
import pandas as pd
from telethon import TelegramClient

# данные из my.telegram.org
api_id = 123456     # замени на свой api_id
api_hash = "your_api_hash"  # замени на свой api_hash
channel_username = "https://t.me/example_channel"  # ссылка на канал

client = TelegramClient("parser_session", api_id, api_hash)


async def main():
    await client.start()
    channel = await client.get_entity(channel_username)

    file_name = "massage.csv"

    # загружаем уже сохранённых пользователей
    if os.path.exists(file_name):
        df_old = pd.read_csv(file_name)
        saved_users = set(df_old["username"].dropna().tolist())
    else:
        df_old = pd.DataFrame()
        saved_users = set()

    new_users = []
    count = 0

    async for message in client.iter_messages(channel):
        if not message.sender_id:
            continue

        try:
            sender = await message.get_sender()
            username = sender.username if sender.username else f"id_{sender.id}"
        except:
            username = f"id_{message.sender_id}"

        # проверяем, был ли уже этот пользователь
        if username in saved_users:
            continue

        new_users.append({
            "id": sender.id,
            "username": username
        })
        saved_users.add(username)

        count += 1
        if count % 50 == 0:
            print(f"Собрано {count} уникальных пользователей...")

    if new_users:
        df_new = pd.DataFrame(new_users)
        if not df_old.empty:
            df = pd.concat([df_old, df_new], ignore_index=True)
        else:
            df = df_new
        df.to_csv(file_name, index=False, encoding="utf-8-sig")
        print(f"✅ Добавлено {count} новых пользователей (всего: {len(df)})")
    else:
        print("ℹ️ Новых пользователей нет")


with client:
    client.loop.run_until_complete(main())
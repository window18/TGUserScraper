import asyncio
import os
import pandas as pd
from telethon import TelegramClient

api_id = 123456
api_hash = "your_api_hash"
channel_username = "https://t.me/example_channel"

client = TelegramClient("parser_session", api_id, api_hash)


async def main():
    await client.start()
    channel = await client.get_entity(channel_username)

    file_name = "messages.csv"
    last_id = 0

    # если файл уже существует - читаем последний ID
    if os.path.exists(file_name):
        df_old = pd.read_csv(file_name)
        if not df_old.empty:
            last_id = df_old["id"].max()
            print(f"📌 Последний сохранённый ID: {last_id}")

    messages = []
    count = 0

    async for message in client.iter_messages(channel, min_id=last_id):  
        if message.sender_id:
            try:
                sender = await message.get_sender()
                username = sender.username if sender.username else "Нет username"
            except:
                username = "Неизвестно"
        else:
            username = "Системное сообщение"

        messages.append({
            "id": message.id,
            "date": message.date.strftime("%Y-%m-%d %H:%M:%S"),
            "username": username,
            "text": message.text
        })

        count += 1
        if count % 100 == 0:
            print(f"Собрано {count} новых сообщений...")

    if messages:
        df_new = pd.DataFrame(messages)
        if os.path.exists(file_name):
            df_old = pd.read_csv(file_name)
            df = pd.concat([df_old, df_new], ignore_index=True)
        else:
            df = df_new
        df.to_csv(file_name, index=False, encoding="utf-8-sig")
        print(f"✅ Добавлено {count} новых сообщений (всего: {len(df)})")
    else:
        print("ℹ️ Новых сообщений нет")


with client:
    client.loop.run_until_complete(main())
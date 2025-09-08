import os
import csv
import time
from datetime import datetime
from telethon import TelegramClient
from telethon.tl.functions.channels import GetParticipantsRequest
from telethon.tl.types import ChannelParticipantsSearch

api_id = 123456
api_hash = "your_api_hash"

client = TelegramClient("parser_session", api_id, api_hash)

channels = [
    "https://t.me/example_channel1",
    "https://t.me/example_channel2",
    "chatusername3"
]

output_dir = "parsed_users"
os.makedirs(output_dir, exist_ok=True)
log_file = os.path.join(output_dir, "log.txt")

async def parse_channel(channel_link):
    channel = await client.get_entity(channel_link)

    offset = 0
    limit = 100
    users = []

    while True:
        participants = await client(GetParticipantsRequest(
            channel,
            ChannelParticipantsSearch(""),
            offset,
            limit,
            hash=0
        ))

        if not participants.users:
            break

        users.extend(participants.users)
        offset += len(participants.users)

        print(f"📥 {channel_link} — собрано {len(users)} пользователей...")
        time.sleep(2)

    return channel, users


def log_message(message):
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(message + "\n")


async def main():
    await client.start()

    for ch in channels:
        start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        channel, users = await parse_channel(ch)

        file_name = f"{channel.username or channel.id}.csv"
        file_path = os.path.join(output_dir, file_name)

        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "username", "first_name", "last_name", "phone"])
            for user in users:
                writer.writerow([
                    user.id,
                    user.username or "",
                    user.first_name or "",
                    user.last_name or "",
                    user.phone or ""
                ])

        message = f"[{start_time}] Канал: {ch}, пользователей собрано: {len(users)}, сохранено в: {file_path}"
        print(f"✅ {message}")
        log_message(message)

with client:
    client.loop.run_until_complete(main())
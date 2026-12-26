import asyncio

from pytdbot import Client, types

client = Client(
    token="TOKEN",
    api_id=0,
    api_hash="API_HASH",
    files_directory="bot",
    database_encryption_key="KEY",
)


@client.on_command("/start")
async def start(client: Client, message: types.Message):
    name = await message.mention()
    await message.reply_text(f"Hi {name}! Send me some text.", parse_mode="html")


@client.on_message()
async def count(client: Client, message: types.Message):
    if not message.text or message.text.startswith("/"):
        return

    async with message.action("typing"):
        words = len(message.text.split())
        await asyncio.sleep(1)

    await message.reply_text(f"That is {words} words.")


asyncio.run(client.run())

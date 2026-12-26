import asyncio

from pytdbot import Client, types

client = Client(
    token="TOKEN",
    api_id=0,
    api_hash="API_HASH",
    files_directory="bot",
    database_encryption_key="KEY",
)


@client.on_command("/photo")
async def photo(client: Client, message: types.Message):
    async with message.action("upload_photo"):
        await message.reply_photo(
            types.InputFileLocal(path="fountain.jpg"),
            caption="King Fahd's Fountain, Jeddah",
        )


@client.on_message()
async def save(client: Client, message: types.Message):
    if not isinstance(message.content, types.MessageDocument):
        return

    file = await message.download()
    if not file:
        await message.reply_text(f"Download failed: {file.message}")
        return

    await message.reply_text(f"Saved {message.remote_file_size:,} bytes.")


asyncio.run(client.run())

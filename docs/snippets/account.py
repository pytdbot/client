import asyncio

from pytdbot import Client, types

client = Client(
    api_id=0,
    api_hash="API_HASH",
    files_directory="account",
    database_encryption_key="KEY",
    user_bot=True,
)


@client.on_command("!save")
async def save(client: Client, message: types.Message):
    if not message.is_outgoing or not message.reply_to_message_id:
        return

    original = await message.getRepliedMessage()
    if not original:
        await message.edit_text(f"Not saved: {original.message}")
        return

    # The chat with yourself is Saved Messages
    await original.forward(client.options["my_id"])
    await message.edit_text("Saved for later.")


asyncio.run(client.run())

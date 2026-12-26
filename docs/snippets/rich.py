import asyncio

from pytdbot import Client, types, utils

client = Client(
    token="TOKEN",
    api_id=0,
    api_hash="API_HASH",
    files_directory="bot",
    database_encryption_key="KEY",
)


STOPS = [("Bahrah", "30 min"), ("Makkah", "40 min")]


@client.on_command("/trip")
async def trip(client: Client, message: types.Message):
    rows = [
        utils.table_row(utils.table_cell(stop), utils.table_cell(drive))
        for stop, drive in STOPS
    ]
    html = (
        utils.heading(2, "Jeddah to Makkah")
        + utils.table(utils.table_header("Stop", "Drive"), *rows, striped=True)
        + utils.unordered_list(
            utils.list_item("Fill the tank", checked=True),
            utils.list_item("Bring bottles for Zamzam", checked=False),
        )
    )
    await message.reply_rich_message(html=html)


asyncio.run(client.run())

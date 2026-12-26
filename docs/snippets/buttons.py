import asyncio

from pytdbot import Client, types
from pytdbot.utils import callback_data

client = Client(
    token="TOKEN",
    api_id=0,
    api_hash="API_HASH",
    files_directory="bot",
    database_encryption_key="KEY",
)


def keyboard(action: str, **options) -> types.ReplyMarkupInlineKeyboard:
    buttons = [
        types.InlineKeyboardButton(
            text=text,
            type=types.InlineKeyboardButtonTypeCallback(
                data=callback_data(action, data)
            ),
        )
        for text, data in options.items()
    ]
    return types.ReplyMarkupInlineKeyboard(rows=[buttons])


@client.on_command("/order")
async def order(client: Client, message: types.Message):
    await message.reply_text(
        "What are you having?",
        reply_markup=keyboard("drink", Coffee="coffee", Tea="tea"),
    )


@client.on_updateNewCallbackQuery()
async def pressed(client: Client, query: types.UpdateNewCallbackQuery):
    choice = query.callback_data

    if choice.action == "drink":
        await query.edit_message_text(
            f"One {choice.data}. With dates?",
            reply_markup=keyboard("dates", Yes=[choice.data, 3], No=[choice.data, 0]),
        )
        await query.answer("")
    elif choice.action == "dates":
        drink, dates = choice.data
        extra = f" and {dates} dates" if dates else ""
        await query.edit_message_text(f"One {drink}{extra}, coming up.")
        await query.answer("Order placed")


asyncio.run(client.run())

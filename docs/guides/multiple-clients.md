---
description: Run several bots or accounts in one process with ClientManager.
---

# Multiple clients

To run several clients in one program, give them to a [`ClientManager`][pytdbot.ClientManager]. They share one copy of TDLib and one thread that receives updates.

!!! warning "Do not start two clients without a manager"
    TDLib allows one receiving thread for the whole process. Two clients that were started on their own have two, and TDLib then stops your program.

```python
import asyncio

from pytdbot import Client, ClientManager, types


def bot(name: str, token: str) -> Client:
    return Client(
        token=token,
        api_id=0,
        api_hash="API_HASH",
        files_directory=f"data/{name}",
        database_encryption_key="KEY",
    )


shop = bot("shop", "SHOP_TOKEN")
support = bot("support", "SUPPORT_TOKEN")


@shop.on_command("/start")
async def shop_start(client: Client, message: types.Message):
    await message.reply_text("Welcome to the shop.")


@support.on_command("/start")
async def support_start(client: Client, message: types.Message):
    await message.reply_text("How can we help?")


async def main():
    manager = ClientManager([shop, support])
    await manager.start()
    try:
        await asyncio.gather(shop.idle(), support.idle())
    finally:
        await manager.close(close_all_clients=True)


asyncio.run(main())
```

- Each client needs its own `files_directory`.
- Create the manager inside a coroutine, because it needs the running loop.
- `manager.start()` starts the clients and does not wait until they are logged in. If a login fails, that client stops and the error is logged. The other clients keep running.

## Same handlers for all

Register one function on each client, before the manager starts them:

```python
async def hello(client: Client, message: types.Message):
    await message.reply_text(f"I am {client.me.first_name}")


def register(clients: list[Client]):
    for one in clients:
        one.add_command(hello, "/hello")
```

With [plugins](plugins.md), give every client the same folder.

## Add and remove

```python
from pytdbot import ClientManager


async def replace(manager: ClientManager, old: Client, new: Client):
    await manager.add_client(new, start_client=True)
    await manager.delete_client(old.client_id, close_client=True)
```

Next: [TDLib Server](tdlib-server.md).

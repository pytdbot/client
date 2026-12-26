from __future__ import annotations

import asyncio
import logging
from threading import Semaphore, Thread, main_thread

import pytdbot

from .tdjson import TdJson

logger = logging.getLogger(__name__)

_RECEIVE_TIMEOUT = 0.1
_RECEIVE_BATCH_SIZE = 32
_MAX_PENDING_BATCHES = 2


class ClientManager:
    """Client manager for Pytdbot"""

    def __init__(
        self,
        clients: list[pytdbot.Client] | None = None,
        lib_path: str | None = None,
        verbosity: int = 2,
        loop: asyncio.AbstractEventLoop | None = None,
    ) -> None:
        """Manage multiple Pytdbot clients

        Example:
            .. code-block:: python

                >>> from pytdbot import ClientManager, Client
                >>> clients = [Client(...), Client(...), Client(...)]
                >>> client_manager = ClientManager(clients)
                >>> await client_manager.start()

        Parameters:
            clients (``list[pytdbot.Client]``, *optional*):
                List of clients to manage

            lib_path (``str``, *optional*):
                Path to TDlib library

            verbosity (``int``, *optional*):
                Verbosity level of TDlib. Default is ``2``

            loop (``asyncio.AbstractEventLoop``, *optional*):
                Event loop to use
        """

        if clients is not None and not isinstance(clients, (list, pytdbot.Client)):
            raise TypeError("clients must be a list of pytdbot.Client")

        self.loop = loop or asyncio.get_running_loop()
        self.__tdjson = TdJson(lib_path, verbosity)
        self.check_tdlib_version()

        self.__clients: dict[int, pytdbot.Client] = {}

        if isinstance(clients, list):
            self.__pending_clients = tuple(clients)
            self.start_clients_on_add = True
        elif isinstance(clients, pytdbot.Client):
            self.__pending_clients = (clients,)
            self.start_clients_on_add = False
        else:
            self.__pending_clients = ()
            self.start_clients_on_add = False

        self.__receiver_task = None
        self.__close_task = None
        self.__should_exit = False
        self.is_running = False

    async def start(self) -> None:
        """Start the Client Manager"""

        if self.__close_task is not None:
            raise RuntimeError("ClientManager is closed")
        if self.is_running:
            return

        self.is_running = True
        self.__receiver_task = self.loop.create_task(self.__td_receiver_loop())

        pending_clients, self.__pending_clients = self.__pending_clients, ()
        for client in pending_clients:
            await self.add_client(client, start_client=self.start_clients_on_add)

    async def add_client(
        self, client: pytdbot.Client, start_client: bool = False
    ) -> None:
        """Add a client to the manager

        Parameters:
            client (``pytdbot.Client``):
                Client to add

            start_client (``bool``, *optional*):
                Whether to start the client immediately. Default is ``False``
        """

        if not isinstance(client, pytdbot.Client):
            raise TypeError("client must be an instance of pytdbot.Client")
        if self.__close_task is not None:
            raise RuntimeError("ClientManager is closed")

        client_id = self.__tdjson.create_client_id()
        client.client_id = client_id
        client.client_manager = self
        client.loop = self.loop

        self.__clients[client_id] = client

        if start_client:
            await client.start()

        logger.debug(f"Client {client_id} added")

    async def delete_client(self, client_id: int, close_client: bool = False) -> None:
        """Remove a client from the manager

        Parameters:
            client_id (``int``):
                ID of client to remove

            close_client (``bool``, *optional*):
                Whether to close the client before removing. Default is ``False``
        """

        client = self.__clients.get(client_id)
        if client is None:
            raise ValueError(f"Client with ID {client_id} not found")

        if close_client and not (
            client.is_running is False
            and client.authorization_state == "authorizationStateClosed"
        ):
            await client.stop()
        self.__clients.pop(client_id, None)
        if client.client_manager is self and client.client_id == client_id:
            client.client_manager = None
            client.client_id = None
        logger.debug(f"Client {client_id} deleted")

    def send(self, client_id: int, request: dict) -> None:
        """Send a request to TDlib

        Parameters:
            client_id (``int``):
                ID of client to send request from

            request (``dict``):
                Request to send
        """

        if self.__should_exit or (
            self.__receiver_task is not None and self.__receiver_task.done()
        ):
            raise RuntimeError("ClientManager is closed")
        self.__tdjson.send(client_id, request)

    def _execute(self, request: dict) -> dict | None:
        return self.__tdjson.execute(request)

    @property
    def _is_closing(self) -> bool:
        return self.__close_task is not None

    def check_tdlib_version(self):
        if self.__tdjson.version != pytdbot.types.TDLIB_VERSION:
            logger.warning(
                f"Pytdbot v{pytdbot.VERSION} is designed for TDLib v{pytdbot.types.TDLIB_VERSION}, "
                f"but the installed TDLib version is v{self.__tdjson.version}. "
                "This may cause unexpected behavior or errors"
            )

    def __receive_batch(self) -> list[dict]:
        receive = self.__tdjson.receive
        batch = []
        timeout = _RECEIVE_TIMEOUT
        for _ in range(_RECEIVE_BATCH_SIZE):
            try:
                update = receive(timeout)
            except ValueError:
                logger.exception("Failed to decode TDLib response")
            else:
                if update is None:
                    break
                batch.append(update)
            timeout = 0.0
        return batch

    def __receive_updates(self, stopped: asyncio.Future, slots: Semaphore) -> None:
        # Runs in its own thread. The slots stop it from decoding more updates
        # than the event loop can process; TDLib keeps the rest.
        error = None
        try:
            while not self.__should_exit and main_thread().is_alive():
                if not slots.acquire(timeout=_RECEIVE_TIMEOUT):
                    continue
                batch = self.__receive_batch()
                if batch:
                    self.loop.call_soon_threadsafe(self.__process_batch, batch, slots)
                else:
                    slots.release()
        except Exception as exc:
            error = exc

        def finish() -> None:
            if stopped.done():
                return
            if error is None:
                stopped.set_result(None)
            else:
                stopped.set_exception(error)

        try:
            self.loop.call_soon_threadsafe(finish)
        except RuntimeError:  # the event loop is closed
            pass

    def __process_batch(self, batch: list[dict], slots: Semaphore) -> None:
        try:
            for update in batch:
                if self.__should_exit:
                    break
                if not isinstance(update, dict):
                    logger.warning("Received an invalid TDLib response")
                    continue
                client_id = update.get("@client_id")
                if not isinstance(client_id, int):
                    logger.debug("Received TDLib response without a client ID")
                    continue
                client = self.__clients.get(client_id)
                if client is None:
                    logger.warning("Unknown client ID in update: %s", client_id)
                    continue
                try:
                    client._receive_update(update)
                except Exception:
                    logger.exception("Failed to process %s", update.get("@type"))
        finally:
            slots.release()

    async def __td_receiver_loop(self) -> None:
        stopped = self.loop.create_future()
        receiver = Thread(
            target=self.__receive_updates,
            args=(stopped, Semaphore(_MAX_PENDING_BATCHES)),
            name="ClientManager",
        )
        receiver.start()
        try:
            logger.info("ClientManager started")
            await stopped
        except Exception:
            logger.exception("Error in td_receiver")
        finally:
            self.__should_exit = True
            # TDLib must not be read from two threads, so wait for this one.
            # It checks the flag at least every _RECEIVE_TIMEOUT seconds.
            receiver.join()
            self.is_running = False
            for client in self.__clients.values():
                client._on_receiver_stopped()
            logger.debug("ClientManager stopped")

    async def close(self, close_all_clients: bool = False) -> bool:
        """Close the Client Manager

        Parameters:
            close_all_clients (``bool``, *optional*):
                Whether to close all managed clients. Default is ``False``

        Returns:
            ``bool``
        """
        if self.__close_task is None:
            self.__close_task = self.loop.create_task(self.__close(close_all_clients))
        return await asyncio.shield(self.__close_task)

    async def __close(self, close_all_clients: bool) -> bool:
        try:
            if close_all_clients and self.__clients:
                if self.__receiver_task is None:
                    self.is_running = True
                    self.__receiver_task = self.loop.create_task(
                        self.__td_receiver_loop()
                    )
                results = await asyncio.gather(
                    *(
                        self.delete_client(client_id, close_client=True)
                        for client_id in self.__clients
                    ),
                    return_exceptions=True,
                )
                for result in results:
                    if isinstance(result, BaseException):
                        raise result
        finally:
            self.__should_exit = True
            if self.__receiver_task is not None:
                await self.__receiver_task
            logger.info("ClientManager closed")
        return True

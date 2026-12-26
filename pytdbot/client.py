from __future__ import annotations

import asyncio
import signal
import sys
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from importlib import import_module
from importlib import reload as reload_module
from inspect import iscoroutinefunction
from itertools import count
from json import dumps
from logging import DEBUG, getLogger
from os.path import join as join_path
from pathlib import Path
from platform import python_implementation, python_version
from threading import current_thread, main_thread

try:
    import nats
except ImportError:
    nats = None

import pytdbot

from . import types
from .client_manager import ClientManager
from .exception import AuthorizationError, StopHandlers
from .filters import Filter
from .handlers import Decorators, Handler
from .methods import Methods
from .types import LogStream, Plugins
from .utils import (
    MediaAlbumFuture,
    create_extra_id,
    deepdiff,
    dict_to_obj,
    encode_request,
    get_bot_id_from_token,
    json_loads,
    obj_to_dict,
    obj_to_json,
)

_MAX_SYNC_PARSE_LENGTH = 4096
_MAX_EARLY_SEND_RESULTS = 1024


@dataclass
class _PendingMessageResponses:
    count: int = 0
    completed: dict[tuple[int, int], types.Message | types.Error] = field(
        default_factory=dict
    )
    overflowed: bool = False


class Client(Decorators, Methods):
    r"""Pytdbot, a TDLib client

    Parameters:
        token (``str``, *optional*):
            Bot token

        api_id (``int``, *optional*):
            Identifier for Telegram API access, which can be obtained at https://my.telegram.org

        api_hash (``str``, *optional*):
            Identifier hash for Telegram API access, which can be obtained at https://my.telegram.org

        nats_url (``str``, *optional*):
            URL for NATS server connection

        instance_id (``str``, *optional*):
            Instance ID for NATS connections and queues. Default is ``None`` (random)

        lib_path (``str``, *optional*):
            Path to TDLib library. Default is ``None`` (auto-detect)

        plugins (:class:`~pytdbot.types.Plugins`, *optional*):
            Plugins to load

        default_parse_mode (``str``, *optional*):
            The default ``parse_mode`` for methods: :meth:`~pytdbot.Client.sendTextMessage`, :meth:`~pytdbot.Client.sendPhoto`, :meth:`~pytdbot.Client.sendAudio`, :meth:`~pytdbot.Client.sendVideo`, :meth:`~pytdbot.Client.sendDocument`, :meth:`~pytdbot.Client.sendAnimation`, :meth:`~pytdbot.Client.sendVoice`, :meth:`~pytdbot.Client.sendCopy`, :meth:`~pytdbot.Client.editTextMessage`; Default is ``None`` (Don\'t parse)
            Supported values: ``markdown``, ``markdownv2``, ``html``

        system_language_code (``str``, *optional*):
            System language code. Default is ``en``

        device_model (``str``, *optional*):
            Device model. Default is ``None`` (auto-detect)

        files_directory (``str``, *optional*):
            Directory for storing files and database

        database_encryption_key (``str`` | ``bytes``):
            Encryption key for database encryption

        use_test_dc (``bool``, *optional*):
            If set to true, the Telegram test environment will be used instead of the production environment. Default is ``False``

        use_file_database (``bool``, *optional*):
            If set to true, information about downloaded and uploaded files will be saved between application restarts. Default is ``True``

        use_chat_info_database (``bool``, *optional*):
            If set to true, the library will maintain a cache of users, basic groups, supergroups, channels and secret chats. Implies ``use_file_database``. Default is ``True``

        use_message_database (``bool``, *optional*):
            If set to true, the library will maintain a cache of chats and messages. Implies use_chat_info_database. Default is ``False``

        options (``dict``, *optional*):
            Pass key-value dictionary to set TDLib options. Check the list of available options at https://core.telegram.org/tdlib/options

        workers (``int``, *optional*):
            Number of workers to handle updates. Default is ``5``. If set to ``None``, updates will be immediately handled instead of being queued, which can impact performance.

        queue_size (``int``, *optional*):
            Maximum number of updates waiting for local workers. Defaults to ``1000``. A full queue drops new updates for user handlers while responses and internal handlers continue. Set to ``0`` for an unlimited queue.

        default_handlers_timeout (``float``, *optional*):
            Default timeout for handlers. If set, each handler will be awaited with this timeout (ignored if ``timeout`` is set when registering handler). Default is ``None`` (no timeout)

        no_updates (``bool``, *optional*):
            Whether the client should handle updates or not. Applicable only when using [TDLib Server](https://github.com/pytdbot/tdlib-server). Default is ``False``

        td_verbosity (``int``, *optional*):
            Verbosity level of TDLib. Default is ``2``

        td_log (:class:`~pytdbot.types.LogStream`, *optional*):
            Log stream. Default is ``None`` (Log to ``stdout``)

        user_bot (``bool``, *optional*):
            Pass ``True`` if this is a user-bot. Default is ``False``
    """

    def __init__(
        self,
        token: str | None = None,
        api_id: int | None = None,
        api_hash: str | None = None,
        nats_url: str | None = None,
        instance_id: str | None = None,
        lib_path: str | None = None,
        plugins: Plugins | None = None,
        default_parse_mode: str | None = None,
        system_language_code: str = "en",
        device_model: str | None = None,
        files_directory: str | None = None,
        database_encryption_key: str | bytes | None = None,
        use_test_dc: bool = False,
        use_file_database: bool = True,
        use_chat_info_database: bool = True,
        use_message_database: bool = False,
        options: dict | None = None,
        workers: int = 5,
        queue_size: int = 1000,
        default_handlers_timeout: float | None = None,
        no_updates: bool = False,
        load_messages_before_reply: bool = False,
        td_verbosity: int = 2,
        td_log: LogStream | None = None,
        user_bot: bool = False,
    ) -> None:
        self.__api_id = api_id
        self.__api_hash = api_hash
        self.__nats_url = nats_url
        self._nats_instance_id = (
            instance_id if isinstance(instance_id, str) else create_extra_id(4)
        )
        self.__token = token
        self.__database_encryption_key = database_encryption_key
        self.files_directory = files_directory
        self.lib_path = lib_path
        self.plugins = plugins
        self.default_parse_mode = (
            default_parse_mode
            if isinstance(default_parse_mode, str)
            and default_parse_mode.lower() in {"markdown", "markdownv2", "html"}
            else None
        )
        self.system_language_code = system_language_code
        self.device_model = device_model
        self.use_test_dc = use_test_dc
        self.use_file_database = use_file_database
        self.use_chat_info_database = use_chat_info_database
        self.use_message_database = use_message_database
        self.td_options = options
        self.workers = workers
        self.queue_size = queue_size
        self.default_handlers_timeout = default_handlers_timeout
        self.no_updates = no_updates
        self.load_messages_before_reply = load_messages_before_reply
        if queue_size < 0:
            raise ValueError("queue_size must be non-negative")
        self.queue = asyncio.Queue(maxsize=queue_size)
        self.user_bot = user_bot
        self.my_id = (
            get_bot_id_from_token(self.__token)
            if isinstance(self.__token, str)
            else None
        )
        self.client_id = None
        self.client_manager = None
        self.__owns_client_manager = False
        self.logger = getLogger(f"{__name__}:{self.my_id or 0}")
        self.td_verbosity = td_verbosity
        self.td_log = td_log
        self.connection_state: str = None
        self.is_running = None
        self.me: types.User = None
        self.is_authenticated = False
        self.is_reloading_plugins = False
        self.is_nats = True if nats_url else False
        self.options = {}
        self.allow_outgoing_message_types: tuple = (types.MessagePaymentRefunded,)
        self.get_message_methods = {
            "getmessage",
            "getmessagelocally",
            "getrepliedmessage",
            "getcallbackquerymessage",
        }  # TODO: improve this

        self._check_init_args()

        self._handlers = {"initializer": [], "finalizer": []}
        self._current_handlers = {}
        self._command_handlers: dict[str, list] = {}
        self._prefix_handlers: list = []
        self._current_command_handlers: dict[str, tuple] = {}
        self._current_prefix_handlers: tuple = ()
        self.__command_dispatcher = None
        self.__request_id_prefix = create_extra_id(4)
        self.__request_ids = count(1)
        self._results: dict[str, asyncio.Future] = {}
        self.__message_results: dict[tuple[int, int], asyncio.Future] = {}
        self.__pending_message_responses: dict[int, _PendingMessageResponses] = {}
        self._workers_tasks = None
        self.__stop_task = None
        self.__tasks: set[asyncio.Task] = set()
        self.__login_error: AuthorizationError | None = None
        self.__wait_login: asyncio.Event = None
        self.__authorization_state: str = None
        self.__cache = {"is_coro_filter": {}}
        self.__local_handlers = {
            "updateAuthorizationState": self.__handle_authorization_state,
            "updateMessageSendSucceeded": self.__handle_update_message_succeeded,
            "updateMessageSendFailed": self.__handle_update_message_failed,
            "updateConnectionState": self.__handle_connection_state,
            "updateOption": self.__handle_update_option,
            "updateUser": self.__handle_update_user,
        }
        self.__is_queue_worker = False
        self.__update_queue_full = False
        self.__is_closing = False
        self.__idle_event: asyncio.Event = None
        self.__closed_event: asyncio.Event = None

        # NATS
        self.__nc = None
        self.__nats_requests: set[asyncio.Task] = set()
        self.__requests_subject = f"bot.{self.my_id}.requests"
        self.__updates_subject = f"bot.{self.my_id}.updates"
        self.__broadcast_subject = f"bot.{self.my_id}.broadcast"

        self.loop = None

        if plugins is not None:
            self._load_plugins()

        self.logger.info(f"Pytdbot v{pytdbot.VERSION}")

    async def __aenter__(self):
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        try:
            await self.stop()
        except Exception:
            pass

    @property
    def authorization_state(self) -> str:
        r"""Current authorization state"""

        return self.__authorization_state

    async def getServerStats(
        self,
    ) -> pytdbot.types.ServerStats | pytdbot.types.Error:
        """Returns TDLib Server stats"""

        self._check_nats()

        return await self.invoke({"@type": "getServerStats"})

    async def start(self, wait_login: bool = True) -> None:
        r"""Start pytdbot client

        Parameters:
            wait_login (``bool``, *optional*):
                Whether to wait until the client is logged in. For bots only. Default is ``True``
        """

        if not self.is_running:
            self.logger.info("Starting pytdbot client...")

            self.loop = asyncio.get_running_loop()
            self.__idle_event = asyncio.Event()
            self.__closed_event = asyncio.Event()
            self.__is_closing = False
            self.__stop_task = None
            self.__login_error = None

            if self.is_nats:
                await self.__start_nats()
            elif not self.client_manager:
                self.__wait_login = asyncio.Event() if not self.user_bot else None

                self.client_manager = ClientManager(
                    self, self.lib_path, self.td_verbosity, loop=self.loop
                )
                self.__owns_client_manager = True
                await self.client_manager.start()

            self.is_running = True

            if isinstance(self.td_log, LogStream) and not self.is_nats:
                await self.__send(
                    {"@type": "setLogStream", "log_stream": obj_to_dict(self.td_log)}
                )

            if isinstance(self.workers, int) and not self.is_nats:
                self._workers_tasks = [
                    self.loop.create_task(self._queue_update_worker())
                    for _ in range(self.workers)
                ]
                self.__is_queue_worker = True

                self.logger.info(f"Started with {self.workers} workers")
            else:
                self.__is_queue_worker = False
                self.logger.info("Started with unlimited updates processes")

        self.loop.create_task(
            self.getOption(name="version")
        )  # Ping TDLib to start processing updates

        if wait_login and self.__wait_login:
            await self.__wait_login.wait()
            if self.__login_error is not None:
                raise self.__login_error

    def add_handler(
        self,
        update_type: type[pytdbot.types.Update] | str,
        func: Callable,
        filters: pytdbot.filters.Filter | None = None,
        position: int | None = None,
        inner_object: bool = False,
        timeout: float | None = None,
        is_from_plugin: bool = False,
    ) -> None:
        r"""Add an update handler

        Parameters:
            update_type (``str`` || :class:`~pytdbot.types.Update`):
                An update type

            func (``Callable``):
                A callable function

            filters (:class:`~pytdbot.filters.Filter`, *optional*):
                message filter

            position (``int``, *optional*):
                The function position in handlers list. Default is ``None`` (append)

            inner_object (``bool``, *optional*):
                Wether to pass an inner object of update or not; for example ``UpdateNewMessage.message``. Default is ``False``

            timeout (``float``, *optional*):
                Max execution time for the handler before it timeout. If ``None``, ``Client.default_handlers_timeout`` is preferred. Default is ``None``

            is_from_plugin (``bool``, *optional*):
                Wether this handler is from a loaded plugin (this can help reloading plugin during runtime; for development only). Default is ``False``

        Raises:
            TypeError
        """

        if not isinstance(update_type, str):
            if issubclass(update_type, types.Update):
                update_type = update_type.getType()
            else:
                raise TypeError(
                    "update_type must be str or subclass of pytdbot.types.Update"
                )
        if not isinstance(func, Callable):
            raise TypeError("func must be callable")
        if filters is not None and not isinstance(filters, Filter):
            raise TypeError("filters must be instance of pytdbot.filters.Filter")

        handler = Handler(
            func=func,
            update_type=update_type,
            filter=filters,
            position=position,
            inner_object=inner_object,
            timeout=timeout,
            is_from_plugin=is_from_plugin,
        )

        if update_type not in self._handlers:
            self._handlers[update_type] = []

        if isinstance(position, int):
            self._handlers[update_type].insert(position, handler)
        else:
            self._handlers[update_type].append(handler)

        self._update_handlers()

    def reload_plugins(self):
        """Reload all plugins, non-plugin handlers are not ``reloaded``
        .. note::
            This is for ``development purposes only`` and should not be used
            in production environments
        """

        if self.is_reloading_plugins:
            return

        self.is_reloading_plugins = True
        for handlers in self._handlers.values():
            for handler in handlers.copy():
                if handler.is_from_plugin:
                    self.remove_handler(handler.func)

        self._command_handlers = {
            command: [handler for handler in handlers_ if not handler.is_from_plugin]
            for command, handlers_ in self._command_handlers.items()
        }
        self._command_handlers = {
            command: handlers_
            for command, handlers_ in self._command_handlers.items()
            if handlers_
        }
        self._prefix_handlers = [
            (prefix, handler)
            for prefix, handler in self._prefix_handlers
            if not handler.is_from_plugin
        ]

        self._load_plugins(reload_plugins=True)
        self.is_reloading_plugins = False

    def remove_handler(self, func: Callable) -> bool:
        r"""Remove an update handler

        Parameters:
            func (``Callable``):
                A callable function

        Raises:
            TypeError

        Returns:
            :py:class:`bool`: True if handler was removed, False otherwise
        """

        if not isinstance(func, Callable):
            raise TypeError("func must be callable")

        removed = False
        for handlers in self._handlers.values():
            for handler in handlers.copy():
                if handler.func == func:
                    handlers.remove(handler)
                    removed = True

        if self._remove_command_handler(func):
            removed = True

        if removed:
            self._update_handlers()
        return removed

    def _remove_command_handler(self, func: Callable) -> bool:
        removed = False

        for commands in self._command_handlers.values():
            for handler in commands.copy():
                if handler.func == func:
                    commands.remove(handler)
                    removed = True

        self._command_handlers = {
            command: handlers
            for command, handlers in self._command_handlers.items()
            if handlers
        }
        prefix_handlers = [
            (prefix, handler)
            for prefix, handler in self._prefix_handlers
            if handler.func != func
        ]

        if len(prefix_handlers) != len(self._prefix_handlers):
            removed = True

        self._prefix_handlers = prefix_handlers

        return removed

    def add_command(
        self,
        func: Callable,
        *commands: str,
        filters: Filter = None,
        position: int = None,
        timeout: float = None,
        prefix: bool = False,
        is_from_plugin: bool = False,
    ) -> None:
        r"""Add a command handler routed by ``message.text``

        Commands are matched exactly as received: no slash is prepended,
        so register ``"/start"`` to answer ``/start``.

        Example:
            .. code-block:: python

                async def start(client, message):
                    await message.reply_text("Started")

                client.add_command(start, "/start")

        Parameters:
            func (``Callable``):
                A callable function

            commands (``str``):
                One or more command strings

            filters (:class:`~pytdbot.filters.Filter`, *optional*):
                A message filter

            position (``int``, *optional*):
                The dispatcher position in the handlers list. The smallest
                position across all command registrations wins.
                Default is ``None`` (append)

            timeout (``float``, *optional*):
                Max execution time for the handler before it timeout. If ``None``, ``Client.default_handlers_timeout`` is preferred. Default is ``None``

            prefix (``bool``, *optional*):
                Match with ``startswith`` instead of exact equality.
                Default is ``False``

            is_from_plugin (``bool``, *optional*):
                Whether this handler comes from a loaded plugin. Default is ``False``

        Raises:
            TypeError
        """

        if not commands or not all(
            isinstance(command, str) and command for command in commands
        ):
            raise TypeError("commands must be non-empty strings")
        if not isinstance(func, Callable):
            raise TypeError("func must be callable")
        if filters is not None and not isinstance(filters, Filter):
            raise TypeError("filters must be instance of pytdbot.filters.Filter")
        if not iscoroutinefunction(func):
            raise TypeError("Handler must be async")

        handler = Handler(
            func=func,
            update_type="updateNewMessage",
            filter=filters,
            position=position,
            inner_object=True,
            timeout=timeout,
            is_from_plugin=is_from_plugin,
        )

        if prefix:
            for command in commands:
                self._prefix_handlers.append((command, handler))
        else:
            for command in commands:
                self._command_handlers.setdefault(command, []).append(handler)

        self.__ensure_command_dispatcher(position)
        self._update_handlers()

    def remove_command(self, func: Callable) -> bool:
        r"""Remove a command handler

        Parameters:
            func (``Callable``):
                A callable function

        Returns:
            :py:class:`bool`: True if a registration was removed, False otherwise
        """

        if not isinstance(func, Callable):
            raise TypeError("func must be callable")

        removed = self._remove_command_handler(func)
        if removed:
            self._update_handlers()
        return removed

    def __ensure_command_dispatcher(self, position: int = None) -> None:
        if self.__command_dispatcher is None:
            self.__command_dispatcher = Handler(
                func=self.__dispatch_commands,
                update_type="updateNewMessage",
                filter=None,
                position=position,
                inner_object=True,
                timeout=None,
                is_from_plugin=False,
            )
            self._handlers.setdefault("updateNewMessage", []).append(
                self.__command_dispatcher
            )
        elif position is not None and (
            self.__command_dispatcher.position is None
            or position < self.__command_dispatcher.position
        ):
            self.__command_dispatcher.position = position

    @staticmethod
    async def __dispatch_commands(client: "pytdbot.Client", message):
        # staticmethod: Handler.__call__ invokes func(client, update)
        text = message.text
        if not text:
            return

        handlers = client._current_command_handlers.get(text)
        if handlers is None and client._current_prefix_handlers:
            for prefix, handler in client._current_prefix_handlers:
                if text.startswith(prefix):
                    handlers = (handler,)
                    break

        if handlers is None:
            return

        await client.__run_handlers(handlers, message, message, "Command handler")

    async def invoke(
        self,
        request: dict,
    ) -> types.TlObject:
        r"""Invoke a new TDLib request

        Example:
            .. code-block:: python

                from pytdbot import Client

                async with Client(...) as client:
                    res = await client.invoke({"@type": "getOption", "name": "version"})
                    if not isinstance(res, types.Error):
                        print(res)

        Parameters:
            request (``dict``):
                The request to be sent

        Returns:
            :class:`~pytdbot.types.Result`
        """

        # TL objects inside the request are converted while it is being encoded
        request = dict(request) if type(request) is dict else obj_to_dict(request)
        request_method = request["@type"].lower()
        is_debug = self.logger.isEnabledFor(DEBUG)
        is_chat_attempted_load = request_method == "getchat"
        is_message_attempted_load = request_method in self.get_message_methods

        while True:
            if self.__closed_event is not None and self.__closed_event.is_set():
                raise RuntimeError("Client is closed")
            request_id = f"{self.__request_id_prefix}{next(self.__request_ids):x}"
            request["@extra"] = {"id": request_id}
            if is_debug:
                self.logger.debug("Sending: %s", dumps(obj_to_dict(request), indent=4))

            future = asyncio.get_running_loop().create_future()
            self._results[request_id] = future
            try:
                await self.__send(request)
                result = await future
            finally:
                self._results.pop(request_id, None)
                if not future.done():
                    future.cancel()

            if not isinstance(result, types.Error):
                break

            error_code = result.code
            error_message = result.message

            if error_message.startswith(
                "Failed to parse JSON object as TDLib request:"
            ):
                raise ValueError(error_message)

            if error_code != 400:
                break

            chat_id = request.get("chat_id")
            message_id = request.get("message_id")

            if not is_message_attempted_load and (
                error_message == "Message not found" and (chat_id and message_id)
            ):
                is_message_attempted_load = True

                self.logger.debug(f"Attempt to load message {message_id} in {chat_id}")

                message = await self.getMessage(chat_id=chat_id, message_id=message_id)
                if message:
                    self.logger.debug(f"Message {message_id} in {chat_id} is loaded")
                    continue
                else:
                    self.logger.debug(
                        f"Failed to load message {message_id} in {chat_id}"
                    )

            if not is_chat_attempted_load and (
                error_message == "Chat not found" and chat_id
            ):
                is_chat_attempted_load = True

                self.logger.debug(f"Attempt to load chat {chat_id}")

                chat = await self.getChat(chat_id=chat_id)
                if not isinstance(chat, types.Error):
                    self.logger.debug(f"Chat {chat_id} is loaded")

                    reply_to_message_id = (
                        obj_to_dict(request.get("reply_to")) or {}
                    ).get("message_id", 0)

                    # if the request is a reply to another message
                    # load the replied message to avoid "Message not found"
                    if reply_to_message_id > 0:
                        await self.getMessage(
                            chat_id=chat_id, message_id=reply_to_message_id
                        )

                    continue
                else:
                    self.logger.error(f"Couldn't load chat {chat_id}")

            break

        return result

    async def parseTextEntities(
        self,
        *,
        text: str | None = "",
        parse_mode: types.TextParseModeMarkdown | types.TextParseModeHTML | None = None,
    ) -> types.Error | types.FormattedText:
        """Parse text entities using TDLib."""
        manager = self.client_manager
        if (
            manager is not None
            and manager.is_running
            and self.is_running
            and not self.is_nats
            and not self.__is_closing
            and type(text) is str
            and len(text) <= _MAX_SYNC_PARSE_LENGTH
            and not self.logger.isEnabledFor(DEBUG)
        ):
            request = obj_to_dict(
                {"@type": "parseTextEntities", "text": text, "parse_mode": parse_mode}
            )
            if result := manager._execute(request):
                parsed = dict_to_obj(result, self)
                if isinstance(parsed, types.Error) and parsed.message.startswith(
                    "Failed to parse JSON object as TDLib request:"
                ):
                    raise ValueError(parsed.message)
                return parsed
        return await super().parseTextEntities(text=text, parse_mode=parse_mode)

    async def call_method(self, method: str, **kwargs) -> types.TlObject:
        r"""Call a method. with keyword arguments (``kwargs``) support

        Example:
            .. code-block:: python

                from pytdbot import Client

                async with Client(...) as client:
                    res = await client.call_method("getOption", name="version"})
                    if not isinstance(res, types.Error):
                        print(res)

        Parameters:
            method (``str``):
                TDLib method name

        Returns:
            Any :class:`~pytdbot.types.TlObject`
        """

        kwargs["@type"] = method

        return await self.invoke(kwargs)

    async def run(self) -> None:
        r"""Start the client and block until the client is stopped

        Example:
            .. code-block:: python

                import asyncio
                from pytdbot import Client

                client = Client(...)

                @client.on_updateNewMessage()
                async def new_message(c,update):
                    await update.reply_text('Hello!')

                asyncio.run(client.run())
        """

        await self.start()

        self._register_signal_handlers()

        await self.idle()

    async def idle(self):
        r"""Idle and wait until the client is stopped"""

        if not self.__idle_event:
            self.__idle_event = asyncio.Event()

        await self.__idle_event.wait()

    async def stop(self) -> bool:
        r"""Stop the client

        Raises:
            `RuntimeError`:
                If the instance is already stopped

        Returns:
            :py:class:`bool`: ``True`` on success
        """

        if (
            self.is_running is False
            and self.authorization_state == "authorizationStateClosed"
        ):
            raise RuntimeError("Instance is not running")

        if self.__stop_task is None or self.__stop_task.done():
            self.__is_closing = True
            self.__stop_task = asyncio.create_task(self.__stop())
        return await asyncio.shield(self.__stop_task)

    async def __stop(self) -> bool:
        self.logger.info("Waiting for TDLib to close...")
        if self.__closed_event is None:
            self.__closed_event = asyncio.Event()
        if self.__idle_event is None:
            self.__idle_event = asyncio.Event()
        if self.authorization_state == "authorizationStateClosed":
            self.__closed_event.set()
        try:
            if not self.is_nats and self.authorization_state not in {
                "authorizationStateClosing",
                "authorizationStateClosed",
            }:
                try:
                    await self.close()
                except asyncio.CancelledError:
                    if not self.__closed_event.is_set():
                        raise

            if self.is_nats:
                # TDLib Server does not allow workers to close its client.
                for state in (
                    types.AuthorizationStateClosing(),
                    types.AuthorizationStateClosed(),
                ):
                    await self.process_update(
                        obj_to_dict(
                            types.UpdateAuthorizationState(authorization_state=state)
                        )
                    )

            await self.__closed_event.wait()
        finally:
            try:
                if self.is_nats and self.__nc is not None:
                    await self.__nc.close()
            finally:
                await self.__stop_client()
                if self.__owns_client_manager:
                    manager = self.client_manager
                    if not manager._is_closing:
                        await manager.close()
                    self.client_manager = None
                    self.client_id = None
                    self.__owns_client_manager = False
                self.__idle_event.set()
                if self.__wait_login:
                    self.__wait_login.set()
        self.logger.info("Instance closed")
        return True

    def _cancel_pending_requests(self) -> None:
        for task in self.__nats_requests:
            task.cancel()
        self.__nats_requests.clear()
        for results in (self._results, self.__message_results):
            for future in results.values():
                future.cancel()
            results.clear()
        self.__pending_message_responses.clear()

    def _on_receiver_stopped(self) -> None:
        self._cancel_pending_requests()
        if self.__closed_event is not None:
            self.__closed_event.set()

    async def _wait_for_message_send(
        self,
        chat_id: int,
        send: Awaitable[types.Message | types.Messages | types.Error],
    ) -> types.Message | types.Messages | types.Error:
        responses = self.__pending_message_responses.get(chat_id)
        if responses is None:
            responses = self.__pending_message_responses[chat_id] = (
                _PendingMessageResponses()
            )
        responses.count += 1
        registered = []
        waiter = None
        try:
            try:
                result = await send
                if isinstance(result, types.Error):
                    return result

                messages = (
                    result.messages if isinstance(result, types.Messages) else (result,)
                )
                if not any(
                    isinstance(message.sending_state, types.MessageSendingStatePending)
                    for message in messages
                ):
                    return result
                if self.__closed_event is not None and self.__closed_event.is_set():
                    raise RuntimeError("Client is closed")

                waiter = (
                    MediaAlbumFuture(types.Messages(total_count=len(messages)))
                    if isinstance(result, types.Messages)
                    else asyncio.get_running_loop().create_future()
                )
                for message in messages:
                    if not isinstance(
                        message.sending_state, types.MessageSendingStatePending
                    ):
                        waiter.set_result(message)
                        continue
                    key = (message.chat_id, message.id)
                    if key in responses.completed:
                        waiter.set_result(responses.completed.pop(key))
                    elif responses.overflowed:
                        raise RuntimeError("Too many early TDLib send completions")
                    else:
                        self.__message_results[key] = waiter
                        registered.append(key)
            finally:
                responses.count -= 1
                if (
                    not responses.count
                    and self.__pending_message_responses.get(chat_id) is responses
                ):
                    del self.__pending_message_responses[chat_id]
            return await waiter
        finally:
            for key in registered:
                if self.__message_results.get(key) is waiter:
                    del self.__message_results[key]
            if waiter is not None and not waiter.done():
                waiter.cancel()

    async def __send(self, request: dict) -> None:
        if self.is_nats:
            task = asyncio.current_task()
            if task is not None:
                self.__nats_requests.add(task)
            try:
                reply = await self.__nc.request(
                    self.__requests_subject,
                    encode_request(request),
                    timeout=None,
                )
                # Errors are raised to the caller of this request
                self._receive_update(json_loads(reply.data))
            finally:
                if task is not None:
                    self.__nats_requests.discard(task)
        else:
            self.client_manager.send(self.client_id, request)

    def _check_nats(self):
        assert self.is_nats, "This method is only available for TDLib Server"

    def _check_init_args(self):
        if self.user_bot:
            return

        if not self.is_nats:
            if not isinstance(self.__api_id, int):
                raise TypeError("api_id must be an int")
            if not isinstance(self.__api_hash, str):
                raise TypeError("api_hash must be a str")
            if not isinstance(self.__database_encryption_key, (str, bytes)):
                raise TypeError("database_encryption_key must be str or bytes")
            if not isinstance(self.files_directory, str):
                raise TypeError("files_directory must be a str")
            if not isinstance(self.td_verbosity, int):
                raise TypeError("td_verbosity must be an int")

        if self.__token and not self.my_id:
            raise ValueError("Invalid bot token")

        if isinstance(self.workers, int) and self.workers < 1:
            raise ValueError("workers must be greater than 0")

    def _update_handlers(self):
        self._current_handlers = {
            k: tuple(sorted(v, key=lambda x: (x.position is None, x.position)))
            for k, v in self._handlers.items()
        }
        self._current_command_handlers = {
            command: tuple(
                sorted(handlers, key=lambda x: (x.position is None, x.position))
            )
            for command, handlers in self._command_handlers.items()
        }
        self._current_prefix_handlers = tuple(self._prefix_handlers)

    def _load_plugins(self, reload_plugins: bool = False):
        count = 0
        handlers = 0
        plugin_paths = sorted(Path(self.plugins.folder).rglob("*.py"))

        if self.plugins.include:
            plugin_paths = [
                path
                for path in plugin_paths
                if ".".join((*path.parent.parts, path.stem)) in self.plugins.include
            ]
        elif self.plugins.exclude:
            plugin_paths = [
                path
                for path in plugin_paths
                if ".".join((*path.parent.parts, path.stem)) not in self.plugins.exclude
            ]

        for path in plugin_paths:
            module_path = ".".join((*path.parent.parts, path.stem))

            try:
                module = import_module(module_path)
                if reload_plugins:
                    reload_module(module)
            except Exception:
                self.logger.exception(f"Failed to import plugin {module_path}")
                continue

            plugin_handlers_count = 0
            handlers_to_load = []
            handlers_to_load += [
                obj._handler
                for obj in vars(module).values()
                if hasattr(obj, "_handler")
                and isinstance(obj._handler, Handler)
                and obj._handler not in handlers_to_load
            ]

            for handler in handlers_to_load:
                if iscoroutinefunction(handler.func):
                    if handler.commands:
                        self.add_command(
                            handler.func,
                            *handler.commands,
                            filters=handler.filter,
                            position=handler.position,
                            timeout=handler.timeout,
                            prefix=handler.prefix,
                            is_from_plugin=True,
                        )
                    else:
                        self.add_handler(
                            update_type=handler.update_type,
                            func=handler.func,
                            filters=handler.filter,
                            position=handler.position,
                            inner_object=handler.inner_object,
                            timeout=handler.timeout,
                            is_from_plugin=True,
                        )
                    handlers += 1
                    plugin_handlers_count += 1

                    self.logger.debug(
                        f"Handler {handler.func} added from {module_path}"
                    )
                else:
                    self.logger.warning(
                        f"Handler {handler.func} is not an async function from module {module_path}"
                    )
            count += 1

            self.logger.debug(
                f"Plugin {module_path} is fully imported with {plugin_handlers_count} handlers"
            )

        self.logger.info(f"From {count} plugins got {handlers} handlers")

    def is_coro_filter(self, func: Callable) -> bool:
        if func in self.__cache["is_coro_filter"]:
            return self.__cache["is_coro_filter"][func]
        else:
            is_coro = iscoroutinefunction(func)
            self.__cache["is_coro_filter"][func] = is_coro
            return is_coro

    async def process_update(self, update: dict) -> None:
        update_obj = self.__dispatch_update(update)
        if update_obj is not None:
            await self._handle_update(update_obj)

    def _receive_update(self, update: dict) -> None:
        """Process an update without waiting for its handlers"""

        if type(self).process_update is not Client.process_update:
            # A subclass wants to see every update
            self.__create_task(self.process_update(update))
            return

        update_obj = self.__dispatch_update(update)
        if update_obj is not None:
            self.__create_task(self._handle_update(update_obj))

    def __create_task(self, coro) -> None:
        # The event loop keeps only weak references to its tasks
        task = self.loop.create_task(coro)
        self.__tasks.add(task)
        task.add_done_callback(self.__tasks.discard)

    def __dispatch_update(self, update: dict) -> types.TlObject | None:
        """Resolve request results, run internal handlers and queue the update

        Returns the update if there is no queue and the caller has to handle it
        """

        if not update:
            self.logger.warning("Received None update")
            return None

        is_debug = self.logger.isEnabledFor(DEBUG)

        if isinstance(extra := update.get("@extra"), dict) and extra:
            result_id = extra.get("id")

            if is_debug:
                self.logger.debug(
                    f"Received result for {result_id}: {obj_to_json(update, indent=4)}"
                )

            if isinstance(result_id, str) and (
                result := self._results.pop(result_id, None)
            ):
                if not result.done():
                    try:
                        decoded = dict_to_obj(update, self)
                    except Exception as exc:
                        result.set_exception(exc)
                    else:
                        result.set_result(decoded)

            elif update["@type"] == "error" and "option" in extra:
                self.logger.error(f"{extra['option']}: {update['message']}")

            return None

        if is_debug:
            self.logger.debug(f"Received: {obj_to_json(update, indent=4)}")

        update_type = update.get("@type")
        update_obj = None

        handler = self.__local_handlers.get(update_type)
        if handler is not None and (
            update_type != "updateUser" or self.__is_own_user(update.get("user"))
        ):
            update_obj = dict_to_obj(update, self)
            coro = handler(update_obj)
            if coro is not None:
                self.__create_task(coro)

        has_handlers = update_type in self._current_handlers

        if not self.__is_queue_worker:
            if not has_handlers:
                return None
            return dict_to_obj(update, self) if update_obj is None else update_obj

        # Updates that nobody handles must not take the place of those that
        # somebody does. One is queued only when nothing else is waiting, so a
        # handler which is registered before it is dispatched still gets it.
        if not has_handlers and not self.queue.empty():
            return None

        if self.queue.full():
            if not self.__update_queue_full:
                self.logger.warning(
                    "Update queue full. Dropping updates for user handlers."
                )
                self.__update_queue_full = True
            return None

        self.queue.put_nowait(
            dict_to_obj(update, self) if update_obj is None else update_obj
        )
        return None

    def __is_own_user(self, user: dict | None) -> bool:
        return bool(
            self.is_authenticated and self.me and user and user.get("id") == self.me.id
        )

    def get_inner_object(self, update: types.TlObject):
        if isinstance(update, types.UpdateNewMessage):
            return update.message
        return update

    async def __run_handlers(self, handlers, update, inner_object, name: str) -> None:
        for handler in handlers:
            try:
                handler_value = inner_object if handler.inner_object else update

                if handler.filter is not None:
                    filter_function = handler.filter.func
                    if self.is_coro_filter(filter_function):
                        if not await filter_function(self, handler_value):
                            continue
                    elif not filter_function(self, handler_value):
                        continue

                timeout = handler.timeout or self.default_handlers_timeout
                if timeout is None or handler is self.__command_dispatcher:
                    # Commands have their own timeouts
                    await handler.func(self, handler_value)
                else:
                    try:
                        await asyncio.wait_for(
                            self.__call_handler(handler, handler_value, name),
                            timeout=timeout,
                        )
                    except asyncio.TimeoutError:
                        self.logger.warning(
                            f"{name} {handler} timed out after {timeout} seconds"
                        )
            except StopHandlers:
                raise
            except asyncio.CancelledError:
                if self.__is_closing or self.__is_task_cancelled():
                    raise
                # Something the handler was waiting for is cancelled, not the
                # handler itself. Without this the worker would silently exit.
                self.logger.exception(f"{name} {handler} awaited a cancelled task")
            except Exception:
                self.logger.exception(f"Exception in {name} {handler}")

    async def __call_handler(self, handler, handler_value, name: str) -> None:
        try:
            await handler.func(self, handler_value)
        except asyncio.TimeoutError:
            # Raised by the handler itself, its own timeout did not expire
            self.logger.exception(f"Exception in {name} {handler}")

    def __is_task_cancelled(self) -> bool:
        task = asyncio.current_task()
        if sys.version_info >= (3, 11):
            return task is None or task.cancelling() > 0
        # Python 3.10 cannot tell the difference, but workers are canceled only
        # when the client is closing
        return task not in (self._workers_tasks or ())

    async def _handle_update(self, update):
        update_type = update.getType()
        if update_type not in self._current_handlers:
            return

        if (
            not self.user_bot
            and isinstance(update, types.UpdateNewMessage)
            and update.message.is_outgoing
            and not isinstance(
                update.message.content, self.allow_outgoing_message_types
            )
        ):
            return

        inner_object = self.get_inner_object(update)
        try:
            if initializers := self._current_handlers["initializer"]:
                await self.__run_handlers(
                    initializers, update, inner_object, "Initializer"
                )
            await self.__run_handlers(
                self._current_handlers[update_type], update, inner_object, "Handler"
            )
        except StopHandlers:
            pass
        finally:
            if finalizers := self._current_handlers["finalizer"]:
                try:
                    await self.__run_handlers(
                        finalizers, update, inner_object, "Finalizer"
                    )
                except StopHandlers:
                    pass

    async def _queue_update_worker(self):
        while self.is_running:
            update = await self.queue.get()
            try:
                await self._handle_update(update)
            except Exception:
                self.logger.exception("Got worker exception")
            finally:
                self.queue.task_done()
                if self.queue.empty():
                    self.__update_queue_full = False

    async def set_td_parameters(self):
        r"""Make a call to :meth:`~pytdbot.Client.setTdlibParameters` with the current client init parameters

        Raises:
            `AuthorizationError`
        """

        if self.is_nats:
            return

        if isinstance(self.__database_encryption_key, str):
            self.__database_encryption_key = self.__database_encryption_key.encode(
                "utf-8"
            )

        res = await self.setTdlibParameters(
            use_test_dc=self.use_test_dc,
            api_id=self.__api_id,
            api_hash=self.__api_hash,
            system_language_code=self.system_language_code,
            device_model=f"{python_implementation()} {python_version()}",
            use_file_database=self.use_file_database,
            use_chat_info_database=self.use_chat_info_database,
            use_message_database=self.use_message_database,
            use_secret_chats=False,
            system_version=None,
            files_directory=self.files_directory,
            database_encryption_key=self.__database_encryption_key,
            database_directory=join_path(self.files_directory, "database"),
            application_version=f"Pytdbot {pytdbot.__version__}",
        )
        if isinstance(res, types.Error):
            await self.__fail_login(res.message)

    async def __fail_login(self, message: str) -> None:
        error = AuthorizationError(message)
        if self.__wait_login is not None and not self.__wait_login.is_set():
            # start() is waiting for the login and raises the error to the caller
            self.logger.error(f"Login failed: {message}")
            self.__login_error = error
            await self.stop()
        else:
            await self.stop()
            raise error

    async def _set_options(self):
        if not isinstance(self.td_options, dict):
            return

        for k, v in self.td_options.items():
            v_type = type(v)

            if v_type is str:
                data = {"@type": "optionValueString", "value": v}
            elif v_type is int:
                data = {"@type": "optionValueInteger", "value": v}
            elif v_type is bool:
                data = {"@type": "optionValueBoolean", "value": v}
            else:
                raise ValueError(f"Option {k} has unsupported type {v_type}")

            self.loop.create_task(
                self.__send(
                    {
                        "@type": "setOption",
                        "name": k,
                        "value": data,
                        "@extra": {"option": k, "value": v, "id": ""},
                    }
                )
            )
            self.logger.debug(f"Option {k} sent with value {v}")

    async def __handle_authorization_state(
        self, update: types.UpdateAuthorizationState
    ):
        self.__authorization_state = update.authorization_state.getType()
        if self.__is_closing and self.authorization_state not in {
            "authorizationStateClosing",
            "authorizationStateClosed",
        }:
            return

        self.logger.info(
            f"Authorization state changed to {self.authorization_state.removeprefix('authorizationState')}"
        )

        if self.authorization_state == "authorizationStateWaitTdlibParameters":
            await self._set_options()
            await self.set_td_parameters()
        elif self.authorization_state == "authorizationStateWaitPhoneNumber":
            self._print_welcome()
            await self.__handle_authorization_state_wait_phone_number()
        elif self.authorization_state == "authorizationStateReady":
            self.is_authenticated = True
            self.__idle_event.clear()

            self.me = await self.getMe()
            if self.__wait_login:
                self.__wait_login.set()

            if isinstance(self.me, types.Error):
                self.logger.error(f"Get me error: {self.me.message}")
            else:
                self.logger.info(
                    f"Logged in as {self.me.first_name} "
                    f"{str(self.me.id) if not self.me.usernames else '@' + self.me.usernames.editable_username}"
                )

        if self.authorization_state == "authorizationStateClosing":
            self.__is_closing = True
        elif self.authorization_state == "authorizationStateClosed":
            self._cancel_pending_requests()
            if self.__closed_event is not None:
                self.__closed_event.set()
            if self.__stop_task is None:
                await self.stop()

    async def __handle_connection_state(self, update: types.UpdateConnectionState):
        self.connection_state: str = update.state.getType()
        self.logger.info(
            f"Connection state changed to {self.connection_state.removeprefix('connectionState')}"
        )

    def __handle_update_message_succeeded(
        self, update: types.UpdateMessageSendSucceeded
    ):
        self.__resolve_message_send(
            update.message.chat_id, update.old_message_id, update.message
        )

    async def __handle_update_message_failed(
        self, update: types.UpdateMessageSendFailed
    ):
        self.__resolve_message_send(
            update.message.chat_id,
            update.old_message_id,
            update.message if update.message.media_album_id else update.error,
        )
        try:
            await self.deleteMessages(
                chat_id=update.message.chat_id, message_ids=[update.message.id]
            )
        except Exception:
            self.logger.exception("Failed to delete message after send failure")

    def __resolve_message_send(
        self, chat_id: int, message_id: int, result: types.Message | types.Error
    ) -> None:
        key = (chat_id, message_id)
        if (waiter := self.__message_results.pop(key, None)) is not None:
            if not waiter.done():
                waiter.set_result(result)
            return

        # A completion can arrive before sendMessage returns its temporary ID.
        # Chat ID 0 covers callback replies where the chat is not known yet.
        for pending_chat_id in (chat_id, 0):
            if (
                responses := self.__pending_message_responses.get(pending_chat_id)
            ) is not None:
                if len(responses.completed) < _MAX_EARLY_SEND_RESULTS:
                    responses.completed[key] = result
                else:
                    responses.overflowed = True

    async def __handle_update_option(self, update: types.UpdateOption):
        if isinstance(update.value, types.OptionValueBoolean):
            self.options[update.name] = bool(update.value.value)
        elif isinstance(update.value, types.OptionValueEmpty):
            self.options[update.name] = None
        elif isinstance(update.value, types.OptionValueInteger):
            self.options[update.name] = int(update.value.value)
        else:
            self.options[update.name] = update.value.value

        if update.name == "my_id":
            self.my_id = str(update.value.value)

        if self.is_authenticated:
            self.logger.info(
                f"Option {update.name} changed to {self.options[update.name]}"
            )

    async def __nc_error_handler(self, e):
        self.logger.error(f"NATS connection error: {e}")

    async def __nc_reconnect_handler(self):
        self.logger.info("Reconnected to NATS server")

    async def __nc_disconnect_handler(self):
        self.logger.info("Disconnected from NATS server")

    async def __nc_closed_handler(self):
        self.logger.info("Closed connection to NATS server")

    async def __start_nats(self):
        if not nats:
            raise ImportError(
                f"nats-py is not installed, please install it with `{sys.executable} -m pip install --upgrade nats-py`"
            )

        self.__nc = await nats.connect(
            self.__nats_url,
            name=f"Pytdbot instance {self._nats_instance_id}",
            error_cb=self.__nc_error_handler,
            reconnected_cb=self.__nc_reconnect_handler,
            closed_cb=self.__nc_closed_handler,
            disconnected_cb=self.__nc_disconnect_handler,
            max_reconnect_attempts=-1,
        )

        if self.__nc.is_connected:
            self.logger.info("Connected to TDLib server via NATS")
        else:
            raise AuthorizationError("Failed to connect to TDLib server via NATS")

        self.is_running = True

        if not self.no_updates:
            await self.__nc.subscribe(
                self.__updates_subject,
                queue="updates",
                cb=self.__on_update,
            )

        await self.__nc.subscribe(self.__broadcast_subject, cb=self.__on_update)

        await self._set_options()

        res = await self.getCurrentState()
        for update in res.updates:
            # when using obj_to_dict the key "@client_id" won't exists
            # since it's not part of the object
            await self.process_update(obj_to_dict(update))

    async def __on_update(self, update):
        try:
            self._receive_update(json_loads(update.data))
        except Exception:
            self.logger.exception("Failed to process an update from TDLib Server")

    async def __handle_update_user(self, update: types.UpdateUser):
        if self.is_authenticated and self.me and update.user.id == self.me.id:
            self.logger.info(
                f"Updating {self.me.first_name} "
                f"({str(self.me.id) if not self.me.usernames else '@' + self.me.usernames.editable_username}) info"
            )

            try:
                for change in deepdiff(self.me, update.user):
                    self.logger.info(change)
            except Exception:
                self.logger.exception("deepdiff failed")
            self.me = update.user

    async def __handle_authorization_state_wait_phone_number(self):
        if (
            self.is_nats
            or self.authorization_state != "authorizationStateWaitPhoneNumber"
            or not self.__token
        ):
            return

        res = await self.checkAuthenticationBotToken(token=self.__token)

        if isinstance(res, types.Error):
            await self.__fail_login(res.message)

    async def __stop_client(self) -> None:
        self.is_authenticated = False
        self.is_running = False
        self._cancel_pending_requests()

        if self.__is_queue_worker:
            self.__is_queue_worker = False
            for worker_task in self._workers_tasks:
                worker_task.cancel()
            await asyncio.gather(*self._workers_tasks, return_exceptions=True)
            while not self.queue.empty():
                self.queue.get_nowait()
                self.queue.task_done()
            self.__update_queue_full = False

    def _register_signal_handlers(self):
        def _handle_signal():
            self.loop.create_task(self.stop())
            for sig in (
                signal.SIGINT,
                signal.SIGTERM,
                signal.SIGABRT,
                signal.SIGSEGV,
            ):
                self.loop.remove_signal_handler(sig)

        if current_thread() is main_thread():
            try:
                for sig in (
                    signal.SIGINT,
                    signal.SIGTERM,
                    signal.SIGABRT,
                    signal.SIGSEGV,
                ):
                    self.loop.add_signal_handler(sig, _handle_signal)
            except NotImplementedError:  # Windows dosen't support add_signal_handler
                pass

    def _print_welcome(self):
        print(f"Welcome to Pytdbot (v{pytdbot.__version__}). {pytdbot.__copyright__}")
        print(
            f"Pytdbot is free software and comes with ABSOLUTELY NO WARRANTY. Licensed under the terms of {pytdbot.__license__}.\n\n"
        )

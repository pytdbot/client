from __future__ import annotations

from typing import Literal

import pytdbot

from .chatActions import ChatActions
from .instance_dict import cached_property


class MessageBoundMethods:
    def __init__(self):
        self._client: pytdbot.Client

    @cached_property
    def from_id(self) -> int | None:
        r"""Message Sender ID"""

        if isinstance(self.sender_id, pytdbot.types.MessageSenderChat):
            return self.sender_id.chat_id
        elif isinstance(self.sender_id, pytdbot.types.MessageSenderUser):
            return self.sender_id.user_id

    @cached_property
    def reply_to_message_id(self) -> int:
        r"""Replied message ID"""

        if isinstance(self.reply_to, pytdbot.types.MessageReplyToMessage):
            return self.reply_to.message_id

    @cached_property
    def text(self) -> str:
        r"""Text of the message"""

        if isinstance(self.content, pytdbot.types.MessageText):
            return self.content.text.text

        return ""

    @cached_property
    def entities(self) -> list[pytdbot.types.TextEntity] | None:
        r"""Entities of the message"""

        if isinstance(self.content, pytdbot.types.MessageText):
            return self.content.text.entities

    @cached_property
    def caption(self) -> str | None:
        r"""Caption of the received media"""

        if isinstance(
            self.content,
            (
                pytdbot.types.MessagePhoto,
                pytdbot.types.MessageVideo,
                pytdbot.types.MessageAnimation,
                pytdbot.types.MessageAudio,
                pytdbot.types.MessageDocument,
                pytdbot.types.MessageVoiceNote,
                pytdbot.types.MessageWidget,
            ),
        ):
            return self.content.caption.text

    @cached_property
    def caption_entities(self) -> list[pytdbot.types.TextEntity] | None:
        r"""Caption entities of the received media"""

        if isinstance(
            self.content,
            (
                pytdbot.types.MessagePhoto,
                pytdbot.types.MessageVideo,
                pytdbot.types.MessageAnimation,
                pytdbot.types.MessageAudio,
                pytdbot.types.MessageDocument,
                pytdbot.types.MessageVoiceNote,
                pytdbot.types.MessageWidget,
            ),
        ):
            return self.content.caption.entities

    @cached_property
    def widget(self) -> pytdbot.types.MessageWidget | None:
        r"""Widget content of the message"""

        if isinstance(self.content, pytdbot.types.MessageWidget):
            return self.content

    def _get_rich_media(self, block):
        if isinstance(block, pytdbot.types.PageBlockPhoto):
            return block.photo

        if isinstance(block, pytdbot.types.PageBlockVideo):
            return block.video

        if isinstance(block, pytdbot.types.PageBlockAudio):
            return block.audio

        if isinstance(block, pytdbot.types.PageBlockVoiceNote):
            return block.voice_note

        if isinstance(block, pytdbot.types.PageBlockAnimation):
            return block.animation

        if isinstance(block, pytdbot.types.PageBlockDocument):
            return block.document

        if isinstance(
            block,
            (pytdbot.types.PageBlockCollage, pytdbot.types.PageBlockSlideshow),
        ):
            media = []
            for child in block.blocks:
                if m := self._get_rich_media(child):
                    if isinstance(m, list):
                        media.extend(m)
                    else:
                        media.append(m)
            return media

        return None

    @cached_property
    def rich_media(
        self,
    ) -> (
        list[
            pytdbot.types.Photo
            | pytdbot.types.Video
            | pytdbot.types.Audio
            | pytdbot.types.VoiceNote
            | pytdbot.types.Animation
        ]
        | None
    ):
        """Returns all media attachments available in the Rich message"""

        if not isinstance(self.content, pytdbot.types.MessageRichMessage):
            return None

        media = []

        for block in self.content.message.blocks:
            item = self._get_rich_media(block)

            if isinstance(item, list):
                media.extend(item)
            elif item is not None:
                media.append(item)

        return media or None

    @cached_property
    def remote_file_id(self) -> str | None:
        r"""Remote file id"""

        file_id = None
        if isinstance(self.content, pytdbot.types.MessagePhoto):
            file_id = self.content.photo.sizes[-1].photo.remote.id
        elif isinstance(self.content, pytdbot.types.MessageVideo):
            file_id = self.content.video.video.remote.id
        elif isinstance(self.content, pytdbot.types.MessageSticker):
            file_id = self.content.sticker.sticker.remote.id
        elif isinstance(self.content, pytdbot.types.MessageAnimation):
            file_id = self.content.animation.animation.remote.id
        elif isinstance(self.content, pytdbot.types.MessageAudio):
            file_id = self.content.audio.audio.remote.id
        elif isinstance(self.content, pytdbot.types.MessageDocument):
            file_id = self.content.document.document.remote.id
        elif isinstance(self.content, pytdbot.types.MessageVoiceNote):
            file_id = self.content.voice_note.voice.remote.id
        elif isinstance(self.content, pytdbot.types.MessageVideoNote):
            file_id = self.content.video_note.video.remote.id

        return file_id

    @cached_property
    def remote_unique_file_id(self) -> str | None:
        r"""Remote unique file id"""

        unique_file_id = None
        if isinstance(self.content, pytdbot.types.MessagePhoto):
            unique_file_id = self.content.photo.sizes[-1].photo.remote.unique_id
        elif isinstance(self.content, pytdbot.types.MessageVideo):
            unique_file_id = self.content.video.video.remote.unique_id
        elif isinstance(self.content, pytdbot.types.MessageSticker):
            unique_file_id = self.content.sticker.sticker.remote.unique_id
        elif isinstance(self.content, pytdbot.types.MessageAnimation):
            unique_file_id = self.content.animation.animation.remote.unique_id
        elif isinstance(self.content, pytdbot.types.MessageAudio):
            unique_file_id = self.content.audio.audio.remote.unique_id
        elif isinstance(self.content, pytdbot.types.MessageDocument):
            unique_file_id = self.content.document.document.remote.unique_id
        elif isinstance(self.content, pytdbot.types.MessageVoiceNote):
            unique_file_id = self.content.voice_note.voice.remote.unique_id
        elif isinstance(self.content, pytdbot.types.MessageVideoNote):
            unique_file_id = self.content.video_note.video.remote.unique_id

        return unique_file_id

    @cached_property
    def remote_file_size(self) -> int:
        r"""Remote file size in bytes; 0 if unknown"""

        file_size = 0
        if isinstance(self.content, pytdbot.types.MessagePhoto):
            file_size = self.content.photo.sizes[-1].photo.remote.uploaded_size
        elif isinstance(self.content, pytdbot.types.MessageVideo):
            file_size = self.content.video.video.remote.uploaded_size
        elif isinstance(self.content, pytdbot.types.MessageSticker):
            file_size = self.content.sticker.sticker.remote.uploaded_size
        elif isinstance(self.content, pytdbot.types.MessageAnimation):
            file_size = self.content.animation.animation.remote.uploaded_size
        elif isinstance(self.content, pytdbot.types.MessageAudio):
            file_size = self.content.audio.audio.remote.uploaded_size
        elif isinstance(self.content, pytdbot.types.MessageDocument):
            file_size = self.content.document.document.remote.uploaded_size
        elif isinstance(self.content, pytdbot.types.MessageVoiceNote):
            file_size = self.content.voice_note.voice.remote.uploaded_size
        elif isinstance(self.content, pytdbot.types.MessageVideoNote):
            file_size = self.content.video_note.video.remote.uploaded_size

        return file_size

    @cached_property
    def remote_duration(self) -> int:
        r"""Remote media file duration in seconds as defined by the sender; 0 if unknown"""

        duration = 0
        if isinstance(self.content, pytdbot.types.MessageVideo):
            duration = self.content.video.duration
        elif isinstance(self.content, pytdbot.types.MessageAnimation):
            duration = self.content.animation.duration
        elif isinstance(self.content, pytdbot.types.MessageAudio):
            duration = self.content.audio.duration
        elif isinstance(self.content, pytdbot.types.MessageVoiceNote):
            duration = self.content.voice_note.duration
        elif isinstance(self.content, pytdbot.types.MessageVideoNote):
            duration = self.content.video_note.duration

        return duration

    async def mention(self, parse_mode: str = "html") -> str | None:
        r"""Get the text_mention of the message sender

        Parameters:
            parse_mode (``str``, *optional*):
                The parse mode of the mention. Default is ``html``
        """

        chat = await self._client.getChat(chat_id=self.from_id)
        if chat:
            return pytdbot.utils.mention(
                chat.title,
                self.from_id,
                html=True if parse_mode.lower() == "html" else False,
            )

    async def getMessageProperties(
        self,
    ) -> pytdbot.types.Error | pytdbot.types.MessageProperties:
        r"""Get the message properties"""

        return await self._client.getMessageProperties(
            chat_id=self.chat_id,
            message_id=self.id,
        )

    async def getMessageLink(
        self,
        media_timestamp: int = 0,
        for_album: bool = False,
        in_message_thread: bool = False,
    ) -> pytdbot.types.Error | pytdbot.types.MessageLink:
        r"""Get message link

        Parameters:
            media_timestamp (:class:`int`):
                If not 0, timestamp from which the video/audio/video note/voice note/story playing must start, in seconds\. The media can be in the message content or in its link preview

            for_album (:class:`bool`):
                Pass true to create a link for the whole media album

            in_message_thread (:class:`bool`):
                Pass true to create a link to the message as a channel post comment, in a message thread, or a forum topic
        """

        return await self._client.getMessageLink(
            chat_id=self.chat_id,
            message_id=self.id,
            media_timestamp=media_timestamp,
            for_album=for_album,
            in_message_thread=in_message_thread,
        )

    async def getRepliedMessage(
        self,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Get the replied message"""

        return await self._client.getRepliedMessage(
            chat_id=self.chat_id,
            message_id=self.id,
        )

    async def getChat(
        self,
    ) -> pytdbot.types.Error | pytdbot.types.Chat:
        r"""Get chat info"""

        return await self._client.getChat(chat_id=self.chat_id)

    async def getChatMember(
        self,
    ) -> pytdbot.types.Error | pytdbot.types.ChatMember:
        r"""Get member info in the current chat"""

        return await self._client.getChatMember(
            chat_id=self.chat_id, member_id=self.sender_id
        )

    async def getUser(
        self,
    ) -> pytdbot.types.Error | pytdbot.types.User:
        r"""Get user info"""

        return await self._client.getUser(user_id=self.from_id)

    async def setChatMemberStatus(
        self,
        status: pytdbot.types.ChatMemberStatus,
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Set chat member status"""

        return await self._client.setChatMemberStatus(
            chat_id=self.chat_id, member_id=self.sender_id, status=status
        )

    async def leaveChat(self) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Leave the current chat"""

        return await self._client.leaveChat(chat_id=self.chat_id)

    async def ban(
        self, banned_until_date: int = 0
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Ban the message sender

        Parameters:

            banned_until_date (``int``):
                Point in time (Unix timestamp) when the user will be unbanned; 0 if never. If the user is banned for more than 366 days or for less than 30 seconds from the current time, the user is considered to be banned forever. Always 0 in basic groups
        """

        return await self.setChatMemberStatus(
            status=pytdbot.types.ChatMemberStatusBanned(
                banned_until_date=banned_until_date
            )
        )

    async def kick(self) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Kick the message sender"""

        return await self.setChatMemberStatus(
            status=pytdbot.types.ChatMemberStatusLeft()
        )

    async def restrict(
        self,
        permissions: pytdbot.types.ChatPermissions,
        restricted_until_date: int = 0,
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Restrict the message sender

        Parameters:
            permissions (:class:`pytdbot.types.ChatPermissions`):
                New user permissions

            restricted_until_date (``int``, *optional*):
                Point in time (Unix timestamp) when restrictions will be lifted for the user; 0 if never. If the user is restricted for more than 366 days or for less than 30 seconds from the current time, the user is considered to be restricted forever. Always 0 in basic groups
        """

        return await self.setChatMemberStatus(
            status=pytdbot.types.ChatMemberStatusRestricted(
                is_member=True,
                permissions=permissions,
                restricted_until_date=restricted_until_date,
            )
        )

    async def delete(
        self,
        revoke: bool = True,
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Delete the received message

        Parameters:
            revoke (``bool``, *optional*):
                Pass true to delete messages for all chat members. Always true for supergroups, channels and secret chats
        """

        if self.ephemeral_message_id:
            return await self._client.deleteEphemeralMessage(
                chat_id=self.chat_id,
                receiver_user_id=pytdbot.utils.get_message_sender_id(
                    sender=self.receiver_id
                ),
                ephemeral_message_id=self.ephemeral_message_id,
            )

        return await self._client.deleteMessages(
            chat_id=self.chat_id, message_ids=[self.id], revoke=revoke
        )

    async def react(
        self, emoji: str = "👍", is_big: bool = False
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""React to the current message

        Parameters:
            emoji (``str``, *optional*):
                Text representation of the reaction; pass ``None`` to remove the current reaction. Default is ``👍``

            is_big (``bool``, *optional*):
                Pass true if the reactions are added with a big animation. Default is ``False``
        """

        return await self._client.setMessageReactions(
            chat_id=self.chat_id,
            message_id=self.id,
            reaction_types=None
            if not emoji
            else [pytdbot.types.ReactionTypeEmoji(emoji=emoji)],
            is_big=is_big,
        )

    async def pin(
        self,
        disable_notification: bool = False,
        only_for_self: bool = False,
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Pin the message

        Parameters:
            disable_notification (``bool``, *optional*):
                If True, disable notification for the message

            only_for_self (``bool``, *optional*):
                True, if the message needs to be pinned for one side only; private chats only
        """

        return await self._client.pinChatMessage(
            chat_id=self.chat_id,
            message_id=self.id,
            disable_notification=disable_notification,
            only_for_self=only_for_self,
        )

    async def unpin(self) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Unpin the message"""

        return await self._client.unpinChatMessage(
            chat_id=self.chat_id, message_id=self.id
        )

    async def download(
        self,
        priority: int = 1,
        offset: int = 0,
        limit: int = 0,
        synchronous: bool = True,
    ) -> pytdbot.types.Error | pytdbot.types.LocalFile:
        r"""Download the media file and returns ``LocalFile`` object. Shortcut for :meth:`~pytdbot.Client.downloadFile`."""

        res = None
        if isinstance(self.content, pytdbot.types.MessagePhoto):
            res = await self.content.photo.sizes[-1].photo.download(
                priority=priority, offset=offset, limit=limit, synchronous=synchronous
            )
        elif isinstance(self.content, pytdbot.types.MessageVideo):
            res = await self.content.video.video.download(
                priority=priority, offset=offset, limit=limit, synchronous=synchronous
            )
        elif isinstance(self.content, pytdbot.types.MessageSticker):
            res = await self.content.sticker.sticker.download(
                priority=priority, offset=offset, limit=limit, synchronous=synchronous
            )
        elif isinstance(self.content, pytdbot.types.MessageAnimation):
            res = await self.content.animation.animation.download(
                priority=priority, offset=offset, limit=limit, synchronous=synchronous
            )
        elif isinstance(self.content, pytdbot.types.MessageAudio):
            res = await self.content.audio.audio.download(
                priority=priority, offset=offset, limit=limit, synchronous=synchronous
            )
        elif isinstance(self.content, pytdbot.types.MessageDocument):
            res = await self.content.document.document.download(
                priority=priority, offset=offset, limit=limit, synchronous=synchronous
            )
        elif isinstance(self.content, pytdbot.types.MessageVoiceNote):
            res = await self.content.voice_note.voice.download(
                priority=priority, offset=offset, limit=limit, synchronous=synchronous
            )
        elif isinstance(self.content, pytdbot.types.MessageVideoNote):
            res = await self.content.video_note.video.download(
                priority=priority, offset=offset, limit=limit, synchronous=synchronous
            )

        if isinstance(res, pytdbot.types.Error):
            return res
        elif isinstance(res, pytdbot.types.File):
            return res.local

    def action(
        self,
        action: Literal[
            "typing",
            "upload_photo",
            "record_video",
            "upload_video",
            "record_voice",
            "upload_voice",
            "upload_document",
            "choose_sticker",
            "find_location",
            "record_video_note",
            "upload_video_note",
            "cancel",
        ],
        topic_id: pytdbot.types.MessageTopic | None = None,
    ) -> ChatActions:
        r"""Sends a chat action to a specific chat. Supporting context manager (``with`` statement)

        \Example:


            .. code-block:: python

                async with update.action("record_video") as action:
                    ## Any blocking operation
                    await asyncio.sleep(10)
                    action.setAction("upload_video") # change the action to uploading a video

        Or


            .. code-block:: python

                await update.action("typing")
                ## Any blocking operation
                await asyncio.sleep(2)
                await update.reply_text("Hello?")

        \Parameters:
            action (``str``):
                Type of action to broadcast. Choose one, depending on what the user is about to receive: ``typing`` for text messages, ``upload_photo`` for photos, ``record_video`` or ``upload_video`` for videos, ``record_voice`` or ``upload_voice`` for voice notes, ``upload_document`` for general files, ``choose_sticker`` for stickers, ``find_location`` for location data, ``record_video_note`` or ``upload_video_note`` for video notes

            topic_id (:class:`pytdbot.types.MessageTopic`, *optional*):
                Identifier of the topic in which the action is performed. Default is ``None``
        """

        return ChatActions(
            client=self._client,
            chat_id=self.chat_id,
            action=action,
            topic_id=topic_id,
        )

    async def reply_album(
        self,
        contents: list[
            pytdbot.types.InputMessageAnimation
            | pytdbot.types.InputMessageAudio
            | pytdbot.types.InputMessageDocument
            | pytdbot.types.InputMessagePhoto
            | pytdbot.types.InputMessageVideo
        ],
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: pytdbot.types.MessageTopic = None,
        quote: pytdbot.types.InputTextQuote = None,
        no_reply: bool = False,
    ):
        r"""Reply to the message with media album. Shortcut for :meth:`~pytdbot.Client.sendAlbum`."""

        return await self._client.sendAlbum(
            chat_id=self.chat_id,
            contents=contents,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to_message_id=self.id if not no_reply else None,
        )

    async def reply_text(
        self,
        text: str,
        entities: list[pytdbot.types.TextEntity] = None,
        parse_mode: str = None,
        disable_web_page_preview: bool = False,
        url: str = None,
        force_small_media: bool = None,
        force_large_media: bool = None,
        show_above_text: bool = None,
        clear_draft: bool = False,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        no_reply: bool = False,
        ephemeral: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with text. Shortcut for :meth:`~pytdbot.Client.sendTextMessage`."""

        reply_to = None
        if not no_reply:
            if self.ephemeral_message_id:
                reply_to = pytdbot.types.InputMessageReplyToEphemeralMessage(
                    ephemeral_message_id=self.ephemeral_message_id
                )
                ephemeral = True
            else:
                reply_to = pytdbot.types.InputMessageReplyToMessage(
                    message_id=self.id, quote=quote
                )

        return await self._client.sendTextMessage(
            chat_id=self.chat_id,
            text=text,
            entities=entities,
            parse_mode=parse_mode,
            disable_web_page_preview=disable_web_page_preview,
            url=url,
            force_small_media=force_small_media,
            force_large_media=force_large_media,
            show_above_text=show_above_text,
            clear_draft=clear_draft,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            reply_to=reply_to,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (self.from_id if ephemeral else 0),
            reply_markup=reply_markup,
        )

    async def reply_rich_message(
        self,
        *,
        markdown: str = None,
        html: str = None,
        media: list[pytdbot.types.InputRichMessageMedia] = None,
        is_rtl: bool = False,
        detect_automatic_blocks: bool = False,
        clear_draft: bool = False,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        no_reply: bool = False,
        ephemeral: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with Rich message. Shortcut for :meth:`~pytdbot.Client.sendRichMessage`."""

        reply_to = None
        if not no_reply:
            if self.ephemeral_message_id:
                reply_to = pytdbot.types.InputMessageReplyToEphemeralMessage(
                    ephemeral_message_id=self.ephemeral_message_id
                )
                ephemeral = True
            else:
                reply_to = pytdbot.types.InputMessageReplyToMessage(
                    message_id=self.id, quote=quote
                )

        return await self._client.sendRichMessage(
            chat_id=self.chat_id,
            markdown=markdown,
            html=html,
            media=media,
            is_rtl=is_rtl,
            detect_automatic_blocks=detect_automatic_blocks,
            clear_draft=clear_draft,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            reply_to=reply_to,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (self.from_id if ephemeral else 0),
            reply_markup=reply_markup,
        )

    async def reply_widget(
        self,
        html: str,
        *,
        width: int = 0,
        height: int = 0,
        public_data: str = "",
        chat_data: str = "",
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        show_caption_above_media: bool = False,
        allow_queries: bool = False,
        is_shared: bool = False,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        no_reply: bool = False,
        ephemeral: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with a widget. Shortcut for :meth:`~pytdbot.Client.sendWidget`."""

        reply_to = None
        if not no_reply:
            if self.ephemeral_message_id:
                reply_to = pytdbot.types.InputMessageReplyToEphemeralMessage(
                    ephemeral_message_id=self.ephemeral_message_id
                )
                ephemeral = True
            else:
                reply_to = pytdbot.types.InputMessageReplyToMessage(
                    message_id=self.id, quote=quote
                )

        return await self._client.sendWidget(
            chat_id=self.chat_id,
            html=html,
            width=width,
            height=height,
            public_data=public_data,
            chat_data=chat_data,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            show_caption_above_media=show_caption_above_media,
            allow_queries=allow_queries,
            is_shared=is_shared,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            reply_to=reply_to,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (self.from_id if ephemeral else 0),
            reply_markup=reply_markup,
        )

    async def reply_animation(
        self,
        animation: pytdbot.types.InputFile | str,
        thumbnail: pytdbot.types.InputThumbnail | None = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        added_sticker_file_ids: list = None,
        duration: int = 0,
        width: int = 0,
        height: int = 0,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        has_spoiler: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        no_reply: bool = False,
        ephemeral: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with animation. Shortcut for :meth:`~pytdbot.Client.sendAnimation`."""

        reply_to = None
        if not no_reply:
            if self.ephemeral_message_id:
                reply_to = pytdbot.types.InputMessageReplyToEphemeralMessage(
                    ephemeral_message_id=self.ephemeral_message_id
                )
                ephemeral = True
            else:
                reply_to = pytdbot.types.InputMessageReplyToMessage(
                    message_id=self.id, quote=quote
                )

        return await self._client.sendAnimation(
            chat_id=self.chat_id,
            animation=animation,
            thumbnail=thumbnail,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            added_sticker_file_ids=added_sticker_file_ids,
            duration=duration,
            width=width,
            height=height,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            reply_to=reply_to,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (self.from_id if ephemeral else 0),
            has_spoiler=has_spoiler,
            topic_id=topic_id,
            reply_markup=reply_markup,
        )

    async def reply_audio(
        self,
        audio: pytdbot.types.InputFile | str,
        album_cover_thumbnail: pytdbot.types.InputThumbnail | None = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        title: str = None,
        performer: str = None,
        duration: int = 0,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        no_reply: bool = False,
        ephemeral: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with audio. Shortcut for :meth:`~pytdbot.Client.sendAudio`."""

        reply_to = None
        if not no_reply:
            if self.ephemeral_message_id:
                reply_to = pytdbot.types.InputMessageReplyToEphemeralMessage(
                    ephemeral_message_id=self.ephemeral_message_id
                )
                ephemeral = True
            else:
                reply_to = pytdbot.types.InputMessageReplyToMessage(
                    message_id=self.id, quote=quote
                )

        return await self._client.sendAudio(
            chat_id=self.chat_id,
            audio=audio,
            album_cover_thumbnail=album_cover_thumbnail,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            title=title,
            performer=performer,
            duration=duration,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            reply_to=reply_to,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (self.from_id if ephemeral else 0),
            reply_markup=reply_markup,
        )

    async def reply_document(
        self,
        document: pytdbot.types.InputFile | str,
        thumbnail: pytdbot.types.InputThumbnail | None = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        disable_content_type_detection: bool = True,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        no_reply: bool = False,
        ephemeral: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with a document. Shortcut for :meth:`~pytdbot.Client.sendDocument`."""

        reply_to = None
        if not no_reply:
            if self.ephemeral_message_id:
                reply_to = pytdbot.types.InputMessageReplyToEphemeralMessage(
                    ephemeral_message_id=self.ephemeral_message_id
                )
                ephemeral = True
            else:
                reply_to = pytdbot.types.InputMessageReplyToMessage(
                    message_id=self.id, quote=quote
                )

        return await self._client.sendDocument(
            chat_id=self.chat_id,
            document=document,
            thumbnail=thumbnail,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            disable_content_type_detection=disable_content_type_detection,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            reply_to=reply_to,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (self.from_id if ephemeral else 0),
            reply_markup=reply_markup,
        )

    async def reply_invoice(
        self,
        title: str,
        amount: int,
        payload: bytes,
        description: str = "",
        subscription_period: int = 0,
        start_parameter: str = "",
        photo_url: str = "",
        photo_size: int = 0,
        photo_width: int = 0,
        photo_height: int = 0,
        recurring_payment_terms_of_service_url: str = "",
        terms_of_service_url: str = "",
        no_reply: bool = False,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with a Telegram Stars invoice. Shortcut for :meth:`~pytdbot.Client.sendInvoice`."""

        return await self._client.sendInvoice(
            chat_id=self.chat_id,
            title=title,
            amount=amount,
            payload=payload,
            description=description,
            subscription_period=subscription_period,
            start_parameter=start_parameter,
            photo_url=photo_url,
            photo_size=photo_size,
            photo_width=photo_width,
            photo_height=photo_height,
            recurring_payment_terms_of_service_url=recurring_payment_terms_of_service_url,
            terms_of_service_url=terms_of_service_url,
            reply_to_message_id=self.id if not no_reply else None,
        )

    async def reply_photo(
        self,
        photo: pytdbot.types.InputFile | str,
        thumbnail: pytdbot.types.InputThumbnail | None = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        added_sticker_file_ids: list = None,
        width: int = 0,
        height: int = 0,
        self_destruct_type: pytdbot.types.MessageSelfDestructType | None = None,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        has_spoiler: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        no_reply: bool = False,
        ephemeral: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with a photo. Shortcut for :meth:`~pytdbot.Client.sendPhoto`."""

        reply_to = None
        if not no_reply:
            if self.ephemeral_message_id:
                reply_to = pytdbot.types.InputMessageReplyToEphemeralMessage(
                    ephemeral_message_id=self.ephemeral_message_id
                )
                ephemeral = True
            else:
                reply_to = pytdbot.types.InputMessageReplyToMessage(
                    message_id=self.id, quote=quote
                )

        return await self._client.sendPhoto(
            chat_id=self.chat_id,
            photo=photo,
            thumbnail=thumbnail,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            added_sticker_file_ids=added_sticker_file_ids,
            width=width,
            height=height,
            self_destruct_type=self_destruct_type,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            has_spoiler=has_spoiler,
            topic_id=topic_id,
            reply_to=reply_to,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (self.from_id if ephemeral else 0),
            reply_markup=reply_markup,
        )

    async def reply_video(
        self,
        video: pytdbot.types.InputFile | str,
        thumbnail: pytdbot.types.InputThumbnail | None = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        added_sticker_file_ids: list = None,
        supports_streaming: bool = None,
        duration: int = 0,
        width: int = 0,
        height: int = 0,
        self_destruct_type: pytdbot.types.MessageSelfDestructType | None = None,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        has_spoiler: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        no_reply: bool = False,
        ephemeral: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with a video. Shortcut for :meth:`~pytdbot.Client.sendVideo`."""

        reply_to = None
        if not no_reply:
            if self.ephemeral_message_id:
                reply_to = pytdbot.types.InputMessageReplyToEphemeralMessage(
                    ephemeral_message_id=self.ephemeral_message_id
                )
                ephemeral = True
            else:
                reply_to = pytdbot.types.InputMessageReplyToMessage(
                    message_id=self.id, quote=quote
                )

        return await self._client.sendVideo(
            chat_id=self.chat_id,
            video=video,
            thumbnail=thumbnail,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            added_sticker_file_ids=added_sticker_file_ids,
            supports_streaming=supports_streaming,
            duration=duration,
            width=width,
            height=height,
            self_destruct_type=self_destruct_type,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            has_spoiler=has_spoiler,
            topic_id=topic_id,
            reply_to=reply_to,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (self.from_id if ephemeral else 0),
            reply_markup=reply_markup,
        )

    async def reply_video_note(
        self,
        video_note: pytdbot.types.InputFile | str,
        thumbnail: pytdbot.types.InputThumbnail | None = None,
        duration: int = 0,
        length: int = 0,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        no_reply: bool = False,
        ephemeral: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with a video note. Shortcut for :meth:`~pytdbot.Client.sendVideoNote`."""

        reply_to = None
        if not no_reply:
            if self.ephemeral_message_id:
                reply_to = pytdbot.types.InputMessageReplyToEphemeralMessage(
                    ephemeral_message_id=self.ephemeral_message_id
                )
                ephemeral = True
            else:
                reply_to = pytdbot.types.InputMessageReplyToMessage(
                    message_id=self.id, quote=quote
                )

        return await self._client.sendVideoNote(
            chat_id=self.chat_id,
            video_note=video_note,
            thumbnail=thumbnail,
            duration=duration,
            length=length,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            reply_to=reply_to,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (self.from_id if ephemeral else 0),
            reply_markup=reply_markup,
        )

    async def reply_voice(
        self,
        voice: pytdbot.types.InputFile | str,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        duration: int = 0,
        waveform: bytes = None,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        no_reply: bool = False,
        ephemeral: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with a voice note. Shortcut for :meth:`~pytdbot.Client.sendVoice`."""

        reply_to = None
        if not no_reply:
            if self.ephemeral_message_id:
                reply_to = pytdbot.types.InputMessageReplyToEphemeralMessage(
                    ephemeral_message_id=self.ephemeral_message_id
                )
                ephemeral = True
            else:
                reply_to = pytdbot.types.InputMessageReplyToMessage(
                    message_id=self.id, quote=quote
                )

        return await self._client.sendVoice(
            chat_id=self.chat_id,
            voice=voice,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            duration=duration,
            waveform=waveform,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            reply_to=reply_to,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (self.from_id if ephemeral else 0),
            reply_markup=reply_markup,
        )

    async def reply_sticker(
        self,
        sticker: pytdbot.types.InputFile | str,
        emoji: str = None,
        thumbnail: pytdbot.types.InputThumbnail | None = None,
        width: int = 0,
        height: int = 0,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        no_reply: bool = False,
        ephemeral: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Reply to the message with a sticker. Shortcut for :meth:`~pytdbot.Client.sendSticker`."""

        reply_to = None
        if not no_reply:
            if self.ephemeral_message_id:
                reply_to = pytdbot.types.InputMessageReplyToEphemeralMessage(
                    ephemeral_message_id=self.ephemeral_message_id
                )
                ephemeral = True
            else:
                reply_to = pytdbot.types.InputMessageReplyToMessage(
                    message_id=self.id, quote=quote
                )

        return await self._client.sendSticker(
            chat_id=self.chat_id,
            sticker=sticker,
            emoji=emoji,
            thumbnail=thumbnail,
            width=width,
            height=height,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            reply_to=reply_to,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (self.from_id if ephemeral else 0),
            reply_markup=reply_markup,
        )

    async def copy(
        self,
        chat_id: int,
        in_game_share: bool = None,
        replace_caption: bool = None,
        new_caption: str = None,
        new_caption_entities: list = None,
        parse_mode: str = None,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: pytdbot.types.MessageTopic | None = None,
        quote: pytdbot.types.InputTextQuote | None = None,
        reply_to_message_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkupInlineKeyboard
        | pytdbot.types.ReplyMarkupShowKeyboard
        | pytdbot.types.ReplyMarkupForceReply
        | pytdbot.types.ReplyMarkupRemoveKeyboard
        | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Copy message to chat. Shortcut for :meth:`~pytdbot.Client.sendCopy`."""

        return await self._client.sendCopy(
            chat_id=chat_id,
            from_chat_id=self.chat_id,
            message_id=self.id,
            in_game_share=in_game_share,
            replace_caption=replace_caption,
            new_caption=new_caption,
            new_caption_entities=new_caption_entities,
            parse_mode=parse_mode,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to_message_id=reply_to_message_id,
            reply_markup=reply_markup,
        )

    async def forward(
        self,
        chat_id: int,
        in_game_share: bool = False,
        disable_notification: bool = False,
    ) -> pytdbot.types.Error | pytdbot.types.Message:
        r"""Forward message to chat. Shortcut for :meth:`~pytdbot.Client.forwardMessage`."""

        return await self._client.forwardMessage(
            chat_id=chat_id,
            from_chat_id=self.chat_id,
            message_id=self.id,
            in_game_share=in_game_share,
            disable_notification=disable_notification,
        )

    async def edit_text(
        self,
        text: str,
        parse_mode: str = None,
        entities: list = None,
        disable_web_page_preview: bool = False,
        url: str = None,
        force_small_media: bool = None,
        force_large_media: bool = None,
        show_above_text: bool = None,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message | pytdbot.types.Ok:
        r"""Edit text message. Shortcut for :meth:`~pytdbot.Client.editTextMessage`."""

        ephemeral_message_id = self.ephemeral_message_id
        receiver_user_id = 0
        if ephemeral_message_id and self.receiver_id:
            receiver_user_id = pytdbot.utils.get_message_sender_id(self.receiver_id)

        return await self._client.editTextMessage(
            chat_id=self.chat_id,
            message_id=self.id,
            ephemeral_message_id=ephemeral_message_id,
            receiver_user_id=receiver_user_id,
            text=text,
            parse_mode=parse_mode,
            entities=entities,
            disable_web_page_preview=disable_web_page_preview,
            url=url,
            force_small_media=force_small_media,
            force_large_media=force_large_media,
            show_above_text=show_above_text,
            reply_markup=reply_markup,
        )

    async def edit_rich_message(
        self,
        *,
        html: str = None,
        markdown: str = None,
        media: list[pytdbot.types.InputRichMessageMedia] = None,
        is_rtl: bool = False,
        detect_automatic_blocks: bool = False,
        receiver_user_id: int = 0,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message | pytdbot.types.Ok:
        r"""Edit rich message. Shortcut for :meth:`~pytdbot.Client.editRichMessage`."""

        return await self._client.editRichMessage(
            chat_id=self.chat_id,
            message_id=self.id,
            ephemeral_message_id=self.ephemeral_message_id,
            html=html,
            markdown=markdown,
            media=media,
            is_rtl=is_rtl,
            detect_automatic_blocks=detect_automatic_blocks,
            receiver_user_id=receiver_user_id
            if receiver_user_id
            else (
                pytdbot.utils.get_message_sender_id(self.receiver_id)
                if self.ephemeral_message_id and self.receiver_id
                else 0
            ),
            reply_markup=reply_markup,
        )

    async def edit_animation(
        self,
        animation: pytdbot.types.InputFile | str,
        thumbnail: pytdbot.types.InputThumbnail | None = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        added_sticker_file_ids: list = None,
        duration: int = 0,
        width: int = 0,
        height: int = 0,
        show_caption_above_media: bool = False,
        has_spoiler: bool = False,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message | pytdbot.types.Ok:
        r"""Edit animation message. Shortcut for :meth:`~pytdbot.Client.editAnimationMessage`."""

        ephemeral_message_id = self.ephemeral_message_id
        receiver_user_id = 0
        if ephemeral_message_id and self.receiver_id:
            receiver_user_id = pytdbot.utils.get_message_sender_id(self.receiver_id)

        return await self._client.editAnimationMessage(
            chat_id=self.chat_id,
            animation=animation,
            message_id=self.id,
            ephemeral_message_id=ephemeral_message_id,
            receiver_user_id=receiver_user_id,
            thumbnail=thumbnail,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            added_sticker_file_ids=added_sticker_file_ids,
            duration=duration,
            width=width,
            height=height,
            show_caption_above_media=show_caption_above_media,
            has_spoiler=has_spoiler,
            reply_markup=reply_markup,
        )

    async def edit_audio(
        self,
        audio: pytdbot.types.InputFile | str,
        album_cover_thumbnail: pytdbot.types.InputThumbnail | None = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        title: str = None,
        performer: str = None,
        duration: int = 0,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message | pytdbot.types.Ok:
        r"""Edit audio message. Shortcut for :meth:`~pytdbot.Client.editAudioMessage`."""

        ephemeral_message_id = self.ephemeral_message_id
        receiver_user_id = 0
        if ephemeral_message_id and self.receiver_id:
            receiver_user_id = pytdbot.utils.get_message_sender_id(self.receiver_id)

        return await self._client.editAudioMessage(
            chat_id=self.chat_id,
            audio=audio,
            message_id=self.id,
            ephemeral_message_id=ephemeral_message_id,
            receiver_user_id=receiver_user_id,
            album_cover_thumbnail=album_cover_thumbnail,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            title=title,
            performer=performer,
            duration=duration,
            reply_markup=reply_markup,
        )

    async def edit_document(
        self,
        document: pytdbot.types.InputFile | str,
        thumbnail: pytdbot.types.InputThumbnail | None = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        disable_content_type_detection: bool = True,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message | pytdbot.types.Ok:
        r"""Edit document message. Shortcut for :meth:`~pytdbot.Client.editDocumentMessage`."""

        ephemeral_message_id = self.ephemeral_message_id
        receiver_user_id = 0
        if ephemeral_message_id and self.receiver_id:
            receiver_user_id = pytdbot.utils.get_message_sender_id(self.receiver_id)

        return await self._client.editDocumentMessage(
            chat_id=self.chat_id,
            document=document,
            message_id=self.id,
            ephemeral_message_id=ephemeral_message_id,
            receiver_user_id=receiver_user_id,
            thumbnail=thumbnail,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            disable_content_type_detection=disable_content_type_detection,
            reply_markup=reply_markup,
        )

    async def edit_photo(
        self,
        photo: pytdbot.types.InputFile | str,
        thumbnail: pytdbot.types.InputThumbnail | None = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        added_sticker_file_ids: list = None,
        width: int = 0,
        height: int = 0,
        show_caption_above_media: bool = False,
        has_spoiler: bool = False,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message | pytdbot.types.Ok:
        r"""Edit photo message. Shortcut for :meth:`~pytdbot.Client.editPhotoMessage`."""

        ephemeral_message_id = self.ephemeral_message_id
        receiver_user_id = 0
        if ephemeral_message_id and self.receiver_id:
            receiver_user_id = pytdbot.utils.get_message_sender_id(self.receiver_id)

        return await self._client.editPhotoMessage(
            chat_id=self.chat_id,
            photo=photo,
            message_id=self.id,
            ephemeral_message_id=ephemeral_message_id,
            receiver_user_id=receiver_user_id,
            thumbnail=thumbnail,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            added_sticker_file_ids=added_sticker_file_ids,
            width=width,
            height=height,
            show_caption_above_media=show_caption_above_media,
            has_spoiler=has_spoiler,
            reply_markup=reply_markup,
        )

    async def edit_video(
        self,
        video: pytdbot.types.InputFile | str,
        thumbnail: pytdbot.types.InputThumbnail | None = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        added_sticker_file_ids: list = None,
        supports_streaming: bool = None,
        duration: int = 0,
        width: int = 0,
        height: int = 0,
        show_caption_above_media: bool = False,
        has_spoiler: bool = False,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Message | pytdbot.types.Ok:
        r"""Edit video message. Shortcut for :meth:`~pytdbot.Client.editVideoMessage`."""

        ephemeral_message_id = self.ephemeral_message_id
        receiver_user_id = 0
        if ephemeral_message_id and self.receiver_id:
            receiver_user_id = pytdbot.utils.get_message_sender_id(self.receiver_id)

        return await self._client.editVideoMessage(
            chat_id=self.chat_id,
            video=video,
            message_id=self.id,
            ephemeral_message_id=ephemeral_message_id,
            receiver_user_id=receiver_user_id,
            thumbnail=thumbnail,
            caption=caption,
            caption_entities=caption_entities,
            parse_mode=parse_mode,
            added_sticker_file_ids=added_sticker_file_ids,
            supports_streaming=supports_streaming,
            duration=duration,
            width=width,
            height=height,
            show_caption_above_media=show_caption_above_media,
            has_spoiler=has_spoiler,
            reply_markup=reply_markup,
        )

    async def edit_widget_data(
        self,
        *,
        public_data: str = None,
        chat_data: str = None,
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Edit data of the widget message. Shortcut for :meth:`~pytdbot.Client.editWidgetData`."""

        return await self._client.editWidgetData(
            chat_id=self.chat_id,
            message_id=self.id,
            public_data=public_data,
            chat_data=chat_data,
        )

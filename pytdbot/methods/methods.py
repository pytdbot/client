from pytdbot.types.td_types import InputSticker, InputVideoNote, InputVoiceNote

from ..types import (
    ChatTypeSupergroup,
    Error,
    FormattedText,
    HttpUrl,
    InputAnimation,
    InputAudio,
    InputDocument,
    InputFile,
    InputFileRemote,
    InputMessageAnimation,
    InputMessageAudio,
    InputMessageContent,
    InputMessageDocument,
    InputMessageForwarded,
    InputMessageInvoice,
    InputMessagePhoto,
    InputMessageReplyTo,
    InputMessageReplyToMessage,
    InputMessageRichMessage,
    InputMessageSharedWidget,
    InputMessageSticker,
    InputMessageText,
    InputMessageVideo,
    InputMessageVideoNote,
    InputMessageVoiceNote,
    InputMessageWidget,
    InputPhoto,
    InputRichMessage,
    InputRichMessageMedia,
    InputTextQuote,
    InputThumbnail,
    InputVideo,
    Invoice,
    LabeledPricePart,
    LinkPreviewOptions,
    Message,
    MessageCopyOptions,
    Messages,
    MessageSelfDestructType,
    MessageSendOptions,
    MessageTopic,
    Ok,
    ReplyMarkup,
    ReplyMarkupForceReply,
    ReplyMarkupInlineKeyboard,
    ReplyMarkupRemoveKeyboard,
    ReplyMarkupShowKeyboard,
    RichMessageSourceHtml,
    RichMessageSourceMarkdown,
    TextEntity,
    TextParseModeHTML,
    TextParseModeMarkdown,
)
from ..utils import MediaAlbumFuture
from .td_functions import TDLibFunctions


class Methods(TDLibFunctions):
    r"""TDLib API functions class"""

    async def parseText(
        self,
        text: str,
        parse_mode: str = "html",
    ) -> Error | FormattedText:
        r"""Parses Bold, Italic, Underline, Strikethrough, Spoiler, Code, Pre, PreCode, TextUrl and MentionName entities contained in the text

        Parameters:
            text (``str``):
                The text to parse

            parse_mode (``str``):
                Text parse mode. Currently supported: markdown, markdownv2 and html. Default is "html"

        Returns:
            :class:`~pytdbot.types.FormattedText`
        """

        if not text or not parse_mode:
            return

        parse_mode = parse_mode.lower()

        if parse_mode == "markdown":
            mode = TextParseModeMarkdown(version=1)
        elif parse_mode == "markdownv2":
            mode = TextParseModeMarkdown(version=2)
        elif parse_mode == "html":
            mode = TextParseModeHTML()
        else:
            raise ValueError(
                "Invalid parse_mode. Currently supported: markdown, markdownv2, html"
            )

        return await self.parseTextEntities(text=text, parse_mode=mode)

    async def getSupergroupId(
        self,
        chat_id: int,
    ) -> Error | int | None:
        r"""Get supergroup id from chat id

        Parameters:
            chat_id (``int``):
                Chat identifier

        Returns:
            ``int``
        """

        chat_info = await self.getChat(chat_id=chat_id)
        if not chat_info:
            return chat_info

        if isinstance(chat_info.type, ChatTypeSupergroup):
            return chat_info.type.supergroup_id

        return None

    async def sendAlbum(
        self,
        chat_id: int,
        contents: list[
            InputMessageAnimation
            | InputMessageAudio
            | InputMessageDocument
            | InputMessagePhoto
            | InputMessageVideo
        ],
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
    ) -> Error | Messages:
        r"""Sends 2-10 messages grouped together into an album. Currently, only audio, document, photo and video messages can be grouped into an album. Documents and audio files can be only grouped in an album with messages of the same type. Returns sent messages

        Parameters:
            chat_id (``int``):
                Target chat

            contents (:class:`~pytdbot.types.InputMessageAnimation` | :class:`~pytdbot.types.InputMessageAudio` | :class:`~pytdbot.types.InputMessageDocument` | :class:`~pytdbot.types.InputMessagePhoto` | :class:`~pytdbot.types.InputMessageVideo`, *optional*):
                Contents of messages to be sent. At most 10 messages can be added to an album. All messages must have the same value of show_caption_above_media

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``None``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

        Returns:
            :class:`~pytdbot.types.Messages`
        """

        if isinstance(reply_to_message_id, int) and reply_to_message_id > 0:
            reply_to = InputMessageReplyToMessage(
                message_id=reply_to_message_id, quote=quote
            )

        if self.load_messages_before_reply and isinstance(
            reply_to, InputMessageReplyToMessage
        ):
            await self.getMessage(chat_id=chat_id, message_id=reply_to.message_id)

        res = await self.sendMessageAlbum(
            chat_id=chat_id,
            topic_id=topic_id,
            reply_to=reply_to,
            options=MessageSendOptions(
                disable_notification=disable_notification,
                protect_content=protect_content,
                allow_paid_broadcast=allow_paid_broadcast,
            ),
            input_message_contents=contents,
        )

        if not res:
            return res

        album_future = MediaAlbumFuture(res)
        for message in res.messages:
            self._results[f"{message.chat_id}:{message.id}"] = album_future

        return await album_future

    async def sendTextMessage(
        self,
        chat_id: int,
        text: str,
        entities: list[TextEntity] | None = None,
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
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send text message to chat

        Parameters:
            chat_id (``int``):
                Target chat

            text (``str``):
                Text to send

            entities (``list``, *optional*):
                List of ``TextEntity`` objects to parse in the text. If you want to send a text with formatting, use ```parse_mode``` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            disable_web_page_preview (``bool``, *optional*):
                Disables link previews for links in this message. Default is ``False``

            url (``str``, *optional*):
                URL to use for link preview. If empty, then the first URL found in the message text will be used. Default is ``None``

            force_small_media (``bool``, *optional*):
                True, if shown media preview must be small; ignored in secret chats or if the URL isn't explicitly specified. Default is ``None``

            force_large_media (``bool``, *optional*):
                True, if shown media preview must be large; ignored in secret chats or if the URL isn't explicitly specified. Default is ``None``

            show_above_text (``bool``, *optional*):
                True, if link preview must be shown above message text; otherwise, the link preview will be shown below the message text; ignored in secret chats. Default is ``None``

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``None``

            clear_draft (``bool``, *optional*):
                True, if a chat message draft must be deleted. Default is ``False``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message`
        """

        parse_mode = parse_mode or self.default_parse_mode
        if entities and isinstance(entities, list):
            text = FormattedText(text=text, entities=entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(text, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            text = parse
        else:
            text = FormattedText(text=text)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageText(
                text=text,
                link_preview_options=LinkPreviewOptions(
                    is_disabled=disable_web_page_preview,
                    url=url,
                    force_small_media=force_small_media,
                    force_large_media=force_large_media,
                    show_above_text=show_above_text,
                ),
                clear_draft=clear_draft,
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendRichMessage(
        self,
        chat_id: int,
        *,
        markdown: str = None,
        html: str = None,
        media: list[InputRichMessageMedia] = None,
        is_rtl: bool = False,
        detect_automatic_blocks: bool = False,
        clear_draft: bool = False,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send rich message to chat; either markdown or html must be provided

        Parameters:
            chat_id (``int``):
                Target chat

            markdown (``str``, *optional*):
                Markdown-formatted text of the message

            html (``str``, *optional*):
                HTML-formatted text of the message

            media (list[:class:`~pytdbot.types.InputRichMessageMedia`], *optional*):
                Media used in the message

            is_rtl (``bool``, *optional*):
                Pass true if the message must be shown from right to left. Default is ``False``

            detect_automatic_blocks (``bool``, *optional*):
                Pass true to enable detection of URLs, email addresses and other automatic blocks. Default is ``False``

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``None``

            clear_draft (``bool``, *optional*):
                True, if a chat message draft must be deleted. Default is ``False``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message`
        """

        if not markdown and not html:
            raise ValueError("Either markdown or html must be provided")

        if markdown and html:
            raise ValueError("Only one of markdown or html can be provided")

        if markdown:
            source = RichMessageSourceMarkdown(text=markdown, media=media)
        else:
            source = RichMessageSourceHtml(text=html, media=media)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageRichMessage(
                message=InputRichMessage(
                    source=source,
                    is_rtl=is_rtl,
                    detect_automatic_blocks=detect_automatic_blocks,
                ),
                clear_draft=clear_draft,
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendWidget(
        self,
        chat_id: int,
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
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send widget to chat; for bots only

        Parameters:
            chat_id (``int``):
                Target chat

            html (``str``):
                HTML code of the widget; 1-32768 bytes; must not exceed 4096 bytes when compressed by zlib with the maximal compression level

            width (``int``, *optional*):
                Width of the widget; 0 if the widget must occupy the whole width of the message bubble. Default is ``0``

            height (``int``, *optional*):
                Height of the widget; 0 if the height of the widget isn't fixed. Default is ``0``

            public_data (``str``, *optional*):
                Public data of the widget, which will be available in copies and forwards of the message

            chat_data (``str``, *optional*):
                Data of the widget, which is specific to the chat

            caption (``str``, *optional*):
                Widget caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to send a caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            show_caption_above_media (``bool``, *optional*):
                True, if the caption must be shown above the widget; otherwise, the caption must be shown below the widget. Default is ``False``

            allow_queries (``bool``, *optional*):
                Pass true to allow the widget to send queries to the bot. Default is ``False``

            is_shared (``bool``, *optional*):
                Pass true to create a shared widget, which can be sent again by its identifier. Default is ``False``

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``None``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message`
        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageWidget(
                width=width,
                height=height,
                html=html,
                public_data=public_data,
                chat_data=chat_data,
                caption=caption,
                show_caption_above_media=show_caption_above_media,
                allow_queries=allow_queries,
                is_shared=is_shared,
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendSharedWidget(
        self,
        chat_id: int,
        widget_id: int,
        *,
        chat_data: str = "",
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        show_caption_above_media: bool = False,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send an existing shared widget to chat; for bots only

        Parameters:
            chat_id (``int``):
                Target chat

            widget_id (``int``):
                Identifier of the shared widget

            chat_data (``str``, *optional*):
                Data of the widget, which is specific to the chat

            caption (``str``, *optional*):
                Widget caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to send a caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            show_caption_above_media (``bool``, *optional*):
                True, if the caption must be shown above the widget; otherwise, the caption must be shown below the widget. Default is ``False``

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``None``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message`
        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageSharedWidget(
                widget_id=widget_id,
                chat_data=chat_data,
                caption=caption,
                show_caption_above_media=show_caption_above_media,
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendAnimation(
        self,
        chat_id: int,
        animation: InputFile | str,
        thumbnail: InputThumbnail = None,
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
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send animation to chat

        Parameters:
            chat_id (``int``):
                Target chat

            animation (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                Animation to send

            thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Thumbnail of the animation to send

            caption (``str``, *optional*):
                Animation caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to send a caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            added_sticker_file_ids (``list``, *optional*):
                File identifiers of the stickers added to the animation, if applicable

            duration (``int``, *optional*):
                Duration of the animation, in seconds

            width (``int``, *optional*):
                Width of the animation

            height (``int``, *optional*):
                Height of the animation

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``False``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            has_spoiler (``bool``, *optional*):
                True, if the photo preview must be covered by a spoiler animation; not supported in secret chats

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message`

        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        if isinstance(animation, str):
            animation = InputFileRemote(id=animation)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageAnimation(
                animation=InputAnimation(
                    animation=animation,
                    thumbnail=thumbnail,
                    added_sticker_file_ids=added_sticker_file_ids,
                    duration=duration,
                    width=width,
                    height=height,
                ),
                caption=caption,
                has_spoiler=has_spoiler,
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendAudio(
        self,
        chat_id: int,
        audio: InputFile | str,
        album_cover_thumbnail: InputThumbnail = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        title: str = None,
        performer: str = None,
        duration: int = 0,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send audio to chat

        Parameters:
            chat_id (``int``):
                Target chat

            audio (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                Audio to send

            album_cover_thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Thumbnail of the album cover to be set

            caption (``str``, *optional*):
                Audio caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to send a caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            title (``str``, *optional*):
                Title of the audio

            performer (``str``, *optional*):
                Performer of the audio

            duration (``int``, *optional*):
                Duration of the audio, in seconds

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``False``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup


        Returns:
            :class:`~pytdbot.types.Message`

        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        if isinstance(audio, str):
            audio = InputFileRemote(id=audio)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageAudio(
                audio=InputAudio(
                    audio=audio,
                    album_cover_thumbnail=album_cover_thumbnail,
                    title=title,
                    performer=performer,
                    duration=duration,
                ),
                caption=caption,
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendDocument(
        self,
        chat_id: int,
        document: InputFile | str,
        thumbnail: InputThumbnail = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        disable_content_type_detection: bool = True,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send document to chat

        Parameters:
            chat_id (``int``):
                Target chat

            document (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                Document to send

            thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Thumbnail of the document to be set

            caption (``str``, *optional*):
                Document caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to send a caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            disable_content_type_detection (``bool``, *optional*):
                If true, automatic file type detection will be disabled and the document will be always sent as file. Always true for files sent to secret chats

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``False``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup


        Returns:
            :class:`~pytdbot.types.Message`
        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        if isinstance(document, str):
            document = InputFileRemote(id=document)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageDocument(
                document=InputDocument(
                    document=document,
                    thumbnail=thumbnail,
                    disable_content_type_detection=disable_content_type_detection,
                ),
                caption=caption,
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendInvoice(
        self,
        *,
        chat_id: int,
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
        reply_to: InputMessageReplyTo | None = None,
        reply_to_message_id: int = 0,
    ) -> Error | Message:
        r"""Send invoice to chat

        Parameters:
            chat_id (``int``):
                Target chat

            title (``str``):
                Product title; 1-32 characters

            amount (``int``):
                Amount of Telegram Stars to be paid

            payload (``bytes``):
                The invoice payload

            description (``str``, *optional*):
                Product description; 0-255 characters

            subscription_period (``int``, *optional*):
                The number of seconds between consecutive Telegram Star debiting for subscription invoices; 0 if the invoice doesn't create subscription

            start_parameter (``str``, *optional*):
                Unique invoice bot deep link parameter for the generation of this invoice. If empty, it would be possible to pay directly from forwards of the invoice message

            photo_url (``str``, *optional*):
                Product photo URL; optional

            photo_size (``int``, *optional*):
                Product photo size

            photo_width (``int``, *optional*):
                Product photo width

            photo_height (``int``, *optional*):
                Product photo height

            recurring_payment_terms_of_service_url (``str``, *optional*):
                An HTTP URL with terms of service for recurring payments. If non-empty, the invoice payment will result in recurring payments and the user must accept the terms of service before allowed to pay

            terms_of_service_url (``str``, *optional*):
                An HTTP URL with terms of service for non-recurring payments. If non-empty, then the user must accept the terms of service before allowed to pay

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

        Returns:
            :class:`~pytdbot.types.Message`
        """

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageInvoice(
                invoice=Invoice(
                    currency="XTR",
                    price_parts=[
                        LabeledPricePart(
                            label="",
                            amount=amount,
                        )
                    ],
                    subscription_period=subscription_period,
                    recurring_payment_terms_of_service_url=recurring_payment_terms_of_service_url,
                    terms_of_service_url=terms_of_service_url,
                ),
                title=title,
                description=description,
                photo_url=photo_url,
                photo_size=photo_size,
                photo_width=photo_width,
                photo_height=photo_height,
                payload=payload,
                start_parameter=start_parameter,
            ),
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
        )

    async def sendPhoto(
        self,
        chat_id: int,
        photo: InputFile | str,
        thumbnail: InputThumbnail = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        added_sticker_file_ids: list = None,
        width: int = 0,
        height: int = 0,
        self_destruct_type: MessageSelfDestructType = None,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        has_spoiler: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send photo to chat

        Parameters:
            chat_id (``int``):
                Target chat

            photo (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                Photo to send

            thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Thumbnail of the photo to be set

            caption (``str``, *optional*):
                Photo caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to send a caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            added_sticker_file_ids (``list``, *optional*):
                List of file identifiers of added stickers

            width (``int``, *optional*):
                Photo width

            height (``int``, *optional*):
                Photo height

            self_destruct_type (:class:`~pytdbot.types.MessageSelfDestructType`, *optional*):
                Photo self-destruct type; pass null if none; private chats only

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``False``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            has_spoiler (``bool``, *optional*):
                True, if the photo preview must be covered by a spoiler animation; not supported in secret chats

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup


        Returns:
            :class:`~pytdbot.types.Message`
        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        if isinstance(photo, str):
            photo = InputFileRemote(id=photo)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessagePhoto(
                photo=InputPhoto(
                    photo=photo,
                    thumbnail=thumbnail,
                    added_sticker_file_ids=added_sticker_file_ids,
                    width=width,
                    height=height,
                ),
                self_destruct_type=self_destruct_type,
                caption=caption,
                has_spoiler=has_spoiler,
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendVideo(
        self,
        chat_id: int,
        video: InputFile | str,
        thumbnail: InputThumbnail = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        added_sticker_file_ids: list = None,
        supports_streaming: bool = None,
        duration: int = 0,
        width: int = 0,
        height: int = 0,
        self_destruct_type: MessageSelfDestructType = None,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        has_spoiler: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send video to chat

        Parameters:
            chat_id (``int``):
                Target chat

            video (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                Video to send

            thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Thumbnail of the video to be set

            caption (``str``, *optional*):
                Video caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to send a caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            added_sticker_file_ids (``list``, *optional*):
                List of file identifiers of added stickers

            supports_streaming (``bool``, *optional*):
                True, if the video should be tried to be streamed

            duration (``int``, *optional*):
                Duration of sent video in seconds

            width (``int``, *optional*):
                Video width

            height (``int``, *optional*):
                Video height

            self_destruct_type (:class:`~pytdbot.types.MessageSelfDestructType`, *optional*):
                Video self-destruct type; pass null if none; private chats only

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``False``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            has_spoiler (``bool``, *optional*):
                True, if the photo preview must be covered by a spoiler animation; not supported in secret chats

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup


        Returns:
            :class:`~pytdbot.types.Message`
        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        if isinstance(video, str):
            video = InputFileRemote(id=video)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageVideo(
                video=InputVideo(
                    video=video,
                    thumbnail=thumbnail,
                    added_sticker_file_ids=added_sticker_file_ids,
                    duration=duration,
                    width=width,
                    height=height,
                    supports_streaming=supports_streaming,
                ),
                caption=caption,
                self_destruct_type=self_destruct_type,
                has_spoiler=has_spoiler,
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendVideoNote(
        self,
        chat_id: int,
        video_note: InputFile | str,
        thumbnail: InputThumbnail = None,
        duration: int = 0,
        length: int = 0,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send video note to chat

        Parameters:
            chat_id (``int``):
                Target chat

            video_note (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                Video note to send

            thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Thumbnail of the video note to be set

            duration (``int``, *optional*):
                Duration of sent video note in seconds

            length (``int``, *optional*):
                Video width and height

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``False``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message`

        """

        if isinstance(video_note, str):
            video_note = InputFileRemote(id=video_note)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageVideoNote(
                video_note=InputVideoNote(
                    video_note=video_note,
                    thumbnail=thumbnail,
                    duration=duration,
                    length=length,
                ),
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendVoice(
        self,
        chat_id: int,
        voice: InputFile | str,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        duration: int = 0,
        waveform: bytes = None,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send voice to chat

        Parameters:
            chat_id (``int``):
                Target chat

            voice (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                Voice to send

            caption (``str``, *optional*):
                Voice caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to send a caption without parsing entities, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Parse mode for the caption. Default is None

            duration (``int``, *optional*):
                Duration of sent voice in seconds

            waveform (`bytes`, *optional*):
                Waveform representation of the voice note, in 5-bit format

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``False``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup


        Returns:
            :class:`~pytdbot.types.Message`
        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        if isinstance(voice, str):
            voice = InputFileRemote(id=voice)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageVoiceNote(
                voice_note=InputVoiceNote(
                    voice_note=voice,
                    duration=duration,
                    waveform=waveform,
                ),
                caption=caption,
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendSticker(
        self,
        chat_id: int,
        sticker: InputFile | str,
        emoji: str = None,
        thumbnail: InputThumbnail = None,
        width: int = 0,
        height: int = 0,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Send sticker to chat

        Parameters:
            chat_id (``int``):
                Target chat

            sticker (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                Sticker to send

            emoji (``str``, *optional*):
                Emoji associated with the sticker

            thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Sticker thumbnail

            width (``int``, *optional*):
                Sticker width

            height (``int``, *optional*):
                Sticker height

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``False``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup


        Returns:
            :class:`~pytdbot.types.Message`
        """

        if isinstance(sticker, str):
            sticker = InputFileRemote(id=sticker)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageSticker(
                sticker=InputSticker(
                    sticker=sticker,
                    thumbnail=thumbnail,
                    width=width,
                    height=height,
                ),
                emoji=emoji,
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def sendCopy(
        self,
        chat_id: int,
        from_chat_id: int,
        message_id: int,
        in_game_share: bool = None,
        replace_caption: bool = None,
        new_caption: str = None,
        new_caption_entities: list = None,
        parse_mode: str = None,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ) -> Error | Message:
        r"""Copy message to chat

        Parameters:
            chat_id (``int``):
                Target chat

            from_chat_id (``int``):
                Identifier for the chat this forwarded message came from

            message_id (``int``):
                Identifier of the message to forward

            in_game_share (``bool``, *optional*):
                True, if a game message is being shared from a launched game; applies only to game messages

            replace_caption (``bool``, *optional*):
                True, if media caption of the message copy needs to be replaced

            new_caption (``str``, *optional*):
                New caption of the message copy

            new_caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects representing entities in the new caption

            parse_mode (``str``, *optional*):
                Mode for parsing entities in the new caption

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``False``

            protect_content (``bool``, *optional*):
                If True, the content of the message must be protected from forwarding and saving

            allow_paid_broadcast (``bool``, *optional*):
                Pass true to allow the message to ignore regular broadcast limits for a small fee; for bots only. Default is ``False``

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            quote (:class:`~pytdbot.types.InputTextQuote`, *optional*):
                Chosen quote from the replied message; may be null if none

            reply_to (:class:`~pytdbot.types.InputMessageReplyTo`, *optional*):
                Information about the message or the story this message is replying to; may be null if none

            reply_to_message_id (``int``, *optional*):
                Identifier of the message to reply. Ignored if ``reply_to`` is specified

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            callback_query_id (``int``, *optional*):
                Identifier of the callback query which triggered the message; for Ephemeral messages only

            replace_callback_query_message (``bool``, *optional*):
                Pass true if the ephemeral message must replace the message from which the callback query originated. Default is ``False``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup


        Returns:
            :class:`~pytdbot.types.Message`
        """

        parse_mode = parse_mode or self.default_parse_mode
        if new_caption_entities and isinstance(new_caption_entities, list):
            caption = FormattedText(text=new_caption, entities=new_caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(new_caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=new_caption)

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageForwarded(
                from_chat_id=from_chat_id,
                message_id=message_id,
                in_game_share=in_game_share,
                copy_options=MessageCopyOptions(
                    send_copy=True, replace_caption=replace_caption, new_caption=caption
                ),
            ),
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            topic_id=topic_id,
            quote=quote,
            reply_to=reply_to,
            reply_to_message_id=reply_to_message_id,
            receiver_user_id=receiver_user_id,
            callback_query_id=callback_query_id,
            replace_callback_query_message=replace_callback_query_message,
            reply_markup=reply_markup,
        )

    async def forwardMessage(
        self,
        chat_id: int,
        from_chat_id: int,
        message_id: int,
        topic_id: MessageTopic = None,
        in_game_share: bool = False,
        disable_notification: bool = False,
    ):
        r"""Forward message to chat

        Parameters:
            chat_id (``int``):
                Target chat

            from_chat_id (``int``):
                Identifier for the chat this forwarded message came from

            message_id (``int``):
                Identifier of the message to forward

            topic_id (:class:`~pytdbot.types.MessageTopic`, *optional*):
                Topic in which the message will be sent; pass null if none

            in_game_share (``bool``, *optional*):
                True, if a game message is being shared from a launched game; applies only to game messages

            disable_notification (``bool``, *optional*):
                If True, disable notification for the message. Default is ``False``

        Returns:
            :class:`~pytdbot.types.Message`
        """

        return await self.sendMessageWithContent(
            chat_id=chat_id,
            content=InputMessageForwarded(
                from_chat_id=from_chat_id,
                message_id=message_id,
                in_game_share=in_game_share,
            ),
            topic_id=topic_id,
            disable_notification=disable_notification,
        )

    async def editTextMessage(
        self,
        *,
        chat_id: int = 0,
        text: str,
        message_id: int = 0,
        ephemeral_message_id: int = 0,
        receiver_user_id: int = 0,
        inline_message_id: str = None,
        parse_mode: str = None,
        entities: list = None,
        disable_web_page_preview: bool = False,
        url: str = None,
        force_small_media: bool = None,
        force_large_media: bool = None,
        show_above_text: bool = None,
        reply_markup: ReplyMarkup = None,
    ) -> Error | Message | Ok:
        r"""Edit text message

        Parameters:
            chat_id (``int``):
                Chat identifier

            text (``str``):
                New text of the message

            message_id (``int``):
                Message identifier in the chat

            ephemeral_message_id (``int``, *optional*):
                Identifier of the message to be deleted; for Ephemeral messages only

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            inline_message_id (``str``, *optional*):
                Identifier of the inline message. When set, ``chat_id`` is ignored

            parse_mode (``str``, *optional*):
                Mode for parsing entities in the message text

            entities (``list``, *optional*):
                List of ``MessageEntity`` objects representing entities that may appear in the message text

            disable_web_page_preview (``bool``, *optional*):
                Disables link previews for links in this message. Default is ``False``

            url (``str``, *optional*):
                URL to use for link preview. If empty, then the first URL found in the message text will be used. Default is ``None``

            force_small_media (``bool``, *optional*):
                True, if shown media preview must be small; ignored in secret chats or if the URL isn't explicitly specified. Default is ``None``

            force_large_media (``bool``, *optional*):
                True, if shown media preview must be large; ignored in secret chats or if the URL isn't explicitly specified. Default is ``None``

            show_above_text (``bool``, *optional*):
                True, if link preview must be shown above message text; otherwise, the link preview will be shown below the message text; ignored in secret chats. Default is ``None``

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message` or :class:`~pytdbot.types.Ok` for Ephemeral and inline messages
        """

        if not inline_message_id and not self.use_message_database:
            load_message = await self.getMessage(chat_id=chat_id, message_id=message_id)
            if isinstance(load_message, Error):
                return load_message

        parse_mode = parse_mode or self.default_parse_mode
        if entities and isinstance(entities, list):
            text = FormattedText(text=text, entities=entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(text, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            text = parse
        else:
            text = FormattedText(text=text)

        if inline_message_id:
            return await self.editInlineMessageText(
                inline_message_id=inline_message_id,
                reply_markup=reply_markup
                if isinstance(reply_markup, ReplyMarkup)
                else None,
                input_message_content=InputMessageText(
                    text=text,
                    link_preview_options=LinkPreviewOptions(
                        is_disabled=disable_web_page_preview,
                        url=url,
                        force_small_media=force_small_media,
                        force_large_media=force_large_media,
                        show_above_text=show_above_text,
                    ),
                ),
            )

        if ephemeral_message_id:
            return await self.editEphemeralMessage(
                chat_id=chat_id,
                receiver_user_id=receiver_user_id,
                ephemeral_message_id=ephemeral_message_id,
                reply_markup=reply_markup,
                input_message_content=InputMessageText(
                    text=text,
                    link_preview_options=LinkPreviewOptions(
                        is_disabled=disable_web_page_preview,
                        url=url,
                        force_small_media=force_small_media,
                        force_large_media=force_large_media,
                        show_above_text=show_above_text,
                    ),
                ),
            )

        return await self.editMessageText(
            chat_id=chat_id,
            message_id=message_id,
            reply_markup=reply_markup
            if isinstance(reply_markup, ReplyMarkup)
            else None,
            input_message_content=InputMessageText(
                text=text,
                link_preview_options=LinkPreviewOptions(
                    is_disabled=disable_web_page_preview,
                    url=url,
                    force_small_media=force_small_media,
                    force_large_media=force_large_media,
                    show_above_text=show_above_text,
                ),
            ),
        )

    async def editRichMessage(
        self,
        *,
        chat_id: int = 0,
        message_id: int = 0,
        ephemeral_message_id: int = 0,
        inline_message_id: str = None,
        html: str = None,
        markdown: str = None,
        media: list[InputRichMessageMedia] = None,
        is_rtl: bool = False,
        detect_automatic_blocks: bool = False,
        receiver_user_id: int = 0,
        reply_markup: ReplyMarkup = None,
    ) -> Error | Message | Ok:
        r"""Edit rich message

        Parameters:
            chat_id (``int``):
                Chat identifier

            message_id (``int``):
                Message identifier in the chat

            ephemeral_message_id (``int``, *optional*):
                Identifier of the message to be deleted; for Ephemeral messages only

            inline_message_id (``str``, *optional*):
                Identifier of the inline message. When set, ``chat_id`` is ignored

            html (``str``, *optional*):
                New HTML content of the message

            markdown (``str``, *optional*):
                New Markdown content of the message

            media (list[:class:`~pytdbot.types.InputRichMessageMedia`], *optional*):
                Media used in the message

            is_rtl (``bool``, *optional*):
                Pass true if the message must be shown from right to left. Default is ``False``

            detect_automatic_blocks (``bool``, *optional*):
                Pass true to enable detection of URLs, email addresses and other automatic blocks. Default is ``False``

            receiver_user_id (``int``, *optional*):
                Identifier of the user who will receive the message; for Ephemeral messages only

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message` or :class:`~pytdbot.types.Ok` for Ephemeral and inline messages
        """

        if not message_id and not ephemeral_message_id and not inline_message_id:
            raise ValueError(
                "Either message_id, ephemeral_message_id or inline_message_id must be provided"
            )

        if not markdown and not html:
            raise ValueError("Either markdown or html must be provided")

        if markdown and html:
            raise ValueError("Only one of markdown or html can be provided")

        if not inline_message_id and not self.use_message_database:
            load_message = await self.getMessage(chat_id=chat_id, message_id=message_id)
            if isinstance(load_message, Error):
                return load_message

        if markdown:
            source = RichMessageSourceMarkdown(text=markdown, media=media)
        else:
            source = RichMessageSourceHtml(text=html, media=media)

        if inline_message_id:
            return await self.editInlineMessageText(
                inline_message_id=inline_message_id,
                reply_markup=reply_markup
                if isinstance(reply_markup, ReplyMarkup)
                else None,
                input_message_content=InputMessageRichMessage(
                    message=InputRichMessage(
                        source=source,
                        is_rtl=is_rtl,
                        detect_automatic_blocks=detect_automatic_blocks,
                    ),
                ),
            )

        if ephemeral_message_id:
            return await self.editEphemeralMessage(
                chat_id=chat_id,
                receiver_user_id=receiver_user_id,
                ephemeral_message_id=ephemeral_message_id,
                reply_markup=reply_markup,
                input_message_content=InputMessageRichMessage(
                    message=InputRichMessage(
                        source=source,
                        is_rtl=is_rtl,
                        detect_automatic_blocks=detect_automatic_blocks,
                    ),
                ),
            )

        return await self.editMessageText(
            chat_id=chat_id,
            message_id=message_id,
            reply_markup=reply_markup
            if isinstance(reply_markup, ReplyMarkup)
            else None,
            input_message_content=InputMessageRichMessage(
                message=InputRichMessage(
                    source=source,
                    is_rtl=is_rtl,
                    detect_automatic_blocks=detect_automatic_blocks,
                ),
            ),
        )

    async def editAnimationMessage(
        self,
        *,
        chat_id: int = 0,
        animation: InputFile | str,
        message_id: int = 0,
        ephemeral_message_id: int = 0,
        receiver_user_id: int = 0,
        inline_message_id: str = None,
        thumbnail: InputThumbnail = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        added_sticker_file_ids: list = None,
        duration: int = 0,
        width: int = 0,
        height: int = 0,
        show_caption_above_media: bool = False,
        has_spoiler: bool = False,
        reply_markup: ReplyMarkup = None,
    ) -> Error | Message | Ok:
        r"""Edit animation message; the message content is fully replaced

        Parameters:
            chat_id (``int``):
                Chat identifier

            animation (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                New animation of the message

            message_id (``int``):
                Message identifier in the chat

            ephemeral_message_id (``int``, *optional*):
                Identifier of the ephemeral message; for Ephemeral messages only

            receiver_user_id (``int``, *optional*):
                Identifier of the user who received the message; for Ephemeral messages only

            inline_message_id (``str``, *optional*):
                Identifier of the inline message. When set, ``chat_id`` is ignored

            thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Thumbnail of the animation to be set; not supported for remote files

            caption (``str``, *optional*):
                Animation caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to edit the caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            added_sticker_file_ids (``list``, *optional*):
                File identifiers of the stickers added to the animation, if applicable

            duration (``int``, *optional*):
                Duration of the animation, in seconds

            width (``int``, *optional*):
                Width of the animation

            height (``int``, *optional*):
                Height of the animation

            show_caption_above_media (``bool``, *optional*):
                True, if the caption must be shown above the animation; otherwise, the caption must be shown below the animation. Default is ``False``

            has_spoiler (``bool``, *optional*):
                True, if the animation preview must be covered by a spoiler animation; not supported in secret chats

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message` or :class:`~pytdbot.types.Ok` for Ephemeral and inline messages
        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        if isinstance(animation, str):
            animation = InputFileRemote(id=animation)

        return await self.editMessageWithContent(
            chat_id=chat_id,
            content=InputMessageAnimation(
                animation=InputAnimation(
                    animation=animation,
                    thumbnail=thumbnail,
                    added_sticker_file_ids=added_sticker_file_ids,
                    duration=duration,
                    width=width,
                    height=height,
                ),
                caption=caption,
                show_caption_above_media=show_caption_above_media,
                has_spoiler=has_spoiler,
            ),
            message_id=message_id,
            ephemeral_message_id=ephemeral_message_id,
            receiver_user_id=receiver_user_id,
            inline_message_id=inline_message_id,
            reply_markup=reply_markup,
        )

    async def editAudioMessage(
        self,
        *,
        chat_id: int = 0,
        audio: InputFile | str,
        message_id: int = 0,
        ephemeral_message_id: int = 0,
        receiver_user_id: int = 0,
        inline_message_id: str = None,
        album_cover_thumbnail: InputThumbnail = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        title: str = None,
        performer: str = None,
        duration: int = 0,
        reply_markup: ReplyMarkup = None,
    ) -> Error | Message | Ok:
        r"""Edit audio message; the message content is fully replaced

        Parameters:
            chat_id (``int``):
                Chat identifier

            audio (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                New audio of the message

            message_id (``int``):
                Message identifier in the chat

            ephemeral_message_id (``int``, *optional*):
                Identifier of the ephemeral message; for Ephemeral messages only

            receiver_user_id (``int``, *optional*):
                Identifier of the user who received the message; for Ephemeral messages only

            inline_message_id (``str``, *optional*):
                Identifier of the inline message. When set, ``chat_id`` is ignored

            album_cover_thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Thumbnail of the album cover to be set; not supported for remote files

            caption (``str``, *optional*):
                Audio caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to edit the caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            title (``str``, *optional*):
                Title of the audio

            performer (``str``, *optional*):
                Performer of the audio

            duration (``int``, *optional*):
                Duration of the audio, in seconds

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message` or :class:`~pytdbot.types.Ok` for Ephemeral and inline messages
        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        if isinstance(audio, str):
            audio = InputFileRemote(id=audio)

        return await self.editMessageWithContent(
            chat_id=chat_id,
            content=InputMessageAudio(
                audio=InputAudio(
                    audio=audio,
                    album_cover_thumbnail=album_cover_thumbnail,
                    title=title,
                    performer=performer,
                    duration=duration,
                ),
                caption=caption,
            ),
            message_id=message_id,
            ephemeral_message_id=ephemeral_message_id,
            receiver_user_id=receiver_user_id,
            inline_message_id=inline_message_id,
            reply_markup=reply_markup,
        )

    async def editDocumentMessage(
        self,
        *,
        chat_id: int = 0,
        document: InputFile | str,
        message_id: int = 0,
        ephemeral_message_id: int = 0,
        receiver_user_id: int = 0,
        inline_message_id: str = None,
        thumbnail: InputThumbnail = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        disable_content_type_detection: bool = True,
        reply_markup: ReplyMarkup = None,
    ) -> Error | Message | Ok:
        r"""Edit document message; the message content is fully replaced

        Parameters:
            chat_id (``int``):
                Chat identifier

            document (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                New document of the message

            message_id (``int``):
                Message identifier in the chat

            ephemeral_message_id (``int``, *optional*):
                Identifier of the ephemeral message; for Ephemeral messages only

            receiver_user_id (``int``, *optional*):
                Identifier of the user who received the message; for Ephemeral messages only

            inline_message_id (``str``, *optional*):
                Identifier of the inline message. When set, ``chat_id`` is ignored

            thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Thumbnail of the document to be set; not supported for remote files

            caption (``str``, *optional*):
                Document caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to edit the caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            disable_content_type_detection (``bool``, *optional*):
                If true, automatic file type detection will be disabled and the document will be always sent as file. Always true for files sent to secret chats

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message` or :class:`~pytdbot.types.Ok` for Ephemeral and inline messages
        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        if isinstance(document, str):
            document = InputFileRemote(id=document)

        return await self.editMessageWithContent(
            chat_id=chat_id,
            content=InputMessageDocument(
                document=InputDocument(
                    document=document,
                    thumbnail=thumbnail,
                    disable_content_type_detection=disable_content_type_detection,
                ),
                caption=caption,
            ),
            message_id=message_id,
            ephemeral_message_id=ephemeral_message_id,
            receiver_user_id=receiver_user_id,
            inline_message_id=inline_message_id,
            reply_markup=reply_markup,
        )

    async def editPhotoMessage(
        self,
        *,
        chat_id: int = 0,
        photo: InputFile | str,
        message_id: int = 0,
        ephemeral_message_id: int = 0,
        receiver_user_id: int = 0,
        inline_message_id: str = None,
        thumbnail: InputThumbnail = None,
        caption: str = None,
        caption_entities: list = None,
        parse_mode: str = None,
        added_sticker_file_ids: list = None,
        width: int = 0,
        height: int = 0,
        show_caption_above_media: bool = False,
        has_spoiler: bool = False,
        reply_markup: ReplyMarkup = None,
    ) -> Error | Message | Ok:
        r"""Edit photo message; the message content is fully replaced

        Parameters:
            chat_id (``int``):
                Chat identifier

            photo (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                New photo of the message

            message_id (``int``):
                Message identifier in the chat

            ephemeral_message_id (``int``, *optional*):
                Identifier of the ephemeral message; for Ephemeral messages only

            receiver_user_id (``int``, *optional*):
                Identifier of the user who received the message; for Ephemeral messages only

            inline_message_id (``str``, *optional*):
                Identifier of the inline message. When set, ``chat_id`` is ignored

            thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Thumbnail of the photo to be set; not supported for remote files

            caption (``str``, *optional*):
                Photo caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to edit the caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            added_sticker_file_ids (``list``, *optional*):
                List of file identifiers of added stickers

            width (``int``, *optional*):
                Photo width

            height (``int``, *optional*):
                Photo height

            show_caption_above_media (``bool``, *optional*):
                True, if the caption must be shown above the photo; otherwise, the caption must be shown below the photo. Default is ``False``

            has_spoiler (``bool``, *optional*):
                True, if the photo preview must be covered by a spoiler animation; not supported in secret chats

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message` or :class:`~pytdbot.types.Ok` for Ephemeral and inline messages
        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        if isinstance(photo, str):
            photo = InputFileRemote(id=photo)

        return await self.editMessageWithContent(
            chat_id=chat_id,
            content=InputMessagePhoto(
                photo=InputPhoto(
                    photo=photo,
                    thumbnail=thumbnail,
                    added_sticker_file_ids=added_sticker_file_ids,
                    width=width,
                    height=height,
                ),
                caption=caption,
                show_caption_above_media=show_caption_above_media,
                has_spoiler=has_spoiler,
            ),
            message_id=message_id,
            ephemeral_message_id=ephemeral_message_id,
            receiver_user_id=receiver_user_id,
            inline_message_id=inline_message_id,
            reply_markup=reply_markup,
        )

    async def editVideoMessage(
        self,
        *,
        chat_id: int = 0,
        video: InputFile | str,
        message_id: int = 0,
        ephemeral_message_id: int = 0,
        receiver_user_id: int = 0,
        inline_message_id: str = None,
        thumbnail: InputThumbnail = None,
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
        reply_markup: ReplyMarkup = None,
    ) -> Error | Message | Ok:
        r"""Edit video message; the message content is fully replaced

        Parameters:
            chat_id (``int``):
                Chat identifier

            video (:class:`~pytdbot.types.InputFileRemote` | :class:`~pytdbot.types.InputFileLocal` | ``str``):
                New video of the message

            message_id (``int``):
                Message identifier in the chat

            ephemeral_message_id (``int``, *optional*):
                Identifier of the ephemeral message; for Ephemeral messages only

            receiver_user_id (``int``, *optional*):
                Identifier of the user who received the message; for Ephemeral messages only

            inline_message_id (``str``, *optional*):
                Identifier of the inline message. When set, ``chat_id`` is ignored

            thumbnail (:class:`~pytdbot.types.InputThumbnail`, *optional*):
                Thumbnail of the video to be set; not supported for remote files

            caption (``str``, *optional*):
                Video caption

            caption_entities (``list``, *optional*):
                List of ``MessageEntity`` objects to parse in the caption. If you want to edit the caption with formatting, use ``parse_mode`` instead

            parse_mode (``str``, *optional*):
                Mode for parsing entities. Default is ``markdown``

            added_sticker_file_ids (``list``, *optional*):
                List of file identifiers of added stickers

            supports_streaming (``bool``, *optional*):
                True, if the video should be tried to be streamed

            duration (``int``, *optional*):
                Duration of sent video in seconds

            width (``int``, *optional*):
                Video width

            height (``int``, *optional*):
                Video height

            show_caption_above_media (``bool``, *optional*):
                True, if the caption must be shown above the video; otherwise, the caption must be shown below the video. Default is ``False``

            has_spoiler (``bool``, *optional*):
                True, if the video preview must be covered by a spoiler animation; not supported in secret chats

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message` or :class:`~pytdbot.types.Ok` for Ephemeral and inline messages
        """

        parse_mode = parse_mode or self.default_parse_mode
        if isinstance(caption_entities, list):
            caption = FormattedText(text=caption, entities=caption_entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, Error):
                return parse
            caption = parse
        else:
            caption = FormattedText(text=caption)

        if isinstance(video, str):
            video = InputFileRemote(id=video)

        return await self.editMessageWithContent(
            chat_id=chat_id,
            content=InputMessageVideo(
                video=InputVideo(
                    video=video,
                    thumbnail=thumbnail,
                    added_sticker_file_ids=added_sticker_file_ids,
                    duration=duration,
                    width=width,
                    height=height,
                    supports_streaming=supports_streaming,
                ),
                caption=caption,
                show_caption_above_media=show_caption_above_media,
                has_spoiler=has_spoiler,
            ),
            message_id=message_id,
            ephemeral_message_id=ephemeral_message_id,
            receiver_user_id=receiver_user_id,
            inline_message_id=inline_message_id,
            reply_markup=reply_markup,
        )

    async def editWidgetData(
        self,
        chat_id: int,
        message_id: int,
        *,
        public_data: str = None,
        chat_data: str = None,
    ) -> Error | Ok:
        r"""Edit data of a widget sent by the bot; for bots only

        Parameters:
            chat_id (``int``):
                The chat the message belongs to

            message_id (``int``):
                Identifier of the widget message

            public_data (``str``, *optional*):
                New public data of the widget

            chat_data (``str``, *optional*):
                New data of the widget, which is specific to the chat

        Returns:
            :class:`~pytdbot.types.Ok`
        """

        if public_data is None and chat_data is None:
            raise ValueError("Either public_data or chat_data must be provided")

        return await self.editMessageWidgetData(
            chat_id=chat_id,
            message_id=message_id,
            edit_public_data=public_data is not None,
            public_data=public_data or "",
            edit_chat_data=chat_data is not None,
            chat_data=chat_data or "",
        )

    async def editInlineWidgetData(
        self,
        inline_message_id: str,
        *,
        public_data: str = None,
        chat_data: str = None,
    ) -> Error | Ok:
        r"""Edit data of a widget in an inline message sent via the bot; for bots only

        Parameters:
            inline_message_id (``str``):
                Identifier of the inline message

            public_data (``str``, *optional*):
                New public data of the widget

            chat_data (``str``, *optional*):
                New data of the widget, which is specific to the chat

        Returns:
            :class:`~pytdbot.types.Ok`
        """

        if public_data is None and chat_data is None:
            raise ValueError("Either public_data or chat_data must be provided")

        return await self.editInlineMessageWidgetData(
            inline_message_id=inline_message_id,
            edit_public_data=public_data is not None,
            public_data=public_data or "",
            edit_chat_data=chat_data is not None,
            chat_data=chat_data or "",
        )

    async def editMessageWithContent(
        self,
        chat_id: int,
        content: InputMessageContent,
        message_id: int = 0,
        ephemeral_message_id: int = 0,
        receiver_user_id: int = 0,
        inline_message_id: str = None,
        reply_markup: ReplyMarkup = None,
    ) -> Error | Message | Ok:
        r"""Edit message content

        Parameters:
            chat_id (``int``):
                Chat identifier

            content (:class:`~pytdbot.types.InputMessageContent`):
                New content of the message. Must be one of the following types: inputMessageAnimation, inputMessageAudio, inputMessageDocument, inputMessagePhoto, or inputMessageVideo

            message_id (``int``):
                Message identifier in the chat

            ephemeral_message_id (``int``, *optional*):
                Identifier of the ephemeral message; for Ephemeral messages only

            receiver_user_id (``int``, *optional*):
                Identifier of the user who received the message; for Ephemeral messages only

            inline_message_id (``str``, *optional*):
                Identifier of the inline message. When set, ``chat_id`` is ignored

            reply_markup (:class:`~pytdbot.types.ReplyMarkupInlineKeyboard` | :class:`~pytdbot.types.ReplyMarkupShowKeyboard` | :class:`~pytdbot.types.ReplyMarkupForceReply` | :class:`~pytdbot.types.ReplyMarkupRemoveKeyboard`, *optional*):
                The message reply markup

        Returns:
            :class:`~pytdbot.types.Message` or :class:`~pytdbot.types.Ok` for Ephemeral and inline messages
        """

        if not message_id and not ephemeral_message_id and not inline_message_id:
            raise ValueError(
                "Either message_id, ephemeral_message_id or inline_message_id must be provided"
            )

        reply_markup = reply_markup if isinstance(reply_markup, ReplyMarkup) else None

        if inline_message_id:
            return await self.editInlineMessageMedia(
                inline_message_id=inline_message_id,
                reply_markup=reply_markup,
                input_message_content=content,
            )

        if ephemeral_message_id:
            return await self.editEphemeralMessage(
                chat_id=chat_id,
                receiver_user_id=receiver_user_id,
                ephemeral_message_id=ephemeral_message_id,
                reply_markup=reply_markup,
                input_message_content=content,
            )

        if not self.use_message_database:
            load_message = await self.getMessage(chat_id=chat_id, message_id=message_id)
            if isinstance(load_message, Error):
                return load_message

        return await self.editMessageMedia(
            chat_id=chat_id,
            message_id=message_id,
            reply_markup=reply_markup,
            input_message_content=content,
        )

    async def sendMessageWithContent(
        self,
        chat_id: int,
        content: InputMessageContent,
        disable_notification: bool = False,
        protect_content: bool = False,
        allow_paid_broadcast: bool = False,
        topic_id: MessageTopic = None,
        quote: InputTextQuote = None,
        reply_to: InputMessageReplyTo = None,
        reply_to_message_id: int = 0,
        receiver_user_id: int = 0,
        callback_query_id: int = 0,
        replace_callback_query_message: bool = False,
        reply_markup: (
            ReplyMarkupInlineKeyboard
            | ReplyMarkupShowKeyboard
            | ReplyMarkupForceReply
            | ReplyMarkupRemoveKeyboard
        ) = None,
    ):
        if isinstance(reply_to_message_id, int) and reply_to_message_id > 0:
            reply_to = InputMessageReplyToMessage(
                message_id=reply_to_message_id, quote=quote
            )

        if self.load_messages_before_reply and isinstance(
            reply_to, InputMessageReplyToMessage
        ):
            await self.getMessage(chat_id=chat_id, message_id=reply_to.message_id)

        if callback_query_id and not topic_id and not reply_to:
            res = await self.replyToCallbackQueryWithEphemeralMessage(
                callback_query_id=callback_query_id,
                replace_callback_query_message=replace_callback_query_message,
                protect_content=protect_content,
                reply_markup=reply_markup,
                input_message_content=content,
            )
        elif not receiver_user_id and not callback_query_id:
            res = await self.sendMessage(
                chat_id=chat_id,
                topic_id=topic_id,
                reply_to=reply_to,
                options=MessageSendOptions(
                    disable_notification=disable_notification,
                    protect_content=protect_content,
                    allow_paid_broadcast=allow_paid_broadcast,
                ),
                reply_markup=reply_markup
                if isinstance(reply_markup, ReplyMarkup)
                else None,
                input_message_content=content,
            )
        else:
            res = await self.sendEphemeralMessage(
                chat_id=chat_id,
                topic_id=topic_id,
                receiver_user_id=receiver_user_id,
                callback_query_id=callback_query_id,
                replace_callback_query_message=replace_callback_query_message,
                reply_to=reply_to,
                protect_content=protect_content,
                reply_markup=reply_markup,
                input_message_content=content,
            )

        if isinstance(res, Error):
            return res

        if res.sending_state is None:
            return res

        return await self._create_request_future(None, f"{res.chat_id}:{res.id}")

    async def createStarsInvoice(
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
    ) -> Error | HttpUrl:
        r"""Create an invoice link for Telegram Stars

        Parameters:
            title (``str``):
                Product title; 1-32 characters

            amount (``int``):
                Amount of Telegram Stars to be paid

            payload (``bytes``):
                The invoice payload

            description (``str``, *optional*):
                Product description; 0-255 characters

            subscription_period (``int``, *optional*):
                The number of seconds between consecutive Telegram Star debiting for subscription invoices; 0 if the invoice doesn't create subscription

            start_parameter (``str``, *optional*):
                Unique invoice bot deep link parameter for the generation of this invoice. If empty, it would be possible to pay directly from forwards of the invoice message

            photo_url (``str``, *optional*):
                Product photo URL; optional

            photo_size (``int``, *optional*):
                Product photo size

            photo_width (``int``, *optional*):
                Product photo width

            photo_height (``int``, *optional*):
                Product photo height

            recurring_payment_terms_of_service_url (``str``, *optional*):
                An HTTP URL with terms of service for recurring payments. If non-empty, the invoice payment will result in recurring payments and the user must accept the terms of service before allowed to pay

            terms_of_service_url (``str``, *optional*):
                An HTTP URL with terms of service for non-recurring payments. If non-empty, then the user must accept the terms of service before allowed to pay

        Returns:
            :class:`~pytdbot.types.HttpUrl`
        """

        return await self.createInvoiceLink(
            invoice=InputMessageInvoice(
                invoice=Invoice(
                    currency="XTR",
                    price_parts=[
                        LabeledPricePart(
                            label="",
                            amount=amount,
                        )
                    ],
                    subscription_period=subscription_period,
                    recurring_payment_terms_of_service_url=recurring_payment_terms_of_service_url,
                    terms_of_service_url=terms_of_service_url,
                ),
                title=title,
                description=description,
                photo_url=photo_url,
                photo_size=photo_size,
                photo_width=photo_width,
                photo_height=photo_height,
                payload=payload,
                start_parameter=start_parameter,
            )
        )

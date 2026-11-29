from __future__ import annotations

import pytdbot


class InlineMessageIdBoundMethods:
    def __init__(self):
        self._client: pytdbot.Client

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
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Edit text of the inline message. Shortcut for :meth:`~pytdbot.Client.editTextMessage`"""

        return await self._client.editTextMessage(
            inline_message_id=self.id,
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
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Edit rich message of the inline message. Shortcut for :meth:`~pytdbot.Client.editRichMessage`"""

        return await self._client.editRichMessage(
            inline_message_id=self.id,
            html=html,
            markdown=markdown,
            media=media,
            is_rtl=is_rtl,
            detect_automatic_blocks=detect_automatic_blocks,
            reply_markup=reply_markup,
        )

    async def edit_caption(
        self,
        caption: str,
        caption_entities: list[pytdbot.types.TextEntity] = None,
        parse_mode: str = None,
        show_caption_above_media: bool | None = None,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Edit caption of the inline message. Shortcut for :meth:`~pytdbot.Client.editInlineMessageCaption`"""

        parse_mode = parse_mode or self._client.default_parse_mode
        if isinstance(caption_entities, list):
            caption = pytdbot.types.FormattedText(
                text=caption, entities=caption_entities
            )
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self._client.parseText(caption, parse_mode=parse_mode)
            if isinstance(parse, pytdbot.types.Error):
                return parse
            caption = parse
        else:
            caption = pytdbot.types.FormattedText(text=caption)

        return await self._client.editInlineMessageCaption(
            inline_message_id=self.id,
            caption=caption,
            show_caption_above_media=show_caption_above_media,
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
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Edit animation of the inline message. Shortcut for :meth:`~pytdbot.Client.editAnimationMessage`"""

        return await self._client.editAnimationMessage(
            inline_message_id=self.id,
            animation=animation,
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
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Edit audio of the inline message. Shortcut for :meth:`~pytdbot.Client.editAudioMessage`"""

        return await self._client.editAudioMessage(
            inline_message_id=self.id,
            audio=audio,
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
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Edit document of the inline message. Shortcut for :meth:`~pytdbot.Client.editDocumentMessage`"""

        return await self._client.editDocumentMessage(
            inline_message_id=self.id,
            document=document,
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
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Edit photo of the inline message. Shortcut for :meth:`~pytdbot.Client.editPhotoMessage`"""

        return await self._client.editPhotoMessage(
            inline_message_id=self.id,
            photo=photo,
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
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Edit video of the inline message. Shortcut for :meth:`~pytdbot.Client.editVideoMessage`"""

        return await self._client.editVideoMessage(
            inline_message_id=self.id,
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
            show_caption_above_media=show_caption_above_media,
            has_spoiler=has_spoiler,
            reply_markup=reply_markup,
        )

    async def edit_reply_markup(
        self, reply_markup: pytdbot.types.ReplyMarkup | None
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Edit reply markup of the inline message. Shortcut for :meth:`~pytdbot.Client.editInlineMessageReplyMarkup`"""

        return await self._client.editInlineMessageReplyMarkup(
            inline_message_id=self.id, reply_markup=reply_markup
        )

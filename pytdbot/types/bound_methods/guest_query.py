from __future__ import annotations

import pytdbot


class GuestQueryBoundMethods:
    def __init__(self):
        self._client: pytdbot.Client

    async def answer(
        self, result: pytdbot.types.InputInlineQueryResult
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with an inline result. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`"""

        return await self._client.answerGuestQuery(
            guest_query_id=self.id, result=result
        )

    async def answer_text(
        self,
        text: str,
        title: str,
        result_id: str = "0",
        url: str = "",
        description: str = "",
        thumbnail_url: str = "",
        thumbnail_width: int = 0,
        thumbnail_height: int = 0,
        entities: list[pytdbot.types.TextEntity] = None,
        parse_mode: str = None,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with a text message shown as an article. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`"""

        parse_mode = parse_mode or self._client.default_parse_mode
        if isinstance(entities, list):
            text = pytdbot.types.FormattedText(text=text, entities=entities)
        elif parse_mode and isinstance(parse_mode, str):
            parse = await self._client.parseText(text, parse_mode=parse_mode)
            if isinstance(parse, pytdbot.types.Error):
                return parse
            text = parse
        else:
            text = pytdbot.types.FormattedText(text=text)

        return await self.answer(
            pytdbot.types.InputInlineQueryResultArticle(
                id=result_id,
                url=url,
                title=title,
                description=description,
                thumbnail_url=thumbnail_url,
                thumbnail_width=thumbnail_width,
                thumbnail_height=thumbnail_height,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessageText(text=text),
            )
        )

    async def answer_rich_message(
        self,
        title: str,
        *,
        html: str = None,
        markdown: str = None,
        media: list[pytdbot.types.InputRichMessageMedia] = None,
        is_rtl: bool = False,
        detect_automatic_blocks: bool = False,
        result_id: str = "0",
        url: str = "",
        description: str = "",
        thumbnail_url: str = "",
        thumbnail_width: int = 0,
        thumbnail_height: int = 0,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with a rich message shown as an article. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`"""

        if not markdown and not html:
            raise ValueError("Either markdown or html must be provided")

        if markdown and html:
            raise ValueError("Only one of markdown or html can be provided")

        if markdown:
            source = pytdbot.types.RichMessageSourceMarkdown(text=markdown, media=media)
        else:
            source = pytdbot.types.RichMessageSourceHtml(text=html, media=media)

        return await self.answer(
            pytdbot.types.InputInlineQueryResultArticle(
                id=result_id,
                url=url,
                title=title,
                description=description,
                thumbnail_url=thumbnail_url,
                thumbnail_width=thumbnail_width,
                thumbnail_height=thumbnail_height,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessageRichMessage(
                    message=pytdbot.types.InputRichMessage(
                        source=source,
                        is_rtl=is_rtl,
                        detect_automatic_blocks=detect_automatic_blocks,
                    )
                ),
            )
        )

    async def answer_animation(
        self,
        video_url: str,
        video_mime_type: str,
        caption: str = None,
        caption_entities: list[pytdbot.types.TextEntity] = None,
        parse_mode: str = None,
        title: str = "",
        thumbnail_url: str = "",
        thumbnail_mime_type: str = None,
        video_duration: int = 0,
        video_width: int = 0,
        video_height: int = 0,
        show_caption_above_media: bool = False,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
        result_id: str = "0",
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with an animation by URL. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`

        The animation is taken from ``video_url``; the message content only carries the caption
        """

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

        return await self.answer(
            pytdbot.types.InputInlineQueryResultAnimation(
                id=result_id,
                title=title,
                thumbnail_url=thumbnail_url,
                thumbnail_mime_type=thumbnail_mime_type,
                video_url=video_url,
                video_mime_type=video_mime_type,
                video_duration=video_duration,
                video_width=video_width,
                video_height=video_height,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessageAnimation(
                    animation=pytdbot.types.InputAnimation(
                        animation=pytdbot.types.InputFileRemote(id="")
                    ),
                    caption=caption,
                    show_caption_above_media=show_caption_above_media,
                ),
            )
        )

    async def answer_audio(
        self,
        audio_url: str,
        caption: str = None,
        caption_entities: list[pytdbot.types.TextEntity] = None,
        parse_mode: str = None,
        title: str = "",
        performer: str = "",
        audio_duration: int = 0,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
        result_id: str = "0",
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with an audio file by URL. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`

        The audio is taken from ``audio_url``; the message content only carries the caption
        """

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

        return await self.answer(
            pytdbot.types.InputInlineQueryResultAudio(
                id=result_id,
                title=title,
                performer=performer,
                audio_url=audio_url,
                audio_duration=audio_duration,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessageAudio(
                    audio=pytdbot.types.InputAudio(
                        audio=pytdbot.types.InputFileRemote(id="")
                    ),
                    caption=caption,
                ),
            )
        )

    async def answer_document(
        self,
        document_url: str,
        mime_type: str,
        caption: str = None,
        caption_entities: list[pytdbot.types.TextEntity] = None,
        parse_mode: str = None,
        title: str = "",
        description: str = "",
        thumbnail_url: str = "",
        thumbnail_width: int = 0,
        thumbnail_height: int = 0,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
        result_id: str = "0",
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with a file by URL. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`

        The file is taken from ``document_url``; the message content only carries the caption
        """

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

        return await self.answer(
            pytdbot.types.InputInlineQueryResultDocument(
                id=result_id,
                title=title,
                description=description,
                document_url=document_url,
                mime_type=mime_type,
                thumbnail_url=thumbnail_url,
                thumbnail_width=thumbnail_width,
                thumbnail_height=thumbnail_height,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessageDocument(
                    document=pytdbot.types.InputDocument(
                        document=pytdbot.types.InputFileRemote(id="")
                    ),
                    caption=caption,
                ),
            )
        )

    async def answer_photo(
        self,
        photo_url: str,
        caption: str = None,
        caption_entities: list[pytdbot.types.TextEntity] = None,
        parse_mode: str = None,
        title: str = "",
        description: str = "",
        thumbnail_url: str = "",
        photo_width: int = 0,
        photo_height: int = 0,
        show_caption_above_media: bool = False,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
        result_id: str = "0",
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with a photo by URL. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`

        The photo is taken from ``photo_url``; the message content only carries the caption
        """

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

        return await self.answer(
            pytdbot.types.InputInlineQueryResultPhoto(
                id=result_id,
                title=title,
                description=description,
                thumbnail_url=thumbnail_url,
                photo_url=photo_url,
                photo_width=photo_width,
                photo_height=photo_height,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessagePhoto(
                    photo=pytdbot.types.InputPhoto(
                        photo=pytdbot.types.InputFileRemote(id="")
                    ),
                    caption=caption,
                    show_caption_above_media=show_caption_above_media,
                ),
            )
        )

    async def answer_video(
        self,
        video_url: str,
        mime_type: str,
        caption: str = None,
        caption_entities: list[pytdbot.types.TextEntity] = None,
        parse_mode: str = None,
        title: str = "",
        description: str = "",
        thumbnail_url: str = "",
        video_width: int = 0,
        video_height: int = 0,
        video_duration: int = 0,
        show_caption_above_media: bool = False,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
        result_id: str = "0",
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with a video by URL. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`

        The video is taken from ``video_url``; the message content only carries the caption
        """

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

        return await self.answer(
            pytdbot.types.InputInlineQueryResultVideo(
                id=result_id,
                title=title,
                description=description,
                thumbnail_url=thumbnail_url,
                video_url=video_url,
                mime_type=mime_type,
                video_width=video_width,
                video_height=video_height,
                video_duration=video_duration,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessageVideo(
                    video=pytdbot.types.InputVideo(
                        video=pytdbot.types.InputFileRemote(id="")
                    ),
                    caption=caption,
                    show_caption_above_media=show_caption_above_media,
                ),
            )
        )

    async def answer_voice_note(
        self,
        voice_note_url: str,
        caption: str = None,
        caption_entities: list[pytdbot.types.TextEntity] = None,
        parse_mode: str = None,
        title: str = "",
        voice_note_duration: int = 0,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
        result_id: str = "0",
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with a voice note by URL. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`

        The voice note is taken from ``voice_note_url``; the message content only carries the caption
        """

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

        return await self.answer(
            pytdbot.types.InputInlineQueryResultVoiceNote(
                id=result_id,
                title=title,
                voice_note_url=voice_note_url,
                voice_note_duration=voice_note_duration,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessageVoiceNote(
                    voice_note=pytdbot.types.InputVoiceNote(
                        voice_note=pytdbot.types.InputFileRemote(id="")
                    ),
                    caption=caption,
                ),
            )
        )

    async def answer_sticker(
        self,
        sticker_url: str,
        thumbnail_url: str = "",
        sticker_width: int = 0,
        sticker_height: int = 0,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
        result_id: str = "0",
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with a sticker. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`

        ``sticker_url`` must be a sticker file identifier; TDLib rejects a value that contains a dot
        """

        return await self.answer(
            pytdbot.types.InputInlineQueryResultSticker(
                id=result_id,
                thumbnail_url=thumbnail_url,
                sticker_url=sticker_url,
                sticker_width=sticker_width,
                sticker_height=sticker_height,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessageSticker(
                    sticker=pytdbot.types.InputSticker(
                        sticker=pytdbot.types.InputFileRemote(id="")
                    )
                ),
            )
        )

    async def answer_location(
        self,
        location: pytdbot.types.Location,
        live_period: int = 0,
        title: str = "",
        thumbnail_url: str = "",
        thumbnail_width: int = 0,
        thumbnail_height: int = 0,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
        result_id: str = "0",
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with a location. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`"""

        return await self.answer(
            pytdbot.types.InputInlineQueryResultLocation(
                id=result_id,
                location=location,
                live_period=live_period,
                title=title,
                thumbnail_url=thumbnail_url,
                thumbnail_width=thumbnail_width,
                thumbnail_height=thumbnail_height,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessageLocation(
                    location=location
                ),
            )
        )

    async def answer_venue(
        self,
        venue: pytdbot.types.Venue,
        thumbnail_url: str = "",
        thumbnail_width: int = 0,
        thumbnail_height: int = 0,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
        result_id: str = "0",
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with a venue. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`"""

        return await self.answer(
            pytdbot.types.InputInlineQueryResultVenue(
                id=result_id,
                venue=venue,
                thumbnail_url=thumbnail_url,
                thumbnail_width=thumbnail_width,
                thumbnail_height=thumbnail_height,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessageVenue(venue=venue),
            )
        )

    async def answer_contact(
        self,
        contact: pytdbot.types.Contact,
        thumbnail_url: str = "",
        thumbnail_width: int = 0,
        thumbnail_height: int = 0,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
        result_id: str = "0",
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with a contact. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`"""

        return await self.answer(
            pytdbot.types.InputInlineQueryResultContact(
                id=result_id,
                contact=contact,
                thumbnail_url=thumbnail_url,
                thumbnail_width=thumbnail_width,
                thumbnail_height=thumbnail_height,
                reply_markup=reply_markup,
                input_message_content=pytdbot.types.InputMessageContact(
                    contact=contact
                ),
            )
        )

    async def answer_game(
        self,
        game_short_name: str,
        reply_markup: pytdbot.types.ReplyMarkup | None = None,
        result_id: str = "0",
    ) -> pytdbot.types.Error | pytdbot.types.InlineMessageId:
        r"""Answer to the guest query with a game. Shortcut for :meth:`~pytdbot.Client.answerGuestQuery`"""

        return await self.answer(
            pytdbot.types.InputInlineQueryResultGame(
                id=result_id,
                game_short_name=game_short_name,
                reply_markup=reply_markup,
            )
        )

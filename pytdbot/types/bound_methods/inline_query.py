from __future__ import annotations

import pytdbot


class InlineQueryBoundMethods:
    def __init__(self):
        self._client: pytdbot.Client

    async def answer(
        self,
        results: pytdbot.types.InputInlineQueryResult
        | list[pytdbot.types.InputInlineQueryResult],
        cache_time: int = 0,
        is_personal: bool = False,
        next_offset: str = "",
        button: pytdbot.types.InlineQueryResultsButton | None = None,
    ) -> pytdbot.types.Error | pytdbot.types.Ok:
        r"""Answer to the inline query with a list of results. Shortcut for :meth:`~pytdbot.Client.answerInlineQuery`

        A single result is accepted instead of a list. Pass ``next_offset`` for paging and read ``offset`` from the next query

        Parameters:
            results (:class:`~pytdbot.types.InputInlineQueryResult` | ``list``):
                The results of the query

            cache_time (``int``, *optional*):
                Allowed time to cache the results of the query, in seconds. Default is ``0``

            is_personal (``bool``, *optional*):
                Pass true if results may be cached and returned only for the user who sent the query. Default is ``False``

            next_offset (``str``, *optional*):
                Offset for the next inline query; pass an empty string if there are no more results. Default is ``""``

            button (:class:`~pytdbot.types.InlineQueryResultsButton`, *optional*):
                Button to be shown above inline query results
        """

        if isinstance(results, pytdbot.types.InputInlineQueryResult):
            results = [results]

        return await self._client.answerInlineQuery(
            inline_query_id=self.id,
            results=results,
            cache_time=cache_time,
            next_offset=next_offset,
            is_personal=is_personal,
            button=button,
        )

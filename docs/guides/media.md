---
description: Send photos, videos, files and albums from disk, a URL or a file id, and download what people send.
---

# Media and files

```python
await message.reply_photo(
    types.InputFileLocal(path="fountain.jpg"), caption="King Fahd's Fountain, Jeddah"
)
```

## Where the file comes from

| Source | Pass |
| --- | --- |
| A file on this computer | `types.InputFileLocal(path="fountain.jpg")` |
| A file that is already on Telegram | Its remote id, a string such as `message.remote_file_id` |
| A URL | The URL, a string that begins with `https://` |

!!! warning "A string is never a local path"
    `reply_photo("fountain.jpg")` does not read `fountain.jpg`. A string is a remote file id or a URL. Use `InputFileLocal` for files on disk.

Sending a remote id is the fastest, because nothing is uploaded again. Keep the id after the first upload and use it from then on:

```python
sent = await client.sendVideo(chat_id, types.InputFileLocal(path="intro.mp4"))
if sent:
    video_id = sent.remote_file_id
```

A remote id belongs to the bot or account that received it. Another bot cannot use it.

For bytes in memory, write them to a file first:

```python
import tempfile

with tempfile.NamedTemporaryFile(suffix=".txt") as file:
    file.write(b"Hello")
    file.flush()
    await message.reply_document(types.InputFileLocal(path=file.name))
```

This is safe because `await` returns only after the upload. On Windows, a temporary file cannot be opened twice, so pass `delete=False` and delete it yourself.

## Captions, covers and size

```python
await message.reply_video(
    types.InputFileLocal(path="intro.mp4"),
    caption="<b>Part one</b>",
    parse_mode="html",
    thumbnail=types.InputThumbnail(
        thumbnail=types.InputFileLocal(path="cover.jpg"), width=320, height=180
    ),
    duration=42,
    width=1920,
    height=1080,
    supports_streaming=True,
    has_spoiler=True,
)
```

TDLib does not open a video to measure it. Pass `duration`, `width` and `height` or the player shows the wrong size.

`reply_document` sends the file as it is. A photo sent with `reply_photo` is compressed.

## Albums

An album has 2 to 10 items. Files and music can only be grouped with their own kind.

```python
def photo(path: str, caption: str = "") -> types.InputMessagePhoto:
    return types.InputMessagePhoto(
        photo=types.InputPhoto(photo=types.InputFileLocal(path=path)),
        caption=types.FormattedText(text=caption),
    )


sent = await client.sendAlbum(chat_id, [photo("one.jpg", "Jeddah"), photo("two.jpg")])
```

Here you build the content yourself, so remote ids need [`InputFileRemote`][pytdbot.types.InputFileRemote]. The result is a [`Messages`][pytdbot.types.Messages] with one message for each item.

When someone sends you an album, each item arrives as its own message. They share the same `message.media_album_id`.

## Download

```python
@client.on_message()
async def save(client: Client, message: types.Message):
    if not message.remote_file_id:
        return
    file = await message.download()
    if not file:
        await message.reply_text(f"Download failed: {file.message}")
        return
    print("Saved to", file.path)
```

`download()` waits for the whole file and returns a [`LocalFile`][pytdbot.types.LocalFile]. For photos it takes the largest size. TDLib stores the file in `files_directory` and does not download it again while it is there.

Each kind of file has the same fields on the message:

| Field | What it is |
| --- | --- |
| `message.remote_file_id` | Send the file again with it. |
| `message.remote_unique_file_id` | The same for the same file, also between bots. Compare files with it, it cannot be sent. |
| `message.remote_file_size` | Size in bytes, `0` when unknown. |
| `message.remote_duration` | Length in seconds, as the sender wrote it. |

To download a file you only have the id of:

```python
file = await client.getRemoteFile(remote_file_id=remote_id)
if file:
    file = await file.download()
```

## Progress

Start the download without waiting, then follow [`updateFile`][pytdbot.types.UpdateFile]:

```python
@client.on_updateFile()
async def progress(client: Client, update: types.UpdateFile):
    file = update.file
    if file.local.is_downloading_active and file.size:
        print(f"{file.local.downloaded_size / file.size:.0%}")


@client.on_message()
async def start(client: Client, message: types.Message):
    if isinstance(message.content, types.MessageDocument):
        await message.download(synchronous=False)
```

Uploads report `file.remote.is_uploading_active` and `file.remote.uploaded_size` the same way.

## Free disk space

Downloaded files stay until you remove them. Delete one with `file.delete()`, or many at once:

```python
await client.optimizeStorage(size=1024**3, ttl=7 * 86400, count=-1, immunity_delay=3600)
```

This keeps at most 1 GB and removes files that nobody used for a week. `immunity_delay` protects files from the last hour.

Next: [Rich messages](rich-messages.md).

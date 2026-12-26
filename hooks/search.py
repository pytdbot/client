"""Index the text of the guides for the search, one entry for each heading."""

import json
import re
from html.parser import HTMLParser
from pathlib import Path

HEADINGS = {"h1", "h2", "h3"}
INLINE = {"a", "b", "code", "em", "i", "kbd", "span", "strong"}
SKIPPED = {"script", "style", "svg", "button"}


class Sections(HTMLParser):
    """Split a page into its headings and the text below each."""

    def __init__(self):
        super().__init__()
        self.sections = []
        self.heading = False
        self.skipped = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in HEADINGS:
            self.sections.append({"id": attrs.get("id", ""), "title": "", "text": ""})
            self.heading = True
        elif tag in SKIPPED or (tag == "a" and attrs.get("class") == "headerlink"):
            self.skipped += 1
        self.link = tag == "a" and attrs.get("class") == "headerlink"

    def handle_endtag(self, tag):
        if tag in HEADINGS:
            self.heading = False
        elif tag in SKIPPED or (tag == "a" and self.link):
            self.skipped -= 1
            self.link = False
        elif self.sections and not self.heading and tag not in INLINE:
            self.sections[-1]["text"] += " "

    def handle_data(self, data):
        if self.sections and not self.skipped:
            self.sections[-1]["title" if self.heading else "text"] += data


entries = []


def on_pre_build(config):
    entries.clear()


def on_page_context(context, page, config, nav):
    url = page.url
    if page.is_homepage or url.startswith("reference/"):
        return context
    parser = Sections()
    parser.feed(page.content)
    for position, section in enumerate(parser.sections):
        entries.append(
            {
                "url": f"{url}#{section['id']}" if position else url,
                "title": section["title"].strip(),
                "page": page.title if position else "",
                "text": re.sub(r"\s+", " ", section["text"]).strip(),
            }
        )
    return context


def on_post_build(config):
    folder = Path(config.site_dir, "search")
    folder.mkdir(exist_ok=True)
    folder.joinpath("guides.json").write_text(
        json.dumps(entries, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )

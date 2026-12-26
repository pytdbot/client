"""Add what a shared link shows, with the social card."""

import html
import json

from properdocs.plugins import event_priority


@event_priority(50)
def on_post_page(output, page, config):
    if not config.site_url:
        return output

    site = config.site_url.rstrip("/")
    title = (
        config.extra["home_title"]
        if page.is_homepage
        else page.meta.get("title") or page.title
    )
    description = page.meta.get("description") or config.site_description
    card = f"{site}/assets/brand/social-card.png"
    tags = {
        "og:type": "website",
        "og:site_name": config.site_name,
        "og:title": title,
        "og:description": description,
        "og:url": page.canonical_url or f"{site}/",
        "og:image": card,
        "og:image:type": "image/png",
        "og:image:width": "1200",
        "og:image:height": "630",
        "og:image:alt": f"Pytdbot. {config.extra['tagline']}",
    }
    lines = [
        f'<meta property="{name}" content="{html.escape(value)}">'
        for name, value in tags.items()
    ]
    lines.append('<meta name="twitter:card" content="summary_large_image">')

    if page.is_homepage:
        data = {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": config.site_name,
            "url": f"{site}/",
        }
        lines.append(f'<script type="application/ld+json">{json.dumps(data)}</script>')
    return output.replace("</head>", "\n".join(lines) + "\n</head>", 1)

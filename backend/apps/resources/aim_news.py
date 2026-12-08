import re
from html.parser import HTMLParser
from typing import NamedTuple
from urllib.error import URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen


AIM_NEWS_URL = "https://aim.gov.in/aim-in-news.php"
_RELEVANT_TERMS = re.compile(
    r"\b(atl|atal tinkering|tinkering|teacher|teachers|student|students|"
    r"school|schools|education|stem|curriculum|classes?\s+\d+)\b",
    re.IGNORECASE,
)
_PUBLISHED_RE = re.compile(
    r"Published on\s+(.+?)\s+by\s+(.+)",
    re.IGNORECASE,
)
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097f]")


class AimNewsItem(NamedTuple):
    title: str
    source_url: str
    published_on: str
    publisher: str
    language: str


class _NewsCardParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cards = []
        self.card = None
        self.card_depth = 0
        self.capture = None
        self.text = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if (
            tag == "div"
            and self.card is None
            and "card" in attributes.get("class", "").split()
            and "mb-4" in attributes.get("class", "").split()
        ):
            self.card = {"title": "", "paragraphs": [], "links": []}
            self.card_depth = 1
            return

        if self.card is None:
            return

        if tag == "div":
            self.card_depth += 1
        if tag == "a" and attributes.get("href"):
            self.card["links"].append(attributes["href"])
        if tag == "h4":
            self.capture = "title"
            self.text = []
        elif tag == "p":
            self.capture = "paragraph"
            self.text = []

    def handle_endtag(self, tag):
        if self.card is None:
            return

        if tag in ("h4", "p") and self.capture:
            value = " ".join("".join(self.text).split())
            if self.capture == "title":
                self.card["title"] = value
            else:
                self.card["paragraphs"].append(value)
            self.capture = None
            self.text = []

        if tag == "div":
            self.card_depth -= 1
            if self.card_depth == 0:
                self.cards.append(self.card)
                self.card = None

    def handle_data(self, data):
        if self.card is not None and self.capture:
            self.text.append(data)


def parse_aim_news_html(markup):
    parser = _NewsCardParser()
    parser.feed(markup)

    items = []
    seen_urls = set()
    for card in parser.cards:
        title = card["title"].replace("\ufffd", "'").strip()
        searchable_text = " ".join((title, *card["paragraphs"]))
        if not title or not _RELEVANT_TERMS.search(searchable_text):
            continue
        if not card["links"]:
            continue

        source_url = urljoin(AIM_NEWS_URL, card["links"][0])
        parsed_url = urlsplit(source_url)
        if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
            continue
        if source_url in seen_urls:
            continue

        publication = next(
            (
                _PUBLISHED_RE.fullmatch(paragraph)
                for paragraph in card["paragraphs"]
                if _PUBLISHED_RE.fullmatch(paragraph)
            ),
            None,
        )
        if publication is None:
            continue

        published_on, publisher = publication.groups()
        items.append(
            AimNewsItem(
                title=title,
                source_url=source_url,
                published_on=published_on.strip(),
                publisher=publisher.strip(),
                language="hi" if _DEVANAGARI_RE.search(title) else "en",
            )
        )
        seen_urls.add(source_url)

    return items


def fetch_aim_news():
    request = Request(
        AIM_NEWS_URL,
        headers={"User-Agent": "AtalBotResourceImporter/1.0"},
    )
    try:
        with urlopen(request, timeout=20) as response:
            markup = response.read(5_000_001)
    except (URLError, TimeoutError) as error:
        raise RuntimeError("Could not retrieve the AIM news index.") from error

    if len(markup) > 5_000_000:
        raise RuntimeError("The AIM news index exceeded the 5 MB import limit.")

    return parse_aim_news_html(markup.decode("utf-8", errors="replace"))

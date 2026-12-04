import json
import re
import html
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

categories = {
    "India": "India news",
    "World": "World news",
    "Technology": "technology news",
    "Business": "business news",
    "Sports": "sports news",
    "Entertainment": "entertainment news"
}

news = []

for language in ["en", "hi"]:
    for category, query in categories.items():
        params = {
            "q": query,
            "hl": "hi" if language == "hi" else "en-IN",
            "gl": "IN",
            "ceid": "IN:hi" if language == "hi" else "IN:en"
        }

        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(params)

        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": "Mozilla/5.0"}
            )

            with urllib.request.urlopen(request, timeout=20) as response:
                root = ET.fromstring(response.read())

            for item in root.findall(".//item")[:10]:
                title = item.findtext("title", "")
                raw_description = item.findtext("description", "")
                description = re.sub(
                    r"<[^>]+>", " ", raw_description
                )
                description = html.unescape(description).strip()

                link = item.findtext("link", "")
                date = item.findtext("pubDate", "")
                source = item.find("source")

                image_url = ""

                # Try to find an image supplied in the RSS feed
                for element in item.iter():
                    if element.tag.endswith(
                        ("content", "thumbnail", "enclosure")
                    ):
                        candidate = element.attrib.get("url", "")
                        if candidate.startswith("https://"):
                            image_url = candidate
                            break

                # Try image inside RSS description
                if not image_url:
                    match = re.search(
                        r'<img[^>]+src=["\']([^"\']+)',
                        raw_description,
                        re.IGNORECASE
                    )
                    if match:
                        candidate = html.unescape(match.group(1))
                        if candidate.startswith("https://"):
                            image_url = candidate

                news.append({
                    "category": category,
                    "language": language,
                    "title": html.unescape(title),
                    "description": description[:300],
                    "link": link,
                    "source": source.text if source is not None else "Google News",
                    "date": date,
                    "image": image_url
                })

        except Exception as error:
            print("Feed error:", category, language, error)

with open("news.json", "w", encoding="utf-8") as file:
    json.dump(news, file, ensure_ascii=False, indent=2)

print("Total news fetched:", len(news))

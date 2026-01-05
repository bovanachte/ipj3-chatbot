from typing import Any
from urllib.parse import urlparse

import requests
import xml.etree.ElementTree as et

from app.domain.models import NavigationItem
from app.domain.interfaces import IScraper


class SitemapScraper(IScraper):
    NAMESPACE = {'ns':'http://www.sitemaps.org/schemas/sitemap/0.9'}

    def fetch_and_parse(self, url: str) -> list[NavigationItem]:

        content = self._fetch(url)

        items = self._parse(content)

        return items


    def _extract_title(self, url: str) -> str:

        if not url:
            return "Unknown"

        path = urlparse(url).path.strip('/')
        if not path:
            return "Home"

        segments = path.split('/')
        last_segment = segments[-1]

        target_segment = last_segment

        is_variable = last_segment.startswith(':') or (last_segment.startswith('{') and last_segment.endswith('}'))

        if is_variable and len(segments) > 1:
            target_segment = segments[-2]

        clean_segment = target_segment.replace(':', '').replace('{', '').replace('}', '')
        title = clean_segment.replace('-', ' ').replace('_', ' ')

        return title


    def _fetch(self, url: str) -> bytes:
        response = requests.get(url, timeout=(3, 10))
        response.raise_for_status()
        content = response.content
        return content


    def _parse(self, content: bytes) -> list[NavigationItem]:
        root = et.fromstring(content)
        items = []

        for url_tag in root.findall('ns:url', self.NAMESPACE):
            loc = url_tag.find('ns:loc', self.NAMESPACE)
            desc = url_tag.find('ns:description', self.NAMESPACE)
            auth = url_tag.find('ns:requiresAuth', self.NAMESPACE)
            template = url_tag.find('ns:isTemplate', self.NAMESPACE)

            loc_text = loc.text if loc is not None else ""
            desc_text = desc.text if desc is not None else ""

            requires_auth = (auth is not None and auth.text.lower() == 'true')
            is_template = (template is not None and template.text.lower() == 'true')

            derived_title = self._extract_title(loc_text)

            item = NavigationItem(
                title=derived_title,
                location=loc_text,
                description=desc_text,
                requires_auth=requires_auth,
                is_template=is_template
            )
            items.append(item)


        return items


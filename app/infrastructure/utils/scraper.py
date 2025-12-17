import requests
import xml.etree.ElementTree as et

from app.domain.models import NavigationItem


class Scraper:
    NAMESPACE = {'ns':'http://www.sitemaps.org/schemas/sitemap/0.9'}

    def fetch_and_parse(self, source: str, is_url:bool) -> list[NavigationItem]:

        if is_url:
            response = requests.get(source)
            response.raise_for_status()
            content = response.content
        else:
            content = source

        root = et.fromstring(content)
        items = []

        # zoeken naar <url> tags binnen de namespace
        for url_tag in root.findall('ns:url', self.NAMESPACE):
            loc = url_tag.find('ns:loc', self.NAMESPACE)
            title = url_tag.find('ns:title', self.NAMESPACE)
            desc = url_tag.find('ns:description', self.NAMESPACE)
            auth = url_tag.find('ns:requiresAuth', self.NAMESPACE)

            # tekst ophalen als tag bestaat
            route_text = loc.text if loc is not None else ""
            title_text = title.text if title is not None else "Unknown Page"
            desc_text = desc.text if desc is not None else ""

            requires_auth = (auth is not None and auth.text.lower() == 'true')

            item = NavigationItem(
                route=route_text,
                title=title_text,
                description=desc_text,
                requires_auth=requires_auth
            )
            items.append(item)

        return items



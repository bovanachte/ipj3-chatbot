from pydantic import BaseModel

class SitemapUrlRequest(BaseModel):
    url: str


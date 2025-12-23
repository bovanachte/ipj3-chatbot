from pydantic import BaseModel, Field


class SitemapUrlRequest(BaseModel):
    team_id: str = Field(alias = "teamId")
    url: str = Field(alias = "sitemap_url")


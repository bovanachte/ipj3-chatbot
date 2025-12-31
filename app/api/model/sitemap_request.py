from pydantic import BaseModel, Field, ConfigDict


class SitemapUrlRequest(BaseModel):
    team_id: str = Field(alias = "teamId")
    sitemap_url: str = Field(alias ="sitemapUrl")

model_config = ConfigDict(populate_by_name=True) #Zorgt ervoor dat Pydantic zowel de alias als de echte naam accepteert.
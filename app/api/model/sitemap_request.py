from pydantic import BaseModel, Field, ConfigDict, HttpUrl


class SitemapUrlRequest(BaseModel):
    team_id: str = Field(alias = "teamId",min_length=1)
    sitemap_url: HttpUrl = Field(alias ="sitemapUrl")

    model_config = ConfigDict(populate_by_name=True) #Zorgt ervoor dat Pydantic zowel de alias als de echte naam accepteert.
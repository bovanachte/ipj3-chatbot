from dataclasses import dataclass

@dataclass
class NavigationItem:
    title: str
    location: str
    description: str
    requires_auth: bool
    is_template: bool



from dataclasses import dataclass

@dataclass
class NavigationItem:
    route: str
    title: str
    description: str
    requires_auth: bool


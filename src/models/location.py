"""
Модель местоположения.
"""

from dataclasses import dataclass


@dataclass
class Location:
    """Город/локация."""
    name: str
    lat: float
    lon: float
    country: str = ""
    is_default: bool = False
    
    @property
    def display_name(self) -> str:
        if self.country and self.country not in self.name:
            return f"{self.name}, {self.country}"
        return self.name
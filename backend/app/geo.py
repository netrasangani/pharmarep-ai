"""Map doctor cities to sales territories (demo alignment with territory_sales seed)."""

CITY_TO_TERRITORY: dict[str, str] = {
    "Boston": "Northeast",
    "Chicago": "Midwest",
    "Seattle": "Pacific",
    "Dallas": "South Central",
    "Atlanta": "Southeast",
}


def territory_for_city(city: str) -> str | None:
    return CITY_TO_TERRITORY.get(city)

from dataclasses import dataclass

BASE_URL = "https://eu.pulpo.co/api/v1"

@dataclass
class DefaultZones:
    PACKING_LOCATION_ID: int = 5
    PRODUCTION_LOCATION_ID: int = 3
    DEFAULT_SCHEDULE_DAYS: int = 10
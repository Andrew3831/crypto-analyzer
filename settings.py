from enum import Enum
import os


class StorageType(Enum):
    JSON = "json"
    SQLITE = "sqlite"

class Settings:
    storage: StorageType = StorageType(os.getenv("STORAGE", "json"))
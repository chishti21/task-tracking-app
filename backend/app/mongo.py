from pymongo import MongoClient

from app.config import settings

_client = MongoClient(settings.mongo_url)
_db = _client[settings.mongo_db_name]


def get_task_collection():
    return _db["tasks"]
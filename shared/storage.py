"""
Моки хранилищ: MongoDB, PostgreSQL, MinIO S3, Vector DB.
В продакшене заменяются на реальные драйверы.
"""
import uuid
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any

logger = logging.getLogger("storage")


class MockMongoDB:
    """Мок MongoDB — хранит данные в памяти."""

    def __init__(self, name: str = "default"):
        self.name = name
        self._collections: Dict[str, Dict[str, Any]] = {}
        logger.info(f"[MockMongoDB] Initialized: {name}")

    def create_collection(self, name: str):
        if name not in self._collections:
            self._collections[name] = {}

    def insert(self, collection: str, data: dict) -> dict:
        self.create_collection(collection)
        doc_id = data.get("id", str(uuid.uuid4()))
        data["id"] = doc_id
        data["_created_at"] = datetime.utcnow().isoformat()
        self._collections[collection][doc_id] = data
        logger.info(f"[MockMongoDB:{self.name}] Inserted into {collection}: {doc_id}")
        return data

    def find_one(self, collection: str, doc_id: str) -> Optional[dict]:
        self.create_collection(collection)
        return self._collections[collection].get(doc_id)

    def find_all(self, collection: str, filter_fn=None) -> List[dict]:
        self.create_collection(collection)
        docs = list(self._collections[collection].values())
        if filter_fn:
            docs = [d for d in docs if filter_fn(d)]
        return docs

    def update(self, collection: str, doc_id: str, updates: dict) -> Optional[dict]:
        self.create_collection(collection)
        if doc_id in self._collections[collection]:
            self._collections[collection][doc_id].update(updates)
            logger.info(f"[MockMongoDB:{self.name}] Updated {collection}/{doc_id}")
            return self._collections[collection][doc_id]
        return None

    def delete(self, collection: str, doc_id: str) -> bool:
        self.create_collection(collection)
        if doc_id in self._collections[collection]:
            del self._collections[collection][doc_id]
            return True
        return False


class MockPostgreSQL:
    """Мок PostgreSQL — хранит данные в памяти."""

    def __init__(self, name: str = "default"):
        self.name = name
        self._tables: Dict[str, Dict[str, Any]] = {}
        logger.info(f"[MockPostgreSQL] Initialized: {name}")

    def create_table(self, name: str):
        if name not in self._tables:
            self._tables[name] = {}

    def insert(self, table: str, data: dict) -> dict:
        self.create_table(table)
        doc_id = data.get("id", str(uuid.uuid4()))
        data["id"] = doc_id
        data["_created_at"] = datetime.utcnow().isoformat()
        self._tables[table][doc_id] = data
        logger.info(f"[MockPostgreSQL:{self.name}] Inserted into {table}: {doc_id}")
        return data

    def find_one(self, table: str, doc_id: str) -> Optional[dict]:
        self.create_table(table)
        return self._tables[table].get(doc_id)

    def find_all(self, table: str, filter_fn=None) -> List[dict]:
        self.create_table(table)
        docs = list(self._tables[table].values())
        if filter_fn:
            docs = [d for d in docs if filter_fn(d)]
        return docs

    def update(self, table: str, doc_id: str, updates: dict) -> Optional[dict]:
        self.create_table(table)
        if doc_id in self._tables[table]:
            self._tables[table][doc_id].update(updates)
            return self._tables[table][doc_id]
        return None

    def delete(self, table: str, doc_id: str) -> bool:
        self.create_table(table)
        if doc_id in self._tables[table]:
            del self._tables[table][doc_id]
            return True
        return False


class MockMinIO:
    """Мок MinIO S3 — хранит 'файлы' в памяти."""

    def __init__(self, name: str = "default"):
        self.name = name
        self._buckets: Dict[str, Dict[str, bytes]] = {}
        logger.info(f"[MockMinIO] Initialized: {name}")

    def create_bucket(self, name: str):
        if name not in self._buckets:
            self._buckets[name] = {}

    def put_object(self, bucket: str, key: str, data: bytes) -> str:
        self.create_bucket(bucket)
        url = f"https://minio.local/{bucket}/{key}"
        self._buckets[bucket][key] = data
        logger.info(f"[MockMinIO:{self.name}] Stored {bucket}/{key} ({len(data)} bytes)")
        return url

    def get_object(self, bucket: str, key: str) -> Optional[bytes]:
        self.create_bucket(bucket)
        return self._buckets[bucket].get(key)

    def list_objects(self, bucket: str) -> List[str]:
        self.create_bucket(bucket)
        return list(self._buckets[bucket].keys())


class MockVectorDB:
    """Мок Vector DB для LLM-сервиса."""

    def __init__(self):
        self._documents: Dict[str, Dict[str, Any]] = {}
        logger.info("[MockVectorDB] Initialized")

    def add_document(self, doc_id: str, text: str, metadata: dict = None):
        self._documents[doc_id] = {"text": text, "metadata": metadata or {}}
        logger.info(f"[MockVectorDB] Added document: {doc_id}")

    def search(self, query: str, top_k: int = 3) -> List[dict]:
        # Мок: возвращаем первые top_k документов
        results = []
        for doc_id, doc in list(self._documents.items())[:top_k]:
            results.append({"id": doc_id, "text": doc["text"], "score": 0.95})
        logger.info(f"[MockVectorDB] Search for '{query}': {len(results)} results")
        return results


class MockLocalLLM:
    """Мок локального LLM для генерации планов ухода."""

    def __init__(self):
        logger.info("[MockLocalLLM] Initialized")

    def generate_care_plan(self, plant_species: str, disease: Optional[str] = None) -> dict:
        """Генерирует мок-план ухода."""
        logger.info(f"[MockLocalLLM] Generating care plan for {plant_species} (disease={disease})")
        return {
            "watering_schedule": f"Поливать {plant_species} каждые 3 дня",
            "fertilizing_schedule": "Удобрять раз в 2 недели",
            "light_requirements": "Яркий рассеянный свет",
            "special_instructions": [
                f"Следить за влажностью почвы",
                f"Избегать прямых солнечных лучей",
            ] + ([f"Обработать от {disease}" ] if disease else []),
        }
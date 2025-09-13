from __future__ import annotations

from datetime import datetime
from typing import Any, Dict

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection
from pymongo.errors import CollectionInvalid

from .config import settings

_mongo_client: AsyncIOMotorClient | None = None


def get_client() -> AsyncIOMotorClient:
	global _mongo_client
	if _mongo_client is None:
		_mongo_client = AsyncIOMotorClient(settings.mongodb_uri)
	return _mongo_client


def get_collection() -> AsyncIOMotorCollection:
	client = get_client()
	db = client[settings.database_name]
	return db[settings.collection_name]


async def init_db() -> None:
	collection = get_collection()

	# Create or update collection validator (JSON Schema)
	validator: Dict[str, Any] = {
		"$jsonSchema": {
			"bsonType": "object",
			"required": ["employee_id", "name", "department", "salary", "joining_date", "skills"],
			"properties": {
				"employee_id": {"bsonType": "string"},
				"name": {"bsonType": "string"},
				"department": {"bsonType": "string"},
				"salary": {"bsonType": "int", "minimum": 0},
				"joining_date": {"bsonType": ["date", "string"]},
				"skills": {
					"bsonType": "array",
					"items": {"bsonType": "string"},
				},
			},
		},
	}

	try:
		# Try to create collection with validator (no-op if already exists)
		await collection.database.create_collection(
			settings.collection_name,
			validator=validator,
		)
	except CollectionInvalid:
		pass
	except Exception:
		# If collection exists but without validator, apply collMod
		try:
			await collection.database.command(
				{"collMod": settings.collection_name, "validator": validator, "validationLevel": "moderate"}
			)
		except Exception:
			pass

	# Ensure unique index on employee_id
	await collection.create_index("employee_id", unique=True, name="uniq_employee_id")

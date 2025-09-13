from datetime import datetime
from typing import List, Optional, Any, Dict

from fastapi import APIRouter, HTTPException, Query
from fastapi import status, Depends
from motor.motor_asyncio import AsyncIOMotorCollection
from pymongo import DESCENDING
from pymongo.errors import DuplicateKeyError
from pymongo import ReturnDocument

from ..db import get_collection
from ..models import EmployeeCreate, EmployeeInDB, EmployeeUpdate
from ..auth import get_current_user

router = APIRouter()


def _collection() -> AsyncIOMotorCollection:
	return get_collection()


@router.post("/employees", response_model=EmployeeInDB, status_code=status.HTTP_201_CREATED)
async def create_employee(payload: EmployeeCreate, user: str = Depends(get_current_user)) -> EmployeeInDB:
	collection = _collection()
	try:
		to_insert: Dict[str, Any] = payload.model_dump()
		# Normalize joining_date to datetime for Mongo
		if isinstance(to_insert.get("joining_date"), datetime):
			pass
		else:
			to_insert["joining_date"] = datetime.combine(payload.joining_date, datetime.min.time())
		result = await collection.insert_one(to_insert)
		doc = await collection.find_one({"_id": result.inserted_id})
		return EmployeeInDB.from_mongo(doc)
	except DuplicateKeyError:
		raise HTTPException(status_code=400, detail="employee_id must be unique")


@router.get("/employees", response_model=List[EmployeeInDB])
async def list_employees(
	department: Optional[str] = None,
	page: int = Query(1, ge=1),
	page_size: int = Query(10, ge=1, le=100),
) -> List[EmployeeInDB]:
	collection = _collection()
	query: Dict[str, Any] = {}
	if department:
		query["department"] = department

	cursor = (
		collection.find(query)
		.sort("joining_date", DESCENDING)
		.skip((page - 1) * page_size)
		.limit(page_size)
	)
	results: List[EmployeeInDB] = []
	async for doc in cursor:
		results.append(EmployeeInDB.from_mongo(doc))
	return results


@router.get("/employees/avg-salary")
async def average_salary_by_department() -> List[Dict[str, Any]]:
	collection = _collection()
	pipeline = [
		{"$group": {"_id": "$department", "avg_salary": {"$avg": "$salary"}}},
		{"$project": {"_id": 0, "department": "$_id", "avg_salary": {"$round": ["$avg_salary", 2]}}},
	]
	cursor = collection.aggregate(pipeline)
	results: List[Dict[str, Any]] = []
	async for doc in cursor:
		results.append({"department": doc["department"], "avg_salary": doc["avg_salary"]})
	return results


@router.get("/employees/search", response_model=List[EmployeeInDB])
async def search_by_skill(
	skill: str = Query(..., description="Skill to search, case-insensitive match"),
	page: int = Query(1, ge=1),
	page_size: int = Query(10, ge=1, le=100),
) -> List[EmployeeInDB]:
	collection = _collection()
	query = {"skills": {"$elemMatch": {"$regex": f"^.*{skill}.*$", "$options": "i"}}}
	cursor = (
		collection.find(query)
		.sort("joining_date", DESCENDING)
		.skip((page - 1) * page_size)
		.limit(page_size)
	)
	results: List[EmployeeInDB] = []
	async for doc in cursor:
		results.append(EmployeeInDB.from_mongo(doc))
	return results


@router.get("/employees/{employee_id}", response_model=EmployeeInDB)
async def get_employee(employee_id: str) -> EmployeeInDB:
	collection = _collection()
	doc = await collection.find_one({"employee_id": employee_id})
	if not doc:
		raise HTTPException(status_code=404, detail="Employee not found")
	return EmployeeInDB.from_mongo(doc)


@router.put("/employees/{employee_id}", response_model=EmployeeInDB)
async def update_employee(employee_id: str, payload: EmployeeUpdate, user: str = Depends(get_current_user)) -> EmployeeInDB:
	collection = _collection()
	update_data = {k: v for k, v in payload.model_dump(exclude_unset=True).items() if v is not None}
	if "joining_date" in update_data and not isinstance(update_data["joining_date"], datetime):
		update_data["joining_date"] = datetime.combine(update_data["joining_date"], datetime.min.time())

	if not update_data:
		doc = await collection.find_one({"employee_id": employee_id})
		if not doc:
			raise HTTPException(status_code=404, detail="Employee not found")
		return EmployeeInDB.from_mongo(doc)

	result = await collection.find_one_and_update(
		{"employee_id": employee_id},
		{"$set": update_data},
		return_document=ReturnDocument.AFTER,
	)
	if not result:
		raise HTTPException(status_code=404, detail="Employee not found")
	return EmployeeInDB.from_mongo(result)


@router.delete("/employees/{employee_id}")
async def delete_employee(employee_id: str, user: str = Depends(get_current_user)) -> Dict[str, Any]:
	collection = _collection()
	res = await collection.delete_one({"employee_id": employee_id})
	if res.deleted_count == 0:
		raise HTTPException(status_code=404, detail="Employee not found")
	return {"message": "Employee deleted"}

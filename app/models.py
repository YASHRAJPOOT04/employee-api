from datetime import date, datetime
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field, field_validator


class EmployeeBase(BaseModel):
	employee_id: str = Field(..., description="Unique employee identifier, e.g., E123")
	name: str
	department: str
	salary: int = Field(..., ge=0)
	joining_date: date
	skills: List[str] = Field(default_factory=list)

	@field_validator("skills", mode="before")
	@classmethod
	def normalize_skills(cls, value: Any) -> List[str]:
		if value is None:
			return []
		if isinstance(value, str):
			return [value]
		return [str(v) for v in value]


class EmployeeCreate(EmployeeBase):
	pass


class EmployeeUpdate(BaseModel):
	name: Optional[str] = None
	department: Optional[str] = None
	salary: Optional[int] = Field(default=None, ge=0)
	joining_date: Optional[date] = None
	skills: Optional[List[str]] = None

	@field_validator("skills", mode="before")
	@classmethod
	def normalize_skills_optional(cls, value: Any) -> Optional[List[str]]:
		if value is None:
			return None
		if isinstance(value, str):
			return [value]
		return [str(v) for v in value]


class EmployeeInDB(EmployeeBase):
	id: Optional[str] = Field(default=None, description="MongoDB _id as string")

	@classmethod
	def from_mongo(cls, doc: Dict[str, Any]) -> "EmployeeInDB":
		if not doc:
			return None
		return cls(
			id=str(doc.get("_id")) if doc.get("_id") is not None else None,
			employee_id=doc["employee_id"],
			name=doc["name"],
			department=doc["department"],
			salary=int(doc["salary"]),
			joining_date=doc["joining_date"].date() if isinstance(doc.get("joining_date"), datetime) else doc.get("joining_date"),
			skills=doc.get("skills", []),
		)

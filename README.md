# Employee Assessment API (FastAPI + MongoDB)

## Prerequisites
- Python 3.10+
- MongoDB running locally at `mongodb://localhost:27017`

## Quickstart
```bash
# from project root
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

# run
uvicorn app.main:app --reload
```

- API docs: `http://localhost:8000/docs`

## Environment
Create a `.env` file (defaults shown):
```
mongodb_uri=mongodb://localhost:27017
database_name=assessment_db
collection_name=employees
jwt_secret_key=change-this-in-prod
jwt_algorithm=HS256
jwt_access_token_expires_minutes=60
```

## Features
- CRUD employees with unique `employee_id`
- List by department sorted by joining_date (desc) with pagination
- Average salary by department (aggregation)
- Search employees by skill with pagination
- MongoDB JSON Schema validation and unique index
- JWT auth protecting write routes (demo user: admin/admin123)

## Auth (demo)
- Obtain token:
  - POST `/auth/token` with form data `username=admin`, `password=admin123`
  - Copy `access_token`
- Use token:
  - Click Authorize in Swagger, enter `Bearer <access_token>`
  - Now POST/PUT/DELETE will work

## Endpoints
- POST `/employees` (auth)
- GET `/employees/{employee_id}`
- PUT `/employees/{employee_id}` (auth)
- DELETE `/employees/{employee_id}` (auth)
- GET `/employees?department=Engineering&page=1&page_size=10`
- GET `/employees/avg-salary`
- GET `/employees/search?skill=Python&page=1&page_size=10`

## Sample Document
```json
{
  "employee_id": "E123",
  "name": "John Doe",
  "department": "Engineering",
  "salary": 75000,
  "joining_date": "2023-01-15",
  "skills": ["Python", "MongoDB", "APIs"]
}
```

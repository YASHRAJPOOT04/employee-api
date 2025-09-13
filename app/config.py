from pydantic_settings import BaseSettings


class Settings(BaseSettings):
	mongodb_uri: str = "mongodb://localhost:27017"
	database_name: str = "assessment_db"
	collection_name: str = "employees"

	jwt_secret_key: str = "change-this-in-prod"
	jwt_algorithm: str = "HS256"
	jwt_access_token_expires_minutes: int = 60

	class Config:
		env_file = ".env"
		env_file_encoding = "utf-8"


settings = Settings()

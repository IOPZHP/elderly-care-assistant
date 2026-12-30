from typing import Optional
from pydantic import BaseModel, field_validator

class MedicationCreate(BaseModel):
    name: str

class MedicationUpdate(BaseModel):
    name: Optional[str] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if value is None or value.strip() == "" :
            raise ValueError("Medication name invalid")
        return value
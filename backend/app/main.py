from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator
from typing import Optional

app = FastAPI()

meds_list = [
    {"id": 1, "name":"Aspirin"},
    {"id": 2, "name": "Metformin"}
]

#兼容存在 ID 空缺的初始数据
last_med_id = max((med["id"] for med in meds_list), default=0)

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

@app.get("/")
def root():
    connected_message = dict(message="Elderly Care Assistant is running")
    return connected_message

@app.get("/medications")
def get_meds():    
    return meds_list

@app.post("/medications", status_code=201)
def create_med(medication: MedicationCreate):
    global last_med_id
    last_med_id += 1
    new_med = {"id": last_med_id, "name": medication.name}
    meds_list.append(new_med)
    return new_med

@app.get("/medications/{med_id}")
def get_med(med_id: int):
    for med in meds_list:
        if med_id == med["id"]:
            return med    
    
    raise HTTPException(
        status_code=404,
        detail="Medication not found"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == med_id
    assert data["name"] == "Aspirin"

@app.delete("/medications/{med_id}", status_code=204)
def del_med(med_id: int):
    for i, med in enumerate(meds_list):
        if med_id == med["id"]:
            meds_list.pop(i)
            return 
    
    raise HTTPException(
            status_code=404,
            detail="Medication not found"
        )

@app.patch("/medications/{med_id}")
def update_med(med_id: int, medication: MedicationUpdate):
    for med in meds_list:
        if med["id"] == med_id:
            med.update(medication.model_dump(exclude_unset=True))
            return med

    raise HTTPException(
            status_code=404,
            detail="Medication not found"
        )
        
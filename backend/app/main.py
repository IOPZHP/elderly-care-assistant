from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

meds_list = [
    {"id": 1, "name":"Aspirin"},
    {"id": 2, "name": "Metformin"}
]


class MedicationCreate(BaseModel):
    name: str

@app.get("/")
def root():
    connected_message = dict(message="Elderly Care Assistant is running")
    return connected_message

@app.get("/medications")
def get_meds():    
    return meds_list

@app.post("/medications", status_code=201)
def create_med(medication: MedicationCreate):
    new_med = {"id": len(meds_list) + 1, "name": medication.name}
    meds_list.append(new_med)
    return new_med
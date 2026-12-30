from fastapi import APIRouter, HTTPException
from app.schemas import MedicationCreate, MedicationUpdate
from app import storage
from app.services import medication_service
from app.exceptions import MedicationNotFoundError

router = APIRouter(
    prefix="/medications",
    tags=["Medications"]
)

@router.get("")
def get_meds():    
    return storage.meds_list

@router.post("", status_code=201)
def create_med(medication: MedicationCreate):
    return medication_service.create_med(medication)

@router.get("/{med_id}")
def get_med(med_id: int):
    try:
        return medication_service.get_med(med_id)
    except MedicationNotFoundError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        ) from e

@router.delete("/{med_id}", status_code=204)
def del_med(med_id: int):
    for i, med in enumerate(storage.meds_list):
        if med_id == med["id"]:
            storage.meds_list.pop(i)
            return 
    
    raise HTTPException(
            status_code=404,
            detail="Medication not found"
        )

@router.patch("/{med_id}")
def update_med(med_id: int, medication: MedicationUpdate):
    for med in storage.meds_list:
        if med["id"] == med_id:
            med.update(medication.model_dump(exclude_unset=True))
            return med

    raise HTTPException(
            status_code=404,
            detail="Medication not found"
        )
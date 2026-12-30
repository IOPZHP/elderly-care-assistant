from app import storage
from app.schemas import MedicationCreate
from app.exceptions import MedicationNotFoundError

def create_med(medication: MedicationCreate):
    storage.last_med_id += 1
    new_med = {"id": storage.last_med_id, "name": medication.name}
    storage.meds_list.append(new_med)
    return new_med

def get_med(med_id: int):
    for med in storage.meds_list:
        if med_id == med["id"]:
            return med    
    
    raise MedicationNotFoundError("Medication not found")
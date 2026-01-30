from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
import json
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
# Create FastAPI instance or object
app=FastAPI() 

class Patient(BaseModel):
    id: Annotated[str, Field(..., description="The unique identifier for the patient", example="P001")]
    name: Annotated[str, Field(..., description="The name of the patient", example="shripad pawar")]
    city: Annotated[str, Field(..., description="The city of the patient", example="pune")]
    age: Annotated[int, Field(..., gt=0, lt=120 , description="The age of the patient", example=30)]
    gender: Annotated[Literal['male', 'female', 'other'], Field(..., description="The gender of the patient", example="male")]
    height: Annotated[float, Field(...,gt=0,  description="The height of the patient in meters", example=1.75)]
    weight: Annotated[float, Field(...,gt=0, description="The weight of the patient in kg", example=70.2)]
    # bmi: float
    # verdict: str

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)
    
    @computed_field
    @property
    def verdict(self) -> str:
        bmi_value = self.bmi
        if bmi_value < 18.5:
            return "Underweight"
        elif 18.5 <= bmi_value < 24.9:
            return "Normal weight"
        elif 25 <= bmi_value < 29.9:
            return "Overweight"
        else:
            return "Obesity"
    
class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0, lt=120)]
    gender: Annotated[Optional[Literal['male', 'female', 'other']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]

def load_data():
    with open("patients.json", "r") as file:
        data = json.load(file)
    return data

def save_data(data):
    with open("patients.json", "w") as file:
        json.dump(data, file, indent=4)

@app.get("/")
def hello_world():
    return {"message": "Patient Management System API"}

#each route has its own function -> important
@app.get("/about")
def about():
    return {"message": "This is a Patient Management System API built using FastAPI."}

@app.get("/view")
def view_patients():
    data = load_data()
    return data

# httpexception is used to handle errors and return appropriate HTTP status codes
# Path is used to define path parameters in the URL
@app.get("/patient/{patient_id}")
def get_patient(patient_id: str = Path(..., description="The ID of the patient", example="P001")):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    else:
        # return {"error": "Patient not found"} -> in this case the status code will be 200 OK but we want to return 404 Not Found
        raise HTTPException(status_code=404, detail="Patient not found")
    
@app.get("/sort/")
def sort_patients(sort_by: str = Query(..., description="The field to sort by", example="bmi/height/weight", order="asc/desc")):
    valid_fields = ["bmi", "height", "weight"]
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort field. Valid fields are: {valid_fields}")
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail="Invalid order. Valid orders are: asc, desc")
    
    data = load_data()

    sorted_data = dict(sorted(data.items(), key=lambda item: item[1][sort_by], reverse=(order == 'desc')))
    return sorted_data

    
    
@app.post("/create")
def create_patient(patient: Patient):
    # Load existing data
    data = load_data()
    patient_id = patient.id

    # Check if patient already exists
    if patient_id in data:
        raise HTTPException(status_code=400, detail="Patient already exists")
    
    # Add new patient
    data[patient_id] = patient.model_dump(exclude=["id"])

    # Save updated data
    save_data(data)

    return JSONResponse(status_code=201, content={"message": "Patient created successfully", "patient_id": patient_id})

@app.put("/update/{patient_id}")
def update_patient(patient_id: str = Path(..., description="The ID of the patient to update", example="P001"), patient_update: PatientUpdate = ...):
    data = load_data()

    # Check if patient exists
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Update patient details
    existing_patient = data[patient_id]
    update_data = patient_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        existing_patient[key] = value

    existing_patient['id'] = patient_id  # Ensure ID remains unchanged
    patient_pydantic_object=Patient(**existing_patient)  # Recalculate computed fields
    existing_patient = patient_pydantic_object.model_dump(exclude=["id"])
    # Save updated data
    data[patient_id] = existing_patient
    save_data(data)
    return {"message": "Patient updated successfully", "patient_id": patient_id}

@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: str = Path(..., description="The ID of the patient to delete", example="P001")):
    data = load_data()

    # Check if patient exists
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Delete patient
    del data[patient_id]

    # Save updated data
    save_data(data)

    return {"message": "Patient deleted successfully", "patient_id": patient_id}
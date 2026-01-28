from fastapi import FastAPI, Path, HTTPException, Query
import json
# Create FastAPI instance or object
app=FastAPI() 

def load_data():
    with open("patients.json", "r") as file:
        data = json.load(file)
    return data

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

    
    

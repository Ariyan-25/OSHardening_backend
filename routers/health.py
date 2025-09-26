from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from db.db_connection import get_db
import crud.employee as crud
from typing import Dict
import json
import os

router = APIRouter(
    prefix="/employee-health",  # changed prefix to avoid conflict
    tags=["Employee Health"]
)

# Load the correct rulebook for an OS
def load_rulebook(os_name: str) -> Dict:
    base_path = "data/initial_rulebook.json"
    if not os.path.exists(base_path):
        raise FileNotFoundError(f"{base_path} not found!")
    
    with open(base_path) as f:
        rulebook = json.load(f)
    
    if os_name.lower() in ["linux", "ubuntu"]:
        return rulebook.get("linux_settings", {})
    else:
        return rulebook.get("windows_settings", {})

# Compare employee rules against master
def compare_rules(employee_rules: Dict, master_rules: Dict):
    missing = [section for section in master_rules if section not in employee_rules]
    compliance = round(100 * (len(master_rules) - len(missing)) / len(master_rules), 2)
    return compliance, missing

# New endpoint for all employees with compliance
@router.get("/all-with-compliance")
def all_employees_with_compliance(db: Session = Depends(get_db)):
    employees = crud.get_all_employees(db)
    all_health = []

    for emp in employees:
        master_rules = load_rulebook(emp.os)
        employee_rules = getattr(emp, "rules", {})
        compliance, missing = compare_rules(employee_rules, master_rules)
        all_health.append({
            "employee_id": emp.id,
            "name": emp.name,
            "os": emp.os,
            "compliance": f"{compliance}%",
            "compliant": "Yes" if compliance == 100 else "No"
        })
    return all_health

# Individual employee health-check
@router.get("/{emp_id}/health-check")
def employee_health_check(emp_id: int, db: Session = Depends(get_db)):
    emp = crud.get_employee(db, emp_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    master_rules = load_rulebook(emp.os)
    employee_rules = getattr(emp, "rules", {})
    compliance, missing = compare_rules(employee_rules, master_rules)

    return {
        "employee_id": emp.id,
        "name": emp.name,
        "os": emp.os,
        "compliance": f"{compliance}%",
        "missing_rules": missing
    }


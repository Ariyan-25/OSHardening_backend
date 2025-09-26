# from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session
# from db.db_connection import get_db
# import crud.employee as crud
# from models.employee import Employee
# from typing import List, Dict

# router = APIRouter(prefix="/employee", tags=["Employee"])

# # ------------------------------
# # Static route first: All employee health list
# # ------------------------------
# @router.get("/health-list")
# def get_employee_health_list(db: Session = Depends(get_db)):
#     employees = crud.get_all_employees(db)
#     # Here you can calculate compliance per employee if needed
#     return employees

# # ------------------------------
# # Create employee
# # ------------------------------
# @router.post("/")
# def create_employee(name: str, email: str, department: str = None, os: str = None, db: Session = Depends(get_db)):
#     return crud.create_employee(db, name, email, department, os)

# # ------------------------------
# # Static route: Employee health check by ID
# # ------------------------------
# @router.get("/{emp_id}/health-check")
# def employee_health_check(emp_id: int, db: Session = Depends(get_db)):
#     emp = crud.get_employee(db, emp_id)
#     if not emp:
#         raise HTTPException(status_code=404, detail="Employee not found")
#     # Compute compliance (dummy example)
#     compliance = 95.15
#     missing_rules = ["filesystem", "package_management", "services", "network",
#                      "host_based_firewall", "access_control", "logging_and_auditing",
#                      "system_maintenance"]
#     return {
#         "employee_id": emp.id,
#         "name": emp.name,
#         "os": emp.os,
#         "compliance": f"{compliance}%",
#         "missing_rules": missing_rules
#     }

# # ------------------------------
# # Get employee by ID
# # ------------------------------
# @router.get("/{emp_id}")
# def get_employee(emp_id: int, db: Session = Depends(get_db)):
#     emp = crud.get_employee(db, emp_id)
#     if not emp:
#         raise HTTPException(status_code=404, detail="Employee not found")
#     return emp

# # ------------------------------
# # Get all employees
# # ------------------------------
# @router.get("/")
# def get_all_employees(db: Session = Depends(get_db)):
#     return crud.get_all_employees(db)

# # ------------------------------
# # Update employee
# # ------------------------------
# @router.put("/{emp_id}")
# def update_employee(emp_id: int, name: str = None, email: str = None, department: str = None, os: str = None, db: Session = Depends(get_db)):
#     emp = crud.update_employee(db, emp_id, name, email, department, os)
#     if not emp:
#         raise HTTPException(status_code=404, detail="Employee not found")
#     return emp

# # ------------------------------
# # Delete employee
# # ------------------------------
# @router.delete("/{emp_id}")
# def delete_employee(emp_id: int, db: Session = Depends(get_db)):
#     emp = crud.delete_employee(db, emp_id)
#     if not emp:
#         raise HTTPException(status_code=404, detail="Employee not found")
#     return {"detail": "Employee deleted successfully"}

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from db.db_connection import get_db
import crud.employee as crud
from models.employee import Employee
from crud.rules import get_current_rulebook

router = APIRouter(prefix="/employee", tags=["Employee"])

# ----------------------------
# Employee CRUD Endpoints
# ----------------------------

@router.post("/")
def create_employee(name: str, email: str, department: str = None, os: str = None, db: Session = Depends(get_db)):
    return crud.create_employee(db, name, email, department, os)

@router.get("/{emp_id}")
def get_employee(emp_id: int, db: Session = Depends(get_db)):
    emp = crud.get_employee(db, emp_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return emp

@router.get("/")
def get_all_employees(db: Session = Depends(get_db)):
    return crud.get_all_employees(db)

@router.put("/{emp_id}")
def update_employee(emp_id: int, name: str = None, email: str = None, department: str = None, os: str = None, db: Session = Depends(get_db)):
    emp = crud.update_employee(db, emp_id, name, email, department, os)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return emp

@router.delete("/{emp_id}")
def delete_employee(emp_id: int, db: Session = Depends(get_db)):
    emp = crud.delete_employee(db, emp_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {"detail": "Employee deleted successfully"}

# ----------------------------
# Employee Health Check
# ----------------------------

def compare_rules(employee: Employee, db: Session):
    """
    Compare employee's OS with current rulebook and return compliance %
    and missing rules.
    """
    rb = get_current_rulebook(db)
    if not rb:
        return 0.0, []

    # Check OS-specific rules
    os_rules = rb.content.get(employee.os.lower(), {})
    if not os_rules:
        return 0.0, list(rb.content.keys())  # if OS not found in rulebook

    missing = [rule for rule, val in os_rules.items() if not val]
    total_rules = len(os_rules)
    compliance = ((total_rules - len(missing)) / total_rules * 100) if total_rules > 0 else 0.0
    return compliance, missing

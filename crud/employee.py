from sqlalchemy.orm import Session
from models.employee import Employee

def create_employee(db: Session, name: str, email: str, department: str, os: str):
    new_emp = Employee(name=name, email=email, department=department, os=os)
    db.add(new_emp)
    db.commit()
    db.refresh(new_emp)
    return new_emp

def get_employee(db: Session, emp_id: int):
    return db.query(Employee).filter(Employee.id == emp_id).first()

def get_all_employees(db: Session):
    return db.query(Employee).all()

def update_employee(db: Session, emp_id: int, name: str = None, email: str = None, department: str = None, os: str = None):
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        return None
    if name:
        emp.name = name
    if email:
        emp.email = email
    if department:
        emp.department = department
    if os:
        emp.os = os
    db.commit()
    db.refresh(emp)
    return emp

def delete_employee(db: Session, emp_id: int):
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        return None
    db.delete(emp)
    db.commit()
    return emp

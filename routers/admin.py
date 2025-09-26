from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict

from db.db_connection import get_db
from crud import rules as crud
from schemas.rulebook import RulebookUpdateSchema  # Make sure this exists
from pydantic import BaseModel

router = APIRouter(prefix="/rulebook", tags=["Rulebook"])

# ------------------------------
# Pydantic models
# ------------------------------
class RuleUpdateRequest(BaseModel):
    section: str
    updates: Dict

class NewRulebookRequest(BaseModel):
    content: Dict

# ------------------------------
# Fetch current rulebook
# ------------------------------
@router.get("/current")
def fetch_current_rulebook(db: Session = Depends(get_db)):
    rulebook = crud.get_current_rulebook(db)
    if not rulebook:
        raise HTTPException(status_code=404, detail="No rulebook found")
    return {
        "version": rulebook.version,
        "created_at": rulebook.created_at,
        "rules": rulebook.content
    }

# ------------------------------
# Update a nested section
# ------------------------------
@router.post("/update-section")
def update_rulebook_section_endpoint(update_req: RuleUpdateRequest, db: Session = Depends(get_db)):
    updated_rb = crud.update_rulebook_section(db, update_req.section, update_req.updates)
    if not updated_rb:
        raise HTTPException(status_code=400, detail="Invalid section path or update failed")
    return {
        "detail": "Rulebook section updated",
        "new_version": updated_rb.version,
        "rules": updated_rb.content
    }

# ------------------------------
# Upload a completely new rulebook
# ------------------------------
@router.post("/update")
def upload_new_rulebook(req: NewRulebookRequest, db: Session = Depends(get_db)):
    new_rb = crud.create_rulebook(db, req.content)
    return {
        "detail": "New rulebook created successfully",
        "version": new_rb.version
    }

# ------------------------------
# View all versions
# ------------------------------
@router.get("/all")
def view_all_rulebooks(db: Session = Depends(get_db)):
    rbs = crud.get_all_rulebooks(db)
    return [
        {"version": rb.version, "created_at": rb.created_at, "rules": rb.content}
        for rb in rbs
    ]

# ------------------------------
# Rollback to a specific version
# ------------------------------
@router.post("/rollback/{version}")
def rollback_rulebook_endpoint(version: int, db: Session = Depends(get_db)):
    rb = crud.rollback_rulebook(db, version)
    if not rb:
        raise HTTPException(status_code=404, detail=f"Version {version} not found")
    return {
        "detail": f"Rulebook rolled back to version {version}",
        "new_version": rb.version
    }

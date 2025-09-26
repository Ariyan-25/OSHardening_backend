from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from crud.rules import update_rulebook_section, get_current_rulebook
from db.db_connection import get_db

router = APIRouter(prefix="/rulebook", tags=["Rulebook"])

# Request schema for updating a rulebook section
class RulebookUpdateRequest(BaseModel):
    section: str
    updates: dict

# Endpoint to update a specific section of the rulebook
@router.post("/update")
def update_rulebook_endpoint(request: RulebookUpdateRequest, db: Session = Depends(get_db)):
    updated_rb = update_rulebook_section(db, request.section, request.updates)
    if not updated_rb:
        raise HTTPException(status_code=400, detail="Invalid section path or update failed")
    return {
        "message": "Rulebook updated successfully",
        "new_version": updated_rb.version,
        "content": updated_rb.content
    }

# Endpoint to fetch the current/latest rulebook
@router.get("/current")
def fetch_current_rulebook(db: Session = Depends(get_db)):
    rb = get_current_rulebook(db)
    if not rb:
        raise HTTPException(status_code=404, detail="No rulebook found")
    return {
        "version": rb.version,
        "created_at": rb.created_at,
        "content": rb.content
    }

# Optional: Endpoint to view all versions
@router.get("/all")
def view_all_rulebooks(db: Session = Depends(get_db)):
    from crud.rules import get_all_rulebooks  # lazy import to avoid circular issues
    rbs = get_all_rulebooks(db)
    return [
        {"version": rb.version, "created_at": rb.created_at, "content": rb.content} 
        for rb in rbs
    ]

# Optional: Endpoint to rollback to a specific version
@router.post("/rollback/{version}")
def rollback_rulebook(version: int, db: Session = Depends(get_db)):
    from crud.rules import rollback_rulebook
    rb = rollback_rulebook(db, version)
    if not rb:
        raise HTTPException(status_code=404, detail="Version not found")
    return {
        "message": f"Rolled back to version {version}",
        "new_version": rb.version
    }

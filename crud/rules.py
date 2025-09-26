from sqlalchemy.orm import Session
from models.rules import Rulebook
from copy import deepcopy

# ------------------------------
# Create a new rulebook version
# ------------------------------
def create_rulebook(db: Session, content: dict):
    latest = db.query(Rulebook).order_by(Rulebook.version.desc()).first()
    new_version = 1 if not latest else latest.version + 1

    new_rb = Rulebook(version=new_version, content=content)
    db.add(new_rb)
    db.commit()
    db.refresh(new_rb)
    return new_rb

# ------------------------------
# Get the latest/current rulebook
# ------------------------------
def get_current_rulebook(db: Session):
    return db.query(Rulebook).order_by(Rulebook.version.desc()).first()

# ------------------------------
# Get all rulebook versions
# ------------------------------
def get_all_rulebooks(db: Session):
    return db.query(Rulebook).order_by(Rulebook.version.desc()).all()

# ------------------------------
# Rollback to a specific version
# ------------------------------
def rollback_rulebook(db: Session, version: int):
    rb = db.query(Rulebook).filter(Rulebook.version == version).first()
    if not rb:
        return None
    return create_rulebook(db, rb.content)

# ------------------------------
# Update a nested section helper
# ------------------------------
def update_nested_section(data: dict, section_path: str, updates: dict):
    """
    Traverse the nested dict using dot-separated path and apply updates.
    """
    keys = section_path.split(".")
    d = data
    for k in keys[:-1]:
        if k not in d:
            return False  # invalid path
        d = d[k]
    last_key = keys[-1]
    if last_key not in d:
        return False
    d[last_key].update(updates)
    return True

# ------------------------------
# Update rulebook section
# ------------------------------
def update_rulebook_section(db: Session, section: str, updates: dict):
    """
    Update a section in the current rulebook and create a new version.
    """
    current_rb = get_current_rulebook(db)
    if not current_rb:
        return None

    new_content = deepcopy(current_rb.content)
    success = update_nested_section(new_content, section, updates)
    if not success:
        return None  # invalid section path

    # Create new version with updated content
    return create_rulebook(db, new_content)

# ------------------------------
# Compare employee settings with rulebook
# ------------------------------
def compare_rulebook_section(employee_data: dict, rulebook_section: dict):
    """
    Recursively compare employee settings with rulebook section.
    Returns:
        compliance: percentage of rules matched
        missing: list of keys that are missing or incorrect
    """
    missing = []

    def compare(emp, rb, path=""):
        if isinstance(rb, dict):
            for k, v in rb.items():
                sub_path = f"{path}.{k}" if path else k
                if k not in emp:
                    missing.append(sub_path)
                else:
                    compare(emp[k], v, sub_path)
        else:
            if emp != rb:
                missing.append(path)

    compare(employee_data, rulebook_section)
    total_rules = sum(1 for _ in iter_flatten(rulebook_section))
    compliance = 100 * (1 - len(missing)/total_rules) if total_rules else 100
    return compliance, missing

def iter_flatten(d):
    """Flatten all keys in a nested dict to count total rules"""
    for v in d.values():
        if isinstance(v, dict):
            yield from iter_flatten(v)
        else:
            yield v

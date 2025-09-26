import json
from crud.rules import create_rulebook
from db.db_connection import SessionLocal

db = SessionLocal()

# Load the new merged rulebook
with open("data/initial_rulebook.json") as f:
    initial_rulebook = json.load(f)

# Create rulebook in DB
create_rulebook(db, initial_rulebook)
db.close()

print("Initial rulebook initialized in DB ✅")

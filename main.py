from fastapi import FastAPI
from routers import employee
from routers import admin
from routers import rulebook
from routers import health

app = FastAPI(
    title="OS Hardening Backend",
    description="API for managing employees and rulebook compliance",
    version="1.0.0"
)

# Register routers
app.include_router(employee.router)
app.include_router(admin.router)
app.include_router(rulebook.router)
app.include_router(health.router)  

@app.get("/")
def root():
    return {"message": "Backend server is running 🚀"}

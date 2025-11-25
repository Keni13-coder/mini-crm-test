from fastapi import FastAPI
from app.db import init_db
from app.routers import operators, sources, contacts, leads

app = FastAPI(title="Mini CRM - Lead Distribution System", version="1.0.0")

app.include_router(operators.router, prefix="/api/operators", tags=["operators"])
app.include_router(sources.router, prefix="/api/sources", tags=["sources"])
app.include_router(contacts.router, prefix="/api/contacts", tags=["contacts"])
app.include_router(leads.router, prefix="/api/leads", tags=["leads"])

@app.on_event("startup")
async def startup_event():
    await init_db()

@app.get("/")
async def root():
    return {"message": "Mini CRM API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
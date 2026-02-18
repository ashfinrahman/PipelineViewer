from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import shutil
import os

import models
import schemas
import crud
from database import engine, get_db
from import_utils import import_placements_from_csv, import_placements_from_excel

# Create database tables
models.Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Tech Pipeline Explorer API",
    description="API for tracking university-to-company software engineering placement pipelines",
    version="1.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check
@app.get("/")
def read_root():
    return {
        "message": "Tech Pipeline Explorer API",
        "version": "1.0.0",
        "docs": "/docs"
    }


# University Endpoints
@app.get("/universities", response_model=List[schemas.University])
def get_universities(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all universities"""
    universities = crud.get_universities(db, skip=skip, limit=limit)
    return universities


@app.get("/universities/{university_id}", response_model=schemas.University)
def get_university(university_id: int, db: Session = Depends(get_db)):
    """Get university by ID"""
    university = crud.get_university(db, university_id=university_id)
    if university is None:
        raise HTTPException(status_code=404, detail="University not found")
    return university


@app.get("/universities/{university_id}/placements", response_model=List[schemas.CompanyPlacementDetail])
def get_university_placements(
    university_id: int,
    year: int,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get top company placements for a university in a specific year"""
    university = crud.get_university(db, university_id=university_id)
    if university is None:
        raise HTTPException(status_code=404, detail="University not found")
    
    placements = crud.get_university_placements_by_year(db, university_id, year, limit)
    return placements


@app.get("/universities/search/{short_name}", response_model=schemas.University)
def search_university_by_short_name(short_name: str, db: Session = Depends(get_db)):
    """Search university by short name (e.g., 'UIUC', 'MIT')"""
    university = crud.get_university_by_short_name(db, short_name=short_name)
    if university is None:
        raise HTTPException(status_code=404, detail="University not found")
    return university


# Company Endpoints
@app.get("/companies", response_model=List[schemas.Company])
def get_companies(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all companies"""
    companies = crud.get_companies(db, skip=skip, limit=limit)
    return companies


@app.get("/companies/{company_id}", response_model=schemas.Company)
def get_company(company_id: int, db: Session = Depends(get_db)):
    """Get company by ID"""
    company = crud.get_company(db, company_id=company_id)
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


@app.get("/companies/{company_id}/placements", response_model=List[schemas.UniversityPlacementDetail])
def get_company_placements(
    company_id: int,
    year: int,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get top university sources for a company in a specific year"""
    company = crud.get_company(db, company_id=company_id)
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    
    placements = crud.get_company_placements_by_year(db, company_id, year, limit)
    return placements


@app.get("/companies/search/{name}", response_model=schemas.Company)
def search_company_by_name(name: str, db: Session = Depends(get_db)):
    """Search company by name"""
    company = crud.get_company_by_name(db, name=name)
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


# Placement Endpoints
@app.get("/placements", response_model=List[schemas.Placement])
def get_placements(
    year: Optional[int] = None,
    university_id: Optional[int] = None,
    company_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get placements with optional filters"""
    placements = crud.get_placements(
        db,
        year=year,
        university_id=university_id,
        company_id=company_id,
        skip=skip,
        limit=limit
    )
    return placements


@app.post("/placements", response_model=schemas.Placement)
def create_placement(
    placement: schemas.PlacementCreate,
    db: Session = Depends(get_db)
):
    """Create a new placement record"""
    return crud.create_placement(db=db, placement=placement)


# Analytics Endpoints
@app.get("/analytics/top-pipelines", response_model=List[schemas.TopPipeline])
def get_top_pipelines(
    year: int,
    limit: int = Query(default=20, le=100),
    db: Session = Depends(get_db)
):
    """Get top university-company pipelines by total placements"""
    return crud.get_top_pipelines(db, year=year, limit=limit)


@app.get("/analytics/university/{university_id}/summary", response_model=schemas.UniversitySummary)
def get_university_summary(
    university_id: int,
    year: int,
    db: Session = Depends(get_db)
):
    """Get summary statistics for a university"""
    summary = crud.get_university_summary(db, university_id=university_id, year=year)
    if summary is None:
        raise HTTPException(status_code=404, detail="University not found")
    return summary


@app.get("/analytics/company/{company_id}/summary", response_model=schemas.CompanySummary)
def get_company_summary(
    company_id: int,
    year: int,
    db: Session = Depends(get_db)
):
    """Get summary statistics for a company"""
    summary = crud.get_company_summary(db, company_id=company_id, year=year)
    if summary is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return summary


# Import Endpoints
@app.post("/import/csv", response_model=schemas.CSVImportResponse)
async def import_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Import placement data from CSV file.
    
    Expected CSV format:
    university_name, university_short_name, university_location, company_name, 
    company_industry, company_headquarters, year, intern_count, newgrad_count
    """
    
    # Save uploaded file temporarily
    temp_file = f"temp_{file.filename}"
    try:
        with open(temp_file, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Import data
        result = import_placements_from_csv(db, temp_file)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
    
    finally:
        # Clean up temp file
        if os.path.exists(temp_file):
            os.remove(temp_file)


@app.post("/import/excel", response_model=schemas.CSVImportResponse)
async def import_excel(
    file: UploadFile = File(...),
    sheet_name: str = "0",
    db: Session = Depends(get_db)
):
    """
    Import placement data from Excel file.
    
    Expected Excel format is the same as CSV.
    """
    
    # Save uploaded file temporarily
    temp_file = f"temp_{file.filename}"
    try:
        with open(temp_file, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Import data
        result = import_placements_from_excel(db, temp_file, sheet_name)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
    
    finally:
        # Clean up temp file
        if os.path.exists(temp_file):
            os.remove(temp_file)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
import models
import schemas


# University CRUD
def get_university(db: Session, university_id: int):
    return db.query(models.University).filter(models.University.id == university_id).first()


def get_university_by_short_name(db: Session, short_name: str):
    return db.query(models.University).filter(models.University.short_name == short_name).first()


def get_universities(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.University).offset(skip).limit(limit).all()


def create_university(db: Session, university: schemas.UniversityCreate):
    db_university = models.University(**university.dict())
    db.add(db_university)
    db.commit()
    db.refresh(db_university)
    return db_university


# Company CRUD
def get_company(db: Session, company_id: int):
    return db.query(models.Company).filter(models.Company.id == company_id).first()


def get_company_by_name(db: Session, name: str):
    return db.query(models.Company).filter(models.Company.name == name).first()


def get_companies(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Company).offset(skip).limit(limit).all()


def create_company(db: Session, company: schemas.CompanyCreate):
    db_company = models.Company(**company.dict())
    db.add(db_company)
    db.commit()
    db.refresh(db_company)
    return db_company


# Placement CRUD
def get_placement(db: Session, placement_id: int):
    return db.query(models.Placement).filter(models.Placement.id == placement_id).first()


def get_placements(
    db: Session,
    year: Optional[int] = None,
    university_id: Optional[int] = None,
    company_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100
):
    query = db.query(models.Placement)
    
    if year:
        query = query.filter(models.Placement.year == year)
    if university_id:
        query = query.filter(models.Placement.university_id == university_id)
    if company_id:
        query = query.filter(models.Placement.company_id == company_id)
    
    return query.offset(skip).limit(limit).all()


def create_placement(db: Session, placement: schemas.PlacementCreate):
    db_placement = models.Placement(**placement.dict())
    db.add(db_placement)
    db.commit()
    db.refresh(db_placement)
    return db_placement


def update_placement(
    db: Session,
    university_id: int,
    company_id: int,
    year: int,
    intern_count: int,
    newgrad_count: int
):
    """Update or create a placement record"""
    placement = db.query(models.Placement).filter(
        models.Placement.university_id == university_id,
        models.Placement.company_id == company_id,
        models.Placement.year == year
    ).first()
    
    if placement:
        placement.intern_count = intern_count
        placement.newgrad_count = newgrad_count
    else:
        placement = models.Placement(
            university_id=university_id,
            company_id=company_id,
            year=year,
            intern_count=intern_count,
            newgrad_count=newgrad_count
        )
        db.add(placement)
    
    db.commit()
    db.refresh(placement)
    return placement


# Analytics queries
def get_university_placements_by_year(
    db: Session,
    university_id: int,
    year: int,
    limit: int = 10
) -> List[schemas.CompanyPlacementDetail]:
    """Get top companies for a university in a specific year with percentages"""
    
    # Get total placements for the university in this year
    total = db.query(
        func.sum(models.Placement.intern_count + models.Placement.newgrad_count)
    ).filter(
        models.Placement.university_id == university_id,
        models.Placement.year == year
    ).scalar() or 0
    
    if total == 0:
        return []
    
    # Get placements with company details
    placements = db.query(
        models.Company.name,
        models.Placement.intern_count,
        models.Placement.newgrad_count,
        (models.Placement.intern_count + models.Placement.newgrad_count).label('total')
    ).join(
        models.Placement, models.Company.id == models.Placement.company_id
    ).filter(
        models.Placement.university_id == university_id,
        models.Placement.year == year
    ).order_by(
        desc('total')
    ).limit(limit).all()
    
    # Calculate percentages
    result = []
    for name, intern, newgrad, count in placements:
        result.append(schemas.CompanyPlacementDetail(
            name=name,
            intern=intern,
            newgrad=newgrad,
            total=count,
            percentage=round((count / total) * 100, 1)
        ))
    
    return result


def get_company_placements_by_year(
    db: Session,
    company_id: int,
    year: int,
    limit: int = 10
) -> List[schemas.UniversityPlacementDetail]:
    """Get top universities for a company in a specific year with percentages"""
    
    # Get total placements for the company in this year
    total = db.query(
        func.sum(models.Placement.intern_count + models.Placement.newgrad_count)
    ).filter(
        models.Placement.company_id == company_id,
        models.Placement.year == year
    ).scalar() or 0
    
    if total == 0:
        return []
    
    # Get placements with university details
    placements = db.query(
        models.University.name,
        models.Placement.intern_count,
        models.Placement.newgrad_count,
        (models.Placement.intern_count + models.Placement.newgrad_count).label('total')
    ).join(
        models.Placement, models.University.id == models.Placement.university_id
    ).filter(
        models.Placement.company_id == company_id,
        models.Placement.year == year
    ).order_by(
        desc('total')
    ).limit(limit).all()
    
    # Calculate percentages
    result = []
    for name, intern, newgrad, count in placements:
        result.append(schemas.UniversityPlacementDetail(
            name=name,
            intern=intern,
            newgrad=newgrad,
            total=count,
            percentage=round((count / total) * 100, 1)
        ))
    
    return result


def get_top_pipelines(db: Session, year: int, limit: int = 20) -> List[schemas.TopPipeline]:
    """Get top university-company pipelines by total placements"""
    
    pipelines = db.query(
        models.University.name.label('university_name'),
        models.University.short_name.label('university_short_name'),
        models.Company.name.label('company_name'),
        (models.Placement.intern_count + models.Placement.newgrad_count).label('total_placements'),
        models.Placement.intern_count,
        models.Placement.newgrad_count,
        models.Placement.year
    ).join(
        models.University, models.Placement.university_id == models.University.id
    ).join(
        models.Company, models.Placement.company_id == models.Company.id
    ).filter(
        models.Placement.year == year
    ).order_by(
        desc('total_placements')
    ).limit(limit).all()
    
    return [
        schemas.TopPipeline(
            university_name=p.university_name,
            university_short_name=p.university_short_name,
            company_name=p.company_name,
            total_placements=p.total_placements,
            intern_count=p.intern_count,
            newgrad_count=p.newgrad_count,
            year=p.year
        )
        for p in pipelines
    ]


def get_university_summary(db: Session, university_id: int, year: int) -> Optional[schemas.UniversitySummary]:
    """Get summary statistics for a university"""
    
    university = get_university(db, university_id)
    if not university:
        return None
    
    # Total placements
    total_placements = db.query(
        func.sum(models.Placement.intern_count + models.Placement.newgrad_count)
    ).filter(
        models.Placement.university_id == university_id,
        models.Placement.year == year
    ).scalar() or 0
    
    # Total companies
    total_companies = db.query(
        func.count(func.distinct(models.Placement.company_id))
    ).filter(
        models.Placement.university_id == university_id,
        models.Placement.year == year
    ).scalar() or 0
    
    # Top company
    top_company_data = db.query(
        models.Company.name,
        (models.Placement.intern_count + models.Placement.newgrad_count).label('total')
    ).join(
        models.Placement, models.Company.id == models.Placement.company_id
    ).filter(
        models.Placement.university_id == university_id,
        models.Placement.year == year
    ).order_by(desc('total')).first()
    
    top_company = top_company_data[0] if top_company_data else "N/A"
    top_company_count = top_company_data[1] if top_company_data else 0
    
    avg_placements = (total_placements / total_companies) if total_companies > 0 else 0
    
    return schemas.UniversitySummary(
        name=university.name,
        short_name=university.short_name,
        total_placements=total_placements,
        total_companies=total_companies,
        avg_placements_per_company=round(avg_placements, 1),
        top_company=top_company,
        top_company_count=top_company_count
    )


def get_company_summary(db: Session, company_id: int, year: int) -> Optional[schemas.CompanySummary]:
    """Get summary statistics for a company"""
    
    company = get_company(db, company_id)
    if not company:
        return None
    
    # Total placements
    total_placements = db.query(
        func.sum(models.Placement.intern_count + models.Placement.newgrad_count)
    ).filter(
        models.Placement.company_id == company_id,
        models.Placement.year == year
    ).scalar() or 0
    
    # Total universities
    total_universities = db.query(
        func.count(func.distinct(models.Placement.university_id))
    ).filter(
        models.Placement.company_id == company_id,
        models.Placement.year == year
    ).scalar() or 0
    
    # Top university
    top_university_data = db.query(
        models.University.name,
        (models.Placement.intern_count + models.Placement.newgrad_count).label('total')
    ).join(
        models.Placement, models.University.id == models.Placement.university_id
    ).filter(
        models.Placement.company_id == company_id,
        models.Placement.year == year
    ).order_by(desc('total')).first()
    
    top_university = top_university_data[0] if top_university_data else "N/A"
    top_university_count = top_university_data[1] if top_university_data else 0
    
    avg_placements = (total_placements / total_universities) if total_universities > 0 else 0
    
    return schemas.CompanySummary(
        name=company.name,
        total_placements=total_placements,
        total_universities=total_universities,
        avg_placements_per_university=round(avg_placements, 1),
        top_university=top_university,
        top_university_count=top_university_count
    )

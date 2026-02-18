import pandas as pd
from sqlalchemy.orm import Session
from typing import List
import crud
import schemas
import models


def import_placements_from_csv(db: Session, file_path: str) -> schemas.CSVImportResponse:
    """
    Import placement data from CSV file.
    
    Expected CSV format:
    university_name,university_short_name,university_location,company_name,company_industry,company_headquarters,year,intern_count,newgrad_count
    
    Example:
    University of Illinois Urbana-Champaign,UIUC,Urbana-Champaign IL,Amazon,Technology,Seattle WA,2024,234,108
    """
    
    errors = []
    universities_created = 0
    companies_created = 0
    placements_created = 0
    placements_updated = 0
    
    try:
        # Read CSV file
        df = pd.read_csv(file_path)
        
        # Validate required columns
        required_columns = [
            'university_name', 'university_short_name', 'company_name', 
            'year', 'intern_count', 'newgrad_count'
        ]
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return schemas.CSVImportResponse(
                success=False,
                message=f"Missing required columns: {', '.join(missing_columns)}",
                universities_created=0,
                companies_created=0,
                placements_created=0,
                placements_updated=0,
                errors=[f"Missing columns: {', '.join(missing_columns)}"]
            )
        
        # Process each row
        for idx, row in df.iterrows():
            try:
                # Get or create university
                university = crud.get_university_by_short_name(db, row['university_short_name'])
                if not university:
                    university_data = schemas.UniversityCreate(
                        name=row['university_name'],
                        short_name=row['university_short_name'],
                        location=row.get('university_location')
                    )
                    university = crud.create_university(db, university_data)
                    universities_created += 1
                
                # Get or create company
                company = crud.get_company_by_name(db, row['company_name'])
                if not company:
                    company_data = schemas.CompanyCreate(
                        name=row['company_name'],
                        industry=row.get('company_industry'),
                        headquarters=row.get('company_headquarters')
                    )
                    company = crud.create_company(db, company_data)
                    companies_created += 1
                
                # Check if placement already exists
                existing_placement = db.query(models.Placement).filter(
                    models.Placement.university_id == university.id,
                    models.Placement.company_id == company.id,
                    models.Placement.year == int(row['year'])
                ).first()
                
                # Create or update placement
                if existing_placement:
                    existing_placement.intern_count = int(row['intern_count'])
                    existing_placement.newgrad_count = int(row['newgrad_count'])
                    db.commit()
                    placements_updated += 1
                else:
                    placement_data = schemas.PlacementCreate(
                        university_id=university.id,
                        company_id=company.id,
                        year=int(row['year']),
                        intern_count=int(row['intern_count']),
                        newgrad_count=int(row['newgrad_count'])
                    )
                    crud.create_placement(db, placement_data)
                    placements_created += 1
                    
            except Exception as e:
                error_msg = f"Row {idx + 2}: {str(e)}"
                errors.append(error_msg)
                continue
        
        return schemas.CSVImportResponse(
            success=True,
            message=f"Successfully imported data. Created {universities_created} universities, {companies_created} companies, {placements_created} placements. Updated {placements_updated} placements.",
            universities_created=universities_created,
            companies_created=companies_created,
            placements_created=placements_created,
            placements_updated=placements_updated,
            errors=errors
        )
        
    except Exception as e:
        return schemas.CSVImportResponse(
            success=False,
            message=f"Failed to process CSV: {str(e)}",
            universities_created=universities_created,
            companies_created=companies_created,
            placements_created=placements_created,
            placements_updated=placements_updated,
            errors=[str(e)]
        )


def import_placements_from_excel(db: Session, file_path: str, sheet_name: str = 0) -> schemas.CSVImportResponse:
    """
    Import placement data from Excel file.
    
    Expected Excel format is the same as CSV:
    university_name | university_short_name | university_location | company_name | company_industry | company_headquarters | year | intern_count | newgrad_count
    """
    
    errors = []
    universities_created = 0
    companies_created = 0
    placements_created = 0
    placements_updated = 0
    
    try:
        # Read Excel file
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        
        # Validate required columns
        required_columns = [
            'university_name', 'university_short_name', 'company_name', 
            'year', 'intern_count', 'newgrad_count'
        ]
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return schemas.CSVImportResponse(
                success=False,
                message=f"Missing required columns: {', '.join(missing_columns)}",
                universities_created=0,
                companies_created=0,
                placements_created=0,
                placements_updated=0,
                errors=[f"Missing columns: {', '.join(missing_columns)}"]
            )
        
        # Process each row
        for idx, row in df.iterrows():
            try:
                # Get or create university
                university = crud.get_university_by_short_name(db, row['university_short_name'])
                if not university:
                    university_data = schemas.UniversityCreate(
                        name=row['university_name'],
                        short_name=row['university_short_name'],
                        location=row.get('university_location')
                    )
                    university = crud.create_university(db, university_data)
                    universities_created += 1
                
                # Get or create company
                company = crud.get_company_by_name(db, row['company_name'])
                if not company:
                    company_data = schemas.CompanyCreate(
                        name=row['company_name'],
                        industry=row.get('company_industry'),
                        headquarters=row.get('company_headquarters')
                    )
                    company = crud.create_company(db, company_data)
                    companies_created += 1
                
                # Check if placement already exists
                existing_placement = db.query(models.Placement).filter(
                    models.Placement.university_id == university.id,
                    models.Placement.company_id == company.id,
                    models.Placement.year == int(row['year'])
                ).first()
                
                # Create or update placement
                if existing_placement:
                    existing_placement.intern_count = int(row['intern_count'])
                    existing_placement.newgrad_count = int(row['newgrad_count'])
                    db.commit()
                    placements_updated += 1
                else:
                    placement_data = schemas.PlacementCreate(
                        university_id=university.id,
                        company_id=company.id,
                        year=int(row['year']),
                        intern_count=int(row['intern_count']),
                        newgrad_count=int(row['newgrad_count'])
                    )
                    crud.create_placement(db, placement_data)
                    placements_created += 1
                    
            except Exception as e:
                error_msg = f"Row {idx + 2}: {str(e)}"
                errors.append(error_msg)
                continue
        
        return schemas.CSVImportResponse(
            success=True,
            message=f"Successfully imported data. Created {universities_created} universities, {companies_created} companies, {placements_created} placements. Updated {placements_updated} placements.",
            universities_created=universities_created,
            companies_created=companies_created,
            placements_created=placements_created,
            placements_updated=placements_updated,
            errors=errors
        )
        
    except Exception as e:
        return schemas.CSVImportResponse(
            success=False,
            message=f"Failed to process Excel file: {str(e)}",
            universities_created=universities_created,
            companies_created=companies_created,
            placements_created=placements_created,
            placements_updated=placements_updated,
            errors=[str(e)]
        )


def generate_sample_csv(output_path: str = "sample_placements.csv"):
    """Generate a sample CSV file with the correct format"""
    
    sample_data = {
        'university_name': [
            'University of Illinois Urbana-Champaign',
            'University of Illinois Urbana-Champaign',
            'Stanford University',
            'Stanford University',
            'Massachusetts Institute of Technology'
        ],
        'university_short_name': ['UIUC', 'UIUC', 'Stanford', 'Stanford', 'MIT'],
        'university_location': [
            'Urbana-Champaign, IL',
            'Urbana-Champaign, IL',
            'Stanford, CA',
            'Stanford, CA',
            'Cambridge, MA'
        ],
        'company_name': ['Amazon', 'Google', 'Google', 'Meta', 'Google'],
        'company_industry': ['Technology', 'Technology', 'Technology', 'Technology', 'Technology'],
        'company_headquarters': ['Seattle, WA', 'Mountain View, CA', 'Mountain View, CA', 'Menlo Park, CA', 'Mountain View, CA'],
        'year': [2024, 2024, 2024, 2024, 2024],
        'intern_count': [234, 178, 267, 245, 257],
        'newgrad_count': [108, 89, 145, 133, 141]
    }
    
    df = pd.DataFrame(sample_data)
    df.to_csv(output_path, index=False)
    print(f"Sample CSV generated: {output_path}")

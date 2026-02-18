"""
Initialize the database with sample data
"""

from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
import crud
import schemas

# Create tables
models.Base.metadata.create_all(bind=engine)


def init_sample_data():
    """Initialize database with sample placement data"""
    
    db = SessionLocal()
    
    try:
        # Sample universities
        universities_data = [
            {"name": "University of Illinois Urbana-Champaign", "short_name": "UIUC", "location": "Urbana-Champaign, IL"},
            {"name": "Stanford University", "short_name": "Stanford", "location": "Stanford, CA"},
            {"name": "Massachusetts Institute of Technology", "short_name": "MIT", "location": "Cambridge, MA"},
            {"name": "Carnegie Mellon University", "short_name": "Carnegie Mellon", "location": "Pittsburgh, PA"},
            {"name": "University of California, Berkeley", "short_name": "UC Berkeley", "location": "Berkeley, CA"},
            {"name": "Georgia Institute of Technology", "short_name": "Georgia Tech", "location": "Atlanta, GA"},
            {"name": "University of Texas at Austin", "short_name": "UT Austin", "location": "Austin, TX"},
            {"name": "Temple University", "short_name": "Temple University", "location": "Philadelphia, PA"},
        ]
        
        universities = {}
        for uni_data in universities_data:
            existing = crud.get_university_by_short_name(db, uni_data["short_name"])
            if not existing:
                uni = crud.create_university(db, schemas.UniversityCreate(**uni_data))
                universities[uni_data["short_name"]] = uni
                print(f"Created university: {uni.name}")
            else:
                universities[uni_data["short_name"]] = existing
                print(f"University already exists: {existing.name}")
        
        # Sample companies
        companies_data = [
            {"name": "Amazon", "industry": "Technology", "headquarters": "Seattle, WA"},
            {"name": "Google", "industry": "Technology", "headquarters": "Mountain View, CA"},
            {"name": "Microsoft", "industry": "Technology", "headquarters": "Redmond, WA"},
            {"name": "Meta", "industry": "Technology", "headquarters": "Menlo Park, CA"},
            {"name": "Apple", "industry": "Technology", "headquarters": "Cupertino, CA"},
            {"name": "Comcast", "industry": "Telecommunications", "headquarters": "Philadelphia, PA"},
            {"name": "SAP", "industry": "Enterprise Software", "headquarters": "Walldorf, Germany"},
            {"name": "Capital One", "industry": "Financial Services", "headquarters": "McLean, VA"},
        ]
        
        companies = {}
        for comp_data in companies_data:
            existing = crud.get_company_by_name(db, comp_data["name"])
            if not existing:
                comp = crud.create_company(db, schemas.CompanyCreate(**comp_data))
                companies[comp_data["name"]] = comp
                print(f"Created company: {comp.name}")
            else:
                companies[comp_data["name"]] = existing
                print(f"Company already exists: {existing.name}")
        
        # Sample placements for 2024
        placements_2024 = [
            # UIUC
            {"university": "UIUC", "company": "Amazon", "year": 2024, "intern": 234, "newgrad": 108},
            {"university": "UIUC", "company": "Microsoft", "year": 2024, "intern": 201, "newgrad": 97},
            {"university": "UIUC", "company": "Google", "year": 2024, "intern": 178, "newgrad": 89},
            {"university": "UIUC", "company": "Meta", "year": 2024, "intern": 124, "newgrad": 65},
            {"university": "UIUC", "company": "Apple", "year": 2024, "intern": 98, "newgrad": 58},
            {"university": "UIUC", "company": "Capital One", "year": 2024, "intern": 89, "newgrad": 45},
            
            # Stanford
            {"university": "Stanford", "company": "Google", "year": 2024, "intern": 267, "newgrad": 145},
            {"university": "Stanford", "company": "Meta", "year": 2024, "intern": 245, "newgrad": 133},
            {"university": "Stanford", "company": "Apple", "year": 2024, "intern": 187, "newgrad": 102},
            {"university": "Stanford", "company": "Microsoft", "year": 2024, "intern": 151, "newgrad": 83},
            {"university": "Stanford", "company": "Amazon", "year": 2024, "intern": 128, "newgrad": 70},
            
            # MIT
            {"university": "MIT", "company": "Google", "year": 2024, "intern": 257, "newgrad": 141},
            {"university": "MIT", "company": "Microsoft", "year": 2024, "intern": 208, "newgrad": 113},
            {"university": "MIT", "company": "Amazon", "year": 2024, "intern": 186, "newgrad": 101},
            {"university": "MIT", "company": "Meta", "year": 2024, "intern": 166, "newgrad": 90},
            {"university": "MIT", "company": "Apple", "year": 2024, "intern": 128, "newgrad": 70},
            
            # Temple
            {"university": "Temple University", "company": "Comcast", "year": 2024, "intern": 132, "newgrad": 55},
            {"university": "Temple University", "company": "SAP", "year": 2024, "intern": 95, "newgrad": 48},
            {"university": "Temple University", "company": "Amazon", "year": 2024, "intern": 35, "newgrad": 19},
            
            # Georgia Tech
            {"university": "Georgia Tech", "company": "Amazon", "year": 2024, "intern": 265, "newgrad": 122},
            {"university": "Georgia Tech", "company": "Microsoft", "year": 2024, "intern": 204, "newgrad": 94},
            {"university": "Georgia Tech", "company": "Google", "year": 2024, "intern": 183, "newgrad": 84},
            {"university": "Georgia Tech", "company": "Meta", "year": 2024, "intern": 136, "newgrad": 62},
            {"university": "Georgia Tech", "company": "Capital One", "year": 2024, "intern": 121, "newgrad": 55},
        ]
        
        placements_created = 0
        for p in placements_2024:
            uni = universities.get(p["university"])
            comp = companies.get(p["company"])
            
            if uni and comp:
                placement_data = schemas.PlacementCreate(
                    university_id=uni.id,
                    company_id=comp.id,
                    year=p["year"],
                    intern_count=p["intern"],
                    newgrad_count=p["newgrad"]
                )
                
                try:
                    crud.create_placement(db, placement_data)
                    placements_created += 1
                    print(f"Created placement: {p['university']} -> {p['company']} ({p['year']})")
                except Exception as e:
                    print(f"Placement already exists or error: {p['university']} -> {p['company']}")
        
        print(f"\n✅ Sample data initialized!")
        print(f"Created {placements_created} new placements")
        
    finally:
        db.close()


if __name__ == "__main__":
    print("Initializing database with sample data...")
    init_sample_data()

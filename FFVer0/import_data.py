import pandas as pd
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models

# Function to generate a simple short code (e.g., "Temple University" -> "TEMPLE")
def generate_short_name(name):
    # Special cases
    if "Pennsylvania" in name: return "UPENN"
    if "Temple" in name: return "TEMPLE"
    if "Drexel" in name: return "DREXEL"
    if "State" in name: return "PSU"
    if "Georgia" in name: return "GATECH"
    # Default: First word, uppercase
    return name.split(' ')[0].upper()

def import_csv_data():
    db = SessionLocal()
    print("Reading CSV data...")
    
    try:
        df = pd.read_csv("data.csv")
    except FileNotFoundError:
        print("❌ Error: data.csv not found! Make sure it's in the FFVer0 folder.")
        return

    for index, row in df.iterrows():
        uni_name = row['university']
        comp_name = row['company']
        role_type = row['role']  # "Intern" or "New Grad"
        year_val = int(row['year'])
        count_val = int(row['count'])

        # --- 1. Find or Create University ---
        university = db.query(models.University).filter(models.University.name == uni_name).first()
        if not university:
            # Your model requires a short_name, so we generate one
            short_code = generate_short_name(uni_name)
            university = models.University(
                name=uni_name, 
                short_name=short_code, 
                location="Unknown"
            )
            db.add(university)
            db.commit()
            db.refresh(university)

        # --- 2. Find or Create Company ---
        company = db.query(models.Company).filter(models.Company.name == comp_name).first()
        if not company:
            company = models.Company(name=comp_name, industry="Tech", headquarters="Unknown")
            db.add(company)
            db.commit()
            db.refresh(company)

        # --- 3. Find or Create Placement ---
        # We check if a row already exists for this Uni + Company + Year
        placement = db.query(models.Placement).filter(
            models.Placement.university_id == university.id,
            models.Placement.company_id == company.id,
            models.Placement.year == year_val
        ).first()

        if not placement:
            # Create a new row (initialize counts to 0)
            placement = models.Placement(
                university_id=university.id,
                company_id=company.id,
                year=year_val,
                intern_count=0,
                newgrad_count=0
            )
            db.add(placement)
        
        # --- 4. Update the correct column ---
        # This maps your CSV "Role" to the database columns
        if "Intern" in role_type:
            placement.intern_count += count_val
        else:
            placement.newgrad_count += count_val

        db.commit()
    
    db.close()
    print("✅ Successfully imported all data into the advanced schema!")

if __name__ == "__main__":
    import_csv_data()
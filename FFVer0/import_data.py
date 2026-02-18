import pandas as pd
from sqlalchemy.orm import Session
from database import SessionLocal
import models

# Function to generate a simple short code
def generate_short_name(name):
    if "Pennsylvania" in name: return "UPENN"
    if "Temple" in name: return "TEMPLE"
    if "Drexel" in name: return "DREXEL"
    if "State" in name: return "PSU"
    if "Georgia" in name: return "GATECH"
    return name.split(' ')[0].upper()

def import_csv_data():
    db = SessionLocal()
    print("Reading CSV data...")
    
    try:
        df = pd.read_csv("data.csv")
    except FileNotFoundError:
        print("❌ Error: data.csv not found! Make sure it's in the FFVer0 folder.")
        return

    stats = {
        'universities_created': 0,
        'companies_created': 0,
        'placements_created': 0,
        'placements_updated': 0,
        'rows_processed': 0,
        'errors': []
    }

    for index, row in df.iterrows():
        try:
            uni_name = row['university']
            comp_name = row['company']
            role_type = row['role']  # "Intern", "New Grad", or "Co-op"
            year_val = int(row['year'])
            count_val = int(row['count'])

            # --- 1. Find or Create University ---
            university = db.query(models.University).filter(models.University.name == uni_name).first()
            if not university:
                short_code = generate_short_name(uni_name)
                university = models.University(
                    name=uni_name, 
                    short_name=short_code, 
                    location="Unknown"
                )
                db.add(university)
                db.commit()
                db.refresh(university)
                stats['universities_created'] += 1
                print(f"  ✅ Created university: {uni_name}")

            # --- 2. Find or Create Company ---
            company = db.query(models.Company).filter(models.Company.name == comp_name).first()
            if not company:
                company = models.Company(name=comp_name, industry="Tech", headquarters="Unknown")
                db.add(company)
                db.commit()
                db.refresh(company)
                stats['companies_created'] += 1
                print(f"  ✅ Created company: {comp_name}")

            # --- 3. Find or Create Placement ---
            # Check if a row already exists for this Uni + Company + Year
            placement = db.query(models.Placement).filter(
                models.Placement.university_id == university.id,
                models.Placement.company_id == company.id,
                models.Placement.year == year_val
            ).first()

            is_new_placement = False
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
                is_new_placement = True
            
            # --- 4. Update the correct column ---
            # IMPROVED: Handle Co-op and Intern separately
            if "Intern" in role_type or "Co-op" in role_type:
                placement.intern_count += count_val
                print(f"  → {uni_name} → {comp_name} ({year_val}): +{count_val} {role_type} (Intern count now: {placement.intern_count})")
            elif "New Grad" in role_type:
                placement.newgrad_count += count_val
                print(f"  → {uni_name} → {comp_name} ({year_val}): +{count_val} {role_type} (NewGrad count now: {placement.newgrad_count})")
            else:
                # Unknown role type - default to new grad
                print(f"  ⚠️  Warning: Unknown role type '{role_type}' for {uni_name} → {comp_name}. Treating as New Grad.")
                placement.newgrad_count += count_val

            db.commit()
            
            if is_new_placement:
                stats['placements_created'] += 1
            else:
                stats['placements_updated'] += 1
            
            stats['rows_processed'] += 1
            
        except Exception as e:
            error_msg = f"Row {index + 2}: {str(e)}"
            stats['errors'].append(error_msg)
            print(f"  ❌ Error processing row {index + 2}: {e}")
            continue
    
    db.close()
    
    # Print summary
    print("\n" + "="*60)
    print("📊 IMPORT SUMMARY")
    print("="*60)
    print(f"✅ Rows processed: {stats['rows_processed']}")
    print(f"🎓 Universities created: {stats['universities_created']}")
    print(f"🏢 Companies created: {stats['companies_created']}")
    print(f"📝 Placements created: {stats['placements_created']}")
    print(f"🔄 Placements updated: {stats['placements_updated']}")
    
    if stats['errors']:
        print(f"\n⚠️  Errors encountered: {len(stats['errors'])}")
        for error in stats['errors']:
            print(f"  - {error}")
    
    print("\n✅ Successfully imported all data into the database!")

if __name__ == "__main__":
    import_csv_data()
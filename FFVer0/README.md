# Tech Pipeline Explorer - Backend API

A FastAPI backend for tracking university-to-company software engineering placement pipelines.

## Features

- 🎓 **University Management** - Track universities and their placement records
- 🏢 **Company Management** - Manage companies and their recruitment sources
- 📊 **Placement Tracking** - Record intern and new grad placements with yearly data
- 📈 **Analytics** - Get insights on top pipelines, summaries, and trends
- 📥 **Data Import** - Bulk import from CSV/Excel files
- 🔍 **Search & Filter** - Query data by university, company, year

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Validation**: Pydantic
- **Data Import**: Pandas

## Setup

### Prerequisites

- Python 3.8+
- PostgreSQL 12+

### Installation

1. **Clone the repository** (or navigate to backend directory)

2. **Create virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Set up PostgreSQL database**

```bash
# Create database
createdb tech_pipeline_db

# Or using psql
psql -U postgres
CREATE DATABASE tech_pipeline_db;
```

5. **Configure environment variables**

```bash
cp .env.example .env
# Edit .env with your database credentials
```

Example `.env`:

```
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/tech_pipeline_db
```

6. **Run the application**

```bash
python main.py
```

The API will be available at `http://localhost:8000`

### API Documentation

Once running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Database Schema

### Universities Table

- `id` - Primary key
- `name` - Full university name
- `short_name` - Abbreviation (e.g., "UIUC", "MIT")
- `location` - City, State

### Companies Table

- `id` - Primary key
- `name` - Company name
- `industry` - Industry sector
- `headquarters` - Location

### Placements Table

- `id` - Primary key
- `university_id` - Foreign key to universities
- `company_id` - Foreign key to companies
- `year` - Academic year
- `intern_count` - Number of intern placements
- `newgrad_count` - Number of new grad placements

## API Endpoints

### Universities

#### Get all universities

```
GET /universities?skip=0&limit=100
```

#### Get university by ID

```
GET /universities/{university_id}
```

#### Search university by short name

```
GET /universities/search/{short_name}
```

Example: `GET /universities/search/UIUC`

#### Get university placements

```
GET /universities/{university_id}/placements?year=2024&limit=10
```

### Companies

#### Get all companies

```
GET /companies?skip=0&limit=100
```

#### Get company by ID

```
GET /companies/{company_id}
```

#### Search company by name

```
GET /companies/search/{name}
```

Example: `GET /companies/search/Amazon`

#### Get company placements

```
GET /companies/{company_id}/placements?year=2024&limit=10
```

### Placements

#### Get placements with filters

```
GET /placements?year=2024&university_id=1&company_id=5
```

#### Create placement

```
POST /placements
```

Body:

```json
{
  "university_id": 1,
  "company_id": 5,
  "year": 2024,
  "intern_count": 150,
  "newgrad_count": 75
}
```

### Analytics

#### Get top pipelines

```
GET /analytics/top-pipelines?year=2024&limit=20
```

Returns the top university-company pipelines by total placements.

#### Get university summary

```
GET /analytics/university/{university_id}/summary?year=2024
```

Returns statistics: total placements, total companies, average placements, top company.

#### Get company summary

```
GET /analytics/company/{company_id}/summary?year=2024
```

Returns statistics: total placements, total universities, average placements, top university.

### Data Import

#### Import from CSV

```
POST /import/csv
```

Upload a CSV file with the following format:

| university_name                         | university_short_name | university_location  | company_name | company_industry | company_headquarters | year | intern_count | newgrad_count |
| --------------------------------------- | --------------------- | -------------------- | ------------ | ---------------- | -------------------- | ---- | ------------ | ------------- |
| University of Illinois Urbana-Champaign | UIUC                  | Urbana-Champaign, IL | Amazon       | Technology       | Seattle, WA          | 2024 | 234          | 108           |

#### Import from Excel

```
POST /import/excel?sheet_name=0
```

Upload an Excel file with the same format as CSV.

## Usage Examples

### Example 1: Get UIUC's placements for 2024

```bash
# First, get university ID
curl http://localhost:8000/universities/search/UIUC

# Then get placements
curl "http://localhost:8000/universities/1/placements?year=2024&limit=10"
```

Response:

```json
[
  {
    "name": "Amazon",
    "intern": 234,
    "newgrad": 108,
    "total": 342,
    "percentage": 18.2
  },
  {
    "name": "Microsoft",
    "intern": 201,
    "newgrad": 97,
    "total": 298,
    "percentage": 15.9
  }
]
```

### Example 2: Get Amazon's top universities for 2024

```bash
# First, get company ID
curl http://localhost:8000/companies/search/Amazon

# Then get placements
curl "http://localhost:8000/companies/1/placements?year=2024&limit=10"
```

### Example 3: Import data from CSV

```bash
curl -X POST \
  http://localhost:8000/import/csv \
  -F "file=@placements_data.csv"
```

### Example 4: Get top 20 pipelines for 2024

```bash
curl "http://localhost:8000/analytics/top-pipelines?year=2024&limit=20"
```

## Generating Sample Data

You can generate a sample CSV file to test imports:

```python
from import_utils import generate_sample_csv
generate_sample_csv("sample_placements.csv")
```

## Development

### Running in development mode

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Database migrations

For production, consider using Alembic for database migrations:

```bash
pip install alembic
alembic init migrations
# Configure alembic.ini and run migrations
```

## Production Deployment

1. **Set up environment variables properly**
   - Use secure database credentials
   - Set `DATABASE_URL` to production database

2. **Use a production WSGI server**

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

3. **Configure CORS**
   - Update `allow_origins` in `main.py` to your frontend domain
   - Remove wildcard `"*"` in production

4. **Set up reverse proxy** (nginx, traefik)

5. **Enable HTTPS**

## Testing

You can test the API using:

- Built-in Swagger UI at `/docs`
- ReDoc at `/redoc`
- Postman or Insomnia
- cURL commands

## License

MIT

## Support

For issues or questions, please open an issue on the repository.

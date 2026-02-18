# Tech Pipeline Explorer - Quick Start Guide

## 🚀 Getting Started

This guide will help you get both the frontend and backend running.

## Backend Setup

### 1. Install PostgreSQL

```bash
# macOS
brew install postgresql
brew services start postgresql

# Ubuntu/Debian
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql

# Windows
# Download from https://www.postgresql.org/download/
```

### 2. Create Database

```bash
# Create database
createdb tech_pipeline_db

# Or using psql
psql -U postgres
CREATE DATABASE tech_pipeline_db;
\q
```

### 3. Set up Python Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure database
cp .env.example .env
# Edit .env with your database URL:
# DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/tech_pipeline_db
```

### 4. Initialize Database with Sample Data

```bash
# This will create tables and add sample data
python init_db.py
```

### 5. Run the Backend

```bash
python main.py
```

Backend will be available at: http://localhost:8000

API Documentation: http://localhost:8000/docs

## Frontend Setup

### 1. Set up Node.js Project

```bash
# Create a new React project (if you haven't already)
npx create-react-app tech-pipeline-frontend
cd tech-pipeline-frontend

# Install dependencies
npm install recharts lucide-react
```

### 2. Replace App.jsx

Copy the `tech-pipeline-explorer.jsx` file content into your `src/App.js`

### 3. Update API Calls

In the frontend code, update the mock data to fetch from the backend API:

```javascript
// Example: Replace mock data with API calls
const fetchUniversityData = async (shortName, year) => {
  // Get university
  const uniResponse = await fetch(
    `http://localhost:8000/universities/search/${shortName}`,
  );
  const university = await uniResponse.json();

  // Get placements
  const placementsResponse = await fetch(
    `http://localhost:8000/universities/${university.id}/placements?year=${year}`,
  );
  const placements = await placementsResponse.json();

  return { ...university, companies: placements };
};
```

### 4. Run the Frontend

```bash
npm start
```

Frontend will be available at: http://localhost:3000

## Testing the Full Stack

### 1. Test Backend API

```bash
# Get all universities
curl http://localhost:8000/universities

# Get UIUC placements for 2024
curl "http://localhost:8000/universities/search/UIUC"
# Use the returned ID in:
curl "http://localhost:8000/universities/1/placements?year=2024"

# Get top pipelines
curl "http://localhost:8000/analytics/top-pipelines?year=2024&limit=10"
```

### 2. Import Sample Data

```bash
# Generate sample CSV
python generate_sample_csv.py

# Import via API
curl -X POST http://localhost:8000/import/csv -F "file=@sample_placements.csv"
```

### 3. Test Frontend

1. Open http://localhost:3000
2. Toggle between "University → Companies" and "Company → Universities"
3. Search for universities like "UIUC", "Stanford", "MIT"
4. Search for companies like "Amazon", "Google", "Microsoft"
5. Change the year selector to see different data

## Architecture

```
┌─────────────────┐
│                 │
│   React         │
│   Frontend      │◄──── User Interface
│   (Port 3000)   │
│                 │
└────────┬────────┘
         │
         │ HTTP Requests
         │
         ▼
┌─────────────────┐
│                 │
│   FastAPI       │
│   Backend       │◄──── REST API
│   (Port 8000)   │
│                 │
└────────┬────────┘
         │
         │ SQLAlchemy ORM
         │
         ▼
┌─────────────────┐
│                 │
│  PostgreSQL     │◄──── Database
│  Database       │
│                 │
└─────────────────┘
```

## Common Issues

### Database Connection Error

```
Error: could not connect to server
```

**Solution**: Make sure PostgreSQL is running

```bash
# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql
```

### Port Already in Use

```
Error: Address already in use
```

**Solution**: Kill the process using the port

```bash
# Find process on port 8000
lsof -i :8000
kill -9 <PID>

# Or use a different port
uvicorn main:app --port 8001
```

### CORS Error in Frontend

```
Access to fetch has been blocked by CORS policy
```

**Solution**: Make sure the backend CORS middleware is configured correctly in `main.py`

## Next Steps

1. **Connect Frontend to Backend**: Update the frontend to fetch real data from API endpoints
2. **Add Authentication**: Implement user login/registration
3. **Add More Features**:
   - Year-over-year trends
   - Company comparisons
   - University rankings
   - Export data functionality
4. **Deploy**:
   - Backend: Heroku, AWS, Google Cloud
   - Frontend: Vercel, Netlify
   - Database: AWS RDS, Google Cloud SQL

## Resources

- FastAPI Documentation: https://fastapi.tiangolo.com/
- SQLAlchemy Documentation: https://docs.sqlalchemy.org/
- React Documentation: https://react.dev/
- PostgreSQL Documentation: https://www.postgresql.org/docs/

## Support

If you encounter any issues:

1. Check the console for error messages
2. Verify database connection
3. Ensure all dependencies are installed
4. Check API documentation at http://localhost:8000/docs

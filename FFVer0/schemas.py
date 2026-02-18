from pydantic import BaseModel, Field
from typing import List, Optional


# University Schemas
class UniversityBase(BaseModel):
    name: str
    short_name: str
    location: Optional[str] = None


class UniversityCreate(UniversityBase):
    pass


class University(UniversityBase):
    id: int

    class Config:
        from_attributes = True


# Company Schemas
class CompanyBase(BaseModel):
    name: str
    industry: Optional[str] = None
    headquarters: Optional[str] = None


class CompanyCreate(CompanyBase):
    pass


class Company(CompanyBase):
    id: int

    class Config:
        from_attributes = True


# Placement Schemas
class PlacementBase(BaseModel):
    university_id: int
    company_id: int
    year: int
    intern_count: int = Field(ge=0)
    newgrad_count: int = Field(ge=0)


class PlacementCreate(PlacementBase):
    pass


class Placement(PlacementBase):
    id: int
    total_count: int

    class Config:
        from_attributes = True


# Response Schemas for API endpoints
class CompanyPlacementDetail(BaseModel):
    """Company placement detail for university view"""
    name: str
    intern: int
    newgrad: int
    total: int
    percentage: float


class UniversityPlacementDetail(BaseModel):
    """University placement detail for company view"""
    name: str
    intern: int
    newgrad: int
    total: int
    percentage: float


class UniversityWithPlacements(BaseModel):
    """University with its top company placements"""
    id: int
    name: str
    short_name: str
    location: Optional[str]
    companies: List[CompanyPlacementDetail]

    class Config:
        from_attributes = True


class CompanyWithPlacements(BaseModel):
    """Company with its top university sources"""
    id: int
    name: str
    industry: Optional[str]
    headquarters: Optional[str]
    universities: List[UniversityPlacementDetail]

    class Config:
        from_attributes = True


# Analytics Schemas
class TopPipeline(BaseModel):
    """Top university-company pipeline"""
    university_name: str
    university_short_name: str
    company_name: str
    total_placements: int
    intern_count: int
    newgrad_count: int
    year: int


class UniversitySummary(BaseModel):
    """Summary statistics for a university"""
    name: str
    short_name: str
    total_placements: int
    total_companies: int
    avg_placements_per_company: float
    top_company: str
    top_company_count: int


class CompanySummary(BaseModel):
    """Summary statistics for a company"""
    name: str
    total_placements: int
    total_universities: int
    avg_placements_per_university: float
    top_university: str
    top_university_count: int


# Import Schemas
class CSVImportResponse(BaseModel):
    """Response from CSV import operation"""
    success: bool
    message: str
    universities_created: int
    companies_created: int
    placements_created: int
    placements_updated: int
    errors: List[str] = []

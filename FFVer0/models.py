from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from database import Base


class University(Base):
    __tablename__ = "universities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    short_name = Column(String, unique=True, nullable=False)  # e.g., "UIUC", "MIT"
    location = Column(String)  # e.g., "Urbana-Champaign, IL"
    
    # Relationships
    placements = relationship("Placement", back_populates="university", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<University {self.short_name}: {self.name}>"


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    industry = Column(String)  # e.g., "Technology", "Finance", "Consulting"
    headquarters = Column(String)  # e.g., "Seattle, WA"
    
    # Relationships
    placements = relationship("Placement", back_populates="company", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Company {self.name}>"


class Placement(Base):
    __tablename__ = "placements"

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(Integer, ForeignKey("universities.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    year = Column(Integer, nullable=False, index=True)
    intern_count = Column(Integer, default=0, nullable=False)
    newgrad_count = Column(Integer, default=0, nullable=False)
    
    # Relationships
    university = relationship("University", back_populates="placements")
    company = relationship("Company", back_populates="placements")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('university_id', 'company_id', 'year', name='unique_placement_per_year'),
        Index('idx_placements_year', 'year'),
        Index('idx_placements_university_year', 'university_id', 'year'),
        Index('idx_placements_company_year', 'company_id', 'year'),
    )

    @property
    def total_count(self):
        return self.intern_count + self.newgrad_count

    def __repr__(self):
        return f"<Placement {self.university.short_name} -> {self.company.name} ({self.year}): {self.total_count}>"

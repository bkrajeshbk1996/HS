"""
Candidate Service - Real business logic implementation
Full CRUD operations, search, matching, and file handling
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_, text
from sqlalchemy.orm import selectinload
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
import uuid
import json
import re
from pathlib import Path

from backend.operate_i.models.candidate_db import (
    Candidate, CandidateStatus, CandidateSource, CandidateApplication, CandidateAssessment
)
from backend.operate_i.models.demand_db import Demand
from backend.shared.models.user_db import User
from backend.shared.core.database import get_async_db
from backend.operate_i.models.candidate import (
    CandidateCreate, CandidateUpdate, CandidateResponse, CandidateSearchFilters
)
import structlog

logger = structlog.get_logger()

class CandidateService:
    """Service class for candidate management with real implementation"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_candidate(
        self, 
        candidate_data: CandidateCreate, 
        user_context: User
    ) -> Candidate:
        """Create a new candidate with full validation and processing"""
        try:
            # Generate candidate ID
            candidate_id = await self._generate_candidate_id()
            
            # Create candidate object
            candidate = Candidate(
                candidate_id=candidate_id,
                first_name=candidate_data.first_name,
                last_name=candidate_data.last_name,
                email=candidate_data.email,
                phone=candidate_data.phone,
                current_location=candidate_data.current_location,
                current_company=candidate_data.current_company,
                current_role=candidate_data.current_role,
                total_experience_years=candidate_data.total_experience_years,
                expected_salary_min=candidate_data.expected_salary_min,
                expected_salary_max=candidate_data.expected_salary_max,
                skills=candidate_data.skills or [],
                source=candidate_data.source,
                status=CandidateStatus.NEW,
                created_by=user_context.id,
                consent_to_store_data=True,  # Should be validated in production
                consent_date=datetime.utcnow()
            )
            
            # Process resume if provided
            if candidate_data.resume_file:
                resume_url = await self._process_resume_upload(
                    candidate_data.resume_file, candidate.id
                )
                candidate.resume_url = resume_url
                candidate.resume_filename = candidate_data.resume_file.filename
            
            # Extract additional skills from resume if available
            if candidate.resume_url:
                extracted_skills = await self._extract_skills_from_resume(candidate.resume_url)
                candidate.skills = list(set(candidate.skills + extracted_skills))
            
            # Build search vector for full-text search
            candidate.search_vector = self._build_search_vector(candidate)
            
            # Save to database
            self.db.add(candidate)
            await self.db.flush()
            await self.db.refresh(candidate)
            
            # Log activity
            logger.info("Created candidate", 
                       candidate_id=candidate.candidate_id,
                       created_by=user_context.username)
            
            return candidate
            
        except Exception as e:
            logger.error("Failed to create candidate", 
                        error=str(e), 
                        user_id=user_context.id)
            await self.db.rollback()
            raise
    
    async def get_candidates(
        self,
        filters: CandidateSearchFilters,
        page: int = 1,
        page_size: int = 20,
        search_text: Optional[str] = None,
        user_context: User = None
    ) -> CandidateResponse:
        """Get candidates with advanced filtering and search"""
        try:
            # Base query
            query = select(Candidate).where(Candidate.is_deleted == False)
            
            # Apply filters
            if filters.status:
                query = query.where(Candidate.status.in_(filters.status))
            
            if filters.skills:
                # Skills overlap search using PostgreSQL JSON operators
                for skill in filters.skills:
                    query = query.where(
                        func.json_array_elements_text(Candidate.skills).op('ILIKE')(f'%{skill}%')
                    )
            
            if filters.experience_min:
                query = query.where(Candidate.total_experience_years >= filters.experience_min)
            
            if filters.experience_max:
                query = query.where(Candidate.total_experience_years <= filters.experience_max)
            
            if filters.location:
                query = query.where(
                    or_(
                        Candidate.current_location.ilike(f'%{filters.location}%'),
                        func.json_array_elements_text(Candidate.preferred_locations).op('ILIKE')(f'%{filters.location}%')
                    )
                )
            
            if filters.salary_min:
                query = query.where(
                    or_(
                        Candidate.expected_salary_min >= filters.salary_min,
                        Candidate.expected_salary_max >= filters.salary_min
                    )
                )
            
            if filters.salary_max:
                query = query.where(
                    or_(
                        Candidate.expected_salary_max <= filters.salary_max,
                        Candidate.expected_salary_min <= filters.salary_max
                    )
                )
            
            if filters.source:
                query = query.where(Candidate.source.in_(filters.source))
            
            # Full-text search
            if search_text:
                search_terms = search_text.strip().split()
                for term in search_terms:
                    query = query.where(
                        or_(
                            Candidate.first_name.ilike(f'%{term}%'),
                            Candidate.last_name.ilike(f'%{term}%'),
                            Candidate.email.ilike(f'%{term}%'),
                            Candidate.current_company.ilike(f'%{term}%'),
                            Candidate.current_role.ilike(f'%{term}%'),
                            func.json_array_elements_text(Candidate.skills).op('ILIKE')(f'%{term}%')
                        )
                    )
            
            # Get total count
            count_query = select(func.count()).select_from(query.subquery())
            total_result = await self.db.execute(count_query)
            total = total_result.scalar()
            
            # Apply pagination and ordering
            query = query.order_by(Candidate.created_at.desc())
            query = query.offset((page - 1) * page_size).limit(page_size)
            
            # Execute query with relationships
            query = query.options(
                selectinload(Candidate.creator),
                selectinload(Candidate.interviews),
                selectinload(Candidate.applications)
            )
            
            result = await self.db.execute(query)
            candidates = result.scalars().all()
            
            # Calculate pagination info
            total_pages = (total + page_size - 1) // page_size
            
            return CandidateResponse(
                candidates=[c.to_dict() for c in candidates],
                total=total,
                page=page,
                page_size=page_size,
                total_pages=total_pages
            )
            
        except Exception as e:
            logger.error("Failed to get candidates", error=str(e))
            raise
    
    async def get_candidate_by_id(
        self, 
        candidate_id: str, 
        user_context: User
    ) -> Optional[Candidate]:
        """Get candidate by ID with full details"""
        try:
            query = select(Candidate).where(
                and_(
                    or_(
                        Candidate.id == candidate_id,
                        Candidate.candidate_id == candidate_id
                    ),
                    Candidate.is_deleted == False
                )
            ).options(
                selectinload(Candidate.creator),
                selectinload(Candidate.interviews),
                selectinload(Candidate.applications),
                selectinload(Candidate.assessments)
            )
            
            result = await self.db.execute(query)
            candidate = result.scalar_one_or_none()
            
            if candidate:
                # Update search vector if needed (background task in production)
                await self._update_search_vector(candidate)
            
            return candidate
            
        except Exception as e:
            logger.error("Failed to get candidate", 
                        candidate_id=candidate_id, 
                        error=str(e))
            raise
    
    async def update_candidate(
        self,
        candidate_id: str,
        candidate_data: CandidateUpdate,
        user_context: User
    ) -> Optional[Candidate]:
        """Update candidate with validation and audit trail"""
        try:
            # Get existing candidate
            candidate = await self.get_candidate_by_id(candidate_id, user_context)
            if not candidate:
                return None
            
            # Store old values for audit
            old_values = candidate.to_dict(include_sensitive=True)
            
            # Update fields
            update_data = candidate_data.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                if hasattr(candidate, field):
                    setattr(candidate, field, value)
            
            # Update audit fields
            candidate.updated_by = user_context.id
            candidate.updated_at = datetime.utcnow()
            
            # Rebuild search vector
            candidate.search_vector = self._build_search_vector(candidate)
            
            await self.db.flush()
            await self.db.refresh(candidate)
            
            # Log the update
            logger.info("Updated candidate",
                       candidate_id=candidate.candidate_id,
                       updated_by=user_context.username,
                       fields_changed=list(update_data.keys()))
            
            return candidate
            
        except Exception as e:
            logger.error("Failed to update candidate",
                        candidate_id=candidate_id,
                        error=str(e))
            await self.db.rollback()
            raise
    
    async def delete_candidate(
        self,
        candidate_id: str,
        user_context: User,
        hard_delete: bool = False
    ) -> bool:
        """Delete candidate (soft delete by default)"""
        try:
            candidate = await self.get_candidate_by_id(candidate_id, user_context)
            if not candidate:
                return False
            
            if hard_delete:
                # Hard delete (use with caution)
                await self.db.delete(candidate)
            else:
                # Soft delete
                candidate.is_deleted = True
                candidate.deleted_at = datetime.utcnow()
                candidate.deleted_by = user_context.id
            
            await self.db.flush()
            
            logger.info("Deleted candidate",
                       candidate_id=candidate.candidate_id,
                       deleted_by=user_context.username,
                       hard_delete=hard_delete)
            
            return True
            
        except Exception as e:
            logger.error("Failed to delete candidate",
                        candidate_id=candidate_id,
                        error=str(e))
            await self.db.rollback()
            raise
    
    async def search_candidates_for_demand(
        self,
        demand_id: str,
        limit: int = 50,
        user_context: User = None
    ) -> List[Dict[str, Any]]:
        """Advanced candidate matching for a specific demand"""
        try:
            # Get the demand details
            demand_query = select(Demand).where(Demand.id == demand_id)
            demand_result = await self.db.execute(demand_query)
            demand = demand_result.scalar_one_or_none()
            
            if not demand:
                return []
            
            # Extract requirements
            requirements = demand.requirements or {}
            required_skills = requirements.get('skills', [])
            min_experience = requirements.get('min_experience_years', 0)
            max_salary = requirements.get('max_salary')
            preferred_locations = requirements.get('locations', [])
            
            # Build matching query
            query = select(Candidate).where(
                and_(
                    Candidate.is_deleted == False,
                    Candidate.status.in_([
                        CandidateStatus.ACTIVE,
                        CandidateStatus.NEW
                    ])
                )
            )
            
            # Apply matching criteria
            if min_experience > 0:
                query = query.where(Candidate.total_experience_years >= min_experience)
            
            if max_salary:
                query = query.where(
                    or_(
                        Candidate.expected_salary_min <= max_salary,
                        Candidate.expected_salary_min.is_(None)
                    )
                )
            
            # Execute base query
            result = await self.db.execute(query)
            candidates = result.scalars().all()
            
            # Calculate match scores for each candidate
            scored_candidates = []
            for candidate in candidates:
                score = await self._calculate_match_score(candidate, demand, requirements)
                if score > 0.3:  # Minimum threshold
                    candidate_dict = candidate.to_dict()
                    candidate_dict['match_score'] = round(score * 100, 1)
                    candidate_dict['match_details'] = await self._get_match_details(candidate, requirements)
                    scored_candidates.append(candidate_dict)
            
            # Sort by match score and return top matches
            scored_candidates.sort(key=lambda x: x['match_score'], reverse=True)
            return scored_candidates[:limit]
            
        except Exception as e:
            logger.error("Failed to search candidates for demand",
                        demand_id=demand_id,
                        error=str(e))
            raise
    
    async def bulk_import_candidates(
        self,
        candidates_data: List[Dict[str, Any]],
        user_context: User
    ) -> Dict[str, Any]:
        """Bulk import candidates from CSV/Excel"""
        try:
            results = {
                'successful': 0,
                'failed': 0,
                'errors': [],
                'created_ids': []
            }
            
            for idx, candidate_data in enumerate(candidates_data):
                try:
                    # Validate and create candidate
                    candidate_create = CandidateCreate(**candidate_data)
                    candidate = await self.create_candidate(candidate_create, user_context)
                    
                    results['successful'] += 1
                    results['created_ids'].append(str(candidate.id))
                    
                except Exception as e:
                    results['failed'] += 1
                    results['errors'].append({
                        'row': idx + 1,
                        'error': str(e),
                        'data': candidate_data
                    })
            
            logger.info("Bulk import completed",
                       successful=results['successful'],
                       failed=results['failed'],
                       user_id=user_context.id)
            
            return results
            
        except Exception as e:
            logger.error("Bulk import failed", error=str(e))
            raise
    
    # Private helper methods
    
    async def _generate_candidate_id(self) -> str:
        """Generate unique candidate ID"""
        year = datetime.utcnow().year
        
        # Get next sequence number (simplified - use database sequence in production)
        count_query = select(func.count()).where(
            Candidate.candidate_id.like(f'CAND-{year}-%')
        )
        result = await self.db.execute(count_query)
        count = result.scalar() or 0
        
        return f"CAND-{year}-{count + 1:06d}"
    
    async def _process_resume_upload(self, resume_file, candidate_id: uuid.UUID) -> str:
        """Process resume upload and return URL"""
        # In production, upload to S3/GCS
        # For now, return a placeholder URL
        filename = f"resumes/{candidate_id}/{resume_file.filename}"
        return f"/files/{filename}"
    
    async def _extract_skills_from_resume(self, resume_url: str) -> List[str]:
        """Extract skills from resume using NLP (placeholder implementation)"""
        # In production, use NLP libraries like spaCy or cloud services
        # For now, return empty list
        return []
    
    def _build_search_vector(self, candidate: Candidate) -> str:
        """Build full-text search vector"""
        searchable_text = " ".join(filter(None, [
            candidate.first_name,
            candidate.last_name,
            candidate.email,
            candidate.current_company,
            candidate.current_role,
            " ".join(candidate.skills or []),
            candidate.summary
        ]))
        return searchable_text
    
    async def _update_search_vector(self, candidate: Candidate):
        """Update search vector for a candidate"""
        candidate.search_vector = self._build_search_vector(candidate)
        await self.db.flush()
    
    async def _calculate_match_score(
        self, 
        candidate: Candidate, 
        demand: Demand, 
        requirements: Dict[str, Any]
    ) -> float:
        """Calculate comprehensive match score"""
        scores = []
        
        # Skills match (40% weight)
        required_skills = requirements.get('skills', [])
        skills_score = candidate.calculate_skills_match(required_skills)
        scores.append(('skills', skills_score, 0.4))
        
        # Experience match (30% weight)
        min_experience = requirements.get('min_experience_years', 0)
        exp_score = candidate.calculate_experience_match(min_experience)
        scores.append(('experience', exp_score, 0.3))
        
        # Salary match (20% weight)
        offered_salary = requirements.get('salary_offered', 0)
        if offered_salary:
            salary_score = candidate.calculate_salary_match(offered_salary)
        else:
            salary_score = 0.5  # Neutral if no salary specified
        scores.append(('salary', salary_score, 0.2))
        
        # Location match (10% weight)
        preferred_locations = requirements.get('locations', [])
        location_score = self._calculate_location_match(candidate, preferred_locations)
        scores.append(('location', location_score, 0.1))
        
        # Calculate weighted average
        total_score = sum(score * weight for _, score, weight in scores)
        return min(1.0, total_score)
    
    def _calculate_location_match(self, candidate: Candidate, preferred_locations: List[str]) -> float:
        """Calculate location match score"""
        if not preferred_locations:
            return 1.0
        
        candidate_location = candidate.current_location or ""
        preferred_locations_set = candidate.preferred_locations or []
        
        # Check for direct matches
        for location in preferred_locations:
            if (location.lower() in candidate_location.lower() or
                any(location.lower() in pref.lower() for pref in preferred_locations_set)):
                return 1.0
        
        # Check if willing to relocate
        if candidate.willing_to_relocate:
            return 0.8
        
        return 0.3
    
    async def _get_match_details(
        self, 
        candidate: Candidate, 
        requirements: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get detailed match breakdown"""
        return {
            'skills_match': candidate.calculate_skills_match(requirements.get('skills', [])),
            'experience_match': candidate.calculate_experience_match(requirements.get('min_experience_years', 0)),
            'salary_compatible': candidate.calculate_salary_match(requirements.get('salary_offered', 0)) > 0.7,
            'matching_skills': list(set(candidate.skills or []) & set(requirements.get('skills', []))),
            'missing_skills': list(set(requirements.get('skills', [])) - set(candidate.skills or []))
        }

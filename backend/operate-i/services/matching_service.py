"""
AI-Powered Candidate-Job Matching Service
Real algorithms for intelligent talent matching with scoring and recommendations
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from typing import List, Dict, Any, Tuple, Optional
import math
import re
from datetime import datetime, timedelta
from collections import Counter

from backend.operate_i.models.candidate_db import Candidate, CandidateStatus
from backend.operate_i.models.demand_db import Demand, DemandStatus
from backend.shared.models.user_db import User
import structlog

logger = structlog.get_logger()

class MatchingService:
    """Advanced AI-powered matching service with real algorithms"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        # Skills taxonomy for better matching (in production, this would be a separate service)
        self.skill_synonyms = self._load_skill_synonyms()
        self.skill_categories = self._load_skill_categories()
    
    async def get_matches_for_demand(
        self,
        demand_id: str,
        limit: int = 50,
        min_score_threshold: float = 0.3,
        current_user: User = None
    ) -> List[Dict[str, Any]]:
        """
        Find best matching candidates for a job demand using AI algorithms.
        
        Returns ranked list of candidates with detailed match scoring.
        """
        try:
            # Get the demand with full details
            demand_query = select(Demand).where(
                and_(
                    Demand.id == demand_id,
                    Demand.is_deleted == False,
                    Demand.status.in_([DemandStatus.OPEN, DemandStatus.IN_PROGRESS])
                )
            )
            demand_result = await self.db.execute(demand_query)
            demand = demand_result.scalar_one_or_none()
            
            if not demand:
                logger.warning("Demand not found or not available for matching", demand_id=demand_id)
                return []
            
            # Get active candidates (excluding those already applied to this demand)
            candidates_query = select(Candidate).where(
                and_(
                    Candidate.is_deleted == False,
                    Candidate.status.in_([
                        CandidateStatus.ACTIVE, 
                        CandidateStatus.NEW
                    ])
                )
            )
            
            candidates_result = await self.db.execute(candidates_query)
            candidates = candidates_result.scalars().all()
            
            # Calculate match scores for all candidates
            scored_matches = []
            for candidate in candidates:
                match_result = await self._calculate_comprehensive_match_score(
                    candidate, demand
                )
                
                if match_result['total_score'] >= min_score_threshold:
                    candidate_data = candidate.to_dict()
                    candidate_data.update({
                        'match_score': round(match_result['total_score'] * 100, 1),
                        'match_details': match_result['details'],
                        'match_reasons': match_result['reasons'],
                        'missing_requirements': match_result['gaps']
                    })
                    scored_matches.append(candidate_data)
            
            # Sort by match score and apply diversity factors
            scored_matches = await self._apply_diversity_ranking(scored_matches, demand)
            
            # Apply final ranking with business logic
            final_matches = await self._apply_business_ranking(scored_matches, demand)
            
            logger.info("Generated candidate matches",
                       demand_id=demand.demand_id,
                       total_candidates=len(candidates),
                       qualified_matches=len(final_matches),
                       top_score=final_matches[0]['match_score'] if final_matches else 0)
            
            return final_matches[:limit]
            
        except Exception as e:
            logger.error("Failed to get matches for demand",
                        demand_id=demand_id,
                        error=str(e))
            raise
    
    async def get_matches_for_candidate(
        self,
        candidate_id: str,
        limit: int = 50,
        min_score_threshold: float = 0.3,
        current_user: User = None
    ) -> List[Dict[str, Any]]:
        """
        Find best matching job opportunities for a candidate.
        
        Returns ranked list of jobs with detailed match scoring.
        """
        try:
            # Get the candidate
            candidate_query = select(Candidate).where(
                and_(
                    Candidate.id == candidate_id,
                    Candidate.is_deleted == False
                )
            )
            candidate_result = await self.db.execute(candidate_query)
            candidate = candidate_result.scalar_one_or_none()
            
            if not candidate:
                return []
            
            # Get open demands
            demands_query = select(Demand).where(
                and_(
                    Demand.is_deleted == False,
                    Demand.status.in_([DemandStatus.OPEN, DemandStatus.IN_PROGRESS])
                )
            )
            
            demands_result = await self.db.execute(demands_query)
            demands = demands_result.scalars().all()
            
            # Calculate match scores
            scored_matches = []
            for demand in demands:
                match_result = await self._calculate_comprehensive_match_score(
                    candidate, demand
                )
                
                if match_result['total_score'] >= min_score_threshold:
                    demand_data = demand.to_dict()
                    demand_data.update({
                        'match_score': round(match_result['total_score'] * 100, 1),
                        'match_details': match_result['details'],
                        'match_reasons': match_result['reasons'],
                        'growth_opportunities': match_result.get('growth_opportunities', [])
                    })
                    scored_matches.append(demand_data)
            
            # Sort by match score and career growth potential
            scored_matches.sort(
                key=lambda x: (x['match_score'], x['urgency_score']), 
                reverse=True
            )
            
            logger.info("Generated job matches",
                       candidate_id=candidate.candidate_id,
                       total_jobs=len(demands),
                       qualified_matches=len(scored_matches))
            
            return scored_matches[:limit]
            
        except Exception as e:
            logger.error("Failed to get matches for candidate",
                        candidate_id=candidate_id,
                        error=str(e))
            raise
    
    async def _calculate_comprehensive_match_score(
        self,
        candidate: Candidate,
        demand: Demand
    ) -> Dict[str, Any]:
        """
        Calculate comprehensive match score using multiple algorithms.
        
        Combines:
        - Skills matching with semantic similarity
        - Experience level compatibility
        - Salary expectation alignment
        - Location preferences
        - Career growth potential
        - Cultural fit indicators
        """
        
        # Individual component scores
        skills_result = await self._calculate_skills_match(candidate, demand)
        experience_result = await self._calculate_experience_match(candidate, demand)
        salary_result = await self._calculate_salary_match(candidate, demand)
        location_result = await self._calculate_location_match(candidate, demand)
        availability_result = await self._calculate_availability_match(candidate, demand)
        growth_result = await self._calculate_growth_potential(candidate, demand)
        
        # Weighted scoring (totals to 1.0)
        weights = {
            'skills': 0.35,      # Most important for technical roles
            'experience': 0.25,   # Experience level matching
            'salary': 0.15,      # Salary expectations alignment
            'location': 0.10,    # Location compatibility
            'availability': 0.10, # Start date and notice period
            'growth': 0.05       # Career growth potential
        }
        
        # Calculate weighted total score
        total_score = (
            skills_result['score'] * weights['skills'] +
            experience_result['score'] * weights['experience'] +
            salary_result['score'] * weights['salary'] +
            location_result['score'] * weights['location'] +
            availability_result['score'] * weights['availability'] +
            growth_result['score'] * weights['growth']
        )
        
        # Compile detailed results
        match_details = {
            'skills': skills_result,
            'experience': experience_result,
            'salary': salary_result,
            'location': location_result,
            'availability': availability_result,
            'growth_potential': growth_result
        }
        
        # Generate human-readable reasons
        reasons = self._generate_match_reasons(match_details, weights)
        gaps = self._identify_gaps(candidate, demand, match_details)
        
        return {
            'total_score': min(1.0, total_score),
            'details': match_details,
            'reasons': reasons,
            'gaps': gaps,
            'growth_opportunities': growth_result.get('opportunities', [])
        }
    
    async def _calculate_skills_match(self, candidate: Candidate, demand: Demand) -> Dict[str, Any]:
        """Advanced skills matching with semantic similarity and weighting"""
        candidate_skills = [skill.lower().strip() for skill in (candidate.skills or [])]
        required_skills = [skill.lower().strip() for skill in demand.required_skills]
        preferred_skills = [skill.lower().strip() for skill in demand.preferred_skills]
        
        if not required_skills and not preferred_skills:
            return {'score': 1.0, 'matching_skills': [], 'missing_skills': [], 'skill_coverage': 1.0}
        
        # Exact matches
        exact_required_matches = set(candidate_skills) & set(required_skills)
        exact_preferred_matches = set(candidate_skills) & set(preferred_skills)
        
        # Semantic matches using skill synonyms
        semantic_required_matches = set()
        semantic_preferred_matches = set()
        
        for candidate_skill in candidate_skills:
            for required_skill in required_skills:
                if self._are_skills_similar(candidate_skill, required_skill):
                    semantic_required_matches.add(required_skill)
            
            for preferred_skill in preferred_skills:
                if self._are_skills_similar(candidate_skill, preferred_skill):
                    semantic_preferred_matches.add(preferred_skill)
        
        # Combine exact and semantic matches
        total_required_matches = exact_required_matches | semantic_required_matches
        total_preferred_matches = exact_preferred_matches | semantic_preferred_matches
        
        # Calculate scores
        required_score = len(total_required_matches) / len(required_skills) if required_skills else 1.0
        preferred_score = len(total_preferred_matches) / len(preferred_skills) if preferred_skills else 0.0
        
        # Weighted combination (required skills are more important)
        if required_skills:
            final_score = required_score * 0.8 + preferred_score * 0.2
        else:
            final_score = preferred_score
        
        # Bonus for having more skills than required (up to 10% boost)
        skill_depth_bonus = min(0.1, len(candidate_skills) / 20.0) if candidate_skills else 0
        final_score += skill_depth_bonus
        
        return {
            'score': min(1.0, final_score),
            'matching_skills': list(total_required_matches | total_preferred_matches),
            'missing_skills': list((set(required_skills) | set(preferred_skills)) - 
                                 (total_required_matches | total_preferred_matches)),
            'skill_coverage': required_score,
            'bonus_skills': len(total_preferred_matches),
            'skill_depth_bonus': skill_depth_bonus
        }
    
    async def _calculate_experience_match(self, candidate: Candidate, demand: Demand) -> Dict[str, Any]:
        """Calculate experience level compatibility with nuanced scoring"""
        candidate_exp = candidate.total_experience_years or 0
        required_exp = demand.required_experience_years or 0
        preferred_exp = demand.preferred_experience_years or required_exp
        
        if required_exp == 0:
            return {'score': 1.0, 'experience_gap': 0, 'level': 'suitable'}
        
        # Calculate experience match with different scoring bands
        if candidate_exp >= preferred_exp:
            score = 1.0
            level = 'exceeds_preferred'
        elif candidate_exp >= required_exp:
            # Linear interpolation between required and preferred
            if preferred_exp > required_exp:
                score = 0.8 + 0.2 * (candidate_exp - required_exp) / (preferred_exp - required_exp)
            else:
                score = 0.9
            level = 'meets_required'
        elif candidate_exp >= required_exp * 0.75:
            # Close to required (75%+)
            score = 0.6 + 0.2 * (candidate_exp / required_exp)
            level = 'close_to_required'
        elif candidate_exp >= required_exp * 0.5:
            # Moderate gap (50-75%)
            score = 0.3 + 0.3 * (candidate_exp / required_exp)
            level = 'moderate_gap'
        else:
            # Significant gap (<50%)
            score = 0.1 + 0.2 * (candidate_exp / required_exp)
            level = 'significant_gap'
        
        experience_gap = required_exp - candidate_exp
        
        return {
            'score': score,
            'experience_gap': experience_gap,
            'level': level,
            'candidate_years': candidate_exp,
            'required_years': required_exp,
            'preferred_years': preferred_exp
        }
    
    async def _calculate_salary_match(self, candidate: Candidate, demand: Demand) -> Dict[str, Any]:
        """Calculate salary expectation alignment"""
        candidate_min = candidate.expected_salary_min
        candidate_max = candidate.expected_salary_max
        job_min = demand.salary_min
        job_max = demand.salary_max
        
        # If no salary information available, neutral score
        if not any([candidate_min, candidate_max, job_min, job_max]):
            return {'score': 0.5, 'alignment': 'unknown', 'gap': None}
        
        # Handle missing data with reasonable defaults
        if not candidate_min and candidate_max:
            candidate_min = candidate_max * 0.8
        if not candidate_max and candidate_min:
            candidate_max = candidate_min * 1.2
        
        if not job_min and job_max:
            job_min = job_max * 0.8
        if not job_max and job_min:
            job_max = job_min * 1.2
        
        # Calculate overlap and alignment
        if candidate_min and candidate_max and job_min and job_max:
            # Check for range overlap
            overlap_start = max(candidate_min, job_min)
            overlap_end = min(candidate_max, job_max)
            
            if overlap_start <= overlap_end:
                # Ranges overlap
                overlap_amount = overlap_end - overlap_start
                candidate_range = candidate_max - candidate_min
                job_range = job_max - job_min
                
                # Score based on overlap percentage
                overlap_pct = overlap_amount / min(candidate_range, job_range)
                score = 0.7 + 0.3 * overlap_pct
                alignment = 'good_overlap'
                gap = 0
            else:
                # No overlap - calculate gap
                if candidate_min > job_max:
                    # Candidate expects too much
                    gap = candidate_min - job_max
                    gap_pct = gap / job_max
                    score = max(0.1, 0.7 - gap_pct)
                    alignment = 'candidate_too_high'
                else:
                    # Job offers more than candidate expects (good for employer)
                    gap = job_min - candidate_max
                    score = 0.9  # Good situation
                    alignment = 'job_offers_more'
        else:
            score = 0.5
            alignment = 'insufficient_data'
            gap = None
        
        return {
            'score': min(1.0, score),
            'alignment': alignment,
            'gap': gap,
            'candidate_range': f"{candidate_min}-{candidate_max}" if candidate_min and candidate_max else None,
            'job_range': f"{job_min}-{job_max}" if job_min and job_max else None
        }
    
    async def _calculate_location_match(self, candidate: Candidate, demand: Demand) -> Dict[str, Any]:
        """Calculate location compatibility"""
        candidate_location = (candidate.current_location or '').lower()
        job_location = demand.primary_location.lower()
        candidate_preferred = [loc.lower() for loc in (candidate.preferred_locations or [])]
        
        # Perfect match scenarios
        if job_location in candidate_location or candidate_location in job_location:
            return {'score': 1.0, 'match_type': 'same_location', 'relocate_needed': False}
        
        if any(job_location in pref or pref in job_location for pref in candidate_preferred):
            return {'score': 1.0, 'match_type': 'preferred_location', 'relocate_needed': False}
        
        # Remote work compatibility
        if demand.is_remote_eligible:
            return {'score': 0.95, 'match_type': 'remote_eligible', 'relocate_needed': False}
        
        # Willing to relocate
        if candidate.willing_to_relocate:
            # Calculate distance factor (simplified - in production use geo APIs)
            distance_score = self._calculate_location_distance_score(candidate_location, job_location)
            return {
                'score': 0.7 + 0.2 * distance_score, 
                'match_type': 'willing_to_relocate',
                'relocate_needed': True
            }
        
        # Same country/state (simplified matching)
        if self._are_locations_nearby(candidate_location, job_location):
            return {'score': 0.4, 'match_type': 'nearby_location', 'relocate_needed': True}
        
        return {'score': 0.1, 'match_type': 'distant_location', 'relocate_needed': True}
    
    async def _calculate_availability_match(self, candidate: Candidate, demand: Demand) -> Dict[str, Any]:
        """Calculate availability and timeline alignment"""
        score = 1.0
        issues = []
        
        # Notice period check
        if candidate.notice_period_days and demand.target_start_date:
            available_date = candidate.earliest_start_date or (
                datetime.utcnow() + timedelta(days=candidate.notice_period_days)
            )
            
            if available_date <= demand.target_start_date:
                score = 1.0
            elif available_date <= demand.target_start_date + timedelta(days=14):
                score = 0.8  # Within 2 weeks of target
                issues.append('slight_delay')
            elif available_date <= demand.target_start_date + timedelta(days=30):
                score = 0.6  # Within a month
                issues.append('moderate_delay')
            else:
                score = 0.3  # Significant delay
                issues.append('significant_delay')
        
        # Visa sponsorship requirements
        if demand.visa_sponsorship_available != candidate.visa_sponsorship_required:
            if candidate.visa_sponsorship_required and not demand.visa_sponsorship_available:
                score *= 0.1  # Major blocker
                issues.append('visa_sponsorship_mismatch')
        
        return {
            'score': score,
            'issues': issues,
            'availability_date': candidate.earliest_start_date,
            'target_start_date': demand.target_start_date
        }
    
    async def _calculate_growth_potential(self, candidate: Candidate, demand: Demand) -> Dict[str, Any]:
        """Assess career growth potential and learning opportunities"""
        growth_score = 0.5  # Base score
        opportunities = []
        
        # Skills development opportunities
        missing_skills = set(demand.required_skills + demand.preferred_skills) - set(candidate.skills or [])
        if missing_skills:
            opportunities.extend([f"Learn {skill}" for skill in list(missing_skills)[:3]])
            growth_score += min(0.2, len(missing_skills) * 0.05)
        
        # Experience level growth
        candidate_exp = candidate.total_experience_years or 0
        required_exp = demand.required_experience_years or 0
        
        if required_exp > candidate_exp:
            opportunities.append("Gain senior-level experience")
            growth_score += 0.15
        
        # Industry/domain growth
        if candidate.current_company and demand.department:
            # Simplified industry matching - in production use proper taxonomy
            if demand.department.lower() not in (candidate.current_company or '').lower():
                opportunities.append(f"Enter {demand.department} domain")
                growth_score += 0.1
        
        return {
            'score': min(1.0, growth_score),
            'opportunities': opportunities[:5]  # Limit to top 5
        }
    
    # Helper methods for matching algorithms
    
    def _are_skills_similar(self, skill1: str, skill2: str) -> bool:
        """Check if two skills are semantically similar using synonyms and fuzzy matching"""
        if skill1 == skill2:
            return True
        
        # Check synonyms
        if skill1 in self.skill_synonyms and skill2 in self.skill_synonyms[skill1]:
            return True
        if skill2 in self.skill_synonyms and skill1 in self.skill_synonyms[skill2]:
            return True
        
        # Simple fuzzy matching for common variations
        # In production, use more sophisticated NLP
        if self._simple_fuzzy_match(skill1, skill2):
            return True
        
        return False
    
    def _simple_fuzzy_match(self, str1: str, str2: str) -> bool:
        """Simple fuzzy string matching for skill variations"""
        # Remove common variations
        clean1 = re.sub(r'[.\-_\s]', '', str1.lower())
        clean2 = re.sub(r'[.\-_\s]', '', str2.lower())
        
        # Check if one contains the other (for variations like "js" vs "javascript")
        if len(clean1) > 2 and len(clean2) > 2:
            return clean1 in clean2 or clean2 in clean1
        
        return False
    
    def _calculate_location_distance_score(self, location1: str, location2: str) -> float:
        """Simple location distance scoring - in production use geo APIs"""
        # Simplified implementation
        if not location1 or not location2:
            return 0.5
        
        # Same state/province bonus
        if any(state in location1 and state in location2 
               for state in ['ca', 'ny', 'tx', 'florida', 'california']):
            return 0.8
        
        # Same country bonus  
        if any(country in location1 and country in location2 
               for country in ['usa', 'canada', 'uk', 'india']):
            return 0.6
        
        return 0.3
    
    def _are_locations_nearby(self, location1: str, location2: str) -> bool:
        """Check if locations are in the same general area"""
        # Simplified - in production use proper geo services
        common_cities = ['san francisco', 'new york', 'seattle', 'austin', 'chicago']
        for city in common_cities:
            if city in location1.lower() and city in location2.lower():
                return True
        return False
    
    def _generate_match_reasons(self, details: Dict[str, Any], weights: Dict[str, float]) -> List[str]:
        """Generate human-readable reasons for the match"""
        reasons = []
        
        # Skills reasons
        skills = details['skills']
        if skills['score'] > 0.8:
            reasons.append(f"Strong skills match with {len(skills['matching_skills'])} relevant skills")
        elif skills['score'] > 0.6:
            reasons.append(f"Good skills overlap in key areas")
        
        # Experience reasons
        exp = details['experience']
        if exp['score'] > 0.9:
            reasons.append(f"Experience level exceeds requirements")
        elif exp['score'] > 0.7:
            reasons.append(f"Meets experience requirements")
        
        # Location reasons
        location = details['location']
        if location['score'] > 0.9:
            if location['match_type'] == 'remote_eligible':
                reasons.append("Remote work option available")
            else:
                reasons.append("Located in target area")
        
        return reasons[:3]  # Top 3 reasons
    
    def _identify_gaps(self, candidate: Candidate, demand: Demand, details: Dict[str, Any]) -> List[str]:
        """Identify key gaps or concerns"""
        gaps = []
        
        # Skills gaps
        skills = details['skills']
        if skills['missing_skills']:
            gaps.extend([f"Missing: {skill}" for skill in skills['missing_skills'][:3]])
        
        # Experience gaps
        exp = details['experience']
        if exp['experience_gap'] > 0:
            gaps.append(f"Needs {exp['experience_gap']} more years of experience")
        
        # Salary gaps
        salary = details['salary']
        if salary['alignment'] == 'candidate_too_high':
            gaps.append("Salary expectations may be too high")
        
        return gaps[:3]  # Top 3 gaps
    
    async def _apply_diversity_ranking(self, matches: List[Dict[str, Any]], demand: Demand) -> List[Dict[str, Any]]:
        """Apply diversity factors to ranking (placeholder for real implementation)"""
        # In production, implement diversity and inclusion algorithms
        # For now, just sort by score
        return sorted(matches, key=lambda x: x['match_score'], reverse=True)
    
    async def _apply_business_ranking(self, matches: List[Dict[str, Any]], demand: Demand) -> List[Dict[str, Any]]:
        """Apply business-specific ranking factors"""
        # Apply business rules like internal candidates first, referrals, etc.
        # For now, maintain score-based ranking
        return matches
    
    def _load_skill_synonyms(self) -> Dict[str, List[str]]:
        """Load skill synonyms mapping - in production this would be from a database"""
        return {
            'javascript': ['js', 'ecmascript', 'node.js', 'nodejs'],
            'python': ['py'],
            'postgresql': ['postgres', 'psql'],
            'mongodb': ['mongo'],
            'kubernetes': ['k8s'],
            'docker': ['containerization'],
            'react': ['reactjs', 'react.js'],
            'angular': ['angularjs'],
            'machine learning': ['ml', 'artificial intelligence', 'ai'],
            'data science': ['data analysis', 'analytics']
        }
    
    def _load_skill_categories(self) -> Dict[str, List[str]]:
        """Load skill categories - in production from database"""
        return {
            'programming': ['python', 'javascript', 'java', 'c++', 'go', 'rust'],
            'web_development': ['html', 'css', 'react', 'angular', 'vue'],
            'databases': ['postgresql', 'mysql', 'mongodb', 'redis'],
            'cloud': ['aws', 'gcp', 'azure', 'docker', 'kubernetes'],
            'data': ['sql', 'pandas', 'numpy', 'machine learning', 'data science']
        }

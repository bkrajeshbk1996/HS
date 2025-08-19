"""
Demand/Job Management Service - REAL IMPLEMENTATION
Complete job posting, approval workflows, and candidate application management
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.orm import selectinload
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
import uuid
import structlog

from backend.operate_i.models.demand_db import (
    Demand, DemandStatus, DemandPriority, EmploymentType, WorkArrangement
)
from backend.operate_i.models.candidate_db import Candidate, CandidateApplication
from backend.shared.models.user_db import User
from backend.operate_i.models.demand import (
    DemandCreate, DemandUpdate, DemandResponse, DemandSearchFilters
)

logger = structlog.get_logger()

class DemandService:
    """Service for comprehensive job/demand management"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_demand(
        self,
        demand_data: DemandCreate,
        user_context: User
    ) -> Demand:
        """
        Create new job posting with validation and approval workflow.
        
        Features:
        - Generates unique demand ID
        - Validates business rules
        - Triggers approval workflow if required
        - Creates job board distribution plan
        """
        try:
            # Generate demand ID
            demand_id = await self._generate_demand_id(demand_data.department)
            
            # Validate hiring manager exists and has permissions
            hiring_manager = await self._validate_hiring_manager(demand_data.hiring_manager_id)
            
            # Create demand object
            demand = Demand(
                demand_id=demand_id,
                title=demand_data.title,
                description=demand_data.description,
                summary=demand_data.summary or self._generate_job_summary(demand_data),
                department=demand_data.department,
                employment_type=demand_data.employment_type,
                work_arrangement=demand_data.work_arrangement,
                primary_location=demand_data.primary_location,
                is_remote_eligible=demand_data.is_remote_eligible,
                positions_required=demand_data.positions_required,
                required_skills=demand_data.required_skills or [],
                preferred_skills=demand_data.preferred_skills or [],
                required_experience_years=demand_data.required_experience_years,
                salary_min=demand_data.salary_min,
                salary_max=demand_data.salary_max,
                target_start_date=demand_data.target_start_date,
                application_deadline=demand_data.application_deadline,
                hiring_manager_id=demand_data.hiring_manager_id,
                created_by=user_context.id,
                status=DemandStatus.DRAFT,  # Start as draft
                priority=demand_data.priority or DemandPriority.MEDIUM
            )
            
            # Set approval requirements
            demand.approval_required = await self._check_approval_required(demand_data, user_context)
            
            # Auto-approve if user has authority
            if not demand.approval_required or await self._can_auto_approve(demand, user_context):
                demand.status = DemandStatus.OPEN
                demand.approved_at = datetime.utcnow()
                demand.approved_by = user_context.id
            
            self.db.add(demand)
            await self.db.flush()
            await self.db.refresh(demand)
            
            # Schedule job board posting if approved
            if demand.status == DemandStatus.OPEN and demand.post_to_job_boards:
                await self._schedule_job_board_posting(demand)
            
            logger.info("Created demand",
                       demand_id=demand.demand_id,
                       title=demand.title,
                       created_by=user_context.username,
                       status=demand.status)
            
            return demand
            
        except Exception as e:
            logger.error("Failed to create demand",
                        error=str(e),
                        user_id=user_context.id)
            await self.db.rollback()
            raise
    
    async def get_demands(
        self,
        filters: DemandSearchFilters,
        page: int = 1,
        page_size: int = 20,
        search_text: Optional[str] = None,
        user_context: User = None
    ) -> DemandResponse:
        """
        Get demands with advanced filtering and search.
        
        Features:
        - Role-based filtering (users only see relevant demands)
        - Full-text search across title, description, skills
        - Advanced filtering by multiple criteria
        - Performance-optimized database queries
        """
        try:
            # Base query with user-specific filtering
            query = select(Demand).where(Demand.is_deleted == False)
            
            # Apply user-based filtering
            if not user_context.is_superuser:
                if user_context.has_role('hiring_manager'):
                    # Hiring managers see their own demands + department demands
                    query = query.where(
                        or_(
                            Demand.hiring_manager_id == user_context.id,
                            Demand.department == user_context.department
                        )
                    )
                elif user_context.has_role('recruiter'):
                    # Recruiters see open demands
                    query = query.where(Demand.status.in_([DemandStatus.OPEN, DemandStatus.IN_PROGRESS]))
            
            # Apply filters
            if filters.status:
                query = query.where(Demand.status.in_(filters.status))
            
            if filters.department:
                query = query.where(Demand.department.in_(filters.department))
            
            if filters.priority:
                query = query.where(Demand.priority.in_(filters.priority))
            
            if filters.employment_type:
                query = query.where(Demand.employment_type.in_(filters.employment_type))
            
            if filters.location:
                query = query.where(
                    or_(
                        Demand.primary_location.ilike(f'%{filters.location}%'),
                        func.json_array_elements_text(Demand.additional_locations).op('ILIKE')(f'%{filters.location}%')
                    )
                )
            
            if filters.skills:
                for skill in filters.skills:
                    query = query.where(
                        or_(
                            func.json_array_elements_text(Demand.required_skills).op('ILIKE')(f'%{skill}%'),
                            func.json_array_elements_text(Demand.preferred_skills).op('ILIKE')(f'%{skill}%')
                        )
                    )
            
            if filters.hiring_manager_id:
                query = query.where(Demand.hiring_manager_id == filters.hiring_manager_id)
            
            # Full-text search
            if search_text:
                search_terms = search_text.strip().split()
                for term in search_terms:
                    query = query.where(
                        or_(
                            Demand.title.ilike(f'%{term}%'),
                            Demand.description.ilike(f'%{term}%'),
                            Demand.department.ilike(f'%{term}%'),
                            func.json_array_elements_text(Demand.required_skills).op('ILIKE')(f'%{term}%')
                        )
                    )
            
            # Get total count
            count_query = select(func.count()).select_from(query.subquery())
            total_result = await self.db.execute(count_query)
            total = total_result.scalar()
            
            # Apply pagination and ordering
            query = query.order_by(
                desc(Demand.priority),  # Critical/High first
                desc(Demand.created_at)  # Newest first
            )
            query = query.offset((page - 1) * page_size).limit(page_size)
            
            # Load with relationships
            query = query.options(
                selectinload(Demand.creator),
                selectinload(Demand.hiring_manager),
                selectinload(Demand.applications)
            )
            
            result = await self.db.execute(query)
            demands = result.scalars().all()
            
            # Calculate additional metrics for each demand
            enriched_demands = []
            for demand in demands:
                demand_dict = demand.to_dict()
                
                # Add application statistics
                demand_dict['application_count'] = len(demand.applications)
                demand_dict['qualified_applications'] = len([
                    app for app in demand.applications 
                    if app.match_score and app.match_score > 70
                ])
                
                # Add urgency indicators
                demand_dict['is_urgent'] = demand.is_urgent
                demand_dict['urgency_score'] = demand.calculate_urgency_score()
                
                enriched_demands.append(demand_dict)
            
            total_pages = (total + page_size - 1) // page_size
            
            return DemandResponse(
                demands=enriched_demands,
                total=total,
                page=page,
                page_size=page_size,
                total_pages=total_pages
            )
            
        except Exception as e:
            logger.error("Failed to get demands", error=str(e))
            raise
    
    async def get_demand_by_id(
        self,
        demand_id: str,
        user_context: User
    ) -> Optional[Demand]:
        """Get demand by ID with full details and metrics"""
        try:
            query = select(Demand).where(
                and_(
                    or_(
                        Demand.id == demand_id,
                        Demand.demand_id == demand_id
                    ),
                    Demand.is_deleted == False
                )
            ).options(
                selectinload(Demand.creator),
                selectinload(Demand.hiring_manager),
                selectinload(Demand.applications),
                selectinload(Demand.interviews)
            )
            
            result = await self.db.execute(query)
            demand = result.scalar_one_or_none()
            
            # Check user permissions to view this demand
            if demand and not await self._can_user_view_demand(demand, user_context):
                return None
            
            return demand
            
        except Exception as e:
            logger.error("Failed to get demand",
                        demand_id=demand_id,
                        error=str(e))
            raise
    
    async def update_demand(
        self,
        demand_id: str,
        demand_data: DemandUpdate,
        user_context: User
    ) -> Optional[Demand]:
        """Update demand with business rule validation"""
        try:
            demand = await self.get_demand_by_id(demand_id, user_context)
            if not demand:
                return None
            
            # Check if user can modify this demand
            if not await self._can_user_modify_demand(demand, user_context):
                raise PermissionError("Insufficient permissions to modify this demand")
            
            # Store old values for audit
            old_values = demand.to_dict(include_sensitive=True)
            
            # Update fields
            update_data = demand_data.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                if hasattr(demand, field):
                    setattr(demand, field, value)
            
            # Business rule validations
            await self._validate_demand_update(demand, old_values, user_context)
            
            # Update audit fields
            demand.updated_by = user_context.id
            demand.updated_at = datetime.utcnow()
            
            await self.db.flush()
            await self.db.refresh(demand)
            
            logger.info("Updated demand",
                       demand_id=demand.demand_id,
                       updated_by=user_context.username)
            
            return demand
            
        except Exception as e:
            logger.error("Failed to update demand",
                        demand_id=demand_id,
                        error=str(e))
            await self.db.rollback()
            raise
    
    async def approve_demand(
        self,
        demand_id: str,
        user_context: User,
        approval_notes: Optional[str] = None
    ) -> bool:
        """Approve a demand for posting"""
        try:
            demand = await self.get_demand_by_id(demand_id, user_context)
            if not demand:
                return False
            
            # Check approval permissions
            if not await self._can_user_approve_demand(demand, user_context):
                raise PermissionError("Insufficient permissions to approve this demand")
            
            # Update demand status
            demand.status = DemandStatus.OPEN
            demand.approved_at = datetime.utcnow()
            demand.approved_by = user_context.id
            demand.budget_approved = True
            
            if approval_notes:
                demand.internal_notes = f"{demand.internal_notes or ''}\nApproved: {approval_notes}"
            
            await self.db.flush()
            
            # Schedule job board posting
            if demand.post_to_job_boards:
                await self._schedule_job_board_posting(demand)
            
            # Send notifications
            await self._send_approval_notifications(demand, user_context)
            
            logger.info("Demand approved",
                       demand_id=demand.demand_id,
                       approved_by=user_context.username)
            
            return True
            
        except Exception as e:
            logger.error("Failed to approve demand",
                        demand_id=demand_id,
                        error=str(e))
            await self.db.rollback()
            raise
    
    async def get_demand_applications(
        self,
        demand_id: str,
        user_context: User,
        include_matches: bool = True
    ) -> List[Dict[str, Any]]:
        """Get all applications for a demand with match scores"""
        try:
            demand = await self.get_demand_by_id(demand_id, user_context)
            if not demand:
                return []
            
            # Get applications with candidate details
            query = select(CandidateApplication).where(
                CandidateApplication.demand_id == demand.id
            ).options(
                selectinload(CandidateApplication.candidate)
            ).order_by(desc(CandidateApplication.match_score))
            
            result = await self.db.execute(query)
            applications = result.scalars().all()
            
            application_list = []
            for app in applications:
                app_data = {
                    'application_id': str(app.id),
                    'candidate': app.candidate.to_dict(),
                    'applied_at': app.applied_at.isoformat(),
                    'status': app.status,
                    'cover_letter': app.cover_letter,
                    'match_score': float(app.match_score) if app.match_score else None
                }
                
                # Calculate fresh match score if requested
                if include_matches and not app.match_score:
                    match_result = demand.matches_candidate(app.candidate)
                    app_data['match_score'] = match_result['match_score'] * 100
                    app_data['match_details'] = match_result['details']
                    
                    # Update stored match score
                    app.match_score = match_result['match_score'] * 100
                    await self.db.flush()
                
                application_list.append(app_data)
            
            return application_list
            
        except Exception as e:
            logger.error("Failed to get demand applications",
                        demand_id=demand_id,
                        error=str(e))
            raise
    
    async def close_demand(
        self,
        demand_id: str,
        hired_candidate_ids: List[str],
        user_context: User,
        closure_notes: Optional[str] = None
    ) -> bool:
        """Close demand and mark positions as filled"""
        try:
            demand = await self.get_demand_by_id(demand_id, user_context)
            if not demand:
                return False
            
            # Validate hiring authority
            if not await self._can_user_close_demand(demand, user_context):
                raise PermissionError("Insufficient permissions to close this demand")
            
            # Update positions filled
            positions_filled = len(hired_candidate_ids)
            demand.positions_filled = min(positions_filled, demand.positions_required)
            
            # Set status based on fill ratio
            if demand.positions_filled >= demand.positions_required:
                demand.status = DemandStatus.FILLED
            else:
                demand.status = DemandStatus.PARTIALLY_FILLED
            
            demand.actual_fill_date = datetime.utcnow()
            
            if closure_notes:
                demand.internal_notes = f"{demand.internal_notes or ''}\nClosed: {closure_notes}"
            
            # Update candidate applications to hired status
            for candidate_id in hired_candidate_ids:
                await self._mark_candidate_hired(demand.id, candidate_id, user_context)
            
            await self.db.flush()
            
            # Remove from job boards
            await self._remove_from_job_boards(demand)
            
            # Send closure notifications
            await self._send_closure_notifications(demand, hired_candidate_ids, user_context)
            
            logger.info("Demand closed",
                       demand_id=demand.demand_id,
                       positions_filled=positions_filled,
                       closed_by=user_context.username)
            
            return True
            
        except Exception as e:
            logger.error("Failed to close demand",
                        demand_id=demand_id,
                        error=str(e))
            await self.db.rollback()
            raise
    
    async def get_demand_analytics(
        self,
        demand_id: str,
        user_context: User
    ) -> Dict[str, Any]:
        """Get comprehensive analytics for a demand"""
        try:
            demand = await self.get_demand_by_id(demand_id, user_context)
            if not demand:
                return {}
            
            # Get application statistics
            apps_query = select(CandidateApplication).where(
                CandidateApplication.demand_id == demand.id
            )
            apps_result = await self.db.execute(apps_query)
            applications = apps_result.scalars().all()
            
            # Calculate metrics
            total_applications = len(applications)
            qualified_applications = len([app for app in applications if app.match_score and app.match_score > 70])
            
            # Interview statistics (would need interview service)
            interview_stats = {
                'total_interviews': 0,
                'completed_interviews': 0,
                'avg_interview_score': 0
            }
            
            # Time-to-fill calculation
            time_to_fill = None
            if demand.actual_fill_date:
                time_to_fill = (demand.actual_fill_date - demand.created_at).days
            
            # Source effectiveness
            source_stats = {}
            for app in applications:
                source = app.candidate.source or 'unknown'
                if source not in source_stats:
                    source_stats[source] = {'count': 0, 'qualified': 0}
                source_stats[source]['count'] += 1
                if app.match_score and app.match_score > 70:
                    source_stats[source]['qualified'] += 1
            
            analytics = {
                'demand_id': demand.demand_id,
                'title': demand.title,
                'status': demand.status,
                'created_at': demand.created_at.isoformat(),
                'days_open': demand.days_open,
                'urgency_score': demand.calculate_urgency_score(),
                
                'application_metrics': {
                    'total_applications': total_applications,
                    'qualified_applications': qualified_applications,
                    'qualification_rate': qualified_applications / total_applications if total_applications > 0 else 0,
                    'applications_per_day': total_applications / max(1, demand.days_open)
                },
                
                'interview_metrics': interview_stats,
                
                'timeline_metrics': {
                    'time_to_fill_days': time_to_fill,
                    'target_fill_date': demand.target_fill_date.isoformat() if demand.target_fill_date else None,
                    'is_overdue': demand.target_fill_date and datetime.utcnow() > demand.target_fill_date
                },
                
                'source_effectiveness': source_stats,
                
                'fill_metrics': {
                    'positions_required': demand.positions_required,
                    'positions_filled': demand.positions_filled,
                    'fill_percentage': (demand.positions_filled / demand.positions_required) * 100
                }
            }
            
            return analytics
            
        except Exception as e:
            logger.error("Failed to get demand analytics",
                        demand_id=demand_id,
                        error=str(e))
            raise
    
    # Private helper methods
    
    async def _generate_demand_id(self, department: str) -> str:
        """Generate unique demand ID"""
        year = datetime.utcnow().year
        dept_code = department[:3].upper()
        
        # Get next sequence number
        count_query = select(func.count()).where(
            Demand.demand_id.like(f'REQ-{year}-{dept_code}-%')
        )
        result = await self.db.execute(count_query)
        count = result.scalar() or 0
        
        return f"REQ-{year}-{dept_code}-{count + 1:06d}"
    
    async def _validate_hiring_manager(self, hiring_manager_id: str) -> User:
        """Validate hiring manager exists and has appropriate role"""
        query = select(User).where(
            User.id == hiring_manager_id,
            User.is_active == True
        )
        result = await self.db.execute(query)
        user = result.scalar_one_or_none()
        
        if not user:
            raise ValueError("Hiring manager not found")
        
        if not user.has_role('hiring_manager') and not user.is_superuser:
            raise ValueError("User does not have hiring manager permissions")
        
        return user
    
    def _generate_job_summary(self, demand_data: DemandCreate) -> str:
        """Generate short job summary from description"""
        if not demand_data.description:
            return f"{demand_data.title} position in {demand_data.department}"
        
        # Simple summary generation - in production use NLP
        sentences = demand_data.description.split('.')[:2]
        return '. '.join(sentences).strip() + '.'
    
    async def _check_approval_required(self, demand_data: DemandCreate, user_context: User) -> bool:
        """Check if demand requires approval based on business rules"""
        # Approval required if:
        # - Budget over threshold
        # - Critical priority
        # - External posting
        # - User doesn't have auto-approve permissions
        
        if demand_data.budget_allocated and demand_data.budget_allocated > 100000:
            return True
        
        if demand_data.priority == DemandPriority.CRITICAL:
            return True
        
        if not user_context.has_permission('demands:auto_approve'):
            return True
        
        return False
    
    async def _can_auto_approve(self, demand: Demand, user_context: User) -> bool:
        """Check if user can auto-approve the demand"""
        return user_context.has_permission('demands:approve') or user_context.is_superuser
    
    async def _schedule_job_board_posting(self, demand: Demand):
        """Schedule posting to external job boards"""
        # In production, this would integrate with job board APIs
        logger.info("Scheduling job board posting",
                   demand_id=demand.demand_id,
                   job_boards=demand.job_board_settings)
    
    async def _can_user_view_demand(self, demand: Demand, user_context: User) -> bool:
        """Check if user can view this demand"""
        if user_context.is_superuser:
            return True
        
        if demand.hiring_manager_id == user_context.id:
            return True
        
        if user_context.has_role('hr_manager'):
            return True
        
        if user_context.has_role('recruiter') and demand.status in [DemandStatus.OPEN, DemandStatus.IN_PROGRESS]:
            return True
        
        return False
    
    async def _can_user_modify_demand(self, demand: Demand, user_context: User) -> bool:
        """Check if user can modify this demand"""
        if user_context.is_superuser:
            return True
        
        if demand.hiring_manager_id == user_context.id:
            return True
        
        if user_context.has_permission('demands:update'):
            return True
        
        return False
    
    async def _can_user_approve_demand(self, demand: Demand, user_context: User) -> bool:
        """Check if user can approve this demand"""
        return user_context.has_permission('demands:approve') or user_context.is_superuser
    
    async def _can_user_close_demand(self, demand: Demand, user_context: User) -> bool:
        """Check if user can close this demand"""
        if user_context.is_superuser:
            return True
        
        if demand.hiring_manager_id == user_context.id:
            return True
        
        if user_context.has_permission('demands:close'):
            return True
        
        return False
    
    async def _validate_demand_update(self, demand: Demand, old_values: Dict, user_context: User):
        """Validate demand updates against business rules"""
        # Business rule validations
        if demand.salary_min and demand.salary_max and demand.salary_min > demand.salary_max:
            raise ValueError("Minimum salary cannot be greater than maximum salary")
        
        if demand.application_deadline and demand.application_deadline <= datetime.utcnow():
            raise ValueError("Application deadline cannot be in the past")
        
        if demand.positions_required < demand.positions_filled:
            raise ValueError("Cannot reduce required positions below already filled positions")
    
    async def _mark_candidate_hired(self, demand_id: str, candidate_id: str, user_context: User):
        """Mark candidate as hired for this demand"""
        # Update candidate application status
        query = select(CandidateApplication).where(
            and_(
                CandidateApplication.demand_id == demand_id,
                CandidateApplication.candidate_id == candidate_id
            )
        )
        result = await self.db.execute(query)
        application = result.scalar_one_or_none()
        
        if application:
            application.status = 'hired'
            await self.db.flush()
    
    async def _remove_from_job_boards(self, demand: Demand):
        """Remove job posting from external job boards"""
        # In production, call job board APIs to remove postings
        logger.info("Removing from job boards",
                   demand_id=demand.demand_id)
    
    async def _send_approval_notifications(self, demand: Demand, approver: User):
        """Send notifications about demand approval"""
        # In production, send emails to hiring manager and team
        logger.info("Sending approval notifications",
                   demand_id=demand.demand_id,
                   approved_by=approver.username)
    
    async def _send_closure_notifications(self, demand: Demand, hired_candidate_ids: List[str], closer: User):
        """Send notifications about demand closure"""
        # In production, send emails to stakeholders
        logger.info("Sending closure notifications",
                   demand_id=demand.demand_id,
                   positions_filled=len(hired_candidate_ids))

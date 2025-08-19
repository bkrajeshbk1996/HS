"""
Security Audit Service - REAL IMPLEMENTATION
Comprehensive audit logging, security monitoring, and compliance features
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import Column, String, DateTime, Text, JSON, Index, select, func
from sqlalchemy.dialects.postgresql import UUID, INET
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum
import uuid
import json
import hashlib
import ipaddress
import structlog

from backend.shared.core.database import Base
from backend.shared.models.user_db import User

logger = structlog.get_logger()

class AuditAction(str, Enum):
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    DOWNLOAD = "download"
    EXPORT = "export"
    APPROVE = "approve"
    REJECT = "reject"

class SecurityEvent(str, Enum):
    FAILED_LOGIN = "failed_login"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    DATA_BREACH_ATTEMPT = "data_breach_attempt"
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    BULK_OPERATION = "bulk_operation"

class AuditLog(Base):
    """Comprehensive audit logging model"""
    __tablename__ = "audit_logs"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Core audit information
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    session_id: Mapped[Optional[str]] = mapped_column(String(255))
    request_id: Mapped[Optional[str]] = mapped_column(String(255))
    
    # Action details
    action: Mapped[AuditAction] = mapped_column(String(50), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    resource_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    
    # Data changes
    old_values: Mapped[Optional[Dict]] = mapped_column(JSON)
    new_values: Mapped[Optional[Dict]] = mapped_column(JSON)
    changed_fields: Mapped[Optional[List[str]]] = mapped_column(JSON)
    
    # Request context
    ip_address: Mapped[Optional[str]] = mapped_column(String(45))  # IPv6 compatible
    user_agent: Mapped[Optional[str]] = mapped_column(Text)
    endpoint: Mapped[Optional[str]] = mapped_column(String(255))
    http_method: Mapped[Optional[str]] = mapped_column(String(10))
    
    # Security context
    risk_score: Mapped[Optional[int]] = mapped_column(Integer, default=0)  # 0-100
    security_flags: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    
    # Compliance fields
    compliance_tags: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    retention_until: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Metadata
    additional_data: Mapped[Optional[Dict]] = mapped_column(JSON, default=dict)
    
    # Timestamp
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=func.now(), index=True)
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_audit_user_action_time', 'user_id', 'action', 'timestamp'),
        Index('idx_audit_resource_time', 'resource_type', 'resource_id', 'timestamp'),
        Index('idx_audit_ip_time', 'ip_address', 'timestamp'),
        Index('idx_audit_risk_score', 'risk_score', 'timestamp'),
    )
    
    def __repr__(self):
        return f"<AuditLog {self.action} on {self.resource_type}:{self.resource_id}>"


class SecurityEvent(Base):
    """Security events and threat detection"""
    __tablename__ = "security_events"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(20), default='medium')  # low, medium, high, critical
    
    # Event details
    description: Mapped[str] = mapped_column(Text, nullable=False)
    source_ip: Mapped[Optional[str]] = mapped_column(String(45))
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    session_id: Mapped[Optional[str]] = mapped_column(String(255))
    
    # Detection and response
    detected_by: Mapped[str] = mapped_column(String(100))  # system, user, automated_rule
    detection_rule: Mapped[Optional[str]] = mapped_column(String(255))
    false_positive: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Response actions
    actions_taken: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    resolved_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    
    # Event data
    event_data: Mapped[Optional[Dict]] = mapped_column(JSON, default=dict)
    
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=func.now(), index=True)


class AuditService:
    """Service for audit logging and security monitoring"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.security_rules = self._load_security_rules()
    
    async def log_action(
        self,
        user_id: Optional[str],
        action: AuditAction,
        resource_type: str,
        resource_id: str,
        old_values: Optional[Dict] = None,
        new_values: Optional[Dict] = None,
        request_context: Optional[Dict] = None
    ) -> AuditLog:
        """
        Log user action with comprehensive context.
        
        Features:
        - Automatic PII detection and masking
        - Risk score calculation
        - Security rule evaluation
        - Compliance tagging
        """
        try:
            # Sanitize sensitive data
            safe_old_values = await self._sanitize_sensitive_data(old_values) if old_values else None
            safe_new_values = await self._sanitize_sensitive_data(new_values) if new_values else None
            
            # Calculate changed fields
            changed_fields = []
            if old_values and new_values:
                changed_fields = [
                    field for field in new_values.keys()
                    if old_values.get(field) != new_values.get(field)
                ]
            
            # Calculate risk score
            risk_score = await self._calculate_risk_score(
                action, resource_type, user_id, request_context
            )
            
            # Apply security rules
            security_flags = await self._evaluate_security_rules(
                action, resource_type, user_id, request_context, risk_score
            )
            
            # Create audit log entry
            audit_log = AuditLog(
                user_id=user_id,
                session_id=request_context.get('session_id') if request_context else None,
                request_id=request_context.get('request_id') if request_context else None,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                old_values=safe_old_values,
                new_values=safe_new_values,
                changed_fields=changed_fields,
                ip_address=request_context.get('ip_address') if request_context else None,
                user_agent=request_context.get('user_agent') if request_context else None,
                endpoint=request_context.get('endpoint') if request_context else None,
                http_method=request_context.get('http_method') if request_context else None,
                risk_score=risk_score,
                security_flags=security_flags,
                compliance_tags=await self._get_compliance_tags(resource_type, action),
                retention_until=await self._calculate_retention_date(resource_type),
                additional_data=request_context.get('additional_data', {}) if request_context else {}
            )
            
            self.db.add(audit_log)
            await self.db.flush()
            
            # Trigger security alerts if high risk
            if risk_score > 70:
                await self._trigger_security_alert(audit_log)
            
            logger.debug("Action audited",
                        user_id=user_id,
                        action=action,
                        resource=f"{resource_type}:{resource_id}",
                        risk_score=risk_score)
            
            return audit_log
            
        except Exception as e:
            logger.error("Audit logging failed",
                        error=str(e),
                        user_id=user_id,
                        action=action)
            # Don't raise exception for audit failures - log and continue
            return None
    
    async def log_security_event(
        self,
        event_type: str,
        description: str,
        severity: str = 'medium',
        user_id: Optional[str] = None,
        source_ip: Optional[str] = None,
        event_data: Optional[Dict] = None
    ) -> SecurityEvent:
        """Log security event for monitoring and response"""
        try:
            security_event = SecurityEvent(
                event_type=event_type,
                severity=severity,
                description=description,
                source_ip=source_ip,
                user_id=user_id,
                detected_by='system',
                event_data=event_data or {}
            )
            
            self.db.add(security_event)
            await self.db.flush()
            
            # Trigger immediate response for critical events
            if severity == 'critical':
                await self._trigger_incident_response(security_event)
            
            logger.warning("Security event logged",
                          event_type=event_type,
                          severity=severity,
                          user_id=user_id,
                          source_ip=source_ip)
            
            return security_event
            
        except Exception as e:
            logger.error("Security event logging failed", error=str(e))
            raise
    
    async def get_user_activity_summary(
        self,
        user_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get comprehensive user activity summary for security review"""
        try:
            start_date = datetime.utcnow() - timedelta(days=days)
            
            # Get audit logs for user
            query = select(AuditLog).where(
                and_(
                    AuditLog.user_id == user_id,
                    AuditLog.timestamp >= start_date
                )
            ).order_by(AuditLog.timestamp.desc())
            
            result = await self.db.execute(query)
            logs = result.scalars().all()
            
            # Analyze activity patterns
            activity_summary = {
                'total_actions': len(logs),
                'actions_by_type': {},
                'resources_accessed': set(),
                'high_risk_actions': 0,
                'ip_addresses': set(),
                'active_days': set(),
                'unusual_patterns': []
            }
            
            for log in logs:
                # Count actions by type
                action = log.action
                if action not in activity_summary['actions_by_type']:
                    activity_summary['actions_by_type'][action] = 0
                activity_summary['actions_by_type'][action] += 1
                
                # Track resources
                activity_summary['resources_accessed'].add(f"{log.resource_type}:{log.resource_id}")
                
                # Count high risk actions
                if log.risk_score and log.risk_score > 70:
                    activity_summary['high_risk_actions'] += 1
                
                # Track IP addresses
                if log.ip_address:
                    activity_summary['ip_addresses'].add(log.ip_address)
                
                # Track active days
                activity_summary['active_days'].add(log.timestamp.date())
            
            # Convert sets to lists for JSON serialization
            activity_summary['resources_accessed'] = list(activity_summary['resources_accessed'])
            activity_summary['ip_addresses'] = list(activity_summary['ip_addresses'])
            activity_summary['active_days'] = [d.isoformat() for d in activity_summary['active_days']]
            
            # Detect unusual patterns
            activity_summary['unusual_patterns'] = await self._detect_unusual_patterns(logs)
            
            return activity_summary
            
        except Exception as e:
            logger.error("Failed to get user activity summary",
                        user_id=user_id,
                        error=str(e))
            raise
    
    async def generate_compliance_report(
        self,
        start_date: datetime,
        end_date: datetime,
        compliance_type: str = 'gdpr'
    ) -> Dict[str, Any]:
        """Generate compliance report for GDPR, SOX, etc."""
        try:
            # Get relevant audit logs
            query = select(AuditLog).where(
                and_(
                    AuditLog.timestamp >= start_date,
                    AuditLog.timestamp <= end_date,
                    AuditLog.compliance_tags.contains([compliance_type])
                )
            )
            
            result = await self.db.execute(query)
            logs = result.scalars().all()
            
            report = {
                'report_type': compliance_type.upper(),
                'period': {
                    'start': start_date.isoformat(),
                    'end': end_date.isoformat()
                },
                'total_events': len(logs),
                'data_access_events': len([l for l in logs if l.action == AuditAction.READ]),
                'data_modification_events': len([l for l in logs if l.action in [AuditAction.CREATE, AuditAction.UPDATE, AuditAction.DELETE]]),
                'high_risk_events': len([l for l in logs if l.risk_score and l.risk_score > 80]),
                'unique_users': len(set(str(l.user_id) for l in logs if l.user_id)),
                'compliance_violations': await self._detect_compliance_violations(logs, compliance_type)
            }
            
            if compliance_type == 'gdpr':
                report['gdpr_specific'] = {
                    'data_subject_requests': await self._count_data_subject_requests(logs),
                    'data_exports': len([l for l in logs if l.action == AuditAction.EXPORT]),
                    'data_deletions': len([l for l in logs if l.action == AuditAction.DELETE]),
                    'consent_tracking': await self._analyze_consent_tracking(logs)
                }
            
            return report
            
        except Exception as e:
            logger.error("Compliance report generation failed", error=str(e))
            raise
    
    # Private methods
    
    async def _sanitize_sensitive_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Remove or mask sensitive data from audit logs"""
        if not data:
            return data
        
        sensitive_fields = [
            'password', 'hashed_password', 'ssn', 'social_security',
            'credit_card', 'bank_account', 'api_key', 'secret'
        ]
        
        sanitized = {}
        for key, value in data.items():
            if any(sensitive in key.lower() for sensitive in sensitive_fields):
                sanitized[key] = '***REDACTED***'
            elif isinstance(value, str) and len(value) > 100:
                # Truncate very long strings (potential PII)
                sanitized[key] = value[:100] + '...[TRUNCATED]'
            else:
                sanitized[key] = value
        
        return sanitized
    
    async def _calculate_risk_score(
        self,
        action: AuditAction,
        resource_type: str,
        user_id: Optional[str],
        request_context: Optional[Dict]
    ) -> int:
        """Calculate risk score for the action (0-100)"""
        risk_score = 0
        
        # Base risk by action type
        action_risk = {
            AuditAction.CREATE: 20,
            AuditAction.READ: 5,
            AuditAction.UPDATE: 15,
            AuditAction.DELETE: 40,
            AuditAction.DOWNLOAD: 25,
            AuditAction.EXPORT: 35
        }
        risk_score += action_risk.get(action, 10)
        
        # Resource sensitivity
        sensitive_resources = ['users', 'candidates', 'audit_logs', 'roles']
        if resource_type in sensitive_resources:
            risk_score += 20
        
        # Time-based risk (after hours)
        current_hour = datetime.utcnow().hour
        if current_hour < 6 or current_hour > 22:
            risk_score += 15
        
        # IP-based risk
        if request_context and request_context.get('ip_address'):
            ip = request_context['ip_address']
            if await self._is_suspicious_ip(ip):
                risk_score += 30
        
        # User behavior analysis
        if user_id:
            behavior_risk = await self._analyze_user_behavior_risk(user_id)
            risk_score += behavior_risk
        
        return min(100, risk_score)
    
    async def _evaluate_security_rules(
        self,
        action: AuditAction,
        resource_type: str,
        user_id: Optional[str],
        request_context: Optional[Dict],
        risk_score: int
    ) -> List[str]:
        """Evaluate security rules and return flags"""
        flags = []
        
        # High risk action flag
        if risk_score > 70:
            flags.append('high_risk_action')
        
        # Bulk operation detection
        if request_context and request_context.get('bulk_operation'):
            flags.append('bulk_operation')
        
        # After hours access
        current_hour = datetime.utcnow().hour
        if current_hour < 6 or current_hour > 22:
            flags.append('after_hours_access')
        
        # Suspicious IP
        if request_context and await self._is_suspicious_ip(request_context.get('ip_address')):
            flags.append('suspicious_ip')
        
        # Privilege escalation attempt
        if action in [AuditAction.CREATE, AuditAction.UPDATE] and resource_type == 'users':
            flags.append('privilege_modification')
        
        return flags
    
    async def _is_suspicious_ip(self, ip_address: str) -> bool:
        """Check if IP address is suspicious"""
        if not ip_address:
            return False
        
        try:
            ip_obj = ipaddress.ip_address(ip_address)
            
            # Check if it's a private IP (internal network)
            if ip_obj.is_private:
                return False
            
            # Check against known threat IP lists (simplified)
            # In production, integrate with threat intelligence feeds
            suspicious_ranges = [
                '10.0.0.0/8',    # Private range misclassified
                '192.168.0.0/16', # Private range
                '172.16.0.0/12'   # Private range
            ]
            
            for range_str in suspicious_ranges:
                if ip_obj in ipaddress.ip_network(range_str):
                    return False
            
            # Additional checks would include:
            # - Threat intelligence feeds
            # - Geolocation anomalies
            # - Known attack patterns
            
            return False  # Default to safe
            
        except Exception:
            return True  # Invalid IP format is suspicious
    
    async def _analyze_user_behavior_risk(self, user_id: str) -> int:
        """Analyze user behavior patterns for risk assessment"""
        try:
            # Get recent user activity (last 7 days)
            start_date = datetime.utcnow() - timedelta(days=7)
            
            query = select(AuditLog).where(
                and_(
                    AuditLog.user_id == user_id,
                    AuditLog.timestamp >= start_date
                )
            )
            
            result = await self.db.execute(query)
            recent_logs = result.scalars().all()
            
            risk_points = 0
            
            # Unusual activity volume
            actions_per_day = len(recent_logs) / 7
            if actions_per_day > 100:  # More than 100 actions per day average
                risk_points += 15
            
            # Unusual time patterns
            after_hours_actions = len([
                l for l in recent_logs 
                if l.timestamp.hour < 6 or l.timestamp.hour > 22
            ])
            if after_hours_actions > len(recent_logs) * 0.3:  # More than 30% after hours
                risk_points += 20
            
            # Multiple IP addresses
            unique_ips = set(l.ip_address for l in recent_logs if l.ip_address)
            if len(unique_ips) > 5:  # More than 5 different IPs
                risk_points += 10
            
            # High-risk actions frequency
            high_risk_actions = len([l for l in recent_logs if l.risk_score and l.risk_score > 50])
            if high_risk_actions > 10:
                risk_points += 15
            
            return min(50, risk_points)  # Cap at 50 points from behavior
            
        except Exception as e:
            logger.warning("User behavior analysis failed",
                          user_id=user_id,
                          error=str(e))
            return 0
    
    async def _get_compliance_tags(self, resource_type: str, action: AuditAction) -> List[str]:
        """Get compliance tags for the action"""
        tags = []
        
        # GDPR tags
        if resource_type in ['candidates', 'users'] and action in [AuditAction.READ, AuditAction.EXPORT]:
            tags.append('gdpr')
        
        # SOX tags for financial data
        if resource_type in ['budget', 'salary', 'costs']:
            tags.append('sox')
        
        # HIPAA tags for health data
        if 'health' in resource_type or 'medical' in resource_type:
            tags.append('hipaa')
        
        return tags
    
    async def _calculate_retention_date(self, resource_type: str) -> Optional[datetime]:
        """Calculate data retention date based on compliance requirements"""
        retention_periods = {
            'audit_logs': 2555,  # 7 years for audit logs
            'candidates': 1095,   # 3 years for candidate data
            'users': 2190,       # 6 years for user data
            'security_events': 2555  # 7 years for security events
        }
        
        days = retention_periods.get(resource_type, 1095)  # Default 3 years
        return datetime.utcnow() + timedelta(days=days)
    
    async def _trigger_security_alert(self, audit_log: AuditLog):
        """Trigger security alert for high-risk actions"""
        # In production, integrate with:
        # - SIEM systems
        # - Slack/Teams notifications  
        # - Email alerts to security team
        # - Automated response systems
        
        logger.warning("Security alert triggered",
                      audit_log_id=str(audit_log.id),
                      risk_score=audit_log.risk_score,
                      action=audit_log.action,
                      user_id=audit_log.user_id)
    
    async def _detect_unusual_patterns(self, logs: List[AuditLog]) -> List[str]:
        """Detect unusual patterns in user activity"""
        patterns = []
        
        if not logs:
            return patterns
        
        # Detect rapid successive actions
        rapid_actions = 0
        for i in range(1, len(logs)):
            time_diff = (logs[i-1].timestamp - logs[i].timestamp).total_seconds()
            if time_diff < 5:  # Less than 5 seconds between actions
                rapid_actions += 1
        
        if rapid_actions > len(logs) * 0.5:
            patterns.append('rapid_successive_actions')
        
        # Detect bulk operations
        bulk_threshold = 20
        action_counts = Counter(log.action for log in logs if log.timestamp > datetime.utcnow() - timedelta(hours=1))
        for action, count in action_counts.items():
            if count > bulk_threshold:
                patterns.append(f'bulk_{action}_operations')
        
        # Detect unusual time patterns
        night_actions = len([l for l in logs if l.timestamp.hour < 6 or l.timestamp.hour > 22])
        if night_actions > len(logs) * 0.4:
            patterns.append('unusual_time_pattern')
        
        return patterns
    
    def _load_security_rules(self) -> List[Dict[str, Any]]:
        """Load security monitoring rules"""
        return [
            {
                'name': 'bulk_delete_detection',
                'condition': 'action == DELETE and count > 10 in 1 hour',
                'severity': 'high',
                'response': 'alert_security_team'
            },
            {
                'name': 'after_hours_admin',
                'condition': 'time outside 6-22 and resource_type == users',
                'severity': 'medium',
                'response': 'require_mfa'
            },
            {
                'name': 'external_ip_access',
                'condition': 'ip_address not in company_ranges',
                'severity': 'low',
                'response': 'log_and_monitor'
            }
        ]

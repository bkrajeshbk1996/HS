"""
Shared utility functions and helpers
"""
import uuid
import hashlib
import secrets
import string
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional, Union
from decimal import Decimal
import re
import json
from pathlib import Path
import structlog

logger = structlog.get_logger()

def generate_uuid() -> str:
    """Generate a new UUID"""
    return str(uuid.uuid4())

def generate_short_id(length: int = 8) -> str:
    """Generate a short random ID"""
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def generate_hash(text: str, algorithm: str = 'sha256') -> str:
    """Generate hash of text"""
    if algorithm == 'sha256':
        return hashlib.sha256(text.encode()).hexdigest()
    elif algorithm == 'md5':
        return hashlib.md5(text.encode()).hexdigest()
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone: str) -> bool:
    """Validate phone number format"""
    # Basic phone validation - can be enhanced based on requirements
    pattern = r'^\+?[\d\s\-\(\)]{10,}$'
    return re.match(pattern, phone) is not None

def sanitize_filename(filename: str) -> str:
    """Sanitize filename by removing/replacing invalid characters"""
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip(' .')
    
    # Ensure filename is not empty
    if not filename:
        filename = 'unnamed_file'
    
    return filename

def calculate_age(birth_date: date) -> int:
    """Calculate age from birth date"""
    today = date.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

def calculate_experience(start_date: date, end_date: Optional[date] = None) -> float:
    """Calculate experience in years"""
    if end_date is None:
        end_date = date.today()
    
    delta = end_date - start_date
    return round(delta.days / 365.25, 2)

def calculate_business_days(start_date: date, end_date: date) -> int:
    """Calculate number of business days between two dates"""
    business_days = 0
    current_date = start_date
    
    while current_date <= end_date:
        if current_date.weekday() < 5:  # Monday = 0, Sunday = 6
            business_days += 1
        current_date += timedelta(days=1)
    
    return business_days

def parse_date(date_str: str, format_str: str = '%Y-%m-%d') -> Optional[date]:
    """Parse date string to date object"""
    try:
        return datetime.strptime(date_str, format_str).date()
    except ValueError:
        return None

def format_currency(amount: Union[int, float, Decimal], currency: str = 'USD') -> str:
    """Format amount as currency"""
    if currency == 'USD':
        return f"${amount:,.2f}"
    elif currency == 'EUR':
        return f"€{amount:,.2f}"
    elif currency == 'INR':
        return f"₹{amount:,.2f}"
    else:
        return f"{currency} {amount:,.2f}"

def calculate_percentage(part: Union[int, float], total: Union[int, float]) -> float:
    """Calculate percentage"""
    if total == 0:
        return 0.0
    return round((part / total) * 100, 2)

def paginate_results(items: List[Any], page: int, page_size: int) -> Dict[str, Any]:
    """Paginate a list of items"""
    total_items = len(items)
    total_pages = (total_items + page_size - 1) // page_size
    
    start_index = (page - 1) * page_size
    end_index = start_index + page_size
    
    paginated_items = items[start_index:end_index]
    
    return {
        "items": paginated_items,
        "total_items": total_items,
        "total_pages": total_pages,
        "current_page": page,
        "page_size": page_size,
        "has_next": page < total_pages,
        "has_previous": page > 1
    }

def deep_merge_dicts(dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
    """Deep merge two dictionaries"""
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge_dicts(result[key], value)
        else:
            result[key] = value
    
    return result

def flatten_dict(d: Dict[str, Any], parent_key: str = '', sep: str = '.') -> Dict[str, Any]:
    """Flatten a nested dictionary"""
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)

def create_slug(text: str, max_length: int = 50) -> str:
    """Create a URL-friendly slug from text"""
    # Convert to lowercase and replace spaces with hyphens
    slug = re.sub(r'[^\w\s-]', '', text.lower())
    slug = re.sub(r'[-\s]+', '-', slug)
    
    # Trim to max length
    if len(slug) > max_length:
        slug = slug[:max_length].rstrip('-')
    
    return slug

def mask_sensitive_data(data: str, mask_char: str = '*', visible_chars: int = 4) -> str:
    """Mask sensitive data (like phone, email, etc.)"""
    if len(data) <= visible_chars:
        return mask_char * len(data)
    
    visible_part = data[-visible_chars:]
    masked_part = mask_char * (len(data) - visible_chars)
    return masked_part + visible_part

def extract_skills_from_text(text: str, skill_keywords: List[str]) -> List[str]:
    """Extract skills from text based on keyword matching"""
    found_skills = []
    text_lower = text.lower()
    
    for skill in skill_keywords:
        if skill.lower() in text_lower:
            found_skills.append(skill)
    
    return list(set(found_skills))  # Remove duplicates

def calculate_match_score(required_skills: List[str], candidate_skills: List[str]) -> float:
    """Calculate match score between required and candidate skills"""
    if not required_skills:
        return 100.0
    
    required_set = set(skill.lower() for skill in required_skills)
    candidate_set = set(skill.lower() for skill in candidate_skills)
    
    matching_skills = required_set.intersection(candidate_set)
    match_score = (len(matching_skills) / len(required_set)) * 100
    
    return round(match_score, 2)

def generate_report_filename(report_type: str, user_id: str, timestamp: Optional[datetime] = None) -> str:
    """Generate standardized report filename"""
    if timestamp is None:
        timestamp = datetime.utcnow()
    
    date_str = timestamp.strftime('%Y%m%d_%H%M%S')
    return f"{report_type}_report_{user_id}_{date_str}.pdf"

def validate_file_type(filename: str, allowed_types: List[str]) -> bool:
    """Validate file type based on extension"""
    file_extension = Path(filename).suffix.lower()
    return file_extension in [ext.lower() for ext in allowed_types]

def convert_size_to_bytes(size_str: str) -> int:
    """Convert size string (e.g., '5MB', '1GB') to bytes"""
    size_str = size_str.upper().strip()
    
    if size_str.endswith('B'):
        size_str = size_str[:-1]
    
    multipliers = {
        'K': 1024,
        'M': 1024**2,
        'G': 1024**3,
        'T': 1024**4
    }
    
    if size_str[-1] in multipliers:
        return int(float(size_str[:-1]) * multipliers[size_str[-1]])
    else:
        return int(size_str)

def serialize_datetime(obj: Any) -> str:
    """Serialize datetime objects to ISO format string"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, date):
        return obj.isoformat()
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

def safe_json_loads(json_str: str) -> Optional[Dict[str, Any]]:
    """Safely load JSON string with error handling"""
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError) as e:
        logger.error("JSON parsing failed", error=str(e), json_str=json_str[:100])
        return None

def get_file_size(file_path: Union[str, Path]) -> int:
    """Get file size in bytes"""
    return Path(file_path).stat().st_size

def ensure_directory_exists(directory: Union[str, Path]) -> Path:
    """Ensure directory exists, create if it doesn't"""
    dir_path = Path(directory)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path

def clean_phone_number(phone: str) -> str:
    """Clean and format phone number"""
    # Remove all non-digit characters except +
    cleaned = re.sub(r'[^\d+]', '', phone)
    
    # Ensure it starts with + for international format
    if not cleaned.startswith('+'):
        # Assume US number if no country code
        if len(cleaned) == 10:
            cleaned = '+1' + cleaned
        elif len(cleaned) == 11 and cleaned.startswith('1'):
            cleaned = '+' + cleaned
        else:
            cleaned = '+' + cleaned
    
    return cleaned

class DateTimeEncoder(json.JSONEncoder):
    """JSON encoder that handles datetime objects"""
    def default(self, obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        elif isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

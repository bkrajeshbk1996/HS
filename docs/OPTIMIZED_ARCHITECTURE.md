# NEW UST Platform - Optimized Architecture

> Note: This document reflects the current repository layout. Use `infrastructure/cloudrun/` for managed deployments and `infrastructure/monitoring/` for Prometheus alerting configs. Some examples reference optional components (e.g., PgBouncer, Debezium); include them only when applicable to your environment.

## Overview
This document outlines the optimized architecture for the NEW UST platform with advanced database schema unification, performance optimizations, and scalability enhancements.

## Architecture Optimizations

### 1. Database Schema Unification

#### Unified Multi-Tenant Schema
```sql
-- Core unified schema across all modules
CREATE SCHEMA core;
CREATE SCHEMA operate_i;
CREATE SCHEMA originate;
CREATE SCHEMA profile_manager;
CREATE SCHEMA operate_external;
CREATE SCHEMA admin;

-- Unified user management across all modules
CREATE TABLE core.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    tenant_id UUID NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    status user_status DEFAULT 'active',
    metadata JSONB DEFAULT '{}'
);

-- Unified audit logging
CREATE TABLE core.audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL,
    user_id UUID REFERENCES core.users(id),
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID NOT NULL,
    action VARCHAR(50) NOT NULL,
    old_values JSONB,
    new_values JSONB,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    ip_address INET,
    user_agent TEXT
) PARTITION BY RANGE (timestamp);

-- Master data unification
CREATE TABLE core.master_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL,
    category VARCHAR(100) NOT NULL,
    type VARCHAR(100) NOT NULL,
    code VARCHAR(100) NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    parent_id UUID REFERENCES core.master_data(id),
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT true,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(tenant_id, category, type, code)
);
```

#### Domain-Specific Optimized Schemas
```sql
-- Operate-I optimized schema
CREATE TABLE operate_i.demands (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL,
    demand_id VARCHAR(100) UNIQUE NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    requirements JSONB NOT NULL,
    status demand_status DEFAULT 'open',
    priority demand_priority DEFAULT 'medium',
    positions_required INTEGER DEFAULT 1,
    positions_filled INTEGER DEFAULT 0,
    created_by UUID REFERENCES core.users(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    target_date TIMESTAMPTZ,
    metadata JSONB DEFAULT '{}'
) PARTITION BY HASH (tenant_id);

-- Create indexes for performance
CREATE INDEX CONCURRENTLY idx_demands_tenant_status 
ON operate_i.demands (tenant_id, status);
CREATE INDEX CONCURRENTLY idx_demands_created_at 
ON operate_i.demands (created_at);
CREATE INDEX CONCURRENTLY idx_demands_requirements_gin 
ON operate_i.demands USING GIN (requirements);

-- MongoDB unified collection structure
db.candidates.createIndex({
    "tenant_id": 1,
    "status": 1,
    "skills.name": 1
});

db.candidates.createIndex({
    "tenant_id": 1,
    "location": "2dsphere"
});

db.candidates.createIndex({
    "tenant_id": 1,
    "updated_at": -1
});
```

### 2. Connection Pooling & Database Optimization

#### PgBouncer Configuration
```ini
# /etc/pgbouncer/pgbouncer.ini
[databases]
newust_primary = host=postgres-primary port=5432 dbname=newust
newust_read = host=postgres-read port=5432 dbname=newust

[pgbouncer]
listen_port = 6432
listen_addr = *
auth_type = md5
auth_file = /etc/pgbouncer/userlist.txt
admin_users = pgbouncer_admin
pool_mode = transaction
max_client_conn = 1000
default_pool_size = 50
max_db_connections = 100
reserve_pool_size = 10
server_check_query = SELECT 1
server_check_delay = 30
```

#### Redis Cluster Configuration
```yaml
# redis-cluster.yml
version: '3.8'
services:
  redis-node-1:
    image: redis:7.2-alpine
    command: redis-server --cluster-enabled yes --cluster-config-file nodes.conf --cluster-node-timeout 5000 --appendonly yes
    ports:
      - "7001:6379"
    volumes:
      - redis-node-1:/data

  redis-node-2:
    image: redis:7.2-alpine
    command: redis-server --cluster-enabled yes --cluster-config-file nodes.conf --cluster-node-timeout 5000 --appendonly yes
    ports:
      - "7002:6379"
    volumes:
      - redis-node-2:/data

  redis-node-3:
    image: redis:7.2-alpine
    command: redis-server --cluster-enabled yes --cluster-config-file nodes.conf --cluster-node-timeout 5000 --appendonly yes
    ports:
      - "7003:6379"
    volumes:
      - redis-node-3:/data
```

### 3. CQRS and Event Sourcing Implementation

#### Command Query Responsibility Segregation
```python
# backend/shared/cqrs/command.py
from abc import ABC, abstractmethod
from typing import Any, Dict
from pydantic import BaseModel

class Command(BaseModel, ABC):
    """Base command class"""
    command_id: str
    tenant_id: str
    user_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class CommandHandler(ABC):
    """Base command handler"""
    
    @abstractmethod
    async def handle(self, command: Command) -> Any:
        pass

class CreateDemandCommand(Command):
    """Create demand command"""
    title: str
    description: str
    requirements: Dict[str, Any]
    hiring_manager: str
    department: str

class CreateDemandHandler(CommandHandler):
    """Create demand command handler"""
    
    def __init__(self, 
                 demand_repository: DemandRepository,
                 event_store: EventStore):
        self.demand_repository = demand_repository
        self.event_store = event_store
    
    async def handle(self, command: CreateDemandCommand) -> str:
        # Create demand aggregate
        demand = Demand.create(
            title=command.title,
            description=command.description,
            requirements=command.requirements,
            created_by=command.user_id,
            tenant_id=command.tenant_id
        )
        
        # Save to write store
        await self.demand_repository.save(demand)
        
        # Publish events
        for event in demand.uncommitted_events:
            await self.event_store.append(event)
        
        return demand.id

# Query side
class DemandQuery(BaseModel):
    """Demand query"""
    tenant_id: str
    status: Optional[List[str]] = None
    department: Optional[str] = None
    page: int = 1
    page_size: int = 20

class DemandQueryHandler:
    """Demand query handler"""
    
    def __init__(self, read_store: ReadStore):
        self.read_store = read_store
    
    async def handle(self, query: DemandQuery) -> DemandResponse:
        # Query optimized read store
        return await self.read_store.get_demands(query)
```

#### Event Sourcing Implementation
```python
# backend/shared/events/event_store.py
from typing import List, Optional
import json
from datetime import datetime

class Event(BaseModel):
    """Base event class"""
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    aggregate_id: str
    event_type: str
    event_data: Dict[str, Any]
    tenant_id: str
    user_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    version: int

class EventStore:
    """Event store implementation"""
    
    def __init__(self, db_pool: asyncpg.Pool):
        self.db_pool = db_pool
    
    async def append(self, event: Event) -> None:
        """Append event to store"""
        async with self.db_pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO core.events (
                    event_id, aggregate_id, event_type, event_data,
                    tenant_id, user_id, timestamp, version
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            """, 
            event.event_id, event.aggregate_id, event.event_type,
            json.dumps(event.event_data), event.tenant_id,
            event.user_id, event.timestamp, event.version)
    
    async def get_events(self, 
                        aggregate_id: str, 
                        from_version: int = 0) -> List[Event]:
        """Get events for aggregate"""
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT * FROM core.events 
                WHERE aggregate_id = $1 AND version > $2
                ORDER BY version
            """, aggregate_id, from_version)
            
            return [Event(**dict(row)) for row in rows]

# Event projections for read models
class DemandProjection:
    """Demand projection handler"""
    
    def __init__(self, read_store: ReadStore):
        self.read_store = read_store
    
    async def handle_demand_created(self, event: Event):
        """Handle demand created event"""
        demand_data = event.event_data
        await self.read_store.create_demand_view({
            'id': event.aggregate_id,
            'title': demand_data['title'],
            'status': 'open',
            'created_at': event.timestamp,
            'tenant_id': event.tenant_id
        })
    
    async def handle_demand_updated(self, event: Event):
        """Handle demand updated event"""
        demand_data = event.event_data
        await self.read_store.update_demand_view(
            event.aggregate_id, 
            demand_data
        )
```

### 4. Advanced Caching Strategy

#### Multi-Level Caching Implementation
```python
# backend/shared/cache/cache_manager.py
from typing import Optional, Any, Dict
import pickle
import json
from enum import Enum

class CacheLevel(Enum):
    L1_MEMORY = "l1_memory"
    L2_REDIS = "l2_redis"
    L3_DATABASE = "l3_database"

class CacheManager:
    """Multi-level cache manager"""
    
    def __init__(self,
                 memory_cache: Dict[str, Any],
                 redis_client: Redis,
                 db_pool: asyncpg.Pool):
        self.memory_cache = memory_cache  # LRU cache
        self.redis_client = redis_client
        self.db_pool = db_pool
    
    async def get(self, key: str, 
                  cache_levels: List[CacheLevel] = None) -> Optional[Any]:
        """Get value from cache with fallback"""
        cache_levels = cache_levels or [
            CacheLevel.L1_MEMORY,
            CacheLevel.L2_REDIS,
            CacheLevel.L3_DATABASE
        ]
        
        # Try L1 cache (memory)
        if CacheLevel.L1_MEMORY in cache_levels:
            if key in self.memory_cache:
                return self.memory_cache[key]
        
        # Try L2 cache (Redis)
        if CacheLevel.L2_REDIS in cache_levels:
            redis_value = await self.redis_client.get(key)
            if redis_value:
                value = pickle.loads(redis_value)
                # Backfill L1 cache
                self.memory_cache[key] = value
                return value
        
        return None
    
    async def set(self, key: str, value: Any, 
                  ttl: int = 3600,
                  cache_levels: List[CacheLevel] = None) -> None:
        """Set value in cache"""
        cache_levels = cache_levels or [
            CacheLevel.L1_MEMORY,
            CacheLevel.L2_REDIS
        ]
        
        # Set in L1 cache
        if CacheLevel.L1_MEMORY in cache_levels:
            self.memory_cache[key] = value
        
        # Set in L2 cache
        if CacheLevel.L2_REDIS in cache_levels:
            await self.redis_client.setex(
                key, ttl, pickle.dumps(value)
            )
    
    async def invalidate(self, pattern: str) -> None:
        """Invalidate cache by pattern"""
        # Clear from memory cache
        keys_to_remove = [
            k for k in self.memory_cache.keys() 
            if k.startswith(pattern)
        ]
        for key in keys_to_remove:
            del self.memory_cache[key]
        
        # Clear from Redis
        keys = await self.redis_client.keys(f"{pattern}*")
        if keys:
            await self.redis_client.delete(*keys)

# Cache decorators
def cached(ttl: int = 3600, 
           key_prefix: str = "",
           cache_levels: List[CacheLevel] = None):
    """Cache decorator"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # Generate cache key
            cache_key = f"{key_prefix}:{func.__name__}:{hash(str(args) + str(kwargs))}"
            
            # Try to get from cache
            cached_result = await cache_manager.get(cache_key, cache_levels)
            if cached_result is not None:
                return cached_result
            
            # Execute function
            result = await func(*args, **kwargs)
            
            # Cache result
            await cache_manager.set(cache_key, result, ttl, cache_levels)
            
            return result
        return wrapper
    return decorator
```

### 5. Database Partitioning Strategy

#### PostgreSQL Partitioning
```sql
-- Time-based partitioning for audit logs
CREATE TABLE core.audit_logs_2024_01 PARTITION OF core.audit_logs
FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

CREATE TABLE core.audit_logs_2024_02 PARTITION OF core.audit_logs
FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');

-- Hash partitioning for demands by tenant
CREATE TABLE operate_i.demands_part_0 PARTITION OF operate_i.demands
FOR VALUES WITH (modulus 4, remainder 0);

CREATE TABLE operate_i.demands_part_1 PARTITION OF operate_i.demands
FOR VALUES WITH (modulus 4, remainder 1);

-- Automated partition management
CREATE OR REPLACE FUNCTION create_monthly_partition(
    table_name TEXT,
    start_date DATE
) RETURNS VOID AS $$
DECLARE
    partition_name TEXT;
    end_date DATE;
BEGIN
    partition_name := table_name || '_' || to_char(start_date, 'YYYY_MM');
    end_date := start_date + INTERVAL '1 month';
    
    EXECUTE format('CREATE TABLE %I PARTITION OF %I
                   FOR VALUES FROM (%L) TO (%L)',
                   partition_name, table_name, start_date, end_date);
END;
$$ LANGUAGE plpgsql;

-- Schedule partition creation
SELECT cron.schedule('create-partitions', '0 0 1 * *', 
    'SELECT create_monthly_partition(''core.audit_logs'', date_trunc(''month'', CURRENT_DATE + INTERVAL ''1 month''))');
```

#### MongoDB Sharding Strategy
```javascript
// Enable sharding
sh.enableSharding("operate_external")

// Shard candidates collection by tenant_id
sh.shardCollection("operate_external.candidates", { "tenant_id": 1, "_id": 1 })

// Shard profiles collection by user_id
sh.shardCollection("profile_manager.profiles", { "user_id": 1 })

// Create compound indexes for sharded collections
db.candidates.createIndex({ "tenant_id": 1, "status": 1, "skills.name": 1 })
db.candidates.createIndex({ "tenant_id": 1, "location": "2dsphere" })
db.candidates.createIndex({ "tenant_id": 1, "created_at": -1 })
```

### 6. Change Data Capture (CDC) Implementation

#### Debezium Configuration
```json
{
  "name": "newust-postgres-connector",
  "config": {
    "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
    "database.hostname": "postgres-primary",
    "database.port": "5432",
    "database.user": "debezium",
    "database.password": "debezium",
    "database.dbname": "newust",
    "database.server.name": "newust-postgres",
    "table.include.list": "operate_i.demands,originate.service_orders,core.users",
    "plugin.name": "pgoutput",
    "publication.name": "newust_publication",
    "slot.name": "newust_slot",
    "transforms": "route",
    "transforms.route.type": "org.apache.kafka.connect.transforms.RegexRouter",
    "transforms.route.regex": "([^.]+)\\.([^.]+)\\.([^.]+)",
    "transforms.route.replacement": "$3"
  }
}
```

#### Event Processing Pipeline
```python
# backend/shared/cdc/event_processor.py
from kafka import KafkaConsumer
import json
from typing import Dict, Any

class CDCEventProcessor:
    """Change Data Capture event processor"""
    
    def __init__(self, kafka_brokers: List[str]):
        self.consumer = KafkaConsumer(
            'demands', 'service_orders', 'users',
            bootstrap_servers=kafka_brokers,
            value_deserializer=lambda m: json.loads(m.decode('utf-8'))
        )
        self.handlers = {
            'demands': self.handle_demand_change,
            'service_orders': self.handle_service_order_change,
            'users': self.handle_user_change
        }
    
    async def process_events(self):
        """Process CDC events"""
        for message in self.consumer:
            topic = message.topic
            event_data = message.value
            
            if topic in self.handlers:
                await self.handlers[topic](event_data)
    
    async def handle_demand_change(self, event: Dict[str, Any]):
        """Handle demand change event"""
        operation = event['op']  # c=create, u=update, d=delete
        
        if operation in ['c', 'u']:
            # Update search index
            await self.update_search_index('demands', event['after'])
            
            # Update materialized views
            await self.update_materialized_views('demands', event['after'])
            
            # Trigger matching algorithm
            if operation == 'c':
                await self.trigger_matching(event['after']['demand_id'])
    
    async def update_search_index(self, index: str, data: Dict[str, Any]):
        """Update Elasticsearch index"""
        await elasticsearch_client.index(
            index=index,
            id=data['id'],
            body=data
        )
    
    async def update_materialized_views(self, table: str, data: Dict[str, Any]):
        """Update materialized views"""
        if table == 'demands':
            # Update demand analytics view
            await self.refresh_demand_analytics()
    
    async def trigger_matching(self, demand_id: str):
        """Trigger matching algorithm for new demand"""
        await kafka_producer.send('matching-requests', {
            'demand_id': demand_id,
            'timestamp': datetime.utcnow().isoformat()
        })
```

### 7. Performance Monitoring & Optimization

#### Database Performance Monitoring
```python
# backend/shared/monitoring/db_monitor.py
import asyncio
import time
from typing import Dict, Any
import structlog

logger = structlog.get_logger()

class DatabaseMonitor:
    """Database performance monitor"""
    
    def __init__(self, db_pool: asyncpg.Pool):
        self.db_pool = db_pool
        self.metrics = {}
    
    async def monitor_query_performance(self):
        """Monitor slow queries"""
        while True:
            try:
                async with self.db_pool.acquire() as conn:
                    slow_queries = await conn.fetch("""
                        SELECT query, mean_exec_time, calls, total_exec_time
                        FROM pg_stat_statements 
                        WHERE mean_exec_time > 1000  -- queries taking > 1 second
                        ORDER BY mean_exec_time DESC
                        LIMIT 10
                    """)
                    
                    for query in slow_queries:
                        logger.warning("Slow query detected",
                                     query=query['query'][:100],
                                     mean_time=query['mean_exec_time'],
                                     calls=query['calls'])
                
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error("Error monitoring queries", error=str(e))
                await asyncio.sleep(60)
    
    async def monitor_connection_usage(self):
        """Monitor connection pool usage"""
        while True:
            try:
                pool_stats = {
                    'size': self.db_pool.get_size(),
                    'min_size': self.db_pool.get_min_size(),
                    'max_size': self.db_pool.get_max_size(),
                    'idle_connections': self.db_pool.get_idle_size()
                }
                
                utilization = (pool_stats['size'] - pool_stats['idle_connections']) / pool_stats['max_size']
                
                if utilization > 0.8:
                    logger.warning("High connection pool utilization",
                                 utilization=utilization,
                                 stats=pool_stats)
                
                await asyncio.sleep(30)
                
            except Exception as e:
                logger.error("Error monitoring connections", error=str(e))
                await asyncio.sleep(30)

# Query optimization hints
class QueryOptimizer:
    """Query optimization utilities"""
    
    @staticmethod
    def add_query_hints(query: str, hints: Dict[str, Any]) -> str:
        """Add query optimization hints"""
        hint_comments = []
        
        if 'use_index' in hints:
            hint_comments.append(f"/*+ USE_INDEX({hints['use_index']}) */")
        
        if 'parallel' in hints:
            hint_comments.append(f"/*+ PARALLEL({hints['parallel']}) */")
        
        if 'cache' in hints:
            hint_comments.append(f"/*+ CACHE({hints['cache']}) */")
        
        return " ".join(hint_comments) + " " + query

# Index recommendation engine
class IndexRecommendation:
    """Index recommendation engine"""
    
    def __init__(self, db_pool: asyncpg.Pool):
        self.db_pool = db_pool
    
    async def analyze_missing_indexes(self) -> List[Dict[str, Any]]:
        """Analyze and recommend missing indexes"""
        async with self.db_pool.acquire() as conn:
            missing_indexes = await conn.fetch("""
                SELECT schemaname, tablename, attname, n_distinct, correlation
                FROM pg_stats
                WHERE schemaname NOT IN ('information_schema', 'pg_catalog')
                AND n_distinct > 100
                AND correlation < 0.1
                ORDER BY n_distinct DESC
            """)
            
            recommendations = []
            for idx in missing_indexes:
                recommendations.append({
                    'table': f"{idx['schemaname']}.{idx['tablename']}",
                    'column': idx['attname'],
                    'recommendation': f"CREATE INDEX ON {idx['schemaname']}.{idx['tablename']} ({idx['attname']})",
                    'reason': f"High cardinality ({idx['n_distinct']}) with low correlation ({idx['correlation']})"
                })
            
            return recommendations
```

This optimized architecture provides:

1. **Unified Schema Design** with multi-tenant support
2. **Advanced Connection Pooling** with PgBouncer and driver-level pooling
3. **CQRS Pattern** for command/query separation
4. **Event Sourcing** for audit trails and state reconstruction
5. **Multi-Level Caching** strategy (L1/L2/L3)
6. **Database Partitioning** for performance and maintenance
7. **Change Data Capture** for real-time synchronization
8. **Performance Monitoring** with automated optimization
9. **Index Optimization** with recommendation engine
10. **Scalable Data Pipeline** with stream processing

The architecture ensures high performance, scalability, and maintainability while providing unified data access patterns across all modules.

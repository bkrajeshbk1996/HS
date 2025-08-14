"""
Shared database connections and utilities
"""
import asyncpg
import motor.motor_asyncio
from elasticsearch import AsyncElasticsearch
import redis.asyncio as redis
import aiopg
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from contextlib import asynccontextmanager
import structlog
from typing import Optional, Dict, Any

from .config import settings, DATABASE_URLS

logger = structlog.get_logger()

# Global connection pools
_postgres_pools: Dict[str, Any] = {}
_mongodb_clients: Dict[str, motor.motor_asyncio.AsyncIOMotorClient] = {}
_elasticsearch_clients: Dict[str, AsyncElasticsearch] = {}
_redis_client: Optional[redis.Redis] = None

# SQLAlchemy engines
_sqlalchemy_engines: Dict[str, Any] = {}

async def init_postgres_pool(database_name: str, database_url: str):
    """Initialize PostgreSQL connection pool for a specific database"""
    try:
        pool = await asyncpg.create_pool(
            database_url,
            min_size=5,
            max_size=20,
            command_timeout=60,
            server_settings={
                'jit': 'off',
                'application_name': f'newust_{database_name}'
            }
        )
        _postgres_pools[database_name] = pool
        logger.info("PostgreSQL pool initialized", database=database_name)
        return pool
    except Exception as e:
        logger.error("Failed to initialize PostgreSQL pool", 
                    database=database_name, error=str(e))
        raise

async def init_mongodb_client(database_name: str, connection_url: str):
    """Initialize MongoDB client for a specific database"""
    try:
        client = motor.motor_asyncio.AsyncIOMotorClient(
            connection_url,
            maxPoolSize=50,
            minPoolSize=5,
            maxIdleTimeMS=30000,
            serverSelectionTimeoutMS=5000
        )
        # Test connection
        await client.admin.command('ping')
        _mongodb_clients[database_name] = client
        logger.info("MongoDB client initialized", database=database_name)
        return client
    except Exception as e:
        logger.error("Failed to initialize MongoDB client", 
                    database=database_name, error=str(e))
        raise

async def init_elasticsearch_client(index_name: str, elasticsearch_url: str):
    """Initialize Elasticsearch client for a specific index"""
    try:
        client = AsyncElasticsearch([elasticsearch_url])
        # Test connection
        await client.ping()
        _elasticsearch_clients[index_name] = client
        logger.info("Elasticsearch client initialized", index=index_name)
        return client
    except Exception as e:
        logger.error("Failed to initialize Elasticsearch client", 
                    index=index_name, error=str(e))
        raise

async def init_redis_client():
    """Initialize Redis client"""
    global _redis_client
    try:
        _redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            socket_keepalive=True,
            socket_keepalive_options={},
            health_check_interval=30
        )
        # Test connection
        await _redis_client.ping()
        logger.info("Redis client initialized")
        return _redis_client
    except Exception as e:
        logger.error("Failed to initialize Redis client", error=str(e))
        raise

async def init_sqlalchemy_engine(database_name: str, database_url: str):
    """Initialize SQLAlchemy async engine"""
    try:
        # Convert asyncpg URL to SQLAlchemy format
        if database_url.startswith("postgresql://"):
            database_url = database_url.replace("postgresql://", "postgresql+asyncpg://")
        
        engine = create_async_engine(
            database_url,
            echo=settings.DEBUG,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
            pool_recycle=3600
        )
        _sqlalchemy_engines[database_name] = engine
        logger.info("SQLAlchemy engine initialized", database=database_name)
        return engine
    except Exception as e:
        logger.error("Failed to initialize SQLAlchemy engine", 
                    database=database_name, error=str(e))
        raise

async def init_databases():
    """Initialize all database connections"""
    try:
        # Initialize PostgreSQL pools
        for db_name, db_url in DATABASE_URLS.items():
            if db_url.startswith("postgresql"):
                await init_postgres_pool(db_name, db_url)
                await init_sqlalchemy_engine(db_name, db_url)
        
        # Initialize MongoDB clients
        mongodb_configs = {
            "profile_manager": settings.MONGODB_URL,
            "operate_i_logs": settings.MONGODB_URL,
            "operate_external_logs": settings.MONGODB_URL
        }
        
        for db_name, db_url in mongodb_configs.items():
            await init_mongodb_client(db_name, db_url)
        
        # Initialize Elasticsearch clients
        es_configs = {
            "demands_supply": settings.ELASTICSEARCH_URL,
            "external_candidates": settings.ELASTICSEARCH_URL
        }
        
        for index_name, es_url in es_configs.items():
            await init_elasticsearch_client(index_name, es_url)
        
        # Initialize Redis
        await init_redis_client()
        
        logger.info("All database connections initialized successfully")
        
    except Exception as e:
        logger.error("Failed to initialize databases", error=str(e))
        raise

async def close_databases():
    """Close all database connections"""
    try:
        # Close PostgreSQL pools
        for db_name, pool in _postgres_pools.items():
            await pool.close()
            logger.info("PostgreSQL pool closed", database=db_name)
        
        # Close SQLAlchemy engines
        for db_name, engine in _sqlalchemy_engines.items():
            await engine.dispose()
            logger.info("SQLAlchemy engine disposed", database=db_name)
        
        # Close MongoDB clients
        for db_name, client in _mongodb_clients.items():
            client.close()
            logger.info("MongoDB client closed", database=db_name)
        
        # Close Elasticsearch clients
        for index_name, client in _elasticsearch_clients.items():
            await client.close()
            logger.info("Elasticsearch client closed", index=index_name)
        
        # Close Redis client
        if _redis_client:
            await _redis_client.close()
            logger.info("Redis client closed")
        
        logger.info("All database connections closed successfully")
        
    except Exception as e:
        logger.error("Error closing database connections", error=str(e))

# Dependency functions for FastAPI
async def get_postgres_db(database_name: str = "shared"):
    """Get PostgreSQL connection"""
    pool = _postgres_pools.get(database_name)
    if not pool:
        raise RuntimeError(f"PostgreSQL pool not initialized for {database_name}")
    
    async with pool.acquire() as connection:
        yield connection

async def get_postgres_session(database_name: str = "shared"):
    """Get SQLAlchemy async session"""
    engine = _sqlalchemy_engines.get(database_name)
    if not engine:
        raise RuntimeError(f"SQLAlchemy engine not initialized for {database_name}")
    
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

async def get_mongodb_db(database_name: str, collection_name: str = None):
    """Get MongoDB database/collection"""
    client = _mongodb_clients.get(database_name)
    if not client:
        raise RuntimeError(f"MongoDB client not initialized for {database_name}")
    
    database = client[database_name]
    if collection_name:
        return database[collection_name]
    return database

async def get_elasticsearch_client(index_name: str):
    """Get Elasticsearch client"""
    client = _elasticsearch_clients.get(index_name)
    if not client:
        raise RuntimeError(f"Elasticsearch client not initialized for {index_name}")
    return client

async def get_redis_client():
    """Get Redis client"""
    if not _redis_client:
        raise RuntimeError("Redis client not initialized")
    return _redis_client

# Utility functions
@asynccontextmanager
async def transaction(database_name: str = "shared"):
    """Database transaction context manager"""
    pool = _postgres_pools.get(database_name)
    if not pool:
        raise RuntimeError(f"PostgreSQL pool not initialized for {database_name}")
    
    async with pool.acquire() as connection:
        async with connection.transaction():
            yield connection

async def execute_query(query: str, params: tuple = None, database_name: str = "shared"):
    """Execute a query and return results"""
    pool = _postgres_pools.get(database_name)
    if not pool:
        raise RuntimeError(f"PostgreSQL pool not initialized for {database_name}")
    
    async with pool.acquire() as connection:
        if params:
            return await connection.fetch(query, *params)
        else:
            return await connection.fetch(query)

async def execute_command(command: str, params: tuple = None, database_name: str = "shared"):
    """Execute a command (INSERT, UPDATE, DELETE)"""
    pool = _postgres_pools.get(database_name)
    if not pool:
        raise RuntimeError(f"PostgreSQL pool not initialized for {database_name}")
    
    async with pool.acquire() as connection:
        if params:
            return await connection.execute(command, *params)
        else:
            return await connection.execute(command)

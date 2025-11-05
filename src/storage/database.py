"""Database setup and schema management."""

import aiosqlite
from pathlib import Path
from typing import Optional
from config.settings import get_settings


# Database schema SQL
SCHEMA_SQL = """
-- Prompts table
CREATE TABLE IF NOT EXISTS prompts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    project_idea TEXT NOT NULL,
    project_type VARCHAR(50) NOT NULL,
    tech_stack TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    quality_score REAL DEFAULT 0.0,
    metadata TEXT
);

-- Tags table
CREATE TABLE IF NOT EXISTS tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(50) UNIQUE NOT NULL
);

-- Prompt tags junction table
CREATE TABLE IF NOT EXISTS prompt_tags (
    prompt_id INTEGER NOT NULL,
    tag_id INTEGER NOT NULL,
    FOREIGN KEY (prompt_id) REFERENCES prompts(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (prompt_id, tag_id)
);

-- User preferences table
CREATE TABLE IF NOT EXISTS user_preferences (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Usage events table
CREATE TABLE IF NOT EXISTS usage_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    data TEXT
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_prompts_created_at ON prompts(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_prompts_project_type ON prompts(project_type);
CREATE INDEX IF NOT EXISTS idx_prompts_quality_score ON prompts(quality_score DESC);
CREATE INDEX IF NOT EXISTS idx_usage_events_timestamp ON usage_events(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_usage_events_type ON usage_events(event_type);
CREATE INDEX IF NOT EXISTS idx_tags_name ON tags(name);

-- Full-text search virtual table
CREATE VIRTUAL TABLE IF NOT EXISTS prompts_fts USING fts5(
    content,
    project_idea,
    content='prompts',
    content_rowid='id'
);

-- Triggers to keep FTS table in sync
CREATE TRIGGER IF NOT EXISTS prompts_fts_insert AFTER INSERT ON prompts BEGIN
    INSERT INTO prompts_fts(rowid, content, project_idea)
    VALUES (new.id, new.content, new.project_idea);
END;

CREATE TRIGGER IF NOT EXISTS prompts_fts_delete AFTER DELETE ON prompts BEGIN
    DELETE FROM prompts_fts WHERE rowid = old.id;
END;

CREATE TRIGGER IF NOT EXISTS prompts_fts_update AFTER UPDATE ON prompts BEGIN
    DELETE FROM prompts_fts WHERE rowid = old.id;
    INSERT INTO prompts_fts(rowid, content, project_idea)
    VALUES (new.id, new.content, new.project_idea);
END;
"""


class Database:
    """Database manager for SQLite operations.
    
    Handles database initialization, connection management, and schema setup.
    """
    
    def __init__(self, db_path: Optional[Path] = None) -> None:
        """Initialize database manager.
        
        Args:
            db_path: Path to database file. If None, uses settings default.
        """
        settings = get_settings()
        self.db_path = db_path or settings.database_path
        self._connection: Optional[aiosqlite.Connection] = None
    
    async def initialize(self) -> None:
        """Initialize database and create schema if needed."""
        # Ensure parent directory exists
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Connect and create schema
        async with aiosqlite.connect(self.db_path) as db:
            # Enable foreign keys
            await db.execute("PRAGMA foreign_keys = ON")
            
            # Execute schema
            await db.executescript(SCHEMA_SQL)
            await db.commit()
    
    async def connect(self) -> aiosqlite.Connection:
        """Get or create database connection.
        
        Returns:
            Database connection
        """
        if self._connection is None:
            self._connection = await aiosqlite.connect(self.db_path)
            self._connection.row_factory = aiosqlite.Row
            await self._connection.execute("PRAGMA foreign_keys = ON")
        return self._connection
    
    async def close(self) -> None:
        """Close database connection."""
        if self._connection:
            await self._connection.close()
            self._connection = None
    
    async def execute(self, sql: str, parameters: tuple = ()) -> aiosqlite.Cursor:
        """Execute SQL statement.
        
        Args:
            sql: SQL statement
            parameters: Query parameters
            
        Returns:
            Cursor object
        """
        conn = await self.connect()
        return await conn.execute(sql, parameters)
    
    async def executemany(self, sql: str, parameters: list) -> aiosqlite.Cursor:
        """Execute SQL statement with multiple parameter sets.
        
        Args:
            sql: SQL statement
            parameters: List of parameter tuples
            
        Returns:
            Cursor object
        """
        conn = await self.connect()
        return await conn.executemany(sql, parameters)
    
    async def commit(self) -> None:
        """Commit current transaction."""
        if self._connection:
            await self._connection.commit()
    
    async def rollback(self) -> None:
        """Rollback current transaction."""
        if self._connection:
            await self._connection.rollback()
    
    async def vacuum(self) -> None:
        """Optimize database by running VACUUM."""
        conn = await self.connect()
        await conn.execute("VACUUM")
    
    async def get_table_info(self, table_name: str) -> list:
        """Get table schema information.
        
        Args:
            table_name: Name of table
            
        Returns:
            List of column information
        """
        cursor = await self.execute(f"PRAGMA table_info({table_name})")
        return await cursor.fetchall()
    
    async def get_stats(self) -> dict:
        """Get database statistics.
        
        Returns:
            Dictionary with database stats
        """
        stats = {}
        
        # Count prompts
        cursor = await self.execute("SELECT COUNT(*) FROM prompts")
        row = await cursor.fetchone()
        stats['total_prompts'] = row[0] if row else 0
        
        # Count tags
        cursor = await self.execute("SELECT COUNT(*) FROM tags")
        row = await cursor.fetchone()
        stats['total_tags'] = row[0] if row else 0
        
        # Count events
        cursor = await self.execute("SELECT COUNT(*) FROM usage_events")
        row = await cursor.fetchone()
        stats['total_events'] = row[0] if row else 0
        
        # Database size
        stats['db_size_bytes'] = self.db_path.stat().st_size if self.db_path.exists() else 0
        
        return stats


# Global database instance
_db_instance: Optional[Database] = None


async def get_database() -> Database:
    """Get or create global database instance.
    
    Returns:
        Database instance
    """
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
        await _db_instance.initialize()
    return _db_instance


async def close_database() -> None:
    """Close global database instance."""
    global _db_instance
    if _db_instance:
        await _db_instance.close()
        _db_instance = None

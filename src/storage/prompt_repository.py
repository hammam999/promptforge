"""Prompt repository for storing and retrieving prompts."""

import json
from datetime import datetime
from typing import List, Optional
from models.prompt import PromptRecord
from storage.database import get_database


class PromptRepository:
    """Repository for managing prompt records in the database.
    
    Provides CRUD operations and search functionality for prompts.
    """
    
    async def save(self, prompt: PromptRecord) -> int:
        """Save a prompt record to the database.
        
        Args:
            prompt: Prompt record to save
            
        Returns:
            ID of saved prompt
        """
        db = await get_database()
        
        # Insert prompt
        cursor = await db.execute(
            """
            INSERT INTO prompts (content, project_idea, project_type, tech_stack, 
                               created_at, quality_score, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                prompt.content,
                prompt.project_idea,
                prompt.project_type,
                prompt.tech_stack,
                prompt.created_at.isoformat(),
                prompt.quality_score,
                json.dumps(prompt.metadata)
            )
        )
        
        prompt_id = cursor.lastrowid
        
        # Save tags
        if prompt.tags:
            await self._save_tags(prompt_id, prompt.tags)
        
        await db.commit()
        return prompt_id
    
    async def _save_tags(self, prompt_id: int, tags: List[str]) -> None:
        """Save tags for a prompt.
        
        Args:
            prompt_id: Prompt ID
            tags: List of tag names
        """
        db = await get_database()
        
        for tag in tags:
            # Insert tag if not exists
            await db.execute(
                "INSERT OR IGNORE INTO tags (name) VALUES (?)",
                (tag,)
            )
            
            # Get tag ID
            cursor = await db.execute(
                "SELECT id FROM tags WHERE name = ?",
                (tag,)
            )
            row = await cursor.fetchone()
            tag_id = row[0]
            
            # Link tag to prompt
            await db.execute(
                "INSERT OR IGNORE INTO prompt_tags (prompt_id, tag_id) VALUES (?, ?)",
                (prompt_id, tag_id)
            )
    
    async def get(self, prompt_id: int) -> Optional[PromptRecord]:
        """Get a prompt by ID.
        
        Args:
            prompt_id: Prompt ID
            
        Returns:
            Prompt record or None if not found
        """
        db = await get_database()
        
        cursor = await db.execute(
            """
            SELECT id, content, project_idea, project_type, tech_stack,
                   created_at, quality_score, metadata
            FROM prompts
            WHERE id = ?
            """,
            (prompt_id,)
        )
        
        row = await cursor.fetchone()
        if not row:
            return None
        
        # Get tags
        tags = await self._get_tags(prompt_id)
        
        return self._row_to_prompt(row, tags)
    
    async def _get_tags(self, prompt_id: int) -> List[str]:
        """Get tags for a prompt.
        
        Args:
            prompt_id: Prompt ID
            
        Returns:
            List of tag names
        """
        db = await get_database()
        
        cursor = await db.execute(
            """
            SELECT t.name
            FROM tags t
            JOIN prompt_tags pt ON t.id = pt.tag_id
            WHERE pt.prompt_id = ?
            """,
            (prompt_id,)
        )
        
        rows = await cursor.fetchall()
        return [row[0] for row in rows]
    
    async def get_all(self, limit: int = 100, offset: int = 0) -> List[PromptRecord]:
        """Get all prompts with pagination.
        
        Args:
            limit: Maximum number of prompts to return
            offset: Number of prompts to skip
            
        Returns:
            List of prompt records
        """
        db = await get_database()
        
        cursor = await db.execute(
            """
            SELECT id, content, project_idea, project_type, tech_stack,
                   created_at, quality_score, metadata
            FROM prompts
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset)
        )
        
        rows = await cursor.fetchall()
        prompts = []
        
        for row in rows:
            tags = await self._get_tags(row[0])
            prompts.append(self._row_to_prompt(row, tags))
        
        return prompts
    
    async def search(self, query: str, limit: int = 50) -> List[PromptRecord]:
        """Search prompts using full-text search.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching prompt records
        """
        db = await get_database()
        
        cursor = await db.execute(
            """
            SELECT p.id, p.content, p.project_idea, p.project_type, p.tech_stack,
                   p.created_at, p.quality_score, p.metadata
            FROM prompts p
            JOIN prompts_fts fts ON p.id = fts.rowid
            WHERE prompts_fts MATCH ?
            ORDER BY rank
            LIMIT ?
            """,
            (query, limit)
        )
        
        rows = await cursor.fetchall()
        prompts = []
        
        for row in rows:
            tags = await self._get_tags(row[0])
            prompts.append(self._row_to_prompt(row, tags))
        
        return prompts
    
    async def filter_by_type(self, project_type: str, limit: int = 100) -> List[PromptRecord]:
        """Filter prompts by project type.
        
        Args:
            project_type: Project type to filter by
            limit: Maximum number of results
            
        Returns:
            List of matching prompt records
        """
        db = await get_database()
        
        cursor = await db.execute(
            """
            SELECT id, content, project_idea, project_type, tech_stack,
                   created_at, quality_score, metadata
            FROM prompts
            WHERE project_type = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (project_type, limit)
        )
        
        rows = await cursor.fetchall()
        prompts = []
        
        for row in rows:
            tags = await self._get_tags(row[0])
            prompts.append(self._row_to_prompt(row, tags))
        
        return prompts
    
    async def filter_by_tag(self, tag: str, limit: int = 100) -> List[PromptRecord]:
        """Filter prompts by tag.
        
        Args:
            tag: Tag name to filter by
            limit: Maximum number of results
            
        Returns:
            List of matching prompt records
        """
        db = await get_database()
        
        cursor = await db.execute(
            """
            SELECT p.id, p.content, p.project_idea, p.project_type, p.tech_stack,
                   p.created_at, p.quality_score, p.metadata
            FROM prompts p
            JOIN prompt_tags pt ON p.id = pt.prompt_id
            JOIN tags t ON pt.tag_id = t.id
            WHERE t.name = ?
            ORDER BY p.created_at DESC
            LIMIT ?
            """,
            (tag, limit)
        )
        
        rows = await cursor.fetchall()
        prompts = []
        
        for row in rows:
            tags = await self._get_tags(row[0])
            prompts.append(self._row_to_prompt(row, tags))
        
        return prompts
    
    async def get_top_quality(self, limit: int = 10) -> List[PromptRecord]:
        """Get prompts with highest quality scores.
        
        Args:
            limit: Maximum number of results
            
        Returns:
            List of top quality prompt records
        """
        db = await get_database()
        
        cursor = await db.execute(
            """
            SELECT id, content, project_idea, project_type, tech_stack,
                   created_at, quality_score, metadata
            FROM prompts
            WHERE quality_score > 0
            ORDER BY quality_score DESC, created_at DESC
            LIMIT ?
            """,
            (limit,)
        )
        
        rows = await cursor.fetchall()
        prompts = []
        
        for row in rows:
            tags = await self._get_tags(row[0])
            prompts.append(self._row_to_prompt(row, tags))
        
        return prompts
    
    async def update(self, prompt: PromptRecord) -> bool:
        """Update an existing prompt.
        
        Args:
            prompt: Prompt record with updated data
            
        Returns:
            True if updated, False if not found
        """
        if prompt.id is None:
            return False
        
        db = await get_database()
        
        cursor = await db.execute(
            """
            UPDATE prompts
            SET content = ?, project_idea = ?, project_type = ?, tech_stack = ?,
                quality_score = ?, metadata = ?
            WHERE id = ?
            """,
            (
                prompt.content,
                prompt.project_idea,
                prompt.project_type,
                prompt.tech_stack,
                prompt.quality_score,
                json.dumps(prompt.metadata),
                prompt.id
            )
        )
        
        if cursor.rowcount == 0:
            return False
        
        # Update tags
        await db.execute("DELETE FROM prompt_tags WHERE prompt_id = ?", (prompt.id,))
        if prompt.tags:
            await self._save_tags(prompt.id, prompt.tags)
        
        await db.commit()
        return True
    
    async def delete(self, prompt_id: int) -> bool:
        """Delete a prompt.
        
        Args:
            prompt_id: Prompt ID to delete
            
        Returns:
            True if deleted, False if not found
        """
        db = await get_database()
        
        cursor = await db.execute(
            "DELETE FROM prompts WHERE id = ?",
            (prompt_id,)
        )
        
        await db.commit()
        return cursor.rowcount > 0
    
    async def clear_all(self) -> int:
        """Delete all prompts.
        
        Returns:
            Number of prompts deleted
        """
        db = await get_database()
        
        cursor = await db.execute("DELETE FROM prompts")
        await db.commit()
        
        return cursor.rowcount
    
    async def count(self) -> int:
        """Get total number of prompts.
        
        Returns:
            Total prompt count
        """
        db = await get_database()
        
        cursor = await db.execute("SELECT COUNT(*) FROM prompts")
        row = await cursor.fetchone()
        
        return row[0] if row else 0
    
    async def get_all_tags(self) -> List[str]:
        """Get all unique tags.
        
        Returns:
            List of all tag names
        """
        db = await get_database()
        
        cursor = await db.execute("SELECT name FROM tags ORDER BY name")
        rows = await cursor.fetchall()
        
        return [row[0] for row in rows]
    
    def _row_to_prompt(self, row: tuple, tags: List[str]) -> PromptRecord:
        """Convert database row to PromptRecord.
        
        Args:
            row: Database row
            tags: List of tags
            
        Returns:
            PromptRecord instance
        """
        return PromptRecord(
            id=row[0],
            content=row[1],
            project_idea=row[2],
            project_type=row[3],
            tech_stack=row[4] or "",
            created_at=datetime.fromisoformat(row[5]),
            quality_score=row[6],
            metadata=json.loads(row[7]) if row[7] else {},
            tags=tags
        )

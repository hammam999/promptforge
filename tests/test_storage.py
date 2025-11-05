"""Tests for storage layer."""

import pytest
import pytest_asyncio
from pathlib import Path
from datetime import datetime
import tempfile
import shutil

# Import storage components
import sys
sys.path.insert(0, 'src')

from storage.database import Database
from storage.prompt_repository import PromptRepository
from storage.context_cache import ContextCache
from storage.preference_manager import PreferenceManager
from models.prompt import PromptRecord
from models.preferences import UserPreferences, UsageEvent


@pytest.fixture
def temp_dir():
    """Create temporary directory for tests."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path)


@pytest_asyncio.fixture
async def test_db(temp_dir):
    """Create test database."""
    db = Database(temp_dir / "test.db")
    await db.initialize()
    yield db
    await db.close()


class TestDatabase:
    """Tests for Database class."""
    
    @pytest.mark.asyncio
    async def test_initialize_database(self, temp_dir):
        """Test database initialization."""
        db = Database(temp_dir / "test.db")
        await db.initialize()
        
        # Check database file exists
        assert db.db_path.exists()
        
        # Check tables exist
        tables = await db.execute("SELECT name FROM sqlite_master WHERE type='table'")
        table_names = [row[0] for row in await tables.fetchall()]
        
        assert 'prompts' in table_names
        assert 'tags' in table_names
        assert 'prompt_tags' in table_names
        assert 'user_preferences' in table_names
        assert 'usage_events' in table_names
        
        await db.close()
    
    @pytest.mark.asyncio
    async def test_get_stats(self, test_db):
        """Test getting database statistics."""
        stats = await test_db.get_stats()
        
        assert 'total_prompts' in stats
        assert 'total_tags' in stats
        assert 'total_events' in stats
        assert 'db_size_bytes' in stats
        assert stats['total_prompts'] == 0  # Empty database


class TestPromptRepository:
    """Tests for PromptRepository class."""
    
    @pytest.mark.asyncio
    async def test_save_and_get_prompt(self, test_db):
        """Test saving and retrieving a prompt."""
        repo = PromptRepository()
        
        # Create test prompt
        prompt = PromptRecord(
            content="# Test Prompt\n\nThis is a test prompt with enough content to pass validation.",
            project_idea="Build a test application for testing purposes",
            project_type="web_application",
            tech_stack='{"language": "Python"}',
            tags=["test", "python"],
            quality_score=0.85
        )
        
        # Save prompt
        prompt_id = await repo.save(prompt)
        assert prompt_id > 0
        
        # Retrieve prompt
        retrieved = await repo.get(prompt_id)
        assert retrieved is not None
        assert retrieved.content == prompt.content
        assert retrieved.project_idea == prompt.project_idea
        assert len(retrieved.tags) == 2
        assert "test" in retrieved.tags
    
    @pytest.mark.asyncio
    async def test_get_all_prompts(self, test_db):
        """Test getting all prompts."""
        repo = PromptRepository()
        
        # Save multiple prompts
        for i in range(3):
            prompt = PromptRecord(
                content=f"# Prompt {i}\n\nThis is test prompt number {i} with enough content.",
                project_idea=f"Test idea {i}",
                project_type="web_application",
                tags=[f"tag{i}"]
            )
            await repo.save(prompt)
        
        # Get all prompts
        prompts = await repo.get_all(limit=10)
        assert len(prompts) == 3
    
    @pytest.mark.asyncio
    async def test_filter_by_type(self, test_db):
        """Test filtering prompts by project type."""
        repo = PromptRepository()
        
        # Save prompts with different types
        for ptype in ["web_application", "mobile_application", "web_application"]:
            prompt = PromptRecord(
                content="# Test\n\nTest content with enough characters to pass validation.",
                project_idea="Test idea",
                project_type=ptype
            )
            await repo.save(prompt)
        
        # Filter by type
        web_prompts = await repo.filter_by_type("web_application")
        assert len(web_prompts) == 2
    
    @pytest.mark.asyncio
    async def test_delete_prompt(self, test_db):
        """Test deleting a prompt."""
        repo = PromptRepository()
        
        # Save prompt
        prompt = PromptRecord(
            content="# Test\n\nTest content with enough characters to pass validation.",
            project_idea="Test idea",
            project_type="web_application"
        )
        prompt_id = await repo.save(prompt)
        
        # Delete prompt
        deleted = await repo.delete(prompt_id)
        assert deleted is True
        
        # Verify deletion
        retrieved = await repo.get(prompt_id)
        assert retrieved is None


class TestContextCache:
    """Tests for ContextCache class."""
    
    def test_set_and_get_cache(self, temp_dir):
        """Test setting and getting cache."""
        cache = ContextCache(temp_dir / "cache", ttl=3600)
        
        # Set cache
        cache.set("test_key", {"data": "test_value"})
        
        # Get cache
        value = cache.get("test_key")
        assert value is not None
        assert value["data"] == "test_value"
    
    def test_cache_expiration(self, temp_dir):
        """Test cache expiration."""
        cache = ContextCache(temp_dir / "cache", ttl=1)
        
        # Set cache with 1 second TTL
        cache.set("test_key", "test_value", ttl=1)
        
        # Should exist immediately
        assert cache.exists("test_key")
        
        # Wait for expiration
        import time
        time.sleep(2)
        
        # Should be expired
        assert cache.get("test_key") is None
    
    def test_invalidate_cache(self, temp_dir):
        """Test cache invalidation."""
        cache = ContextCache(temp_dir / "cache")
        
        # Set cache
        cache.set("test_key", "test_value")
        assert cache.exists("test_key")
        
        # Invalidate
        invalidated = cache.invalidate("test_key")
        assert invalidated is True
        assert not cache.exists("test_key")
    
    def test_clear_cache(self, temp_dir):
        """Test clearing all cache."""
        cache = ContextCache(temp_dir / "cache")
        
        # Set multiple cache entries
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3")
        
        # Clear all
        count = cache.clear()
        assert count == 3
        
        # Verify all cleared
        assert cache.get("key1") is None
        assert cache.get("key2") is None
        assert cache.get("key3") is None


class TestPreferenceManager:
    """Tests for PreferenceManager class."""
    
    @pytest.mark.asyncio
    async def test_get_default_preferences(self, test_db):
        """Test getting default preferences."""
        manager = PreferenceManager()
        
        prefs = await manager.get_preferences()
        assert isinstance(prefs, UserPreferences)
        assert prefs.architecture_style == "layered"
        assert prefs.theme == "dark"
    
    @pytest.mark.asyncio
    async def test_update_preference(self, test_db):
        """Test updating a preference."""
        manager = PreferenceManager()
        
        # Update preference
        await manager.update_preference("theme", "light")
        
        # Get preferences
        prefs = await manager.get_preferences()
        assert prefs.theme == "light"
    
    @pytest.mark.asyncio
    async def test_track_usage(self, test_db):
        """Test tracking usage events."""
        manager = PreferenceManager()
        
        # Track event
        event = UsageEvent(
            event_type="prompt_generated",
            data={"project_type": "web_app", "language": "Python"}
        )
        await manager.track_usage(event)
        
        # Get recent events
        events = await manager.get_recent_events(limit=10)
        assert len(events) == 1
        assert events[0].event_type == "prompt_generated"
    
    @pytest.mark.asyncio
    async def test_analyze_patterns(self, test_db):
        """Test analyzing usage patterns."""
        manager = PreferenceManager()
        
        # Track multiple events
        for i in range(5):
            event = UsageEvent(
                event_type="prompt_generated",
                data={
                    "project_type": "web_application",
                    "language": "Python",
                    "prompt_length": 1500
                }
            )
            await manager.track_usage(event)
        
        # Analyze patterns
        patterns = await manager.analyze_patterns()
        assert patterns.most_used_languages[0][0] == "Python"
        assert patterns.most_used_languages[0][1] == 5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

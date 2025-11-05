"""Preference manager for user preferences and learning."""

import json
from datetime import datetime
from typing import Any, Optional, List, Tuple
from models.preferences import (
    UserPreferences,
    UsageEvent,
    UsagePatterns,
    PreferenceSuggestion
)
from storage.database import get_database


class PreferenceManager:
    """Manager for user preferences and usage tracking.
    
    Handles storing/retrieving preferences and analyzing usage patterns.
    """
    
    async def get_preferences(self) -> UserPreferences:
        """Get user preferences.
        
        Returns:
            UserPreferences instance with current settings
        """
        db = await get_database()
        
        # Get all preferences
        cursor = await db.execute("SELECT key, value FROM user_preferences")
        rows = await cursor.fetchall()
        
        # Build preferences dict
        prefs_dict = {}
        for row in rows:
            key, value = row[0], row[1]
            try:
                prefs_dict[key] = json.loads(value)
            except json.JSONDecodeError:
                prefs_dict[key] = value
        
        # Create UserPreferences with defaults for missing keys
        return UserPreferences(**prefs_dict)
    
    async def update_preference(self, key: str, value: Any) -> None:
        """Update a specific preference.
        
        Args:
            key: Preference key
            value: Preference value (will be JSON serialized)
        """
        db = await get_database()
        
        # Serialize value
        if isinstance(value, (list, dict)):
            value_str = json.dumps(value)
        else:
            value_str = json.dumps(value)
        
        # Insert or update
        await db.execute(
            """
            INSERT INTO user_preferences (key, value, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET
                value = excluded.value,
                updated_at = excluded.updated_at
            """,
            (key, value_str, datetime.now().isoformat())
        )
        
        await db.commit()
    
    async def save_preferences(self, preferences: UserPreferences) -> None:
        """Save complete user preferences.
        
        Args:
            preferences: UserPreferences instance to save
        """
        prefs_dict = preferences.model_dump()
        
        for key, value in prefs_dict.items():
            await self.update_preference(key, value)
    
    async def track_usage(self, event: UsageEvent) -> None:
        """Track a usage event.
        
        Args:
            event: UsageEvent to track
        """
        db = await get_database()
        
        await db.execute(
            """
            INSERT INTO usage_events (event_type, timestamp, data)
            VALUES (?, ?, ?)
            """,
            (
                event.event_type,
                event.timestamp.isoformat(),
                json.dumps(event.data)
            )
        )
        
        await db.commit()
    
    async def get_recent_events(
        self,
        event_type: Optional[str] = None,
        limit: int = 100
    ) -> List[UsageEvent]:
        """Get recent usage events.
        
        Args:
            event_type: Filter by event type (optional)
            limit: Maximum number of events to return
            
        Returns:
            List of UsageEvent instances
        """
        db = await get_database()
        
        if event_type:
            cursor = await db.execute(
                """
                SELECT event_type, timestamp, data
                FROM usage_events
                WHERE event_type = ?
                ORDER BY timestamp DESC
                LIMIT ?
                """,
                (event_type, limit)
            )
        else:
            cursor = await db.execute(
                """
                SELECT event_type, timestamp, data
                FROM usage_events
                ORDER BY timestamp DESC
                LIMIT ?
                """,
                (limit,)
            )
        
        rows = await cursor.fetchall()
        events = []
        
        for row in rows:
            events.append(UsageEvent(
                event_type=row[0],
                timestamp=datetime.fromisoformat(row[1]),
                data=json.loads(row[2]) if row[2] else {}
            ))
        
        return events
    
    async def analyze_patterns(self) -> UsagePatterns:
        """Analyze usage patterns from tracked events.
        
        Returns:
            UsagePatterns with analyzed data
        """
        db = await get_database()
        
        # Get most used languages
        cursor = await db.execute(
            """
            SELECT json_extract(data, '$.language') as lang, COUNT(*) as count
            FROM usage_events
            WHERE event_type = 'prompt_generated'
              AND json_extract(data, '$.language') IS NOT NULL
            GROUP BY lang
            ORDER BY count DESC
            LIMIT 10
            """
        )
        rows = await cursor.fetchall()
        most_used_languages = [(row[0], row[1]) for row in rows if row[0]]
        
        # Get most used project types
        cursor = await db.execute(
            """
            SELECT json_extract(data, '$.project_type') as type, COUNT(*) as count
            FROM usage_events
            WHERE event_type = 'prompt_generated'
              AND json_extract(data, '$.project_type') IS NOT NULL
            GROUP BY type
            ORDER BY count DESC
            LIMIT 10
            """
        )
        rows = await cursor.fetchall()
        most_used_project_types = [(row[0], row[1]) for row in rows if row[0]]
        
        # Calculate average prompt length
        cursor = await db.execute(
            """
            SELECT AVG(CAST(json_extract(data, '$.prompt_length') AS INTEGER))
            FROM usage_events
            WHERE event_type = 'prompt_generated'
              AND json_extract(data, '$.prompt_length') IS NOT NULL
            """
        )
        row = await cursor.fetchone()
        average_prompt_length = int(row[0]) if row and row[0] else 0
        
        # Calculate generation frequency (prompts per day)
        cursor = await db.execute(
            """
            SELECT 
                COUNT(*) as total,
                (julianday('now') - julianday(MIN(timestamp))) as days
            FROM usage_events
            WHERE event_type = 'prompt_generated'
            """
        )
        row = await cursor.fetchone()
        if row and row[0] and row[1] and row[1] > 0:
            generation_frequency = row[0] / row[1]
        else:
            generation_frequency = 0.0
        
        return UsagePatterns(
            most_used_languages=most_used_languages,
            most_used_project_types=most_used_project_types,
            average_prompt_length=average_prompt_length,
            generation_frequency=generation_frequency
        )
    
    async def suggest_preferences(self) -> List[PreferenceSuggestion]:
        """Generate preference suggestions based on usage patterns.
        
        Returns:
            List of PreferenceSuggestion instances
        """
        patterns = await self.analyze_patterns()
        current_prefs = await self.get_preferences()
        suggestions = []
        
        # Suggest preferred languages based on usage
        if patterns.most_used_languages:
            top_languages = [lang for lang, _ in patterns.most_used_languages[:3]]
            if set(top_languages) != set(current_prefs.preferred_languages):
                total_usage = sum(count for _, count in patterns.most_used_languages)
                top_usage = sum(count for _, count in patterns.most_used_languages[:3])
                confidence = top_usage / total_usage if total_usage > 0 else 0.0
                
                suggestions.append(PreferenceSuggestion(
                    key="preferred_languages",
                    suggested_value=top_languages,
                    reason=f"You've used {top_languages[0]} in {patterns.most_used_languages[0][1]} recent projects",
                    confidence=min(confidence, 0.95)
                ))
        
        # Suggest preferred project types
        if patterns.most_used_project_types:
            top_type = patterns.most_used_project_types[0][0]
            total_usage = sum(count for _, count in patterns.most_used_project_types)
            top_usage = patterns.most_used_project_types[0][1]
            
            if top_usage / total_usage > 0.5:  # More than 50% usage
                suggestions.append(PreferenceSuggestion(
                    key="default_project_type",
                    suggested_value=top_type,
                    reason=f"You create {top_type} projects {int(top_usage/total_usage*100)}% of the time",
                    confidence=top_usage / total_usage
                ))
        
        # Suggest prompt style based on average length
        if patterns.average_prompt_length > 0:
            if patterns.average_prompt_length > 2000 and current_prefs.prompt_style != "detailed":
                suggestions.append(PreferenceSuggestion(
                    key="prompt_style",
                    suggested_value="detailed",
                    reason=f"Your prompts average {patterns.average_prompt_length} characters, suggesting you prefer detailed prompts",
                    confidence=0.75
                ))
            elif patterns.average_prompt_length < 1000 and current_prefs.prompt_style != "concise":
                suggestions.append(PreferenceSuggestion(
                    key="prompt_style",
                    suggested_value="concise",
                    reason=f"Your prompts average {patterns.average_prompt_length} characters, suggesting you prefer concise prompts",
                    confidence=0.75
                ))
        
        return suggestions
    
    async def clear_events(self, older_than_days: Optional[int] = None) -> int:
        """Clear usage events.
        
        Args:
            older_than_days: Only clear events older than this many days.
                           If None, clears all events.
        
        Returns:
            Number of events deleted
        """
        db = await get_database()
        
        if older_than_days:
            cursor = await db.execute(
                """
                DELETE FROM usage_events
                WHERE julianday('now') - julianday(timestamp) > ?
                """,
                (older_than_days,)
            )
        else:
            cursor = await db.execute("DELETE FROM usage_events")
        
        await db.commit()
        return cursor.rowcount


# Global preference manager instance
_manager_instance: Optional[PreferenceManager] = None


def get_preference_manager() -> PreferenceManager:
    """Get or create global preference manager instance.
    
    Returns:
        PreferenceManager instance
    """
    global _manager_instance
    if _manager_instance is None:
        _manager_instance = PreferenceManager()
    return _manager_instance

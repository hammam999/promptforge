"""Context cache for storing frequently used contexts."""

import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from typing import Any, Optional, Dict
from config.settings import get_settings


class ContextCache:
    """Cache manager for storing frequently used contexts.
    
    Provides file-based caching with TTL (time-to-live) support.
    """
    
    def __init__(self, cache_dir: Optional[Path] = None, ttl: Optional[int] = None) -> None:
        """Initialize context cache.
        
        Args:
            cache_dir: Directory for cache files. If None, uses settings default.
            ttl: Time-to-live in seconds. If None, uses settings default.
        """
        settings = get_settings()
        self.cache_dir = cache_dir or settings.cache_dir
        self.ttl = ttl or settings.cache_ttl
        
        # Ensure cache directory exists
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_cache_key(self, key: str) -> str:
        """Generate cache file key from string key.
        
        Args:
            key: Original cache key
            
        Returns:
            Hashed cache key suitable for filename
        """
        return hashlib.sha256(key.encode()).hexdigest()
    
    def _get_cache_path(self, key: str) -> Path:
        """Get cache file path for a key.
        
        Args:
            key: Cache key
            
        Returns:
            Path to cache file
        """
        cache_key = self._get_cache_key(key)
        return self.cache_dir / f"{cache_key}.json"
    
    def get(self, key: str) -> Optional[Any]:
        """Get cached value.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found or expired
        """
        cache_path = self._get_cache_path(key)
        
        if not cache_path.exists():
            return None
        
        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            
            # Check expiration
            expires_at = datetime.fromisoformat(cache_data['expires_at'])
            if datetime.now() > expires_at:
                # Cache expired, delete it
                cache_path.unlink()
                return None
            
            return cache_data['value']
        
        except (json.JSONDecodeError, KeyError, ValueError):
            # Invalid cache file, delete it
            cache_path.unlink()
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set cached value.
        
        Args:
            key: Cache key
            value: Value to cache (must be JSON serializable)
            ttl: Time-to-live in seconds. If None, uses default TTL.
        """
        cache_path = self._get_cache_path(key)
        ttl = ttl or self.ttl
        
        expires_at = datetime.now() + timedelta(seconds=ttl)
        
        cache_data = {
            'key': key,
            'value': value,
            'created_at': datetime.now().isoformat(),
            'expires_at': expires_at.isoformat()
        }
        
        with open(cache_path, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2, ensure_ascii=False)
    
    def invalidate(self, key: str) -> bool:
        """Invalidate (delete) a cache entry.
        
        Args:
            key: Cache key
            
        Returns:
            True if cache was deleted, False if not found
        """
        cache_path = self._get_cache_path(key)
        
        if cache_path.exists():
            cache_path.unlink()
            return True
        
        return False
    
    def clear(self) -> int:
        """Clear all cache entries.
        
        Returns:
            Number of cache files deleted
        """
        count = 0
        
        for cache_file in self.cache_dir.glob("*.json"):
            cache_file.unlink()
            count += 1
        
        return count
    
    def clear_expired(self) -> int:
        """Clear expired cache entries.
        
        Returns:
            Number of expired cache files deleted
        """
        count = 0
        now = datetime.now()
        
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                
                expires_at = datetime.fromisoformat(cache_data['expires_at'])
                if now > expires_at:
                    cache_file.unlink()
                    count += 1
            
            except (json.JSONDecodeError, KeyError, ValueError):
                # Invalid cache file, delete it
                cache_file.unlink()
                count += 1
        
        return count
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics.
        
        Returns:
            Dictionary with cache statistics
        """
        total_files = 0
        expired_files = 0
        total_size = 0
        now = datetime.now()
        
        for cache_file in self.cache_dir.glob("*.json"):
            total_files += 1
            total_size += cache_file.stat().st_size
            
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                
                expires_at = datetime.fromisoformat(cache_data['expires_at'])
                if now > expires_at:
                    expired_files += 1
            
            except (json.JSONDecodeError, KeyError, ValueError):
                expired_files += 1
        
        return {
            'total_entries': total_files,
            'expired_entries': expired_files,
            'valid_entries': total_files - expired_files,
            'total_size_bytes': total_size,
            'cache_dir': str(self.cache_dir)
        }
    
    def exists(self, key: str) -> bool:
        """Check if a valid cache entry exists.
        
        Args:
            key: Cache key
            
        Returns:
            True if valid cache exists, False otherwise
        """
        return self.get(key) is not None


# Global cache instance
_cache_instance: Optional[ContextCache] = None


def get_cache() -> ContextCache:
    """Get or create global cache instance.
    
    Returns:
        ContextCache instance
    """
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = ContextCache()
    return _cache_instance

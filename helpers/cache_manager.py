"""
Cache Manager for storing and retrieving UI element positions.
This module manages a persistent cache of UI element locations to reduce LLM calls.
"""
import json
import os
import hashlib
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class CachedElement:
    """Represents a cached UI element with its position and metadata."""
    description: str
    x: int
    y: int
    width: Optional[int] = None
    height: Optional[int] = None
    action_type: str = "click"  # click, type, select, etc.
    screen_hash: str = ""  # Hash of the screen when this element was found
    confidence: float = 1.0  # Confidence score (0-1)
    timestamp: float = 0.0


class CacheManager:
    """
    Manages caching of UI element positions to reduce LLM calls.
    
    The cache stores:
    - Screen hashes for visual regression
    - UI element positions (coordinates)
    - Element descriptions and action types
    """
    
    def __init__(self, cache_dir: str = ".askui_cache"):
        """
        Initialize the cache manager.
        
        Args:
            cache_dir: Directory to store cache files
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        self.elements_cache_file = self.cache_dir / "elements_cache.json"
        self.screens_cache_file = self.cache_dir / "screens_cache.json"
        
        # In-memory caches
        self.elements_cache: Dict[str, List[CachedElement]] = {}
        self.screens_cache: Dict[str, Dict[str, Any]] = {}
        
        # Load existing cache
        self._load_cache()
    
    def _load_cache(self):
        """Load cache from disk."""
        if self.elements_cache_file.exists():
            try:
                with open(self.elements_cache_file, 'r') as f:
                    data = json.load(f)
                    self.elements_cache = {
                        key: [CachedElement(**item) for item in items]
                        for key, items in data.items()
                    }
            except Exception as e:
                print(f"Warning: Could not load elements cache: {e}")
                self.elements_cache = {}
        
        if self.screens_cache_file.exists():
            try:
                with open(self.screens_cache_file, 'r') as f:
                    self.screens_cache = json.load(f)
            except Exception as e:
                print(f"Warning: Could not load screens cache: {e}")
                self.screens_cache = {}
    
    def _save_cache(self):
        """Save cache to disk."""
        try:
            # Save elements cache
            elements_data = {
                key: [asdict(item) for item in items]
                for key, items in self.elements_cache.items()
            }
            with open(self.elements_cache_file, 'w') as f:
                json.dump(elements_data, f, indent=2)
            
            # Save screens cache
            with open(self.screens_cache_file, 'w') as f:
                json.dump(self.screens_cache, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save cache: {e}")
    
    def _generate_cache_key(self, description: str, action_type: str = "click") -> str:
        """
        Generate a cache key from element description and action type.
        
        Args:
            description: Description of the UI element
            action_type: Type of action (click, type, select, etc.)
        
        Returns:
            Cache key string
        """
        key_string = f"{action_type}:{description.lower().strip()}"
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def store_element(
        self,
        description: str,
        position: Tuple[int, int],
        screen_hash: str,
        action_type: str = "click",
        size: Optional[Tuple[int, int]] = None,
        confidence: float = 1.0
    ):
        """
        Store a UI element position in the cache.
        
        Args:
            description: Description of the UI element
            position: (x, y) coordinates
            screen_hash: Hash of the screen when element was found
            action_type: Type of action (click, type, select, etc.)
            size: Optional (width, height) of the element
            confidence: Confidence score (0-1)
        """
        import time
        
        cache_key = self._generate_cache_key(description, action_type)
        
        element = CachedElement(
            description=description,
            x=position[0],
            y=position[1],
            width=size[0] if size else None,
            height=size[1] if size else None,
            action_type=action_type,
            screen_hash=screen_hash,
            confidence=confidence,
            timestamp=time.time()
        )
        
        if cache_key not in self.elements_cache:
            self.elements_cache[cache_key] = []
        
        # Add to cache (keep last 5 entries per key)
        self.elements_cache[cache_key].append(element)
        if len(self.elements_cache[cache_key]) > 5:
            self.elements_cache[cache_key] = self.elements_cache[cache_key][-5:]
        
        self._save_cache()
    
    def get_element(
        self,
        description: str,
        screen_hash: str,
        action_type: str = "click",
        similarity_threshold: float = 0.95
    ) -> Optional[CachedElement]:
        """
        Retrieve a cached UI element position if screen matches.
        
        Args:
            description: Description of the UI element
            screen_hash: Hash of the current screen
            action_type: Type of action (click, type, select, etc.)
            similarity_threshold: Minimum screen similarity to use cache (0-1)
        
        Returns:
            CachedElement if found and screen matches, None otherwise
        """
        cache_key = self._generate_cache_key(description, action_type)
        
        if cache_key not in self.elements_cache:
            return None
        
        # Check if we have a matching screen hash
        for element in reversed(self.elements_cache[cache_key]):  # Check most recent first
            if element.screen_hash == screen_hash:
                return element
        
        # If exact match not found, check screen similarity
        if screen_hash in self.screens_cache:
            for element in reversed(self.elements_cache[cache_key]):
                if element.screen_hash in self.screens_cache:
                    similarity = self.screens_cache[element.screen_hash].get('similarity', {}).get(screen_hash, 0.0)
                    if similarity >= similarity_threshold:
                        return element
        
        return None
    
    def store_screen_similarity(self, hash1: str, hash2: str, similarity: float):
        """
        Store similarity score between two screen hashes.
        
        Args:
            hash1: First screen hash
            hash2: Second screen hash
            similarity: Similarity score (0-1)
        """
        if hash1 not in self.screens_cache:
            self.screens_cache[hash1] = {'similarity': {}}
        if 'similarity' not in self.screens_cache[hash1]:
            self.screens_cache[hash1]['similarity'] = {}
        
        self.screens_cache[hash1]['similarity'][hash2] = similarity
        self._save_cache()
    
    def clear_cache(self):
        """Clear all cached data."""
        self.elements_cache = {}
        self.screens_cache = {}
        if self.elements_cache_file.exists():
            self.elements_cache_file.unlink()
        if self.screens_cache_file.exists():
            self.screens_cache_file.unlink()
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the cache.
        
        Returns:
            Dictionary with cache statistics
        """
        total_elements = sum(len(items) for items in self.elements_cache.values())
        unique_keys = len(self.elements_cache)
        total_screens = len(self.screens_cache)
        
        return {
            'total_cached_elements': total_elements,
            'unique_element_keys': unique_keys,
            'cached_screens': total_screens,
            'cache_dir': str(self.cache_dir)
        }


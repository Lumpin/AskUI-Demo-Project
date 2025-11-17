"""
Caching Tools for AskUI Agent.
These tools wrap AskUI actions and use cache to reduce LLM calls.
"""
import os
from typing import override, Optional, Tuple, TypedDict
from askui.agent_base import AgentBase
from askui.models.shared.tools import Tool

from helpers.cache_manager import CacheManager, CachedElement
from helpers.visual_regression import VisualRegression


class ElementPosition(TypedDict):
    """Type definition for element position data."""
    x: int
    y: int
    width: int
    height: int


class CachedClickTool(Tool):
    """
    A tool that caches click positions and reuses them when screen hasn't changed.
    Reduces LLM calls by storing and retrieving UI element positions.
    """
    
    def __init__(
        self,
        askui_agent: AgentBase,
        cache_manager: CacheManager,
        visual_regression: VisualRegression,
        agent_os
    ):
        super().__init__(
            name="cached_click_tool",
            description=(
                "Clicks on a UI element described by text. "
                "Uses cache to avoid LLM calls when screen hasn't changed. "
                "If the element is cached and screen is similar, uses cached position. "
                "Otherwise, uses AskUI to find and click the element, then caches the position."
            ),
            input_schema={
                "type": "object",
                "properties": {
                    "element_description": {
                        "type": "string",
                        "description": "Description of the UI element to click (e.g., 'Submit button', 'Login link')",
                    },
                },
                "required": ["element_description"],
            },
        )
        self._askui_agent = askui_agent
        self._cache_manager = cache_manager
        self._visual_regression = visual_regression
        self._agent_os = agent_os
        self._cache_hits = 0
        self._cache_misses = 0
    
    @override
    def __call__(self, element_description: str) -> str:
        """
        Click on an element, using cache if available.
        
        Args:
            element_description: Description of the element to click
        
        Returns:
            Result message
        """
        # Get current screen
        current_screen = self._agent_os.screenshot()
        screen_hash = self._visual_regression.get_screen_hash(current_screen)
        
        # Check cache
        cached_element = self._cache_manager.get_element(
            element_description,
            screen_hash,
            action_type="click"
        )
        
        if cached_element:
            # Cache hit - use cached position
            self._cache_hits += 1
            try:
                # Use AskUI's mouse click with cached coordinates
                self._askui_agent.tools.os.mouse.click(
                    x=cached_element.x,
                    y=cached_element.y
                )
                return (
                    f"Clicked on '{element_description}' using cached position "
                    f"({cached_element.x}, {cached_element.y}). "
                    f"Cache hit! (Total hits: {self._cache_hits}, misses: {self._cache_misses})"
                )
            except Exception as e:
                # If cached position fails, fall back to LLM
                return self._fallback_to_llm(element_description, current_screen, screen_hash)
        else:
            # Cache miss - use LLM to find element
            self._cache_misses += 1
            return self._fallback_to_llm(element_description, current_screen, screen_hash)
    
    def _fallback_to_llm(
        self,
        element_description: str,
        current_screen: any,
        screen_hash: str
    ) -> str:
        """Fall back to LLM when cache miss or cached position fails."""
        try:
            # First, try to get element coordinates using AskUI's get() method
            # This allows us to cache the position for future use
            try:
                # Get element position before clicking
                position_data = self._askui_agent.act(
                    f"Get the position (x, y, width, height) of {element_description}",
                    response_schema=ElementPosition
                )
                
                # Store in cache
                self._cache_manager.store_element(
                    description=element_description,
                    position=(position_data['x'], position_data['y']),
                    screen_hash=screen_hash,
                    action_type="click",
                    size=(position_data.act('width', 0), position_data.act('height', 0))
                )
                
                # Now click using the coordinates
                self._askui_agent.tools.os.mouse.click(
                    x=position_data['x'],
                    y=position_data['y']
                )
                
                return (
                    f"Clicked on '{element_description}' using LLM. "
                    f"Position ({position_data['x']}, {position_data['y']}) cached. "
                    f"(Cache hits: {self._cache_hits}, misses: {self._cache_misses})"
                )
            except Exception as get_error:
                # Fallback: just use click() if get() fails
                self._askui_agent.click(element_description)
                return (
                    f"Clicked on '{element_description}' using LLM (could not cache position). "
                    f"(Cache hits: {self._cache_hits}, misses: {self._cache_misses})"
                )
        except Exception as e:
            return f"Error clicking on '{element_description}': {str(e)}"
    
    def get_cache_stats(self) -> dict:
        """Get cache statistics."""
        return {
            'cache_hits': self._cache_hits,
            'cache_misses': self._cache_misses,
            'hit_rate': self._cache_hits / (self._cache_hits + self._cache_misses) if (self._cache_hits + self._cache_misses) > 0 else 0.0
        }


class CachedTypeTool(Tool):
    """
    A tool that caches input field positions and reuses them.
    """
    
    def __init__(
        self,
        askui_agent: AgentBase,
        cache_manager: CacheManager,
        visual_regression: VisualRegression,
        agent_os
    ):
        super().__init__(
            name="cached_type_tool",
            description=(
                "Types text into an input field described by text. "
                "Uses cache to avoid LLM calls when screen hasn't changed."
            ),
            input_schema={
                "type": "object",
                "properties": {
                    "element_description": {
                        "type": "string",
                        "description": "Description of the input field (e.g., 'Email field', 'Password input')",
                    },
                    "text": {
                        "type": "string",
                        "description": "Text to type into the field",
                    },
                },
                "required": ["element_description", "text"],
            },
        )
        self._askui_agent = askui_agent
        self._cache_manager = cache_manager
        self._visual_regression = visual_regression
        self._agent_os = agent_os
        self._cache_hits = 0
        self._cache_misses = 0
    
    @override
    def __call__(self, element_description: str, text: str) -> str:
        """Type text into an element, using cache if available."""
        current_screen = self._agent_os.screenshot()
        screen_hash = self._visual_regression.get_screen_hash(current_screen)
        
        cached_element = self._cache_manager.get_element(
            element_description,
            screen_hash,
            action_type="type"
        )
        
        if cached_element:
            self._cache_hits += 1
            try:
                # Click on cached position first, then type
                self._askui_agent.tools.os.mouse.click(
                    x=cached_element.x,
                    y=cached_element.y
                )
                self._askui_agent.tools.os.keyboard.type(text)
                return (
                    f"Typed '{text}' into '{element_description}' using cached position. "
                    f"Cache hit! (Hits: {self._cache_hits}, Misses: {self._cache_misses})"
                )
            except Exception as e:
                return self._fallback_to_llm(element_description, text, current_screen, screen_hash)
        else:
            self._cache_misses += 1
            return self._fallback_to_llm(element_description, text, current_screen, screen_hash)
    
    def _fallback_to_llm(
        self,
        element_description: str,
        text: str,
        current_screen: any,
        screen_hash: str
    ) -> str:
        """Fall back to LLM when cache miss."""
        try:
            # Try to get element position first
            try:
                position_data = self._askui_agent.act(
                    f"Get the position (x, y, width, height) of {element_description}",
                    response_schema=ElementPosition
                )
                
                # Store in cache
                self._cache_manager.store_element(
                    description=element_description,
                    position=(position_data['x'], position_data['y']),
                    screen_hash=screen_hash,
                    action_type="type",
                    size=(position_data.act('width', 0), position_data.act('height', 0))
                )
                
                # Click and type
                self._askui_agent.tools.os.mouse.click(
                    x=position_data['x'],
                    y=position_data['y']
                )
                self._askui_agent.tools.os.keyboard.type(text)
                
                return (
                    f"Typed '{text}' into '{element_description}' using LLM. "
                    f"Position ({position_data['x']}, {position_data['y']}) cached. "
                    f"(Hits: {self._cache_hits}, Misses: {self._cache_misses})"
                )
            except Exception as get_error:
                # Fallback: just use type() if get() fails
                self._askui_agent.type(element_description, text)
                return (
                    f"Typed '{text}' into '{element_description}' using LLM (could not cache). "
                    f"(Hits: {self._cache_hits}, Misses: {self._cache_misses})"
                )
        except Exception as e:
            return f"Error typing into '{element_description}': {str(e)}"


class CachedGetTool(Tool):
    """
    A tool that caches element information and reuses it when screen hasn't changed.
    """
    
    def __init__(
        self,
        askui_agent: AgentBase,
        cache_manager: CacheManager,
        visual_regression: VisualRegression,
        agent_os
    ):
        super().__init__(
            name="cached_get_tool",
            description=(
                "Gets information about a UI element. "
                "Uses cache to avoid LLM calls when screen hasn't changed."
            ),
            input_schema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Query describing what information to retrieve",
                    },
                },
                "required": ["query"],
            },
        )
        self._askui_agent = askui_agent
        self._cache_manager = cache_manager
        self._visual_regression = visual_regression
        self._agent_os = agent_os
    
    @override
    def __call__(self, query: str) -> str:
        """Get element information, using cache if available."""
        current_screen = self._agent_os.screenshot()
        screen_hash = self._visual_regression.get_screen_hash(current_screen)
        
        # For get operations, we might cache the result, not just the position
        # This is a simplified version - you could extend it to cache query results too
        result = self._askui_agent.get(query, response_schema=str)
        return result


class CacheStatsTool(Tool):
    """
    A tool to get cache statistics and manage the cache.
    """
    
    def __init__(self, cache_manager: CacheManager, caching_tools: list):
        super().__init__(
            name="cache_stats_tool",
            description="Get cache statistics and manage the cache.",
            input_schema={
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "Action to perform: 'stats' to get statistics, 'clear' to clear cache",
                        "enum": ["stats", "clear"],
                    },
                },
                "required": ["action"],
            },
        )
        self._cache_manager = cache_manager
        self._caching_tools = caching_tools
    
    @override
    def __call__(self, action: str) -> str:
        """Get cache statistics or clear cache."""
        if action == "stats":
            stats = self._cache_manager.get_cache_stats()
            
            # Add tool-specific stats
            tool_stats = {}
            for tool in self._caching_tools:
                if hasattr(tool, 'get_cache_stats'):
                    tool_stats[tool.__class__.__name__] = tool.get_cache_stats()
            
            stats['tool_stats'] = tool_stats
            
            return f"Cache Statistics:\n{self._format_stats(stats)}"
        elif action == "clear":
            self._cache_manager.clear_cache()
            return "Cache cleared successfully."
        else:
            return f"Unknown action: {action}"
    
    def _format_stats(self, stats: dict) -> str:
        """Format statistics for display."""
        lines = []
        for key, value in stats.items():
            if isinstance(value, dict):
                lines.append(f"{key}:")
                for sub_key, sub_value in value.items():
                    lines.append(f"  {sub_key}: {sub_value}")
            else:
                lines.append(f"{key}: {value}")
        return "\n".join(lines)


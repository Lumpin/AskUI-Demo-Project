"""
Cache Enhancer for AskUI Agent.
Enhances prompts with cached element positions and extracts coordinates from responses.
"""
import re
from typing import Dict, List, Optional, Tuple
from PIL import Image

from helpers.cache_manager import CacheManager, CachedElement
from helpers.visual_regression import VisualRegression


class CacheEnhancer:
    """
    Enhances agent prompts with cached positions and extracts coordinates from responses.
    """
    
    def __init__(
        self,
        cache_manager: CacheManager,
        visual_regression: VisualRegression,
        agent_os
    ):
        """
        Initialize the cache enhancer.
        
        Args:
            cache_manager: Cache manager instance
            visual_regression: Visual regression instance
            agent_os: AskUI agent OS tools for screenshots
        """
        self.cache_manager = cache_manager
        self.visual_regression = visual_regression
        self.agent_os = agent_os
        self._cache_hits = 0
        self._cache_misses = 0
    
    def enhance_prompt(
        self,
        original_prompt: str,
        action_type: str = "click"
    ) -> str:
        """
        Enhance the prompt with cached element positions.
        
        Args:
            original_prompt: Original agent prompt
            action_type: Type of action (click, type, etc.)
        
        Returns:
            Enhanced prompt with cache information
        """
        # Get current screen
        current_screen = self.agent_os.screenshot()
        screen_hash = self.visual_regression.get_screen_hash(current_screen)
        
        # Extract element descriptions from prompt (simple heuristic)
        element_descriptions = self._extract_element_descriptions(original_prompt)
        
        # Build cache context
        cache_context = []
        for desc in element_descriptions:
            cached_element = self.cache_manager.get_element(
                desc,
                screen_hash,
                action_type=action_type
            )
            if cached_element:
                self._cache_hits += 1
                cache_context.append(
                    f"  - '{desc}': Use cached position ({cached_element.x}, {cached_element.y})"
                )
            else:
                self._cache_misses += 1
        
        # Build enhanced prompt
        enhanced_prompt = original_prompt
        
        if cache_context:
            cache_section = "\n\nOPTIMIZATION: Cached element positions are available for this screen:\n"
            cache_section += "\n".join(cache_context)
            cache_section += "\n\nYou can use these cached coordinates directly with mouse.click(x, y) or keyboard.type() "
            cache_section += "instead of using vision-based element detection, which will be faster and reduce LLM calls. "
            cache_section += "However, ALWAYS verify the screen looks the same before using cached positions. "
            cache_section += "If the screen has changed, use normal element detection and report new coordinates."
            enhanced_prompt += cache_section
        
        return enhanced_prompt
    
    def extract_and_store_coordinates(
        self,
        agent_response: str,
        element_description: str,
        action_type: str = "click"
    ) -> Optional[Tuple[int, int]]:
        """
        Extract coordinates from agent response and store in cache.
        
        Args:
            agent_response: Agent's response text
            element_description: Description of the element
            action_type: Type of action performed
        
        Returns:
            Extracted coordinates (x, y) or None if not found
        """
        # Try to extract coordinates from response
        # Patterns: "clicked at (123, 456)", "at coordinates (123, 456)", "(123, 456)", etc.
        patterns = [
            r'\((\d+),\s*(\d+)\)',  # (x, y)
            r'coordinates?\s*\((\d+),\s*(\d+)\)',  # coordinates (x, y)
            r'at\s*\((\d+),\s*(\d+)\)',  # at (x, y)
            r'x[:\s=](\d+).*?y[:\s=](\d+)',  # x: 123 y: 456
        ]
        
        coordinates = None
        for pattern in patterns:
            match = re.search(pattern, agent_response, re.IGNORECASE)
            if match:
                try:
                    x = int(match.group(1))
                    y = int(match.group(2))
                    coordinates = (x, y)
                    break
                except (ValueError, IndexError):
                    continue
        
        # If coordinates found, store in cache
        if coordinates:
            current_screen = self.agent_os.screenshot()
            screen_hash = self.visual_regression.get_screen_hash(current_screen)
            
            self.cache_manager.store_element(
                description=element_description,
                position=coordinates,
                screen_hash=screen_hash,
                action_type=action_type
            )
        
        return coordinates
    
    def _extract_element_descriptions(self, prompt: str) -> List[str]:
        """
        Extract potential element descriptions from prompt.
        Simple heuristic-based extraction.
        
        Args:
            prompt: Agent prompt
        
        Returns:
            List of potential element descriptions
        """
        descriptions = []
        
        # Look for common patterns
        # "click on X", "select X", "type into X", etc.
        patterns = [
            r'(?:click|select|choose|press)\s+(?:on\s+)?["\']?([^"\']+)["\']?',
            r'(?:type|enter|input)\s+(?:into\s+)?["\']?([^"\']+)["\']?',
            r'["\']([^"\']+)["\']\s+(?:button|link|field|input|dropdown)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            descriptions.extend(matches)
        
        # Also look for quoted strings
        quoted = re.findall(r'["\']([^"\']+)["\']', prompt)
        descriptions.extend(quoted)
        
        # Remove duplicates and clean
        descriptions = list(set([d.strip() for d in descriptions if d.strip()]))
        
        return descriptions[:5]  # Limit to 5 most relevant
    
    def get_cache_stats(self) -> Dict[str, any]:
        """Get cache statistics."""
        total_actions = self._cache_hits + self._cache_misses
        return {
            'cache_hits': self._cache_hits,
            'cache_misses': self._cache_misses,
            'total_actions': total_actions,
            'hit_rate': self._cache_hits / total_actions if total_actions > 0 else 0.0
        }


def create_enhanced_act_wrapper(
    agent,
    cache_manager: CacheManager,
    visual_regression: VisualRegression
):
    """
    Create a wrapper function for agent.act() that enhances prompts with cache.
    
    Args:
        agent: AskUI VisionAgent instance
        cache_manager: Cache manager instance
        visual_regression: Visual regression instance
    
    Returns:
        Wrapped act function
    """
    enhancer = CacheEnhancer(cache_manager, visual_regression, agent.tools.os)
    
    def enhanced_act(prompt: str, tools=None, **kwargs):
        """
        Enhanced act() method that uses cache.
        
        Args:
            prompt: Original prompt
            tools: Tools to use
            **kwargs: Additional arguments
        
        Returns:
            Agent response
        """
        # Enhance prompt with cache
        enhanced_prompt = enhancer.enhance_prompt(prompt)
        
        # Call original act method
        response = agent.act(enhanced_prompt, tools=tools, **kwargs)
        
        # Try to extract and store coordinates from response
        # This is a best-effort attempt
        if isinstance(response, str):
            enhancer.extract_and_store_coordinates(response, "element", "click")
        
        return response
    
    return enhanced_act, enhancer


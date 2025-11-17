"""
Coordinate Reporter Tool for AskUI Agent.
Allows the agent to report coordinates directly for caching.
"""
from typing import override
from askui.models.shared.tools import Tool

from helpers.cache_manager import CacheManager
from helpers.visual_regression import VisualRegression


class CoordinateReporterTool(Tool):
    """
    A tool that allows the agent to report element coordinates for caching.
    """
    
    def __init__(
        self,
        cache_manager: CacheManager,
        visual_regression: VisualRegression,
        agent_os
    ):
        super().__init__(
            name="report_coordinates_tool",
            description=(
                "Report the coordinates of a UI element you just interacted with. "
                "This tool helps optimize future executions by caching element positions. "
                "Use this tool immediately after clicking, typing, or interacting with any element. "
                "The coordinates will be stored and reused when the screen is similar."
            ),
            input_schema={
                "type": "object",
                "properties": {
                    "element_description": {
                        "type": "string",
                        "description": "Description of the UI element (e.g., 'Submit button', 'Email input field')",
                    },
                    "x": {
                        "type": "integer",
                        "description": "X coordinate where you clicked/interacted",
                    },
                    "y": {
                        "type": "integer",
                        "description": "Y coordinate where you clicked/interacted",
                    },
                    "action_type": {
                        "type": "string",
                        "description": "Type of action performed: 'click', 'type', 'select', etc.",
                        "enum": ["click", "type", "select", "hover", "scroll", "other"],
                        "default": "click",
                    },
                    "width": {
                        "type": "integer",
                        "description": "Optional: Width of the element",
                    },
                    "height": {
                        "type": "integer",
                        "description": "Optional: Height of the element",
                    },
                },
                "required": ["element_description", "x", "y"],
            },
        )
        self._cache_manager = cache_manager
        self._visual_regression = visual_regression
        self._agent_os = agent_os
    
    @override
    def __call__(
        self,
        element_description: str,
        x: int,
        y: int,
        action_type: str = "click",
        width: int = None,
        height: int = None
    ) -> str:
        """
        Report coordinates for caching.
        
        Args:
            element_description: Description of the element
            x: X coordinate
            y: Y coordinate
            action_type: Type of action
            width: Optional width
            height: Optional height
        
        Returns:
            Confirmation message
        """
        # Get current screen hash
        current_screen = self._agent_os.screenshot()
        screen_hash = self._visual_regression.get_screen_hash(current_screen)
        
        # Store in cache
        self._cache_manager.store_element(
            description=element_description,
            position=(x, y),
            screen_hash=screen_hash,
            action_type=action_type,
            size=(width, height) if width and height else None
        )
        
        return (
            f"Coordinates ({x}, {y}) for '{element_description}' have been cached. "
            f"This position will be reused when the screen is similar, reducing LLM calls."
        )


import datetime
import os
from askui import VisionAgent
from askui.tools.toolbox import AgentToolbox

from helpers.test_report_template_tool import GetTestReportTemplateTool
from helpers.tools import (
    SaveScreenshotTool,
    GetCurrentTimeTool,
    FileReadTool,
    FileWriteTool,
    FileListTool,
    OpenBrowserTool,
)
from helpers.cache_manager import CacheManager
from helpers.visual_regression import VisualRegression
from helpers.cache_enhancer import create_enhanced_act_wrapper
from helpers.coordinate_reporter_tool import CoordinateReporterTool

def init_custom_tools(
    askui_agent: VisionAgent,
    agent_workspace_directory: str,
    cache_manager: CacheManager = None,
    visual_regression: VisualRegression = None,
):
    """
    Initializes the custom tools for the agent.
    Args:
        askui_agent: The AskUI agent instance.
        agent_workspace_directory: The path to the agent workspace directory.
        cache_manager: Optional cache manager for coordinate caching.
        visual_regression: Optional visual regression for screen comparison.
    Returns:
        A list of custom tools.
    """
    tools = [
        SaveScreenshotTool(askui_agent.tools.os, agent_workspace_directory),
        GetCurrentTimeTool(),
        GetTestReportTemplateTool(),
        FileWriteTool(agent_workspace_directory),
        FileListTool(agent_workspace_directory),
        OpenBrowserTool(askui_agent.tools),
    ]
    
    # Add coordinate reporter tool if caching is enabled
    if cache_manager and visual_regression:
        tools.append(
            CoordinateReporterTool(
                cache_manager,
                visual_regression,
                askui_agent.tools.os
            )
        )
    
    return tools


if __name__ == "__main__":
    agent_workspace_directory_path = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "agent_workspace",
            datetime.datetime.now().strftime("%Y%m%d_%H%M%S"),
        )
    )
    
    # Initialize caching system
    cache_dir = os.path.join(os.path.dirname(__file__), ".askui_cache")
    cache_manager = CacheManager(cache_dir=cache_dir)
    visual_regression = VisualRegression(similarity_threshold=0.95)

    with (
        VisionAgent() as desktop_agent,
    ):
        # Create enhanced act wrapper with caching
        enhanced_act, cache_enhancer = create_enhanced_act_wrapper(
            desktop_agent,
            cache_manager,
            visual_regression
        )
        
        custom_tools = init_custom_tools(
            desktop_agent,
            agent_workspace_directory_path,
            cache_manager=cache_manager,
            visual_regression=visual_regression,
        )

        # # Game Play
        # desktop_agent.act(
        #     """
        #     Open "https://www.mortgagecalculator.org/money-games/grocery-cashier/"
        #     Play the first level of the game.
        #     Save screenshot after each interaction.
        #     Write a detailed report of the game play.
        #     Use only the mouse for interaction with the game UI.
        #     Use Tools in parallel to speed up the game play.
        #     """,
        #     tools=custom_tools,
        # )

        # Send Quote request to GK System
        absolute_csv_file_path = os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "csv_files",
                "demo.csv",
            )
        )
        base_prompt = """
            You are an AI UI Automation Engineer created with AskUI Agent.  
            You are running in a controlled test environment with full control of the computer, browser, and UI.  
            You can analyze and solve image-based questions as part of test execution.
            Analyze the icons and click on the correct one based on the question.
            Execute the test case from the CSV file step by step.  
            After each interaction, capture and save a screenshot.  
            Write a detailed report of every interaction, including visual findings if images are involved.  
            Use tools in parallel to optimize and speed up execution.
            Do Not raise any Exception and do not ask the user for any input.
            
            CRITICAL: After every click, type, or interaction action, you MUST use the report_coordinates_tool 
            to report the exact screen coordinates where you performed the action. This tool is available in your toolset.
            For example, after clicking a button, immediately call report_coordinates_tool with the element description 
            and the (x, y) coordinates. This coordinate reporting is essential for performance optimization and will 
            significantly reduce LLM calls in future executions.
            """
        
        # Use enhanced act wrapper which automatically adds cache context
        enhanced_act(
            base_prompt,
            tools=[
                FileReadTool(absolute_csv_file_path),
            ]
            + custom_tools,
        )
        
        # Print cache statistics after execution
        print("\n" + "="*50)
        print("CACHE STATISTICS")
        print("="*50)
        
        # Cache manager stats
        if cache_manager:
            stats = cache_manager.get_cache_stats()
            for key, value in stats.items():
                print(f"{key}: {value}")
        
        # Cache enhancer stats
        if cache_enhancer:
            enhancer_stats = cache_enhancer.get_cache_stats()
            print("\nCache Enhancer Stats:")
            for key, value in enhancer_stats.items():
                print(f"  {key}: {value}")
        
        print("="*50)
        

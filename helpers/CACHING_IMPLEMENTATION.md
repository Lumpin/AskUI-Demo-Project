# Caching Implementation - Prompt-Based Approach

## Overview

This implementation uses a **prompt-based approach** that works seamlessly with AskUI's agent architecture. Instead of trying to intercept API calls, we enhance the agent's prompt with cached positions and provide tools for coordinate reporting.

## Architecture

### Components

1. **CacheManager** (`cache_manager.py`)
   - Stores and retrieves UI element positions
   - Persistent JSON-based storage
   - Screen hash-based matching

2. **VisualRegression** (`visual_regression.py`)
   - Screen comparison using perceptual hashing
   - SSIM-based similarity detection
   - Multiple hashing algorithms

3. **CacheEnhancer** (`cache_enhancer.py`)
   - Enhances agent prompts with cached positions
   - Extracts coordinates from agent responses
   - Tracks cache hit/miss statistics

4. **CoordinateReporterTool** (`coordinate_reporter_tool.py`)
   - Tool for agent to report coordinates directly
   - Stores coordinates in cache automatically
   - More reliable than text parsing

## How It Works

### 1. Prompt Enhancement

Before each `act()` call:
- Current screen is captured and hashed
- Element descriptions are extracted from the prompt
- Cache is checked for matching screen + element combinations
- If found, cached coordinates are added to the prompt

**Example Enhanced Prompt:**
```
[Original prompt]

OPTIMIZATION: Cached element positions are available for this screen:
  - 'Submit button': Use cached position (450, 320)
  - 'Email field': Use cached position (200, 150)

You can use these cached coordinates directly with mouse.click(x, y) or keyboard.type() 
instead of using vision-based element detection, which will be faster and reduce LLM calls.
```

### 2. Coordinate Reporting

The agent is instructed to:
- Use `report_coordinates_tool` after every interaction
- Report element description and (x, y) coordinates
- Tool automatically stores in cache with screen hash

**Example Usage:**
```
After clicking "Submit" button at (450, 320):
→ Call report_coordinates_tool(
    element_description="Submit button",
    x=450,
    y=320,
    action_type="click"
  )
```

### 3. Cache Lookup

When the agent needs to interact with an element:
- Screen hash is computed
- Cache is searched for matching element + screen hash
- If found, coordinates are provided in the prompt
- Agent can use cached coordinates directly (faster, no LLM call)

## Benefits

1. **No API Interception**: Works with AskUI's natural flow
2. **Agent-Driven**: Agent decides when to use cached positions
3. **Reliable**: Direct coordinate reporting via tool
4. **Flexible**: Falls back gracefully if cache miss
5. **Transparent**: Cache information visible in prompts

## Usage Flow

```
1. Agent receives prompt with cached positions (if available)
2. Agent performs action (using cached coords if provided)
3. Agent reports coordinates using report_coordinates_tool
4. Coordinates stored in cache with screen hash
5. Next execution: cached positions provided in prompt
```

## Configuration

### Similarity Threshold
```python
visual_regression = VisualRegression(similarity_threshold=0.95)
```
- Higher (0.98): More strict, requires near-exact screen match
- Lower (0.90): More lenient, allows minor visual changes

### Cache Directory
```python
cache_dir = os.path.join(os.path.dirname(__file__), ".askui_cache")
cache_manager = CacheManager(cache_dir=cache_dir)
```

## Statistics

After execution, statistics are printed:
- Total cached elements
- Unique element keys
- Cache hit/miss rates
- Cache enhancer performance

## Troubleshooting

### Agent Not Using Cached Positions
- Check if screen hash matches (screen may have changed)
- Verify element descriptions match exactly
- Lower similarity threshold if needed

### Coordinates Not Being Reported
- Ensure prompt includes instruction to use `report_coordinates_tool`
- Check that tool is in the toolset
- Verify agent has access to coordinate information

### Cache Not Persisting
- Check `.askui_cache/` directory exists and is writable
- Verify JSON files are being created
- Check for permission errors

## Future Enhancements

- Automatic coordinate extraction from AskUI's internal state
- Machine learning for better element matching
- Multi-screen cache support
- Cache warming strategies
- Element relationship mapping


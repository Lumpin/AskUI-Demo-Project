# Caching System for AskUI Agent

This caching system optimizes LLM usage and agentic execution by storing UI element positions and reusing them when the screen hasn't changed.

## Overview

The caching system consists of three main components:

1. **CacheManager** (`cache_manager.py`): Manages storage and retrieval of cached UI element positions
2. **VisualRegression** (`visual_regression.py`): Handles screen comparison using image hashing and structural similarity
3. **CachingTools** (`caching_tools.py`): Tools that wrap AskUI actions and check cache first

## How It Works

### 1. Cache Storage
When an action is performed (click, type, etc.):
- The system captures the current screen and computes a hash
- Uses AskUI's `get()` method to retrieve element coordinates
- Stores the element position, screen hash, and metadata in cache

### 2. Cache Retrieval
Before performing an action:
- Captures current screen and computes hash
- Checks if a cached position exists for the element description
- Compares current screen hash with cached screen hash
- If screens match (or are similar above threshold), uses cached position
- Otherwise, falls back to LLM and caches the new position

### 3. Visual Regression
The system uses multiple methods for screen comparison:
- **Perceptual Hash (pHash)**: Robust to minor visual changes
- **Average Hash (aHash)**: Fast comparison method
- **Structural Similarity Index (SSIM)**: Most accurate but requires scikit-image
- **MD5 Hash**: Exact match (sensitive to any changes)

## Usage

The caching system is automatically integrated into `act.py`. The agent will use cached positions when:
- The screen hash matches exactly
- The screen similarity is above the threshold (default: 0.95)

### Available Tools

1. **cached_click_tool**: Clicks on UI elements using cache when available
2. **cached_type_tool**: Types text into input fields using cache when available
3. **cached_get_tool**: Gets element information (with caching support)
4. **cache_stats_tool**: View cache statistics or clear the cache

### Example

```python
# The agent will automatically use caching tools
desktop_agent.act(
    "Click on the Submit button",
    tools=custom_tools  # Includes caching tools
)
```

## Configuration

### Cache Directory
Cache is stored in `.askui_cache/` directory by default. You can change this in `act.py`:

```python
cache_dir = os.path.join(os.path.dirname(__file__), ".askui_cache")
cache_manager = CacheManager(cache_dir=cache_dir)
```

### Similarity Threshold
Adjust the similarity threshold for screen comparison:

```python
visual_regression = VisualRegression(similarity_threshold=0.95)  # 0.0 to 1.0
```

Lower values (e.g., 0.90) allow more variation, higher values (e.g., 0.98) require near-exact matches.

## Cache Statistics

After execution, cache statistics are printed:
- Total cached elements
- Unique element keys
- Cached screens
- Cache hit/miss rates per tool

You can also query cache statistics during execution using the `cache_stats_tool`.

## Benefits

1. **Reduced LLM Calls**: Reuses cached positions when screen is unchanged
2. **Faster Execution**: Direct coordinate-based actions are faster than LLM analysis
3. **Cost Savings**: Fewer API calls to LLM services
4. **Improved Reliability**: Cached positions are tested and proven to work

## Cache Invalidation

The cache is automatically invalidated when:
- Screen hash doesn't match
- Screen similarity is below threshold
- Cache entry is older than 5 entries per key (keeps last 5)

You can manually clear the cache using:
```python
cache_manager.clear_cache()
```

Or via the `cache_stats_tool` with action "clear".

## Technical Details

### Screen Hashing
- Default method: Perceptual Hash (pHash)
- Computes 9x8 grayscale difference hash
- Robust to minor visual changes (animations, timestamps, etc.)

### Element Storage
- Each element is stored with: description, coordinates, screen hash, action type, confidence
- Multiple entries per element (up to 5) for different screen states
- JSON-based persistent storage

### Similarity Comparison
- Primary: SSIM (if scikit-image available)
- Fallback: Perceptual hash Hamming distance
- Configurable threshold for match determination

## Dependencies

Required packages (added to `requirements.txt`):
- `Pillow>=10.0.0`: Image processing
- `numpy>=1.24.0`: Array operations
- `scikit-image>=0.21.0`: SSIM calculation (optional but recommended)

## Future Enhancements

Potential improvements:
- Machine learning-based element detection
- Adaptive similarity thresholds
- Cache warming strategies
- Multi-screen support
- Element relationship mapping


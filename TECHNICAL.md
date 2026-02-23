# MLB The Show 25 Bot - Technical Documentation

Deep dive into how the bot works under the hood.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     MLB Bot Engine                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌─────────────┐  │
│  │  GUI Window  │    │  Detection   │    │  Controller │  │
│  │   (PyQt5)    │    │   Loop       │    │  Input      │  │
│  └──────┬───────┘    └──────┬───────┘    └─────┬───────┘  │
│         │                   │                   │          │
│         └───────────────────┼───────────────────┘          │
│                             │                              │
│                   ┌─────────▼─────────┐                   │
│                   │  Config Manager   │                   │
│                   │   (JSON File)     │                   │
│                   └───────────────────┘                   │
│                                                             │
│         ┌──────────────┐         ┌──────────────┐          │
│         │     Ball     │         │  Automation  │          │
│         │   Detector   │         │   Engines    │          │
│         │  (OpenCV)    │         │              │          │
│         └──────────────┘         └──────────────┘          │
│                                    - Batting               │
│         ┌──────────────┐            - Pitching             │
│         │    Screen    │            - Fielding             │
│         │   Capture    │          └──────────────┘          │
│         │    (mss)     │                                   │
│         └──────────────┘                                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Module Breakdown

### mlb_bot.py (Main Engine)

**Classes:**

1. **DetectionState**
   - Dataclass tracking current detection state
   - Stores: mode, fps, ball_detected, ball_position, predicted_landing, pci_position, strike_zone_height
   - Updates in real-time as detection happens

2. **ScreenCapture**
   - Uses `mss` library for fast screen capture
   - Grabs secondary monitor (capture card input)
   - Converts BGRA → BGR for OpenCV
   - Calculates FPS using rolling window (30-frame buffer)

3. **BallDetector**
   - Core ball detection algorithm
   - Uses HSV color space for red/white ball detection
   - Maintains ball history (deque of 10 last positions)
   - **detect_ball()**: Finds baseball in release point box
   - **predict_landing_zone()**: Projects ball trajectory using polyfit

4. **ControllerInput**
   - Virtual Xbox 360 controller via `vgamepad`
   - Methods: move_left_stick, move_right_stick, press_button, set_triggers
   - All stick ranges normalized to -1.0 to 1.0

5. **BattingAutomation**
   - Handles automatic batting logic
   - **swing()**: Main swing execution
   - **calculate_swing_timing()**: Determines when to swing based on timing offset
   - Flow: Detect ball → Predict landing → Move PCI → Calculate timing → Swing

6. **PitchingAutomation**
   - Executes pinpoint pitching motions
   - Maintains pitch patterns for 7 pitch types
   - **execute_pinpoint()**: Runs stick motion sequence
   - Motion patterns are normalized to -1.0 to 1.0 range

7. **FieldingAutomation**
   - Automated fielding responses
   - **stop_throw_meter()**: Detects green pixels in throw meter area
   - Green detection using HSV masking

8. **MLBShowBot**
   - Main bot engine, orchestrates all systems
   - Runs GUI in separate thread
   - Main thread runs detection loop
   - Callback system for real-time config updates

### gui.py (Settings Interface)

**Classes:**

1. **SettingsWindow**
   - Main PyQt5 window
   - Tab-based interface (5 tabs)
   - Auto-save timer (5-second intervals)
   - Config callbacks to engine

2. **GeneralTab**
   - Resolution, FPS, camera view selection
   - Overlay toggle
   - Hotkey configuration

3. **BattingTab**
   - Timing offset slider (-200 to +200ms)
   - Swing type selection
   - Strike zone height adjustment
   - PCI color picker
   - Release point box X/Y/W/H spinners

4. **PitchingTab**
   - Count-based pitch selection
   - Motion speed adjustment (0.05-1.0s)
   - Target zone visualization

5. **FieldingTab**
   - Meter sensitivity (1-10)
   - Auto-throw toggle
   - Auto-baserunning toggle

6. **BotTab**
   - Game mode selection
   - Cutscene skip toggle
   - Various auto features

### config_manager.py (Configuration)

**Classes:**

1. **ConfigManager**
   - Loads/saves JSON config
   - Default configuration factory
   - Merges loaded config with defaults (ensures all keys exist)
   - Dotted-key access (e.g., "batting.timing_offset")

**Default Structure:**
```
config.json
├── general
│   ├── resolution
│   ├── fps
│   ├── camera_view
│   ├── overlay_enabled
│   └── mode_switch_enabled
├── batting
│   ├── timing_offset
│   ├── swing_type
│   ├── strike_zone_height
│   ├── pci_color
│   └── release_point_box
│       ├── x
│       ├── y
│       ├── width
│       └── height
├── pitching
│   ├── pitch_0_0
│   ├── pitch_2_2
│   ├── motion_speed
│   └── target_zone
├── fielding
│   ├── meter_sensitivity
│   ├── auto_throw
│   └── auto_baserunning
└── bot
    ├── game_mode
    ├── skip_cutscenes
    ├── auto_fielding
    ├── auto_throwing
    └── auto_baserunning
```

## Algorithm Details

### Ball Detection (OpenCV)

```python
def detect_ball(frame):
    # 1. Crop region of interest (release point box)
    roi = frame[y:y+h, x:x+w]
    
    # 2. Convert BGR → HSV (better for color detection)
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    
    # 3. Create red/white masks (baseball colors)
    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    mask = cv2.bitwise_or(mask1, mask2)
    
    # 4. Find contours
    contours = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # 5. Find largest contour (should be ball)
    largest = max(contours, key=cv2.contourArea)
    
    # 6. Get circle around contour
    (cx, cy), radius = cv2.minEnclosingCircle(largest)
    
    # 7. Return center position (in full frame coordinates)
    return (int(x + cx), int(y + cy))
```

**Color Ranges (HSV):**
- Red1: H(0-10), S(50-255), V(50-255)
- Red2: H(170-180), S(50-255), V(50-255)
- This captures both red seams and white ball

### Trajectory Prediction

```python
def predict_landing_zone():
    # 1. Get last 10 ball positions from history
    positions = list(ball_history)
    
    # 2. Extract x and y coordinates
    x_coords = [p[0] for p in positions]
    y_coords = [p[1] for p in positions]
    
    # 3. Fit polynomial (order 1 = line)
    t = np.arange(len(positions))
    x_fit = np.polyfit(t, x_coords, 1)  # Returns [slope, intercept]
    y_fit = np.polyfit(t, y_coords, 1)
    
    # 4. Project forward 10 frames
    future_t = len(positions) + 10
    predicted_x = x_fit[0] * future_t + x_fit[1]
    predicted_y = y_fit[0] * future_t + y_fit[1]
    
    # 5. Return predicted position
    return (predicted_x, predicted_y)
```

This assumes linear trajectory. In reality, baseballs curve and drop, but linear projection works well for short-term prediction.

### PCI Positioning

```python
def move_pci_to_ball(landing_pos, strike_zone):
    # 1. Get strike zone center and dimensions
    sz_x, sz_y = strike_zone['x'], strike_zone['y']
    sz_w, sz_h = strike_zone['width'], strike_zone['height']
    
    # 2. Calculate ball position relative to strike zone
    relative_x = landing_pos[0] - sz_x
    relative_y = landing_pos[1] - sz_y
    
    # 3. Normalize to stick range (-1 to 1)
    stick_x = (relative_x / (sz_w / 2)) * 0.9  # 0.9 = safety margin
    stick_y = (relative_y / (sz_h / 2)) * 0.9
    
    # 4. Clamp to valid range
    stick_x = max(-1, min(1, stick_x))
    stick_y = max(-1, min(1, stick_y))
    
    # 5. Apply to controller (note: Y is inverted)
    controller.move_left_stick(stick_x, -stick_y)
```

### Swing Timing

```python
def calculate_swing_timing(landing_pos):
    # Base swing window for MLB The Show
    base_timing = 0.4  # 400ms
    
    # Add user timing offset
    timing_offset = config['timing_offset'] / 1000.0  # Convert ms to seconds
    
    # Total swing delay
    total_delay = base_timing + timing_offset
    
    return max(0.1, total_delay)  # Minimum 100ms
```

Timing window in MLB The Show is roughly 400ms. Positive offset = later swing, negative = earlier.

### Pinpoint Pitch Execution

```python
def execute_pinpoint(pitch_type, target_x, target_y):
    # Pre-defined motion patterns for each pitch
    pattern = pitch_patterns[pitch_type]
    
    # Pattern example (4-seam):
    # [(0, -1), (0, -0.5), (0, 0)]
    
    for motion_x, motion_y in pattern:
        # Scale motion by user settings
        scaled_x = motion_x * 0.8
        scaled_y = motion_y * 0.8
        
        # Execute motion
        controller.move_right_stick(scaled_x, scaled_y)
        time.sleep(motion_speed)
    
    # Release (return to center)
    controller.move_right_stick(0, 0)
```

Motion patterns are hardcoded approximations. Optimal patterns vary by game version.

## Performance Considerations

### FPS & Latency
- **60 FPS**: 16.67ms per frame
- **120 FPS**: 8.33ms per frame
- Detection takes ~5-10ms per frame
- Total latency: ~30-50ms (2-3 frames at 60 FPS)

### Memory Usage
- Ball history buffer: 10 positions = negligible
- Frame buffer: ~1.5MB (1920x1080 RGB)
- Config: <10KB
- GUI: ~20MB (PyQt5)
- **Total**: ~50-100MB

### CPU Usage
- Screen capture: 5-10% (single thread, uses mss)
- OpenCV detection: 10-20% (depends on resolution)
- GUI rendering: 5-10% (separate thread)
- Controller input: <1%
- **Total**: 30-50% on mid-range CPU

### Optimization Tips
1. Use 60 FPS instead of 120 (halves OpenCV load)
2. Reduce capture resolution if possible
3. Keep release point box small (less area to scan)
4. Close unnecessary GUI tabs
5. Run on GPU-accelerated OpenCV if available

## Extensibility

### Adding New Automation Modes

1. Create new class inheriting from base
2. Implement main execution method
3. Add to MLBShowBot initialization
4. Add GUI tab for settings
5. Add to detection loop mode check

Example:
```python
class NewMode:
    def __init__(self, controller, config):
        self.controller = controller
        self.config = config
    
    def execute(self, frame, state):
        # Automation logic here
        pass
```

### Adding New Config Parameters

1. Add to default config in ConfigManager
2. Add GUI control in relevant tab
3. Add to get_config() method
4. Use in automation class

### Custom Ball Detection

Replace color-based detection with:
- Template matching
- Machine learning (YOLO, etc.)
- Hough circle detection
- Custom neural network

Just override BallDetector.detect_ball().

## Known Limitations

1. **Linear trajectory**: Assumes straight ball path (ignores curves)
2. **Single pitcher view**: Doesn't account for different camera angles
3. **Fixed pitch patterns**: Pinpoint patterns are approximations
4. **No runner tracking**: Can't detect baserunner movements
5. **No game state**: Doesn't know inning, count, score, etc.
6. **RGB capture only**: Requires RGB mode, not HDCP

## Future Improvements

1. Machine learning for pitch recognition
2. Gyro-based trajectory (uses pitch spin rate)
3. Multi-camera support
4. Game state detection (OCR, neural network)
5. Online leaderboard integration
6. Mobile remote control app

---

**This is a sophisticated system.** Take time to understand each component. Calibration is key to success.

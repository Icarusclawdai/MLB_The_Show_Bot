# MLB The Show 25 Automation Bot

A comprehensive Python automation bot for MLB The Show 25 that supports batting, pitching, and fielding automation with a full settings GUI and real-time configuration management.

## Features

### Batting Automation
- **Ball Detection**: Uses OpenCV to detect the baseball leaving the pitcher's hand
- **Trajectory Prediction**: Predicts ball landing location using trajectory analysis
- **PCI Positioning**: Automatically moves Perfect Contact Indicator to predicted location
- **Swing Timing**: Calculates optimal swing timing based on pitch characteristics
- **Adjustable Settings**: 
  - Timing offset (-200ms to +200ms)
  - Swing type selection (Normal, Power, Contact)
  - Strike zone height adjustment
  - Configurable release point detection box
  - PCI color selector

### Pitching Automation
- **Pinpoint Motion**: Executes correct stick motion patterns for each pitch type
  - 4-seam fastball
  - 2-seam fastball
  - Slider
  - Curveball
  - Changeup
  - Sinker
  - Cutter
- **Count-based Pitch Selection**: Configure preferred pitches for specific counts
- **Target Zone Aiming**: Guides aim point for each pitch
- **Adjustable Motion Speed**: Control how fast pinpoint motions execute

### Fielding Automation
- **Throw Meter Detection**: Automatically stops throw meter in green zone
- **Auto-Fielding**: Enable/disable automatic fielding responses
- **Auto-Throwing**: Enable/disable automatic throw execution
- **Auto-Baserunning**: Enable/disable automatic base running
- **Meter Sensitivity**: Adjust throw meter detection sensitivity

### General Features
- **Settings GUI**: Full PyQt5 tabbed interface for all settings
- **Real-time Updates**: Changes apply immediately without restart
- **Config Management**: JSON-based config with auto-save every 5 seconds
- **Detection Overlay**: Visual overlay showing detection state and ball position
- **FPS Counter**: Real-time performance monitoring
- **Hotkey System**: Control mode switching via controller input (RT + D-pad)

## Installation

### Requirements
- Python 3.8+
- Capture card connected and configured
- Xbox controller connected
- 1920x1080 or higher resolution display

### Setup

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Install vgamepad** (for controller input):
```bash
# Windows
pip install vgamepad

# Linux
sudo apt-get install python3-dev libpython3-dev
pip install vgamepad
```

3. **Run the bot**:
```bash
python mlb_bot.py
```

## Configuration

### Settings GUI

The bot launches with a full settings GUI with 5 tabs:

#### General Tab
- **Capture Resolution**: Set capture card resolution (1920x1080, 2560x1440, 3840x2160)
- **FPS**: Choose between 60 or 120 FPS capture
- **Camera View**: Select in-game camera angle (Close, Mid, Broadcast, Custom)
- **Detection Overlay**: Toggle the detection visualization window
- **Hotkey Configuration**: Enable/disable hotkey-based mode switching

#### Batting Tab
- **Timing Offset**: Adjust swing timing (-200ms to +200ms) for early/late hitters
- **Swing Type**: Select swing type (Normal, Power, Contact)
- **Strike Zone Height**: Adjust detection height per batter
- **PCI Color**: Set Perfect Contact Indicator color (avoid white/red which interfere with ball detection)
- **Release Point Box**: Configure the box around pitcher's release point for ball detection
  - X/Y position (adjustable on-screen with RT + RS)
  - Width/Height dimensions

#### Pitching Tab
- **Pitch Selection by Count**: Choose pitches for specific counts (0-0, 2-2, etc.)
- **Pinpoint Motion Speed**: Control motion execution speed (0.05-1.0 seconds)
- **Target Zone**: Visual guide for pitch targeting

#### Fielding Tab
- **Throw Meter Sensitivity**: Adjust detection sensitivity (1-10)
- **Auto-Throw**: Toggle automatic throw meter stopping
- **Auto-Baserunning**: Toggle automatic baserunning

#### Bot Tab
- **Game Mode**: Select gameplay mode (Single Game, Mini Season, Diamond Dynasty)
- **Skip Cutscenes**: Automatically skip intros and cutscenes
- **Auto-Fielding**: Enable/disable automatic fielding
- **Auto-Throwing**: Enable/disable automatic throwing
- **Auto-Baserunning**: Enable/disable automatic baserunning

### Config File

Settings are automatically saved to `config.json` in the script directory.

Example structure:
```json
{
  "general": {
    "resolution": "1920x1080",
    "fps": 60,
    "camera_view": "Close",
    "overlay_enabled": true
  },
  "batting": {
    "timing_offset": 0,
    "swing_type": "Normal",
    "release_point_box": {
      "x": 800,
      "y": 400,
      "width": 150,
      "height": 150
    }
  },
  ...
}
```

## Controller Setup

### Xbox Controller via vgamepad
The bot creates a virtual Xbox 360 controller. All inputs are mapped as follows:

#### Batting Mode
- **Left Stick**: PCI position (automatically controlled)
- **A Button**: Swing (automatically executed)
- **LB**: Hold to take pitch
- **RT + D-pad Up/Down**: Adjust batting timing
- **RT + Right Stick Up/Down**: Adjust strike zone height
- **RT + D-pad Left/Right**: Switch to Pitching/Fielding mode

#### Pitching Mode
- **Right Stick**: Pinpoint motion (automatically executed)
- **A Button**: Confirm pitch (automatically executed after preview)
- **RT + D-pad Left/Right**: Switch modes

#### Fielding Mode
- **A Button**: Stop throw meter (automatically executed)
- **RT + D-pad Left/Right**: Switch modes

## Calibration Guide

### 1. Release Point Box Calibration
The release point box is critical for ball detection accuracy.

#### Method A: Controller (Recommended - Fast)
While the bot is running, hold **RT (right trigger)**:
- **Right Stick**: Move box left/right/up/down
- **D-pad Up**: Increase box size  
- **D-pad Down**: Decrease box size
- Release RT when done

Requires `xinput` library (automatically installed).

#### Method B: GUI (Precise)
Use the spinners in the Batting tab to adjust X, Y, width, and height precisely.

1. Start the bot with the GUI open
2. Load a game with a pitcher view
3. Hold RT and use right stick to move the box over the pitcher's release point
4. Use D-pad Up/Down to adjust box size to be tight around release point
5. Watch the detection overlay (enable in General tab)
6. Release RT when the green box is perfectly framed on the ball release area

### 2. Timing Adjustment
Different batters have different timing windows. Calibrate per batter:

1. In the GUI, use the Timing Offset slider (-200ms to +200ms)
2. Test swings against fastballs
3. If you're early, increase the offset (positive values = later swing)
4. If you're late, decrease the offset (negative values = earlier swing)
5. Save when you find the sweet spot

### 3. Strike Zone Height
Adjust per batter for different stance heights:

1. Use the Strike Zone Height slider
2. Positive values move the detection zone up
3. Negative values move it down
4. Test against pitches at different heights

## Advanced Usage

### Real-time Release Point Adjustment
While the bot is running:
- **RT + Right Stick (up/down)**: Move release point box vertically
- **RT + Right Stick (left/right)**: Move release point box horizontally
- Changes are saved to config automatically

### Custom Pitch Sequences
Edit `config.json` to set pitch preferences for different counts:
```json
"pitching": {
  "pitch_0_0": "4seam",
  "pitch_2_2": "slider",
  "pitch_3_0": "fastball",
  ...
}
```

### Performance Optimization
For better detection accuracy:
1. Disable game overlays and notifications
2. Use capture card in RGB mode (not HDCP)
3. Ensure consistent lighting on TV/monitor
4. Run on a machine with dedicated GPU for OpenCV

## Troubleshooting

### Ball Not Detecting
- Check release point box position in Batting tab
- Ensure capture card is capturing properly (60+ FPS)
- Verify baseball is visible in the configured region
- Try adjusting capture resolution

### Timing Issues
- Use Timing Offset slider to calibrate per pitcher/batter
- Try different swing types if one isn't working
- Increase/decrease motion speed if pinpoint is rushing

### Controller Input Not Working
- Verify Xbox controller is connected
- Check if vgamepad is properly installed
- Run bot with administrator privileges
- Ensure MLB The Show has focus when playing

### Config Not Saving
- Check file permissions in the bot directory
- Ensure `config.json` isn't read-only
- Try running as administrator

## Performance Tips

1. **60 FPS is usually sufficient** - Detection works well at 60 FPS
2. **Close other applications** - Reduces CPU load on capture processing
3. **Use native resolution** - Minimize scaling for better detection accuracy
4. **Disable game motion blur** - Helps with trajectory prediction
5. **Monitor GPU usage** - OpenCV can use significant GPU with 120 FPS capture

## Future Enhancements

- [ ] Machine learning for better pitch classification
- [ ] Advanced trajectory prediction with wind effects
- [ ] Diamond Dynasty auto-grind support
- [ ] Stat tracking and performance analytics
- [ ] Voice command integration
- [ ] Multi-monitor support
- [ ] Custom pitch patterns library
- [ ] Game state detection (inning, score, runner positions)

## License

This tool is for personal use and educational purposes only. Not for commercial distribution.

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review your config.json for issues
3. Check console output for error messages
4. Ensure all dependencies are properly installed

---

**Note**: Use responsibly. Follow the game's terms of service and community guidelines.

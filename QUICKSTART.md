# MLB The Show 25 Bot - Quick Start Guide

Get your bot running in 10 minutes.

## Step 1: Install Dependencies (2 minutes)

### Windows
```bash
pip install -r requirements.txt
run.bat
```

### macOS/Linux
```bash
pip3 install -r requirements.txt
chmod +x run.sh
./run.sh
```

## Step 2: Set Up Your Hardware (2 minutes)

### Required
- Capture card connected to your TV/console
- Xbox controller connected to your PC
- MLB The Show 25 running on console
- Capture software showing game on second monitor/window

### Xbox Settings (IMPORTANT!)
In your console's settings:
1. Display → Go to Video options
2. Set Color Space to **PC RGB**
3. Disable **HDR**
4. Set Color Depth to **24 bpp (8 bit)**
5. Make sure capture card is getting full-screen game feed

## Step 3: Launch the Bot (2 minutes)

Run `run.bat` (Windows) or `./run.sh` (macOS/Linux)

You should see:
1. Console output checking Python/dependencies
2. PyQt5 Settings GUI window opens
3. Detection overlay window appears (if enabled)

## Step 4: Calibrate Release Point Box (3 minutes)

The **Release Point Box** is where the bot looks for the ball being thrown.

### Initial Setup
1. Load a game (any mode, batting first)
2. In the GUI, go to **Batting Tab**
3. Look at **Release Point Detection Box** section
4. Adjust X, Y, Width, Height to frame the pitcher's hand/release point
   - X, Y = top-left corner position
   - Width, Height = box dimensions

### Using the Overlay
1. Make sure "Detection Overlay" is enabled in General Tab
2. You'll see a green box on the detection window
3. That green box is where the bot is looking
4. Adjust until it's centered on where the ball leaves the pitcher's hand

### Controller-Based Calibration (FAST)
While the bot is running, hold **RT (right trigger)**:
- **Right Stick (left/right)**: Move box horizontally
- **Right Stick (up/down)**: Move box vertically
- **D-pad Up**: Increase box size
- **D-pad Down**: Decrease box size

This is way faster than the GUI spinners. Release RT when done.

### Fine-Tuning
- Box should be **tight around release point** (don't make it too big)
- Should capture the **moment the ball leaves the hand**
- Test by throwing a pitch and watching the detection overlay

**This is the most important calibration step. Spend time getting this right!**

## Step 5: Test Batting (3 minutes)

Once release point is calibrated:

1. In **Batting Tab**, set:
   - Timing Offset: 0 (start neutral)
   - Swing Type: Normal
   - Strike Zone Height: 0

2. Load a game and step into the batter's box

3. Let the bot swing at a few pitches (watch detection overlay)

4. Observe:
   - Is the PCI (yellow circle) moving to the ball?
   - Is the swing timing close?
   - Is the bat connecting?

### If Swings Are Missing Pitches
- **Too early**: Increase Timing Offset (move slider right)
- **Too late**: Decrease Timing Offset (move slider left)
- **PCI not moving to ball**: Re-calibrate Release Point Box
- **Box not showing ball**: Increase box width/height

## Step 6: Fine-Tune Per Pitcher/Batter

Different pitchers and batters need different settings.

### Timing Per Batter
Each batter has a different stance/timing window:
1. Select batter in game
2. Adjust **Timing Offset** slider for this specific batter
3. Test 2-3 pitches
4. Save when consistent

### Swing Type Per Count
- **0-0**: Likely fastball → Normal swing
- **0-2**: Likely junk → Contact swing  
- **2-0**: Likely fastball → Power swing

## Step 7: Enable Pitching (Optional)

Once batting is working:

1. In **Pitching Tab**, set:
   - Pitch 0-0: 4seam
   - Pitch 2-2: slider
   - Motion Speed: 0.1

2. Switch to pitching mode (RT + D-pad left)

3. Throw a pitch with the pinpoint meter
   - Let the preview run once
   - Bot takes over automatic stick motion

4. Adjust **Motion Speed** if timing is off

## Step 8: Enable Fielding (Optional)

Once batting/pitching work:

1. In **Fielding Tab**, enable:
   - Auto-Throw
   - Auto-Baserunning

2. Ball will come to you in the field

3. Bot automatically handles throws and baserunning

## Tips for Success

### Release Point Box
- ✅ Small and tight around release point
- ✅ Captures ball leaving pitcher's hand
- ❌ Too large (includes catcher, batter)
- ❌ Too small (misses the ball)

### Timing Offset
- Start at 0 (neutral)
- Test 3-4 pitches per setting
- Increment by 25ms at a time
- Write down what works for each pitcher

### PCI Color
- Avoid white and red (interfere with ball detection)
- Green (#00FF00) works well
- Blue, cyan, magenta also work

### FPS
- 60 FPS is usually sufficient
- 120 FPS is optional (more CPU usage)
- Higher FPS = better ball tracking

### Game Settings
- **Hitting Interface**: Zone with Buttons (required)
- **Batter Controls Display**: Minimal
- **Auto-Fielding**: ON (in-game setting)
- **Auto-Throwing**: ON (in-game setting)
- **Motion Blur**: OFF (helps detection)

## Troubleshooting

### Bot Launches but Won't Detect Ball
1. Check Release Point Box coordinates
2. Make sure capture card is capturing in RGB mode
3. Try increasing box width/height temporarily
4. Check console output for errors

### Swings Are Always Early/Late
1. Adjust Timing Offset slider
2. Make sure MLB settings are correct
3. Try different swing types
4. Re-verify release point box calibration

### GUI Won't Open
1. Make sure PyQt5 is installed: `pip install PyQt5`
2. Try running as administrator
3. Check Python version is 3.8+

### Detection Overlay Not Showing
1. Enable it in General Tab
2. Click Save Config
3. May take a few seconds to appear

### Config Not Saving
1. Ensure write permissions in bot folder
2. Close any antivirus/firewall blocking
3. Try running as administrator

## Next Steps

Once basic batting works:

1. **Calibrate multiple pitchers** - Different speeds need different timing
2. **Build pitcher profiles** - Save settings per pitcher
3. **Practice count situations** - Adjust for 2-strike counts, full counts, etc.
4. **Enable fielding automation** - Let bot handle defense
5. **Run mini seasons** - Test over multiple games

## Advanced: Custom Config File

If you want to manually edit settings, edit `config.json`:

```json
{
  "batting": {
    "timing_offset": 25,
    "swing_type": "Normal",
    "release_point_box": {
      "x": 850,
      "y": 420,
      "width": 140,
      "height": 140
    }
  }
}
```

Changes apply in real-time without restart.

---

**You're ready!** 🎮⚾

Start with Step 1-2, then gradually add complexity. Take your time calibrating the release point box - everything else depends on it.

Good luck, and let me know how it works!

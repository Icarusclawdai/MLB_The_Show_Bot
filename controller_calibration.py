"""
Real-time controller input handling for calibration
Listens for controller inputs and allows on-the-fly adjustment
"""

import threading
import time
from typing import Callable, Optional, Dict, Any
from collections import deque

try:
    import vgamepad as vgp
except ImportError:
    vgp = None

# ============================================================================
# CONTROLLER INPUT LISTENER
# ============================================================================

class ControllerListener:
    """Listens to Xbox controller inputs without vgamepad interference"""
    
    def __init__(self):
        self.running = False
        self.thread = None
        self.callbacks = {}
        
        # Input state tracking
        self.rt_pressed = False
        self.lt_pressed = False
        self.right_stick_x = 0.0
        self.right_stick_y = 0.0
        self.d_pad = {"up": False, "down": False, "left": False, "right": False}
        
        # Try to import xinput (Windows) or use fallback
        try:
            import xinput
            self.xinput = xinput
            self.has_xinput = True
        except ImportError:
            self.has_xinput = False
            print("WARNING: xinput library not found. Controller calibration will not work.")
            print("Install: pip install xinput")
    
    def start(self):
        """Start listening to controller inputs"""
        if not self.has_xinput:
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()
    
    def stop(self):
        """Stop listening"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=1)
    
    def on(self, event: str, callback: Callable):
        """Register callback for event"""
        if event not in self.callbacks:
            self.callbacks[event] = []
        self.callbacks[event].append(callback)
    
    def emit(self, event: str, *args, **kwargs):
        """Emit event to all registered callbacks"""
        if event in self.callbacks:
            for callback in self.callbacks[event]:
                try:
                    callback(*args, **kwargs)
                except Exception as e:
                    print(f"Error in callback for {event}: {e}")
    
    def _listen_loop(self):
        """Main input listening loop"""
        if not self.has_xinput:
            return
        
        state_buffer = deque(maxlen=3)
        
        while self.running:
            try:
                # Get controller state
                state = self.xinput.get_state(0)  # Controller 0
                if not state:
                    time.sleep(0.01)
                    continue
                
                state_buffer.append(state)
                if len(state_buffer) < 2:
                    continue
                
                old_state = state_buffer[-2]
                new_state = state
                
                # Track trigger states
                rt_value = new_state.get('right_trigger', 0) / 255.0
                lt_value = new_state.get('left_trigger', 0) / 255.0
                
                rt_active = rt_value > 0.5
                lt_active = lt_value > 0.5
                
                # Detect trigger presses
                if rt_active and not self.rt_pressed:
                    self.emit("rt_down")
                    self.rt_pressed = True
                elif not rt_active and self.rt_pressed:
                    self.emit("rt_up")
                    self.rt_pressed = False
                
                # Get stick position
                right_stick = new_state.get('right_stick', (0, 0))
                stick_x = right_stick[0] / 32767.0
                stick_y = right_stick[1] / 32767.0
                
                # Only emit if significantly moved (dead zone)
                if abs(stick_x) > 0.3 or abs(stick_y) > 0.3:
                    if self.rt_pressed:
                        self.emit("rt_right_stick", stick_x, stick_y)
                
                # D-pad handling
                d_pad = new_state.get('buttons', {}).get('dpad', {})
                for direction in ["up", "down", "left", "right"]:
                    new_val = d_pad.get(direction, False)
                    old_val = old_state.get('buttons', {}).get('dpad', {}).get(direction, False)
                    
                    if new_val and not old_val:
                        self.emit(f"dpad_{direction}_down")
                        if self.rt_pressed:
                            self.emit(f"rt_dpad_{direction}")
                    elif not new_val and old_val:
                        self.emit(f"dpad_{direction}_up")
                
                time.sleep(0.01)  # Poll at ~100Hz
                
            except Exception as e:
                print(f"Error in controller listen loop: {e}")
                time.sleep(0.1)

# ============================================================================
# CALIBRATION CONTROLLER
# ============================================================================

class CalibrationController:
    """Handles real-time calibration via controller"""
    
    def __init__(self, config_manager, gui_callback: Optional[Callable] = None):
        self.config_manager = config_manager
        self.gui_callback = gui_callback
        self.listener = ControllerListener()
        
        self.calibration_mode = False
        self.step_size = 5  # pixels per adjustment
        
        # Register input handlers
        self.listener.on("rt_down", self.enter_calibration_mode)
        self.listener.on("rt_up", self.exit_calibration_mode)
        self.listener.on("rt_right_stick", self.adjust_release_box)
        self.listener.on("rt_dpad_up", self.increase_box_size)
        self.listener.on("rt_dpad_down", self.decrease_box_size)
        self.listener.on("rt_dpad_left", self.previous_setting)
        self.listener.on("rt_dpad_right", self.next_setting)
    
    def start(self):
        """Start listening to calibration inputs"""
        self.listener.start()
    
    def stop(self):
        """Stop listening"""
        self.listener.stop()
    
    def enter_calibration_mode(self):
        """Enter calibration mode (RT pressed)"""
        self.calibration_mode = True
        print("📍 Calibration Mode: ON")
        print("   Right Stick: Move box position")
        print("   D-pad Up/Down: Adjust box size")
        print("   D-pad Left/Right: Switch settings")
    
    def exit_calibration_mode(self):
        """Exit calibration mode (RT released)"""
        self.calibration_mode = False
        print("📍 Calibration Mode: OFF")
    
    def adjust_release_box(self, stick_x: float, stick_y: float):
        """Adjust release point box position with right stick"""
        if not self.calibration_mode:
            return
        
        config = self.config_manager.load()
        box = config.get("batting", {}).get("release_point_box", {})
        
        # Calculate movement based on stick position
        move_x = int(stick_x * self.step_size)
        move_y = int(-stick_y * self.step_size)  # Y is inverted
        
        # Update box position
        new_x = box.get("x", 800) + move_x
        new_y = box.get("y", 400) + move_y
        
        # Clamp to screen bounds
        new_x = max(0, min(3840, new_x))
        new_y = max(0, min(2160, new_y))
        
        # Save update
        box["x"] = new_x
        box["y"] = new_y
        config["batting"]["release_point_box"] = box
        self.config_manager.save(config)
        
        if self.gui_callback:
            self.gui_callback(config)
        
        print(f"📦 Release Box Position: ({new_x}, {new_y})")
    
    def increase_box_size(self):
        """Increase release point box size (D-pad up)"""
        if not self.calibration_mode:
            return
        
        config = self.config_manager.load()
        box = config.get("batting", {}).get("release_point_box", {})
        
        box["width"] = min(500, box.get("width", 150) + 10)
        box["height"] = min(500, box.get("height", 150) + 10)
        
        config["batting"]["release_point_box"] = box
        self.config_manager.save(config)
        
        if self.gui_callback:
            self.gui_callback(config)
        
        print(f"📦 Release Box Size: {box['width']}x{box['height']}")
    
    def decrease_box_size(self):
        """Decrease release point box size (D-pad down)"""
        if not self.calibration_mode:
            return
        
        config = self.config_manager.load()
        box = config.get("batting", {}).get("release_point_box", {})
        
        box["width"] = max(20, box.get("width", 150) - 10)
        box["height"] = max(20, box.get("height", 150) - 10)
        
        config["batting"]["release_point_box"] = box
        self.config_manager.save(config)
        
        if self.gui_callback:
            self.gui_callback(config)
        
        print(f"📦 Release Box Size: {box['width']}x{box['height']}")
    
    def previous_setting(self):
        """Switch to previous calibration setting (D-pad left)"""
        print("⬅️  Previous setting (feature for future)")
    
    def next_setting(self):
        """Switch to next calibration setting (D-pad right)"""
        print("➡️  Next setting (feature for future)")

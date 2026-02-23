#!/usr/bin/env python3
"""
MLB The Show 25 Automation Bot
Handles batting, pitching, and fielding automation via capture card + vgamepad
Includes real-time settings GUI and config management
"""

import sys
import json
import time
import threading
import cv2
import numpy as np
import mss
from collections import deque
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional, Tuple, Dict, Any

try:
    import vgamepad as vgp
except ImportError:
    print("WARNING: vgamepad not installed. Controller inputs will not work.")
    vgp = None

from gui import SettingsWindow
from config_manager import ConfigManager
from controller_calibration import CalibrationController

# ============================================================================
# DATA CLASSES & CONSTANTS
# ============================================================================

@dataclass
class DetectionState:
    """Tracks current game state and detection results"""
    mode: str = "idle"  # idle, batting, pitching, fielding
    fps: float = 0.0
    ball_detected: bool = False
    ball_position: Optional[Tuple[int, int]] = None
    predicted_landing: Optional[Tuple[int, int]] = None
    pci_position: Optional[Tuple[int, int]] = None
    strike_zone_height: int = 0

# ============================================================================
# SCREEN CAPTURE & DETECTION
# ============================================================================

class ScreenCapture:
    """Handles real-time screen capture from capture card"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.sct = mss.mss()
        self.monitor = self._get_monitor()
        self.last_frame_time = time.time()
        self.fps_samples = deque(maxlen=30)
        
    def _get_monitor(self):
        """Get monitor configuration from config or use primary"""
        monitors = self.sct.monitors
        if len(monitors) > 1:
            return monitors[1]  # Secondary monitor (capture card)
        return monitors[1] if len(monitors) > 1 else monitors[0]
    
    def capture(self) -> Tuple[np.ndarray, float]:
        """Capture screenshot and return frame + FPS"""
        frame = np.array(self.sct.grab(self.monitor))
        frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
        
        # Calculate FPS
        now = time.time()
        delta = now - self.last_frame_time
        if delta > 0:
            self.fps_samples.append(1.0 / delta)
        self.last_frame_time = now
        fps = np.mean(self.fps_samples) if self.fps_samples else 0
        
        return frame, fps

# ============================================================================
# BALL & PITCH DETECTION
# ============================================================================

class BallDetector:
    """Detects baseball using color and shape detection"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.release_box = self.config.get("batting", {}).get("release_point_box", {})
        self.ball_history = deque(maxlen=10)
        
    def detect_ball(self, frame: np.ndarray) -> Optional[Tuple[int, int]]:
        """Detect ball leaving pitcher's hand"""
        if not self.release_box:
            return None
        
        x = self.release_box.get("x", 0)
        y = self.release_box.get("y", 0)
        w = self.release_box.get("width", 100)
        h = self.release_box.get("height", 100)
        
        # Crop region around release point
        roi = frame[y:y+h, x:x+w]
        
        # Convert to HSV for better color detection
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        
        # Red/white ball detection (baseball colors)
        lower_red1 = np.array([0, 50, 50])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 50, 50])
        upper_red2 = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = cv2.bitwise_or(mask1, mask2)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            # Get largest contour (should be the ball)
            largest = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest)
            
            if area > 20:  # Minimum ball size
                (cx, cy), radius = cv2.minEnclosingCircle(largest)
                ball_pos = (int(x + cx), int(y + cy))
                self.ball_history.append(ball_pos)
                return ball_pos
        
        return None
    
    def predict_landing_zone(self) -> Optional[Tuple[int, int]]:
        """Predict where ball will land using trajectory"""
        if len(self.ball_history) < 3:
            return None
        
        # Use linear regression on ball positions to predict trajectory
        positions = list(self.ball_history)
        x_coords = [p[0] for p in positions]
        y_coords = [p[1] for p in positions]
        
        # Fit lines to x and y
        t = np.arange(len(positions))
        try:
            x_fit = np.polyfit(t, x_coords, 1)
            y_fit = np.polyfit(t, y_coords, 1)
            
            # Project forward 10 frames
            future_t = len(positions) + 10
            predicted_x = int(x_fit[0] * future_t + x_fit[1])
            predicted_y = int(y_fit[0] * future_t + y_fit[1])
            
            return (predicted_x, predicted_y)
        except:
            return None

# ============================================================================
# CONTROLLER INPUT
# ============================================================================

class ControllerInput:
    """Manages virtual Xbox 360 controller via vgamepad"""
    
    def __init__(self):
        self.gamepad = None
        if vgp:
            try:
                self.gamepad = vgp.VX360Gamepad()
            except Exception as e:
                print(f"WARNING: Could not initialize vgamepad: {e}")
    
    def move_left_stick(self, x: float, y: float):
        """Move left analog stick (-1 to 1)"""
        if not self.gamepad:
            return
        self.gamepad.left_trigger_float(0.0)
        self.gamepad.right_trigger_float(0.0)
        self.gamepad.left_stick_float(x, y)
        self.gamepad.update()
    
    def move_right_stick(self, x: float, y: float):
        """Move right analog stick (for pitching)"""
        if not self.gamepad:
            return
        self.gamepad.right_stick_float(x, y)
        self.gamepad.update()
    
    def press_button(self, button: str, duration: float = 0.05):
        """Press and release a button"""
        if not self.gamepad:
            return
        
        button_map = {
            "A": self.gamepad.press_button_A,
            "B": self.gamepad.press_button_B,
            "X": self.gamepad.press_button_X,
            "Y": self.gamepad.press_button_Y,
            "LB": self.gamepad.press_button_LB,
            "RB": self.gamepad.press_button_RB,
        }
        
        if button in button_map:
            button_map[button]()
            self.gamepad.update()
            time.sleep(duration)
            
            # Release
            release_map = {
                "A": self.gamepad.release_button_A,
                "B": self.gamepad.release_button_B,
                "X": self.gamepad.release_button_X,
                "Y": self.gamepad.release_button_Y,
                "LB": self.gamepad.release_button_LB,
                "RB": self.gamepad.release_button_RB,
            }
            release_map[button]()
            self.gamepad.update()
    
    def set_triggers(self, rt: float = 0.0, lt: float = 0.0):
        """Set right/left trigger values (0 to 1)"""
        if not self.gamepad:
            return
        self.gamepad.right_trigger_float(rt)
        self.gamepad.left_trigger_float(lt)
        self.gamepad.update()

# ============================================================================
# BATTING AUTOMATION
# ============================================================================

class BattingAutomation:
    """Handles automated batting"""
    
    def __init__(self, controller: ControllerInput, detector: BallDetector, config: Dict[str, Any]):
        self.controller = controller
        self.detector = detector
        self.config = config
        self.batting_config = config.get("batting", {})
        self.timing_offset = self.batting_config.get("timing_offset", 0)
        self.strike_zone_height = self.batting_config.get("strike_zone_height", 0)
        
    def swing(self, frame: np.ndarray, state: DetectionState):
        """Execute swing at predicted location"""
        ball_pos = self.detector.detect_ball(frame)
        
        if ball_pos and not state.ball_detected:
            state.ball_detected = True
            
            # Predict landing zone
            landing = self.detector.predict_landing_zone()
            if landing:
                state.predicted_landing = landing
                
                # Move PCI to predicted location
                strike_zone = self.batting_config.get("strike_zone", {})
                sz_x = strike_zone.get("x", 960)
                sz_y = strike_zone.get("y", 540)
                sz_w = strike_zone.get("width", 200)
                sz_h = strike_zone.get("height", 200)
                
                # Normalize to analog stick range (-1 to 1)
                stick_x = ((landing[0] - sz_x) / (sz_w / 2)) * 0.9
                stick_y = ((landing[1] - sz_y) / (sz_h / 2)) * 0.9
                stick_x = max(-1, min(1, stick_x))
                stick_y = max(-1, min(1, stick_y))
                
                state.pci_position = landing
                self.controller.move_left_stick(stick_x, -stick_y)
                
                # Calculate swing timing based on pitch speed
                swing_delay = self.calculate_swing_timing(landing)
                time.sleep(swing_delay)
                
                # Swing
                self.controller.press_button("A", 0.05)
                state.ball_detected = False
    
    def calculate_swing_timing(self, landing_pos: Tuple[int, int]) -> float:
        """Calculate timing to swing (in seconds)"""
        # This is a simplified timing calculation
        # In reality, you'd analyze pitch speed from video
        base_timing = 0.4  # 400ms swing window
        timing_offset = self.timing_offset / 1000.0  # Convert ms to seconds
        return max(0.1, base_timing + timing_offset)

# ============================================================================
# PITCHING AUTOMATION
# ============================================================================

class PitchingAutomation:
    """Handles automated pitching with pinpoint motion"""
    
    def __init__(self, controller: ControllerInput, config: Dict[str, Any]):
        self.controller = controller
        self.config = config
        self.pitching_config = config.get("pitching", {})
        
        # Pinpoint motion patterns for each pitch type
        self.pitch_patterns = {
            "4seam": [(0, -1), (0, -0.5), (0, 0)],  # Straight up
            "2seam": [(0.3, -1), (0.3, -0.5), (0.3, 0)],  # Slight right
            "slider": [(-0.5, -1), (-0.5, -0.5), (-0.5, 0)],  # Left curve
            "curveball": [(-1, -1), (-1, -0.5), (-1, 0)],  # Hard left
            "changeup": [(0, -0.5), (0, -0.3), (0, 0)],  # Slower motion
            "sinker": [(0.2, -0.8), (0.2, -0.3), (0.2, 0)],  # Drop right
            "cutter": [(-0.2, -1), (-0.2, -0.5), (-0.2, 0)],  # Slight cut
        }
    
    def execute_pinpoint(self, pitch_type: str, target_x: float, target_y: float):
        """Execute pinpoint pitching motion"""
        if pitch_type not in self.pitch_patterns:
            return
        
        pattern = self.pitch_patterns[pitch_type]
        motion_speed = self.pitching_config.get("motion_speed", 0.1)
        
        for motion_x, motion_y in pattern:
            # Scale motion by target zone
            scaled_x = motion_x * 0.8
            scaled_y = motion_y * 0.8
            
            self.controller.move_right_stick(scaled_x, scaled_y)
            time.sleep(motion_speed)
        
        # Release
        self.controller.move_right_stick(0, 0)

# ============================================================================
# FIELDING AUTOMATION
# ============================================================================

class FieldingAutomation:
    """Handles automated fielding"""
    
    def __init__(self, controller: ControllerInput, config: Dict[str, Any]):
        self.controller = controller
        self.config = config
        self.fielding_config = config.get("fielding", {})
    
    def stop_throw_meter(self, frame: np.ndarray) -> bool:
        """Detect and stop throw meter in green zone"""
        # Look for green pixels in throw meter area
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Green detection
        lower_green = np.array([35, 40, 40])
        upper_green = np.array([90, 255, 255])
        mask = cv2.inRange(hsv, lower_green, upper_green)
        
        # Check if significant green area exists
        if cv2.countNonZero(mask) > 100:
            self.controller.press_button("A", 0.03)
            return True
        return False

# ============================================================================
# MAIN BOT ENGINE
# ============================================================================

class MLBShowBot:
    """Main automation engine"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config_manager = ConfigManager(config_path)
        self.config = self.config_manager.load()
        
        self.capture = ScreenCapture(self.config)
        self.detector = BallDetector(self.config)
        self.controller = ControllerInput()
        
        self.batting = BattingAutomation(self.controller, self.detector, self.config)
        self.pitching = PitchingAutomation(self.controller, self.config)
        self.fielding = FieldingAutomation(self.controller, self.config)
        
        self.state = DetectionState()
        self.running = False
        self.detection_overlay = None
        
        # GUI window
        self.gui_window = None
        
        # Calibration controller
        self.calibration = CalibrationController(
            self.config_manager,
            self.on_config_updated
        )
    
    def start(self):
        """Start the bot and GUI"""
        self.running = True
        
        # Start calibration controller
        self.calibration.start()
        
        # Start GUI in separate thread
        gui_thread = threading.Thread(target=self._run_gui, daemon=True)
        gui_thread.start()
        
        # Start detection loop
        self._run_detection_loop()
    
    def _run_gui(self):
        """Run the settings GUI"""
        from PyQt5.QtWidgets import QApplication
        app = QApplication(sys.argv)
        self.gui_window = SettingsWindow(self.config_manager, self.on_config_updated)
        self.gui_window.show()
        app.exec_()
    
    def on_config_updated(self, new_config: Dict[str, Any]):
        """Callback when config is updated in GUI"""
        self.config = new_config
        self.batting.batting_config = new_config.get("batting", {})
        self.batting.timing_offset = self.batting.batting_config.get("timing_offset", 0)
        self.detector.release_box = self.batting.batting_config.get("release_point_box", {})
    
    def _run_detection_loop(self):
        """Main detection and automation loop"""
        while self.running:
            try:
                # Capture frame
                frame, fps = self.capture.capture()
                self.state.fps = fps
                
                # Update detection state based on game mode
                if self.state.mode == "batting":
                    self.batting.swing(frame, self.state)
                elif self.state.mode == "fielding":
                    self.fielding.stop_throw_meter(frame)
                
                # Show detection overlay if enabled
                if self.config.get("general", {}).get("overlay_enabled", True):
                    self._show_overlay(frame)
                
                # Limit FPS
                target_fps = self.config.get("general", {}).get("fps", 60)
                time.sleep(1.0 / target_fps * 0.5)  # Don't sleep full time to maintain responsiveness
                
            except Exception as e:
                print(f"Error in detection loop: {e}")
                time.sleep(0.1)
    
    def _show_overlay(self, frame: np.ndarray):
        """Show detection overlay window"""
        overlay = frame.copy()
        
        # Draw release point box
        release_box = self.config.get("batting", {}).get("release_point_box", {})
        if release_box:
            x = release_box.get("x", 0)
            y = release_box.get("y", 0)
            w = release_box.get("width", 100)
            h = release_box.get("height", 100)
            cv2.rectangle(overlay, (x, y), (x+w, y+h), (0, 255, 0), 2)
        
        # Draw ball position if detected
        if self.state.ball_detected and self.state.ball_position:
            cv2.circle(overlay, self.state.ball_position, 10, (0, 0, 255), 2)
        
        # Draw predicted landing
        if self.state.predicted_landing:
            cv2.circle(overlay, self.state.predicted_landing, 15, (255, 0, 0), 2)
        
        # Draw PCI position
        if self.state.pci_position:
            cv2.circle(overlay, self.state.pci_position, 20, (0, 255, 255), 2)
        
        # Add status text
        status_text = f"Mode: {self.state.mode} | FPS: {self.state.fps:.1f}"
        cv2.putText(overlay, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        # Show overlay
        cv2.imshow("MLB Bot Detection", overlay)
        cv2.waitKey(1)
    
    def stop(self):
        """Stop the bot"""
        self.running = False
        self.calibration.stop()
        cv2.destroyAllWindows()

# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    bot = MLBShowBot("config.json")
    
    try:
        bot.start()
    except KeyboardInterrupt:
        print("\nShutting down...")
        bot.stop()

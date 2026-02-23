"""
PyQt5 Settings GUI for MLB The Show Bot
Provides tabbed interface for configuring all bot parameters
"""

import sys
from typing import Callable, Dict, Any
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QLabel, QSlider, QSpinBox, QDoubleSpinBox, QCheckBox, QPushButton,
    QComboBox, QGroupBox, QFormLayout, QGridLayout, QColorDialog, QFileDialog
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QColor, QIcon, QPixmap

from config_manager import ConfigManager

# ============================================================================
# SETTINGS WINDOW
# ============================================================================

class SettingsWindow(QMainWindow):
    """Main settings window with tabbed interface"""
    
    config_updated = pyqtSignal(dict)
    
    def __init__(self, config_manager: ConfigManager, callback: Callable):
        super().__init__()
        self.config_manager = config_manager
        self.config = config_manager.load()
        self.callback = callback
        
        self.setWindowTitle("MLB The Show 25 Bot - Settings")
        self.setGeometry(100, 100, 900, 700)
        
        # Create main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        
        # Create tab widget
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # Add tabs
        self.general_tab = GeneralTab(self.config)
        self.batting_tab = BattingTab(self.config)
        self.pitching_tab = PitchingTab(self.config)
        self.fielding_tab = FieldingTab(self.config)
        self.bot_tab = BotTab(self.config)
        
        self.tabs.addTab(self.general_tab, "General")
        self.tabs.addTab(self.batting_tab, "Batting")
        self.tabs.addTab(self.pitching_tab, "Pitching")
        self.tabs.addTab(self.fielding_tab, "Fielding")
        self.tabs.addTab(self.bot_tab, "Bot")
        
        # Bottom buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save Config")
        save_btn.clicked.connect(self.save_config)
        
        reset_btn = QPushButton("Reset to Defaults")
        reset_btn.clicked.connect(self.reset_config)
        
        button_layout.addStretch()
        button_layout.addWidget(save_btn)
        button_layout.addWidget(reset_btn)
        
        main_layout.addLayout(button_layout)
        
        # Status bar
        self.statusBar().showMessage("Ready")
        
        # Auto-save timer
        self.auto_save_timer = QTimer()
        self.auto_save_timer.timeout.connect(self.auto_save)
        self.auto_save_timer.start(5000)  # Auto-save every 5 seconds
    
    def save_config(self):
        """Save current configuration"""
        updated_config = {
            "general": self.general_tab.get_config(),
            "batting": self.batting_tab.get_config(),
            "pitching": self.pitching_tab.get_config(),
            "fielding": self.fielding_tab.get_config(),
            "bot": self.bot_tab.get_config(),
        }
        
        self.config_manager.save(updated_config)
        self.callback(updated_config)
        self.statusBar().showMessage("Config saved!")
    
    def auto_save(self):
        """Auto-save config (silent)"""
        try:
            self.save_config()
        except:
            pass
    
    def reset_config(self):
        """Reset to default configuration"""
        self.config_manager.reset_to_defaults()
        self.config = self.config_manager.load()
        self.refresh_all_tabs()
        self.statusBar().showMessage("Config reset to defaults")

    def refresh_all_tabs(self):
        """Refresh all tab displays"""
        self.general_tab.refresh(self.config)
        self.batting_tab.refresh(self.config)
        self.pitching_tab.refresh(self.config)
        self.fielding_tab.refresh(self.config)
        self.bot_tab.refresh(self.config)

# ============================================================================
# GENERAL TAB
# ============================================================================

class GeneralTab(QWidget):
    """General settings: capture, FPS, overlay, hotkeys"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config.get("general", {})
        self.init_ui()
    
    def init_ui(self):
        layout = QFormLayout()
        
        # Resolution
        resolution_label = QLabel("Capture Resolution:")
        resolution_combo = QComboBox()
        resolution_combo.addItems(["1920x1080", "2560x1440", "3840x2160"])
        resolution_combo.setCurrentText(self.config.get("resolution", "1920x1080"))
        self.resolution_combo = resolution_combo
        layout.addRow(resolution_label, resolution_combo)
        
        # FPS
        fps_label = QLabel("FPS:")
        fps_combo = QComboBox()
        fps_combo.addItems(["60", "120"])
        fps_combo.setCurrentText(str(self.config.get("fps", 60)))
        self.fps_combo = fps_combo
        layout.addRow(fps_label, fps_combo)
        
        # Camera View
        camera_label = QLabel("Camera View:")
        camera_combo = QComboBox()
        camera_combo.addItems(["Close", "Mid", "Broadcast", "Custom"])
        camera_combo.setCurrentText(self.config.get("camera_view", "Close"))
        self.camera_combo = camera_combo
        layout.addRow(camera_label, camera_combo)
        
        # Overlay
        overlay_label = QLabel("Detection Overlay:")
        overlay_check = QCheckBox("Show Detection Overlay")
        overlay_check.setChecked(self.config.get("overlay_enabled", True))
        self.overlay_check = overlay_check
        layout.addRow(overlay_label, overlay_check)
        
        # Hotkey config
        hotkey_group = QGroupBox("Hotkey Configuration")
        hotkey_layout = QFormLayout()
        
        mode_switch_label = QLabel("Mode Switch (RT + D-pad L/R):")
        mode_switch_input = QComboBox()
        mode_switch_input.addItems(["Enabled", "Disabled"])
        self.mode_switch_input = mode_switch_input
        hotkey_layout.addRow(mode_switch_label, mode_switch_input)
        
        hotkey_group.setLayout(hotkey_layout)
        layout.addRow(hotkey_group)
        
        self.setLayout(layout)
    
    def get_config(self) -> Dict[str, Any]:
        return {
            "resolution": self.resolution_combo.currentText(),
            "fps": int(self.fps_combo.currentText()),
            "camera_view": self.camera_combo.currentText(),
            "overlay_enabled": self.overlay_check.isChecked(),
            "mode_switch_enabled": self.mode_switch_input.currentText() == "Enabled",
        }
    
    def refresh(self, config: Dict[str, Any]):
        self.config = config.get("general", {})
        self.resolution_combo.setCurrentText(self.config.get("resolution", "1920x1080"))
        self.fps_combo.setCurrentText(str(self.config.get("fps", 60)))
        self.camera_combo.setCurrentText(self.config.get("camera_view", "Close"))
        self.overlay_check.setChecked(self.config.get("overlay_enabled", True))

# ============================================================================
# BATTING TAB
# ============================================================================

class BattingTab(QWidget):
    """Batting settings: timing, swing type, strike zone, PCI, release point"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config.get("batting", {})
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Timing adjustment
        timing_group = QGroupBox("Timing & Swing")
        timing_layout = QFormLayout()
        
        timing_label = QLabel("Timing Offset (ms):")
        timing_slider = QSlider(Qt.Horizontal)
        timing_slider.setRange(-200, 200)
        timing_slider.setValue(self.config.get("timing_offset", 0))
        timing_slider.setTickPosition(QSlider.TicksBelow)
        timing_slider.setTickInterval(50)
        self.timing_slider = timing_slider
        timing_layout.addRow(timing_label, timing_slider)
        
        swing_type_label = QLabel("Swing Type:")
        swing_type_combo = QComboBox()
        swing_type_combo.addItems(["Normal", "Power", "Contact"])
        swing_type_combo.setCurrentText(self.config.get("swing_type", "Normal"))
        self.swing_type_combo = swing_type_combo
        timing_layout.addRow(swing_type_label, swing_type_combo)
        
        timing_group.setLayout(timing_layout)
        layout.addWidget(timing_group)
        
        # Strike zone adjustment
        sz_group = QGroupBox("Strike Zone")
        sz_layout = QFormLayout()
        
        sz_height_label = QLabel("Height Adjustment:")
        sz_height_slider = QSlider(Qt.Horizontal)
        sz_height_slider.setRange(-100, 100)
        sz_height_slider.setValue(self.config.get("strike_zone_height", 0))
        self.sz_height_slider = sz_height_slider
        sz_layout.addRow(sz_height_label, sz_height_slider)
        
        sz_group.setLayout(sz_layout)
        layout.addWidget(sz_group)
        
        # PCI settings
        pci_group = QGroupBox("PCI (Perfect Contact Indicator)")
        pci_layout = QFormLayout()
        
        pci_color_label = QLabel("PCI Color:")
        pci_color_btn = QPushButton("Select Color")
        pci_color_btn.clicked.connect(self.select_pci_color)
        self.pci_color = self.config.get("pci_color", "#00FF00")
        pci_layout.addRow(pci_color_label, pci_color_btn)
        
        pci_group.setLayout(pci_layout)
        layout.addWidget(pci_group)
        
        # Release point box
        release_group = QGroupBox("Release Point Detection Box")
        release_layout = QFormLayout()
        
        release_x_label = QLabel("X Position:")
        release_x_spin = QSpinBox()
        release_x_spin.setRange(0, 3840)
        release_x_spin.setValue(self.config.get("release_point_box", {}).get("x", 800))
        self.release_x_spin = release_x_spin
        release_layout.addRow(release_x_label, release_x_spin)
        
        release_y_label = QLabel("Y Position:")
        release_y_spin = QSpinBox()
        release_y_spin.setRange(0, 2160)
        release_y_spin.setValue(self.config.get("release_point_box", {}).get("y", 400))
        self.release_y_spin = release_y_spin
        release_layout.addRow(release_y_label, release_y_spin)
        
        release_w_label = QLabel("Width:")
        release_w_spin = QSpinBox()
        release_w_spin.setRange(20, 500)
        release_w_spin.setValue(self.config.get("release_point_box", {}).get("width", 150))
        self.release_w_spin = release_w_spin
        release_layout.addRow(release_w_label, release_w_spin)
        
        release_h_label = QLabel("Height:")
        release_h_spin = QSpinBox()
        release_h_spin.setRange(20, 500)
        release_h_spin.setValue(self.config.get("release_point_box", {}).get("height", 150))
        self.release_h_spin = release_h_spin
        release_layout.addRow(release_h_label, release_h_spin)
        
        release_group.setLayout(release_layout)
        layout.addWidget(release_group)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def select_pci_color(self):
        color = QColorDialog.getColor(QColor(self.pci_color), self, "Select PCI Color")
        if color.isValid():
            self.pci_color = color.name()
    
    def get_config(self) -> Dict[str, Any]:
        return {
            "timing_offset": self.timing_slider.value(),
            "swing_type": self.swing_type_combo.currentText(),
            "strike_zone_height": self.sz_height_slider.value(),
            "pci_color": self.pci_color,
            "release_point_box": {
                "x": self.release_x_spin.value(),
                "y": self.release_y_spin.value(),
                "width": self.release_w_spin.value(),
                "height": self.release_h_spin.value(),
            }
        }
    
    def refresh(self, config: Dict[str, Any]):
        self.config = config.get("batting", {})
        self.timing_slider.setValue(self.config.get("timing_offset", 0))
        self.swing_type_combo.setCurrentText(self.config.get("swing_type", "Normal"))
        self.sz_height_slider.setValue(self.config.get("strike_zone_height", 0))
        self.pci_color = self.config.get("pci_color", "#00FF00")
        
        release_box = self.config.get("release_point_box", {})
        self.release_x_spin.setValue(release_box.get("x", 800))
        self.release_y_spin.setValue(release_box.get("y", 400))
        self.release_w_spin.setValue(release_box.get("width", 150))
        self.release_h_spin.setValue(release_box.get("height", 150))

# ============================================================================
# PITCHING TAB
# ============================================================================

class PitchingTab(QWidget):
    """Pitching settings: pitch selection, target zone, pinpoint motion speed"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config.get("pitching", {})
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Pitch selection by count
        count_group = QGroupBox("Pitch Selection by Count")
        count_layout = QFormLayout()
        
        count_0_0_label = QLabel("0-0 Count:")
        count_0_0_combo = QComboBox()
        count_0_0_combo.addItems(["4seam", "2seam", "slider", "curveball", "changeup", "sinker", "cutter"])
        count_0_0_combo.setCurrentText(self.config.get("pitch_0_0", "4seam"))
        self.count_0_0_combo = count_0_0_combo
        count_layout.addRow(count_0_0_label, count_0_0_combo)
        
        count_2_2_label = QLabel("2-2 Count:")
        count_2_2_combo = QComboBox()
        count_2_2_combo.addItems(["4seam", "2seam", "slider", "curveball", "changeup", "sinker", "cutter"])
        count_2_2_combo.setCurrentText(self.config.get("pitch_2_2", "slider"))
        self.count_2_2_combo = count_2_2_combo
        count_layout.addRow(count_2_2_label, count_2_2_combo)
        
        count_group.setLayout(count_layout)
        layout.addWidget(count_group)
        
        # Motion speed
        motion_group = QGroupBox("Pinpoint Motion")
        motion_layout = QFormLayout()
        
        motion_speed_label = QLabel("Motion Speed (seconds):")
        motion_speed_spin = QDoubleSpinBox()
        motion_speed_spin.setRange(0.05, 1.0)
        motion_speed_spin.setSingleStep(0.05)
        motion_speed_spin.setValue(self.config.get("motion_speed", 0.1))
        self.motion_speed_spin = motion_speed_spin
        motion_layout.addRow(motion_speed_label, motion_speed_spin)
        
        motion_group.setLayout(motion_layout)
        layout.addWidget(motion_group)
        
        # Target zone grid info
        target_info = QLabel("Target Zone: Aim right stick to selected zone for each pitch")
        layout.addWidget(target_info)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def get_config(self) -> Dict[str, Any]:
        return {
            "pitch_0_0": self.count_0_0_combo.currentText(),
            "pitch_2_2": self.count_2_2_combo.currentText(),
            "motion_speed": self.motion_speed_spin.value(),
        }
    
    def refresh(self, config: Dict[str, Any]):
        self.config = config.get("pitching", {})
        self.count_0_0_combo.setCurrentText(self.config.get("pitch_0_0", "4seam"))
        self.count_2_2_combo.setCurrentText(self.config.get("pitch_2_2", "slider"))
        self.motion_speed_spin.setValue(self.config.get("motion_speed", 0.1))

# ============================================================================
# FIELDING TAB
# ============================================================================

class FieldingTab(QWidget):
    """Fielding settings: meter sensitivity, auto-throw"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config.get("fielding", {})
        self.init_ui()
    
    def init_ui(self):
        layout = QFormLayout()
        
        # Meter sensitivity
        meter_label = QLabel("Throw Meter Sensitivity:")
        meter_slider = QSlider(Qt.Horizontal)
        meter_slider.setRange(1, 10)
        meter_slider.setValue(self.config.get("meter_sensitivity", 5))
        self.meter_slider = meter_slider
        layout.addRow(meter_label, meter_slider)
        
        # Auto-throw
        auto_throw_label = QLabel("Auto-Throw:")
        auto_throw_check = QCheckBox("Enable automatic throw meter stopping")
        auto_throw_check.setChecked(self.config.get("auto_throw", True))
        self.auto_throw_check = auto_throw_check
        layout.addRow(auto_throw_label, auto_throw_check)
        
        # Auto-baserunning
        auto_baserun_label = QLabel("Auto-Baserunning:")
        auto_baserun_check = QCheckBox("Enable automatic baserunning")
        auto_baserun_check.setChecked(self.config.get("auto_baserunning", True))
        self.auto_baserun_check = auto_baserun_check
        layout.addRow(auto_baserun_label, auto_baserun_check)
        
        self.setLayout(layout)
    
    def get_config(self) -> Dict[str, Any]:
        return {
            "meter_sensitivity": self.meter_slider.value(),
            "auto_throw": self.auto_throw_check.isChecked(),
            "auto_baserunning": self.auto_baserun_check.isChecked(),
        }
    
    def refresh(self, config: Dict[str, Any]):
        self.config = config.get("fielding", {})
        self.meter_slider.setValue(self.config.get("meter_sensitivity", 5))
        self.auto_throw_check.setChecked(self.config.get("auto_throw", True))
        self.auto_baserun_check.setChecked(self.config.get("auto_baserunning", True))

# ============================================================================
# BOT TAB
# ============================================================================

class BotTab(QWidget):
    """Bot settings: game mode, cutscene skip, baserunning"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config.get("bot", {})
        self.init_ui()
    
    def init_ui(self):
        layout = QFormLayout()
        
        # Game mode
        mode_label = QLabel("Game Mode:")
        mode_combo = QComboBox()
        mode_combo.addItems(["Single Game", "Mini Season", "Diamond Dynasty"])
        mode_combo.setCurrentText(self.config.get("game_mode", "Single Game"))
        self.mode_combo = mode_combo
        layout.addRow(mode_label, mode_combo)
        
        # Cutscene skip
        cutscene_label = QLabel("Cutscenes:")
        cutscene_check = QCheckBox("Skip cutscenes automatically")
        cutscene_check.setChecked(self.config.get("skip_cutscenes", True))
        self.cutscene_check = cutscene_check
        layout.addRow(cutscene_label, cutscene_check)
        
        # Auto-fielding
        auto_field_label = QLabel("Auto-Fielding:")
        auto_field_check = QCheckBox("Enable auto-fielding")
        auto_field_check.setChecked(self.config.get("auto_fielding", True))
        self.auto_field_check = auto_field_check
        layout.addRow(auto_field_label, auto_field_check)
        
        # Auto-throwing
        auto_throw_label = QLabel("Auto-Throwing:")
        auto_throw_check = QCheckBox("Enable auto-throwing")
        auto_throw_check.setChecked(self.config.get("auto_throwing", True))
        self.auto_throw_check = auto_throw_check
        layout.addRow(auto_throw_label, auto_throw_check)
        
        # Auto-baserunning
        auto_baserun_label = QLabel("Auto-Baserunning:")
        auto_baserun_check = QCheckBox("Enable auto-baserunning")
        auto_baserun_check.setChecked(self.config.get("auto_baserunning", True))
        self.auto_baserun_check = auto_baserun_check
        layout.addRow(auto_baserun_label, auto_baserun_check)
        
        self.setLayout(layout)
    
    def get_config(self) -> Dict[str, Any]:
        return {
            "game_mode": self.mode_combo.currentText(),
            "skip_cutscenes": self.cutscene_check.isChecked(),
            "auto_fielding": self.auto_field_check.isChecked(),
            "auto_throwing": self.auto_throw_check.isChecked(),
            "auto_baserunning": self.auto_baserun_check.isChecked(),
        }
    
    def refresh(self, config: Dict[str, Any]):
        self.config = config.get("bot", {})
        self.mode_combo.setCurrentText(self.config.get("game_mode", "Single Game"))
        self.cutscene_check.setChecked(self.config.get("skip_cutscenes", True))
        self.auto_field_check.setChecked(self.config.get("auto_fielding", True))
        self.auto_throw_check.setChecked(self.config.get("auto_throwing", True))
        self.auto_baserun_check.setChecked(self.config.get("auto_baserunning", True))

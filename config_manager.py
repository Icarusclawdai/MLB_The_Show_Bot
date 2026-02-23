"""
Configuration Management for MLB The Show Bot
Handles loading, saving, and default config
"""

import json
from pathlib import Path
from typing import Dict, Any

class ConfigManager:
    """Manages bot configuration files"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config_path = Path(config_path)
        self.default_config = self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration"""
        return {
            "general": {
                "resolution": "1920x1080",
                "fps": 60,
                "camera_view": "Close",
                "overlay_enabled": True,
                "mode_switch_enabled": True,
            },
            "batting": {
                "timing_offset": 0,  # milliseconds
                "swing_type": "Normal",
                "strike_zone_height": 0,  # adjustment in pixels
                "pci_color": "#00FF00",
                "release_point_box": {
                    "x": 800,
                    "y": 400,
                    "width": 150,
                    "height": 150,
                }
            },
            "pitching": {
                "pitch_0_0": "4seam",
                "pitch_2_2": "slider",
                "motion_speed": 0.1,  # seconds per motion segment
                "target_zone": {
                    "x": 960,
                    "y": 540,
                    "width": 200,
                    "height": 200,
                }
            },
            "fielding": {
                "meter_sensitivity": 5,
                "auto_throw": True,
                "auto_baserunning": True,
            },
            "bot": {
                "game_mode": "Single Game",
                "skip_cutscenes": True,
                "auto_fielding": True,
                "auto_throwing": True,
                "auto_baserunning": True,
            }
        }
    
    def load(self) -> Dict[str, Any]:
        """Load config from file, or return defaults if not found"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                # Merge with defaults to ensure all keys exist
                return self._merge_with_defaults(config)
            except Exception as e:
                print(f"Error loading config: {e}")
                return self.default_config.copy()
        else:
            # Create default config file
            self.save(self.default_config)
            return self.default_config.copy()
    
    def save(self, config: Dict[str, Any]) -> bool:
        """Save config to file"""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def reset_to_defaults(self) -> bool:
        """Reset config to defaults"""
        return self.save(self.default_config.copy())
    
    def _merge_with_defaults(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge loaded config with defaults to ensure all keys exist"""
        merged = self.default_config.copy()
        
        for key, value in config.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key].update(value)
            else:
                merged[key] = value
        
        return merged
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a config value by dotted key (e.g., 'batting.timing_offset')"""
        parts = key.split('.')
        value = self.load()
        
        for part in parts:
            if isinstance(value, dict) and part in value:
                value = value[part]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> bool:
        """Set a config value by dotted key"""
        parts = key.split('.')
        config = self.load()
        
        # Navigate to the parent dict
        current = config
        for part in parts[:-1]:
            if part not in current:
                current[part] = {}
            current = current[part]
        
        # Set the value
        current[parts[-1]] = value
        
        return self.save(config)

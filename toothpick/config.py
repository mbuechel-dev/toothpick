"""
Configuration for hazard detection and filtering.
"""

from typing import Dict, List, Set
import json
from pathlib import Path


class HazardConfig:
    """Configuration for what constitutes a cycling hazard."""
    
    # Default configuration - conservative settings
    DEFAULT = {
        "speed_threshold_kmh": 100,  # Only flag very high-speed roads
        
        "always_flag_tunnels": True,  # Tunnels are generally dangerous
        
        # Road types to exclude from hazard detection (safe for cycling)
        "safe_road_types": [
            "cycleway",
            "path",
            "footway",
            "pedestrian",
            "track",
            "service",
            "residential",
            "living_street",
            "unclassified"
        ],
        
        # Road types that REQUIRE cycling infrastructure to be safe
        "requires_cycling_infra": [
            "motorway",
            "motorway_link",
            "trunk",
            "trunk_link",
            "primary",
            "primary_link"
        ],
        
        # Acceptable cycling infrastructure (if any of these exist, road is safe)
        "acceptable_infra": [
            "cycleway",
            "lane",
            "track",
            "shared_lane",
            "shoulder"
        ],
        
        # Additional safety indicators
        "safety_tags": {
            "bicycle": ["designated", "yes"],
            "bicycle_road": ["yes"],
            "cyclestreet": ["yes"]
        },
        
        # Explicitly dangerous situations
        "danger_tags": {
            "bicycle": ["no", "dismount"],
            "motor_vehicle": ["designated"],
            "access": ["no", "private"]
        }
    }
    
    # Relaxed configuration - for experienced cyclists
    RELAXED = {
        "speed_threshold_kmh": 120,
        "always_flag_tunnels": True,
        "safe_road_types": [
            "cycleway",
            "path",
            "footway",
            "pedestrian",
            "track",
            "service",
            "residential",
            "living_street",
            "unclassified",
            "tertiary",
            "tertiary_link",
            "secondary",
            "secondary_link"  # Many secondary roads are fine for cycling
        ],
        "requires_cycling_infra": [
            "motorway",
            "motorway_link",
            "trunk",
            "trunk_link"
        ],
        "acceptable_infra": [
            "cycleway",
            "lane",
            "track",
            "shared_lane",
            "shoulder",
            "no"  # Accept roads without explicit cycling infra if not in requires list
        ],
        "safety_tags": {
            "bicycle": ["designated", "yes"],
            "bicycle_road": ["yes"],
            "cyclestreet": ["yes"]
        },
        "danger_tags": {
            "bicycle": ["no", "dismount"],
            "motor_vehicle": ["designated"]
        }
    }
    
    # Strict configuration - for families or cautious cyclists
    STRICT = {
        "speed_threshold_kmh": 70,
        "always_flag_tunnels": True,
        "safe_road_types": [
            "cycleway",
            "path",
            "track",
            "residential",
            "living_street"
        ],
        "requires_cycling_infra": [
            "motorway",
            "motorway_link",
            "trunk",
            "trunk_link",
            "primary",
            "primary_link",
            "secondary",
            "secondary_link",
            "tertiary",
            "tertiary_link"
        ],
        "acceptable_infra": [
            "cycleway",
            "lane",
            "track"
        ],
        "safety_tags": {
            "bicycle": ["designated"],
            "bicycle_road": ["yes"],
            "cyclestreet": ["yes"]
        },
        "danger_tags": {
            "bicycle": ["no", "dismount"],
            "motor_vehicle": ["designated"],
            "access": ["no", "private"]
        }
    }
    
    PRESETS = {
        "default": DEFAULT,
        "relaxed": RELAXED,
        "strict": STRICT
    }
    
    def __init__(self, preset: str = "default", custom_config: Dict = None):
        """
        Initialize hazard configuration.
        
        Args:
            preset: One of 'default', 'relaxed', 'strict'
            custom_config: Optional dict to override specific settings
        """
        if preset not in self.PRESETS:
            raise ValueError(f"Unknown preset: {preset}. Choose from {list(self.PRESETS.keys())}")
        
        self.config = self.PRESETS[preset].copy()
        
        if custom_config:
            self.config.update(custom_config)
    
    def __getitem__(self, key):
        return self.config[key]
    
    def get(self, key, default=None):
        return self.config.get(key, default)
    
    @classmethod
    def from_file(cls, filepath: Path):
        """Load configuration from JSON file."""
        with open(filepath, 'r') as f:
            custom_config = json.load(f)
        return cls(preset="default", custom_config=custom_config)
    
    def to_file(self, filepath: Path):
        """Save configuration to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def is_safe_road_type(self, highway_type: str) -> bool:
        """Check if road type is inherently safe for cycling."""
        return highway_type in self.config["safe_road_types"]
    
    def requires_infra(self, highway_type: str) -> bool:
        """Check if road type requires cycling infrastructure."""
        return highway_type in self.config["requires_cycling_infra"]
    
    def has_acceptable_infra(self, road_tags: Dict) -> bool:
        """Check if road has acceptable cycling infrastructure."""
        for infra_type in self.config["acceptable_infra"]:
            if infra_type == "no":
                continue
            
            # Check various cycleway tags
            for tag in ["cycleway", "cycleway:left", "cycleway:right", "cycleway:both"]:
                if road_tags.get(tag) == infra_type:
                    return True
        
        return False
    
    def has_safety_indicator(self, road_tags: Dict) -> bool:
        """Check if road has safety indicators."""
        for tag, values in self.config["safety_tags"].items():
            if road_tags.get(tag) in values:
                return True
        return False
    
    def has_danger_indicator(self, road_tags: Dict) -> bool:
        """Check if road has explicit danger indicators."""
        for tag, values in self.config["danger_tags"].items():
            if road_tags.get(tag) in values:
                return True
        return False

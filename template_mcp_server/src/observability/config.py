"""Configuration for observability platform."""

from typing import Dict, Tuple

from pydantic import Field
from pydantic_settings import BaseSettings


class ObservabilityConfig(BaseSettings):
    """Configuration for the observability platform."""

    # Storage configuration
    OBSERVABILITY_RETENTION_HOURS: int = Field(
        default=24, description="Data retention period in hours"
    )
    
    # AI Engine configuration
    ANOMALY_DETECTION_SENSITIVITY: float = Field(
        default=3.0, 
        description="Z-score threshold for anomaly detection (higher = less sensitive)"
    )
    
    ANOMALY_DETECTION_WINDOW: int = Field(
        default=20, 
        description="Number of data points for anomaly detection baseline"
    )
    
    CORRELATION_WINDOW_MINUTES: int = Field(
        default=15,
        description="Time window for correlating anomalies into incidents"
    )
    
    # Analysis configuration
    ENABLE_AUTO_ANALYSIS: bool = Field(
        default=True, 
        description="Automatically run AI analysis cycles"
    )
    
    ANALYSIS_INTERVAL_MINUTES: int = Field(
        default=5, 
        description="Interval between automatic analysis cycles"
    )
    
    PREDICTION_HORIZON_MINUTES: int = Field(
        default=60,
        description="How far ahead to predict metric values"
    )
    
    # Metric thresholds (metric_name -> (warning, critical))
    METRIC_THRESHOLDS: Dict[str, Tuple[float, float]] = Field(
        default_factory=lambda: {
            "cpu_usage": (75.0, 90.0),
            "memory_usage": (80.0, 95.0),
            "disk_usage": (85.0, 95.0),
            "error_rate": (0.05, 0.1),
            "response_time_ms": (1000.0, 3000.0),
        },
        description="Warning and critical thresholds for metrics"
    )
    
    class Config:
        """Pydantic config."""
        
        env_prefix = "OBSERVABILITY_"


# Global config instance
_config: ObservabilityConfig = None


def get_observability_config() -> ObservabilityConfig:
    """Get the observability configuration."""
    global _config
    if _config is None:
        _config = ObservabilityConfig()
    return _config

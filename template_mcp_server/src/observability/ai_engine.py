"""AI analysis engine for observability platform.

Provides anomaly detection, predictive alerting, root cause analysis,
and intelligent incident correlation.
"""

import statistics
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from uuid import uuid4

import numpy as np

from template_mcp_server.src.observability.models import (
    Anomaly,
    AnomalyType,
    Incident,
    IncidentStatus,
    LogEntry,
    MetricEntry,
    PredictionResult,
)
from template_mcp_server.src.observability.storage import ObservabilityStorage
from template_mcp_server.utils.pylogger import get_python_logger

logger = get_python_logger()


class AnomalyDetector:
    """Statistical anomaly detection using Z-score and moving averages."""

    def __init__(self, sensitivity: float = 3.0):
        """Initialize anomaly detector.
        
        Args:
            sensitivity: Z-score threshold (default 3.0 = 3 standard deviations)
        """
        self.sensitivity = sensitivity
        logger.info(f"Anomaly detector initialized with sensitivity={sensitivity}")

    async def detect_anomalies(
        self, metrics: List[MetricEntry], window_size: int = 20
    ) -> List[Anomaly]:
        """Detect anomalies in metrics using statistical methods.
        
        Args:
            metrics: List of metric entries to analyze
            window_size: Number of recent points for baseline calculation
            
        Returns:
            List of detected anomalies
        """
        if len(metrics) < window_size:
            logger.debug("Not enough data points for anomaly detection")
            return []

        anomalies = []
        
        # Group metrics by name for analysis
        by_name: Dict[str, List[MetricEntry]] = defaultdict(list)
        for m in metrics:
            by_name[m.name].append(m)
        
        for name, metric_list in by_name.items():
            if len(metric_list) < window_size:
                continue
            
            # Sort by timestamp
            sorted_metrics = sorted(metric_list, key=lambda x: x.timestamp)
            
            # Use sliding window
            for i in range(window_size, len(sorted_metrics)):
                window = sorted_metrics[i - window_size : i]
                current = sorted_metrics[i]
                
                # Calculate statistics
                values = [m.value for m in window]
                mean = statistics.mean(values)
                
                if len(values) > 1:
                    stdev = statistics.stdev(values)
                else:
                    continue
                
                # Detect anomaly using Z-score
                if stdev > 0:
                    z_score = abs((current.value - mean) / stdev)
                    
                    if z_score > self.sensitivity:
                        anomaly_type = (
                            AnomalyType.SPIKE
                            if current.value > mean
                            else AnomalyType.DROP
                        )
                        
                        severity = min(z_score / (self.sensitivity * 2), 1.0)
                        
                        anomaly = Anomaly(
                            id=str(uuid4()),
                            timestamp=current.timestamp,
                            anomaly_type=anomaly_type,
                            severity=severity,
                            source=current.source,
                            metric_name=name,
                            expected_value=mean,
                            actual_value=current.value,
                            description=f"{anomaly_type.value.capitalize()} detected in {name}: "
                            f"expected ~{mean:.2f}, got {current.value:.2f} "
                            f"(z-score: {z_score:.2f})",
                            metadata={
                                "z_score": z_score,
                                "stdev": stdev,
                                "window_size": window_size,
                            },
                        )
                        anomalies.append(anomaly)
                        logger.info(f"Anomaly detected: {anomaly.description}")
        
        return anomalies

    async def detect_threshold_breaches(
        self, metrics: List[MetricEntry], thresholds: Dict[str, Tuple[float, float]]
    ) -> List[Anomaly]:
        """Detect threshold breaches.
        
        Args:
            metrics: List of metrics to check
            thresholds: Dict of metric_name -> (warning_threshold, critical_threshold)
            
        Returns:
            List of threshold breach anomalies
        """
        anomalies = []
        
        for metric in metrics:
            if metric.name not in thresholds:
                continue
            
            warning, critical = thresholds[metric.name]
            
            if metric.value >= critical:
                anomaly = Anomaly(
                    id=str(uuid4()),
                    timestamp=metric.timestamp,
                    anomaly_type=AnomalyType.THRESHOLD_BREACH,
                    severity=0.9,
                    source=metric.source,
                    metric_name=metric.name,
                    expected_value=critical,
                    actual_value=metric.value,
                    description=f"Critical threshold breach: {metric.name} = {metric.value} "
                    f"(threshold: {critical})",
                    metadata={"threshold_type": "critical", "threshold": critical},
                )
                anomalies.append(anomaly)
            elif metric.value >= warning:
                anomaly = Anomaly(
                    id=str(uuid4()),
                    timestamp=metric.timestamp,
                    anomaly_type=AnomalyType.THRESHOLD_BREACH,
                    severity=0.6,
                    source=metric.source,
                    metric_name=metric.name,
                    expected_value=warning,
                    actual_value=metric.value,
                    description=f"Warning threshold breach: {metric.name} = {metric.value} "
                    f"(threshold: {warning})",
                    metadata={"threshold_type": "warning", "threshold": warning},
                )
                anomalies.append(anomaly)
        
        return anomalies


class PredictiveAnalyzer:
    """Predictive analysis using linear regression and trend analysis."""

    async def predict_metric(
        self,
        metrics: List[MetricEntry],
        horizon_minutes: int = 60,
        min_data_points: int = 10,
    ) -> Optional[PredictionResult]:
        """Predict future metric value using simple linear regression.
        
        Args:
            metrics: Historical metric data points
            horizon_minutes: How far ahead to predict (in minutes)
            min_data_points: Minimum data points needed for prediction
            
        Returns:
            Prediction result or None if insufficient data
        """
        if len(metrics) < min_data_points:
            return None
        
        # Sort by timestamp
        sorted_metrics = sorted(metrics, key=lambda x: x.timestamp)
        
        # Prepare data
        base_time = sorted_metrics[0].timestamp
        x = [(m.timestamp - base_time).total_seconds() / 60 for m in sorted_metrics]
        y = [m.value for m in sorted_metrics]
        
        # Simple linear regression
        x_array = np.array(x)
        y_array = np.array(y)
        
        # Calculate slope and intercept
        n = len(x_array)
        x_mean = np.mean(x_array)
        y_mean = np.mean(y_array)
        
        numerator = np.sum((x_array - x_mean) * (y_array - y_mean))
        denominator = np.sum((x_array - x_mean) ** 2)
        
        if denominator == 0:
            return None
        
        slope = numerator / denominator
        intercept = y_mean - slope * x_mean
        
        # Predict future value
        future_x = x[-1] + horizon_minutes
        predicted_value = slope * future_x + intercept
        
        # Calculate confidence based on R-squared
        ss_res = np.sum((y_array - (slope * x_array + intercept)) ** 2)
        ss_tot = np.sum((y_array - y_mean) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        confidence = max(0.0, min(1.0, r_squared))
        
        # Check for alerts
        is_alert = False
        alert_reason = None
        
        # Alert if trend is strongly increasing or decreasing
        if abs(slope) > 0.5 and confidence > 0.7:
            if slope > 0:
                is_alert = True
                alert_reason = f"Metric trending upward (slope: {slope:.2f})"
            else:
                is_alert = True
                alert_reason = f"Metric trending downward (slope: {slope:.2f})"
        
        metric_name = sorted_metrics[0].name if sorted_metrics else "unknown"
        source = sorted_metrics[0].source if sorted_metrics else "unknown"
        
        return PredictionResult(
            metric_name=metric_name,
            source=source,
            predicted_value=float(predicted_value),
            confidence=confidence,
            prediction_horizon_minutes=horizon_minutes,
            is_alert=is_alert,
            alert_reason=alert_reason,
        )


class RootCauseAnalyzer:
    """Root cause analysis using correlation and log analysis."""

    async def analyze_incident(
        self,
        incident: Incident,
        storage: ObservabilityStorage,
        time_window_minutes: int = 30,
    ) -> str:
        """Perform root cause analysis on an incident.
        
        Args:
            incident: The incident to analyze
            storage: Storage instance for data access
            time_window_minutes: Time window to analyze
            
        Returns:
            Root cause analysis description
        """
        # Get data around incident time
        start_time = incident.created_at - timedelta(minutes=time_window_minutes)
        end_time = incident.created_at + timedelta(minutes=time_window_minutes)
        
        # Gather related data
        related_anomalies = []
        for anomaly_id in incident.related_anomalies:
            if anomaly_id in storage.anomalies:
                related_anomalies.append(storage.anomalies[anomaly_id])
        
        # Analyze error logs
        error_logs = await storage.get_logs(
            level="ERROR", start_time=start_time, end_time=end_time, limit=50
        )
        
        critical_logs = await storage.get_logs(
            level="CRITICAL", start_time=start_time, end_time=end_time, limit=50
        )
        
        # Build root cause hypothesis
        causes = []
        
        # Check for error patterns
        if critical_logs:
            causes.append(
                f"Critical errors detected in {len(critical_logs)} log entries"
            )
        
        if error_logs:
            error_sources = set(log.source for log in error_logs)
            causes.append(
                f"Errors observed across {len(error_sources)} services: "
                f"{', '.join(list(error_sources)[:3])}"
            )
        
        # Analyze anomaly patterns
        if related_anomalies:
            anomaly_types = [a.anomaly_type.value for a in related_anomalies]
            anomaly_sources = set(a.source for a in related_anomalies)
            causes.append(
                f"Multiple anomalies ({', '.join(set(anomaly_types))}) "
                f"affecting {', '.join(list(anomaly_sources)[:3])}"
            )
        
        # Check for service-specific issues
        if incident.affected_services:
            causes.append(
                f"Services impacted: {', '.join(incident.affected_services)}"
            )
        
        if not causes:
            return "Insufficient data for root cause analysis. " \
                   "Continue monitoring for patterns."
        
        root_cause = "Probable root cause: " + ". ".join(causes)
        logger.info(f"RCA completed for incident {incident.id}: {root_cause}")
        return root_cause


class IncidentCorrelator:
    """Intelligent incident correlation to group related anomalies."""

    def __init__(self, correlation_window_minutes: int = 15):
        """Initialize correlator.
        
        Args:
            correlation_window_minutes: Time window for correlating events
        """
        self.correlation_window = correlation_window_minutes
        logger.info(
            f"Incident correlator initialized with {correlation_window_minutes}min window"
        )

    async def correlate_anomalies(
        self, anomalies: List[Anomaly], existing_incidents: List[Incident]
    ) -> List[Incident]:
        """Correlate anomalies into incidents.
        
        Args:
            anomalies: List of anomalies to correlate
            existing_incidents: Existing open incidents
            
        Returns:
            List of new or updated incidents
        """
        if not anomalies:
            return []
        
        # Sort anomalies by timestamp
        sorted_anomalies = sorted(anomalies, key=lambda x: x.timestamp)
        
        # Group anomalies by time and source proximity
        incident_groups: List[List[Anomaly]] = []
        current_group: List[Anomaly] = [sorted_anomalies[0]]
        
        for anomaly in sorted_anomalies[1:]:
            time_diff = (
                anomaly.timestamp - current_group[-1].timestamp
            ).total_seconds() / 60
            
            # Group if within time window
            if time_diff <= self.correlation_window:
                current_group.append(anomaly)
            else:
                if len(current_group) >= 2:  # Only create incidents for 2+ anomalies
                    incident_groups.append(current_group)
                current_group = [anomaly]
        
        # Add last group if significant
        if len(current_group) >= 2:
            incident_groups.append(current_group)
        
        # Create or update incidents
        new_incidents = []
        for group in incident_groups:
            incident = await self._create_incident_from_group(group)
            new_incidents.append(incident)
        
        return new_incidents

    async def _create_incident_from_group(
        self, anomalies: List[Anomaly]
    ) -> Incident:
        """Create an incident from a group of correlated anomalies."""
        # Calculate severity (average of anomaly severities)
        avg_severity = sum(a.severity for a in anomalies) / len(anomalies)
        
        # Identify affected services
        affected_services = list(set(a.source for a in anomalies))
        
        # Generate title
        anomaly_types = set(a.anomaly_type.value for a in anomalies)
        title = f"Correlated {', '.join(anomaly_types)} across {len(affected_services)} service(s)"
        
        # Generate description
        description = (
            f"Multiple anomalies detected within a short time window:\n"
            f"- {len(anomalies)} anomalies\n"
            f"- Affected services: {', '.join(affected_services)}\n"
            f"- Time span: {(anomalies[-1].timestamp - anomalies[0].timestamp).total_seconds() / 60:.1f} minutes"
        )
        
        incident = Incident(
            id=str(uuid4()),
            title=title,
            description=description,
            status=IncidentStatus.OPEN,
            severity=avg_severity,
            affected_services=affected_services,
            related_anomalies=[a.id for a in anomalies],
        )
        
        logger.info(f"Created incident {incident.id} from {len(anomalies)} anomalies")
        return incident


class AIObservabilityEngine:
    """Main AI engine coordinating all analysis components."""

    def __init__(self, storage: ObservabilityStorage):
        """Initialize AI engine with storage backend."""
        self.storage = storage
        self.anomaly_detector = AnomalyDetector(sensitivity=3.0)
        self.predictor = PredictiveAnalyzer()
        self.rca_analyzer = RootCauseAnalyzer()
        self.correlator = IncidentCorrelator(correlation_window_minutes=15)
        
        logger.info("AI Observability Engine initialized")

    async def run_analysis_cycle(self) -> Dict[str, any]:
        """Run a complete analysis cycle.
        
        Returns:
            Summary of analysis results
        """
        logger.info("Starting analysis cycle")
        results = {
            "anomalies_detected": 0,
            "predictions_generated": 0,
            "incidents_created": 0,
            "incidents_analyzed": 0,
        }
        
        try:
            # 1. Detect anomalies in recent metrics
            recent_time = datetime.utcnow() - timedelta(hours=1)
            metrics = await self.storage.get_metrics(start_time=recent_time)
            
            if metrics:
                anomalies = await self.anomaly_detector.detect_anomalies(
                    metrics, window_size=20
                )
                
                for anomaly in anomalies:
                    await self.storage.store_anomaly(anomaly)
                results["anomalies_detected"] = len(anomalies)
                
                # 2. Correlate anomalies into incidents
                if anomalies:
                    existing_incidents = await self.storage.get_incidents(
                        status="open"
                    )
                    new_incidents = await self.correlator.correlate_anomalies(
                        anomalies, existing_incidents
                    )
                    
                    for incident in new_incidents:
                        await self.storage.store_incident(incident)
                    results["incidents_created"] = len(new_incidents)
            
            # 3. Generate predictions for key metrics
            # Group metrics by name
            metric_groups: Dict[str, List[MetricEntry]] = defaultdict(list)
            for metric in metrics:
                metric_groups[metric.name].append(metric)
            
            for name, metric_list in metric_groups.items():
                prediction = await self.predictor.predict_metric(
                    metric_list, horizon_minutes=60
                )
                if prediction:
                    await self.storage.store_prediction(prediction)
                    results["predictions_generated"] += 1
            
            # 4. Perform RCA on open incidents
            open_incidents = await self.storage.get_incidents(status="open")
            for incident in open_incidents[:5]:  # Analyze top 5
                if not incident.root_cause:
                    root_cause = await self.rca_analyzer.analyze_incident(
                        incident, self.storage
                    )
                    await self.storage.update_incident(
                        incident.id, root_cause=root_cause
                    )
                    results["incidents_analyzed"] += 1
            
            logger.info(f"Analysis cycle completed: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Error in analysis cycle: {e}", exc_info=True)
            return results

"""Offline BTC-M1 supervisory analytics with DNA-inspired recovery orchestration.

Synthetic or imported test telemetry only. This module has no hardware,
wallet, mining-pool, network, OS, or production update-system integrations.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional
import math

from tools.btc_m1_dna_security import (
    CandidateRoute, DNAInspiredSecurityController, SecurityEvent, WalkerState,
)


@dataclass(frozen=True)
class MinerModuleTelemetry:
    module_id: str
    hashrate_th_s: float
    power_kw: float
    temperature_c: float
    clock_mhz: float
    timestamp_s: float
    configuration_digest: str = "baseline"


class BTCM1Supervisor:
    """Aggregate virtual module telemetry and raise explainable research alerts."""

    def __init__(
        self,
        *,
        power_budget_kw: float,
        thermal_limit_c: float,
        expected_configuration_digest: str,
        hashrate_drop_fraction: float = 0.15,
    ):
        for name, value in (
            ("power_budget_kw", power_budget_kw),
            ("thermal_limit_c", thermal_limit_c),
            ("hashrate_drop_fraction", hashrate_drop_fraction),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"{name} must be finite numeric input")
        if power_budget_kw <= 0 or thermal_limit_c <= 0:
            raise ValueError("power and thermal limits must be positive")
        if not 0 < hashrate_drop_fraction < 1:
            raise ValueError("hashrate_drop_fraction must be between 0 and 1")
        if not expected_configuration_digest:
            raise ValueError("expected_configuration_digest is required")
        self.power_budget_kw = float(power_budget_kw)
        self.thermal_limit_c = float(thermal_limit_c)
        self.expected_configuration_digest = expected_configuration_digest
        self.hashrate_drop_fraction = float(hashrate_drop_fraction)
        self._latest: dict[str, MinerModuleTelemetry] = {}
        self._baseline_hashrate: Optional[float] = None
        self.alerts: list[dict] = []
        self.dna_controller: Optional[DNAInspiredSecurityController] = None

    def ingest(self, sample: MinerModuleTelemetry) -> dict:
        numeric = (
            sample.hashrate_th_s, sample.power_kw, sample.temperature_c,
            sample.clock_mhz, sample.timestamp_s,
        )
        if not sample.module_id or any(
            isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
            for v in numeric
        ):
            raise ValueError("telemetry requires module id and finite numeric readings")
        if min(sample.hashrate_th_s, sample.power_kw, sample.clock_mhz) < 0:
            raise ValueError("hashrate, power, and clock cannot be negative")
        self._latest[sample.module_id] = sample
        summary = self.summary()
        module_alerts = []
        if summary["total_power_kw"] > self.power_budget_kw:
            module_alerts.append("power_budget_exceeded")
        if summary["max_temperature_c"] > self.thermal_limit_c:
            module_alerts.append("thermal_limit_exceeded")
        if self._baseline_hashrate is None and summary["total_hashrate_th_s"] > 0:
            self._baseline_hashrate = summary["total_hashrate_th_s"]
        elif self._baseline_hashrate:
            if summary["total_hashrate_th_s"] < self._baseline_hashrate * (1 - self.hashrate_drop_fraction):
                module_alerts.append("hashrate_drop")
        if sample.configuration_digest != self.expected_configuration_digest:
            module_alerts.append("configuration_integrity_mismatch")
        for code in module_alerts:
            alert = {
                "module_id": sample.module_id,
                "code": code,
                "timestamp_s": sample.timestamp_s,
                "severity": 8 if code == "configuration_integrity_mismatch" else 5,
            }
            self.alerts.append(alert)
        return {"summary": summary, "alerts": module_alerts}

    def summary(self) -> dict:
        samples = list(self._latest.values())
        total_hash = sum(s.hashrate_th_s for s in samples)
        total_power = sum(s.power_kw for s in samples)
        return {
            "module_count": len(samples),
            "total_hashrate_th_s": total_hash,
            "total_power_kw": total_power,
            "system_efficiency_j_per_th": (
                total_power * 1000.0 / total_hash if total_hash > 0 else None
            ),
            "max_temperature_c": max((s.temperature_c for s in samples), default=None),
            "mean_clock_mhz": (
                sum(s.clock_mhz for s in samples) / len(samples) if samples else None
            ),
            "measurement_boundary": "virtual miner modules; facility overhead excluded",
            "physical_hardware_connected": False,
        }

    def begin_dna_recovery(
        self,
        *,
        event_id: str,
        current_version: str,
        candidate_routes: Iterable[CandidateRoute],
        post_switch_health_passed: bool,
    ) -> dict:
        """Run the DNA five-stage recovery model in memory; never changes host code."""
        controller = DNAInspiredSecurityController(current_version)
        controller.attach()
        controller.recognize(SecurityEvent(
            event_id=event_id,
            kind="configuration_integrity_mismatch",
            severity=8,
            observed_at=0.0,
            detail="Supervisor observed a configuration digest mismatch.",
        ))
        try:
            controller.stage(candidate_routes)
            controller.release()
            controller.reattach(post_switch_health_passed)
        except RuntimeError:
            self.dna_controller = controller
            return controller.snapshot()
        self.dna_controller = controller
        return controller.snapshot()

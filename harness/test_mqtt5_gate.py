#!/usr/bin/env python3
"""CONN5 acceptance vectors against the reference decision model.

Vectors CONN5-V1..V4 from docs/mqtt5-broker-negotiation-gate.md.
These prove the gate's decision logic only; they are not broker
or Home Assistant compatibility evidence (that is HM2/EoSim).
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mqtt5_gate import (  # noqa: E402
    MAX_CONNECT_ATTEMPTS,
    BrokerDeclaration,
    check_discovery_survival,
    check_dual_version,
    check_session_history,
    evaluate_declaration,
    on_connect_refused,
)

DUAL = BrokerDeclaration(
    broker_id="bench-broker",
    ha_facing_versions=("5",),
    device_leg_versions=("3.1.1",),
    retained_discovery=True,
    discovery_prefix="homeassistant",
)


class Conn5Vectors(unittest.TestCase):
    def test_v1_311_only_broker_fails_with_alarm_no_fallback(self):
        decl = BrokerDeclaration(
            broker_id="legacy",
            ha_facing_versions=("3.1.1",),
            device_leg_versions=("3.1.1",),
            retained_discovery=True,
            discovery_prefix="homeassistant",
        )
        verdict = evaluate_declaration(decl)
        self.assertFalse(verdict.deployable)
        self.assertEqual(verdict.state, "mqtt5_not_declared_ha_leg")
        self.assertTrue(verdict.alarm)
        self.assertFalse(verdict.fallback_allowed)
        refused = on_connect_refused(attempt=1, reason="connack refusal")
        self.assertEqual(refused.state, "mqtt5_connect_refused")
        self.assertFalse(refused.fallback_allowed)
        self.assertEqual(refused.detail["retry_after_seconds"], 5)

    def test_v2_dual_version_coexistence_passes(self):
        verdict = check_dual_version(DUAL, ha_negotiated="5",
                                     device_negotiated="3.1.1")
        self.assertTrue(verdict.deployable)
        self.assertEqual(verdict.state, "ready")

    def test_v3_mid_session_downgrade_alarms(self):
        verdict = check_session_history(["5", "5", "3.1.1"])
        self.assertFalse(verdict.deployable)
        self.assertEqual(verdict.state, "mqtt5_downgrade_detected")
        self.assertFalse(verdict.fallback_allowed)
        self.assertTrue(check_session_history(["5", "5"]).deployable)

    def test_v4_discovery_survives_restart_and_ha_upgrade(self):
        before = {
            "homeassistant/sensor/a/config": b'{"unique_id":"a"}',
            "homeassistant/switch/b/config": b'{"unique_id":"b"}',
        }
        self.assertTrue(
            check_discovery_survival(before, dict(before)).deployable)
        after = {"homeassistant/sensor/a/config": b'{"unique_id":"a"}'}
        verdict = check_discovery_survival(before, after)
        self.assertFalse(verdict.deployable)
        self.assertEqual(verdict.state, "discovery_not_surviving")
        self.assertEqual(verdict.detail["missing"],
                         ["homeassistant/switch/b/config"])


class Conn5Negatives(unittest.TestCase):
    def test_undeclared_is_not_deployable(self):
        verdict = evaluate_declaration(None)
        self.assertFalse(verdict.deployable)
        self.assertEqual(verdict.state, "undeclared_not_deployable")

    def test_retained_discovery_must_be_declared(self):
        decl = BrokerDeclaration(
            broker_id="no-retained",
            ha_facing_versions=("5",),
            device_leg_versions=("3.1.1",),
            retained_discovery=False,
            discovery_prefix="homeassistant",
        )
        verdict = evaluate_declaration(decl)
        self.assertFalse(verdict.deployable)
        self.assertEqual(verdict.state, "retained_discovery_not_declared")

    def test_retry_is_bounded_and_exhaustion_keeps_alarm(self):
        delays = [on_connect_refused(a).detail["retry_after_seconds"]
                  for a in range(1, MAX_CONNECT_ATTEMPTS + 1)]
        self.assertEqual(delays, sorted(delays))
        self.assertTrue(all(d <= 300 for d in delays))
        exhausted = on_connect_refused(MAX_CONNECT_ATTEMPTS + 1)
        self.assertTrue(exhausted.detail["exhausted"])
        self.assertIsNone(exhausted.detail["retry_after_seconds"])
        self.assertTrue(exhausted.alarm)
        self.assertFalse(exhausted.fallback_allowed)


if __name__ == "__main__":
    unittest.main()

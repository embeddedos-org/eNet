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
    RETRY_CAP_SECONDS,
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
        # At most 5 CONNECT attempts total: refusals of attempts 1-4
        # schedule the next attempt after exactly 5/10/20/40 s;
        # refusal of attempt 5 stops -- no 6th connect is scheduled.
        self.assertEqual(MAX_CONNECT_ATTEMPTS, 5)
        delays = [on_connect_refused(a).detail["retry_after_seconds"]
                  for a in range(1, MAX_CONNECT_ATTEMPTS)]
        self.assertEqual(delays, [5, 10, 20, 40])
        # Cap is a ceiling on any single wait; the schedule stays
        # below it (longest wait 40 s < 300 s cap).
        self.assertTrue(all(d <= RETRY_CAP_SECONDS for d in delays))
        for attempt in (MAX_CONNECT_ATTEMPTS, MAX_CONNECT_ATTEMPTS + 1):
            exhausted = on_connect_refused(attempt)
            self.assertTrue(exhausted.detail["exhausted"])
            self.assertIsNone(exhausted.detail["retry_after_seconds"])
            self.assertTrue(exhausted.alarm)
            self.assertFalse(exhausted.fallback_allowed)
            self.assertFalse(exhausted.deployable)


class Conn5BlockingRegressions(unittest.TestCase):
    """Second-look blocking findings B1-B4, pinned."""

    def decl(self, **overrides):
        fields = dict(
            broker_id="bench-broker",
            ha_facing_versions=("5",),
            device_leg_versions=("3.1.1",),
            retained_discovery=True,
            discovery_prefix="homeassistant",
        )
        fields.update(overrides)
        return BrokerDeclaration(**fields)

    # B1: added topics alarm; empty before snapshot is not surviving.
    def test_b1_added_discovery_topic_alarms(self):
        before = {"homeassistant/sensor/a/config": b'{"unique_id":"a"}'}
        after = dict(before)
        after["homeassistant/sensor/new/config"] = b'{"unique_id":"new"}'
        verdict = check_discovery_survival(before, after)
        self.assertFalse(verdict.deployable)
        self.assertEqual(verdict.state, "discovery_not_surviving")
        self.assertEqual(verdict.detail["added"],
                         ["homeassistant/sensor/new/config"])
        self.assertEqual(verdict.detail["missing"], [])
        self.assertEqual(verdict.detail["changed"], [])

    def test_b1_empty_before_snapshot_is_not_surviving(self):
        for after in ({}, {"homeassistant/sensor/a/config": b"{}"}):
            verdict = check_discovery_survival({}, after)
            self.assertFalse(verdict.deployable)
            self.assertEqual(verdict.state, "discovery_not_surviving")
            self.assertTrue(verdict.detail["empty_before"])

    def test_b1_changed_payload_alarms(self):
        before = {"homeassistant/sensor/a/config": b'{"unique_id":"a"}'}
        after = {"homeassistant/sensor/a/config": b'{"unique_id":"z"}'}
        verdict = check_discovery_survival(before, after)
        self.assertFalse(verdict.deployable)
        self.assertEqual(verdict.detail["changed"],
                         ["homeassistant/sensor/a/config"])

    # B2: device_leg_version_not_declared is a named, documented state.
    def test_b2_undeclared_device_leg_version_alarms(self):
        verdict = check_dual_version(DUAL, ha_negotiated="5",
                                     device_negotiated="5")
        self.assertFalse(verdict.deployable)
        self.assertEqual(verdict.state, "device_leg_version_not_declared")
        self.assertTrue(verdict.alarm)
        self.assertFalse(verdict.fallback_allowed)

    # B4: malformed declarations never return ready.
    def test_b4_malformed_declarations_never_ready(self):
        cases = [
            # (overrides, expected state)
            ({"broker_id": ""}, "malformed_declaration_not_deployable"),
            ({"broker_id": "   "}, "malformed_declaration_not_deployable"),
            ({"broker_id": None}, "malformed_declaration_not_deployable"),
            ({"discovery_prefix": ""},
             "retained_discovery_not_declared"),
            ({"discovery_prefix": "   "},
             "retained_discovery_not_declared"),
            ({"discovery_prefix": None},
             "malformed_declaration_not_deployable"),
            ({"device_leg_versions": ()},
             "malformed_declaration_not_deployable"),
            ({"device_leg_versions": "3.1.1"},
             "malformed_declaration_not_deployable"),
            ({"retained_discovery": "yes"},
             "malformed_declaration_not_deployable"),
            ({"retained_discovery": 1},
             "malformed_declaration_not_deployable"),
            ({"retained_discovery": None},
             "malformed_declaration_not_deployable"),
            # Bare strings: "5" in "15" substring matching must not pass.
            ({"ha_facing_versions": "5"},
             "malformed_declaration_not_deployable"),
            ({"ha_facing_versions": "15"},
             "malformed_declaration_not_deployable"),
            ({"ha_facing_versions": "5.0"},
             "malformed_declaration_not_deployable"),
            # Exact membership: "15" / "5.0" entries are not MQTT 5.
            ({"ha_facing_versions": ("15",)}, "mqtt5_not_declared_ha_leg"),
            ({"ha_facing_versions": ("5.0",)}, "mqtt5_not_declared_ha_leg"),
            ({"ha_facing_versions": (5,)},
             "malformed_declaration_not_deployable"),
            ({"ha_facing_versions": ()}, "mqtt5_not_declared_ha_leg"),
        ]
        for overrides, state in cases:
            with self.subTest(overrides=overrides):
                verdict = evaluate_declaration(self.decl(**overrides))
                self.assertFalse(verdict.deployable)
                self.assertNotEqual(verdict.state, "ready")
                self.assertEqual(verdict.state, state)
                self.assertTrue(verdict.alarm)

    def test_b4_well_formed_declaration_still_ready(self):
        verdict = evaluate_declaration(self.decl())
        self.assertTrue(verdict.deployable)
        self.assertEqual(verdict.state, "ready")

    # Advisory: any non-5 HA-leg history entry alarms, even before
    # the first 5; a history with no 5 never negotiated MQTT 5.
    def test_session_history_any_non5_entry_alarms(self):
        for history in (["3.1.1", "5"], ["5", "3.1.1"], ["5", None]):
            verdict = check_session_history(history)
            self.assertFalse(verdict.deployable)
            self.assertEqual(verdict.state, "mqtt5_downgrade_detected")
        for history in ([], ["3.1.1"], ["3.1.1", "3.1.1"]):
            verdict = check_session_history(history)
            self.assertFalse(verdict.deployable)
            self.assertEqual(verdict.state, "mqtt5_not_declared_ha_leg")
        self.assertTrue(check_session_history(["5"]).deployable)


if __name__ == "__main__":
    unittest.main()

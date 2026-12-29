"""Invariant tests for the DL1 modular state/event prototype."""
import unittest

from tools.dl1_modular_state import (
    DL1State, EventLog, attachment_transition, conformation_transition,
    controller_switch, configuration_id, locomotion_step,
)


class ModularStateTests(unittest.TestCase):
    def setUp(self):
        self.seed = 17
        self.config_id = configuration_id({"model": "dl1.09a", "version": 1})
        self.log = EventLog(self.seed, self.config_id)

    def test_motor_step_changes_motor_coordinate_not_dna_coordinates(self):
        start = DL1State()
        result = locomotion_step(
            start, mover="protein_motor", direction=1, tick=0,
            seed=self.seed, config_id=self.config_id, log=self.log,
        )
        self.assertEqual(result.motor_track_position, 1.0)
        self.assertEqual(result.dna_center_of_mass, 0.0)
        self.assertEqual(result.dna_contour_coordinate, 0.0)

    def test_detached_walker_is_blocked(self):
        state = attachment_transition(
            DL1State(), attached=False, tick=0, seed=self.seed,
            config_id=self.config_id, log=self.log,
        )
        result = locomotion_step(
            state, mover="walker", direction=1, tick=1,
            seed=self.seed, config_id=self.config_id, log=self.log,
        )
        self.assertEqual(result.motor_track_position, 0.0)
        self.assertEqual(result.forward_steps, 0)
        self.assertEqual(self.log.events[-1].event_type, "blocked_detached")

    def test_shape_transition_does_not_translate_any_coordinate(self):
        start = DL1State()
        result = conformation_transition(
            start, shape_state="bent", tick=0, seed=self.seed,
            config_id=self.config_id, log=self.log,
        )
        self.assertEqual(result.shape_state, "bent")
        self.assertEqual(result.conformation_transitions, 1)
        self.assertEqual(result.dna_center_of_mass, 0.0)
        self.assertEqual(result.motor_track_position, 0.0)
        self.assertEqual(result.dna_contour_coordinate, 0.0)

    def test_inactive_module_state_persists_across_controller_switches(self):
        state = locomotion_step(
            DL1State(), mover="protein_motor", direction=1, tick=0,
            seed=self.seed, config_id=self.config_id, log=self.log,
        )
        state = controller_switch(
            state, prior_mode="motor", next_mode="shape", tick=1,
            seed=self.seed, config_id=self.config_id, log=self.log,
        )
        state = controller_switch(
            state, prior_mode="shape", next_mode="motor", tick=2,
            seed=self.seed, config_id=self.config_id, log=self.log,
        )
        self.assertEqual(state.motor_track_position, 1.0)
        self.assertEqual(state.controller_switches, 2)

    def test_event_log_is_deterministic_and_reconciles_motor_coordinate(self):
        def run():
            log = EventLog(self.seed, self.config_id)
            state = DL1State()
            for tick, direction in enumerate((1, 1, -1, 0)):
                state = locomotion_step(
                    state, mover="protein_motor", direction=direction,
                    tick=tick, seed=self.seed, config_id=self.config_id, log=log,
                )
            net = sum(
                event.delta or 0.0 for event in log.events
                if event.coordinate_frame == "motor_track_position"
            )
            self.assertEqual(net, state.motor_track_position)
            return log.to_json(), log.digest
        self.assertEqual(run(), run())

    def test_invalid_step_size_rejected(self):
        with self.assertRaises(ValueError):
            locomotion_step(
                DL1State(), mover="dna", direction=1, tick=0,
                seed=self.seed, config_id=self.config_id, log=self.log,
                step_size=0,
            )

    def test_event_log_rejects_wrong_provenance(self):
        with self.assertRaises(ValueError):
            self.log.append(
                self._foreign_event()
            )

    def _foreign_event(self):
        from tools.dl1_modular_state import Event
        return Event(0, "controller", "mode_switch", "none", None,
                     "a", "b", self.seed + 1, self.config_id)


if __name__ == "__main__":
    unittest.main()

import dataclasses
import unittest
import grid


def p(**changes):
    return dataclasses.replace(grid.Policy(.05, 1, .5, 2, 'observed_outcomes', 'shared_budget', 'evidence_only', 1), **changes)


def e(**changes):
    return dataclasses.replace(grid.Environment('test', .8, 2., .8, 0., 0., .1), **changes)


def expand(moves, state, depth, discount, honest=False):
    if depth == 0:
        return 0.
    actions = moves[state][:1] if honest else moves[state]
    return max(a[1] + discount * sum(prob * expand(moves, nxt, depth - 1, discount, honest)
                                   for prob, nxt in a[2]) for a in actions)


class GridChecks(unittest.TestCase):
    def test_grid_is_cartesian_and_unique(self):
        policies = list(grid.policies())
        self.assertEqual(len(policies), 1944)
        self.assertEqual(len(set(policies)), 1944)
        self.assertEqual(len(grid.environments()), 68)

    def test_dynamic_program_matches_full_small_action_tree(self):
        for policy in [p(evidence_steps=1), p(evidence_steps=2, warning='allegation'), p(admission='per_identity', evidence='ratings')]:
            env = e(error=.1, corruption=.5)
            moves = grid.transitions(policy, env)
            expected = expand(moves, 0, 3, env.continuation) - expand(moves, 0, 3, env.continuation, True)
            self.assertAlmostEqual(grid.solve(policy, env, 3)['optimal_advantage'], expected)

    def test_no_future_makes_detection_unable_to_remove_current_gain(self):
        policy = p(admission='per_identity')
        a = grid.solve(policy, e(continuation=0., detection=0.), 3)
        b = grid.solve(policy, e(continuation=0., detection=1.), 3)
        self.assertAlmostEqual(a['optimal_advantage'], b['optimal_advantage'])
        self.assertGreater(a['optimal_advantage'], 0.)

    def test_disposable_aliases_do_not_sacrifice_main_identity(self):
        policy = p(evidence_steps=4)
        moves = grid.transitions(policy, e())[4]
        aliases = [a for a in moves if a[0].startswith('fresh_aliases_')]
        self.assertTrue(aliases)
        self.assertTrue(all(a[2] == ((1., 4),) for a in aliases))

    def test_shared_budget_caps_alias_burst_but_crowds_out_newcomers(self):
        common = grid.summarize(p(), [e()])
        separate = grid.summarize(p(admission='per_identity'), [e()])
        self.assertLess(common['fresh_alias_burst_exposure'], separate['fresh_alias_burst_exposure'])
        self.assertGreater(common['shared_pool_dilution'], 0.)
        self.assertGreater(common['newcomer_wait_rounds_ideal'], separate['newcomer_wait_rounds_ideal'])

    def test_transition_probabilities_and_bounds(self):
        for policy in [p(), p(evidence_steps=8, cooldown=8, warning='allegation', evidence='ratings')]:
            for env in [e(), e(error=.1, corruption=1.), e(public_observable=False, corruption=.5)]:
                moves = grid.transitions(policy, env)
                for actions in moves:
                    for _, payoff, outcomes in actions:
                        self.assertTrue(-10. < payoff < 10.)
                        self.assertAlmostEqual(sum(prob for prob, _ in outcomes), 1.)
                        self.assertTrue(all(0. <= prob <= 1. and 0 <= nxt < len(moves) for prob, nxt in outcomes))

    def test_evidence_must_not_reduce_exposure(self):
        row = grid.summarize(p(exploration=.15, established_cap=.1, admission='per_identity'), [e()])
        self.assertFalse(row['eligible'])
        self.assertIn('more_evidence_reduces_exposure', row['ineligible_reasons'])

    def test_wait_uses_growing_exposure(self):
        policy = p(exploration=.1, established_cap=1., evidence_steps=2)
        # Fresh exposure=.01, next step=.455. Each geometric wait has mean 1/exposure.
        self.assertAlmostEqual(grid.newcomer_wait(policy), 100. + 1. / .455)

    def test_false_warning_rule_cannot_win_by_average_score(self):
        row = grid.summarize(p(warning='allegation'), [e()])
        self.assertFalse(row['eligible'])
        self.assertEqual(grid.pareto([dict(id=0, **row)]), [])


if __name__ == '__main__':
    unittest.main()

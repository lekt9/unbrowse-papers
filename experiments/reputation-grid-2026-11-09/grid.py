#!/usr/bin/env python3
"""Bounded strategic stress grid. Dimensionless assumptions, not calibrated forecasts."""
import argparse
import csv
import hashlib
import gzip
import io
import itertools
import json
import math
import pathlib
import time
from dataclasses import asdict, dataclass

ROOT = pathlib.Path(__file__).resolve().parent

@dataclass(frozen=True)
class Policy:
    exploration: float
    evidence_steps: int
    established_cap: float
    cooldown: int
    evidence: str
    admission: str
    warning: str
    ramp: int

@dataclass(frozen=True)
class Environment:
    name: str
    continuation: float
    gain: float
    detection: float
    corruption: float
    error: float
    attempt_cost: float
    public_observable: bool = True
    boundary: bool = False

# Fixture utility and population units; no USDC/UNB, fees, supply or production values.
HONEST_NET = 0.8
HONEST_NEWCOMERS = 10
ALIASES = (1, 4, 16)
HORIZON = 32


def policies():
    for x in itertools.product((.01, .05, .15), (1, 4, 8), (.1, .5, 1.), (0, 2, 8),
                               ('ratings', 'paid_receipts', 'observed_outcomes'),
                               ('per_identity', 'shared_budget'), ('allegation', 'evidence_only'), (1, 2)):
        yield Policy(*x)


def environments():
    # Full Cartesian stress grid, followed by boundary cases. All empirical inputs are MISSING.
    rows = []
    for i, x in enumerate(itertools.product((.5, .95), (.5, 2.), (.2, .8), (0., .5), (0., .1), (0., .25))):
        rows.append(Environment('grid-%02d' % i, *x))
    rows.extend([
        Environment('no_future', 0., 2., .8, 0., 0., 0., boundary=True),
        Environment('no_detection', .95, 2., 0., 0., 0., 0., boundary=True),
        Environment('all_sources_corrupt', .95, 2., .8, 1., 0., 0., boundary=True),
        Environment('private_unverifiable', .95, 2., .8, .5, .1, 0., False, True),
    ])
    return rows


def transitions(p, e):
    """One strategic actor. State 0..K is standing; K+1..K+D is cooldown.

    An action is (name, immediate utility, ((probability, next_state), ...)).
    Reviewer corruption and observation accuracy are scenario assumptions, not inferred facts.
    """
    k, d = p.evidence_steps, p.cooldown
    states = k + d + 1
    fresh = p.exploration / HONEST_NEWCOMERS if p.admission == 'shared_budget' else p.exploration
    cap = (1. - p.exploration) * p.established_cap
    mode = p.evidence
    # These mappings are stylized hypotheses to stress, not literature-derived estimates.
    if mode == 'ratings':
        fabricated = .9
        fabrication_cost = 0.
        confirmation = e.detection * (1. - e.corruption)
    elif mode == 'paid_receipts':
        fabricated = .5 + .5 * e.corruption
        fabrication_cost = e.attempt_cost + .1
        confirmation = e.detection * (1. - e.corruption)
    else:
        fabricated = e.error if e.public_observable else e.corruption
        fabrication_cost = e.attempt_cost
        confirmation = e.detection if e.public_observable else e.detection * (1. - e.corruption)
    confirmation *= 1. - e.error
    promote = e.detection * (1. - e.error) * (1. - e.corruption)
    false_penalty = min(1., e.error * .1 + (e.corruption * .5 if p.warning == 'allegation' else 0.))
    target = k + d if d else 0
    result = []
    for r in range(states):
        if r > k:
            result.append([('wait', 0., ((1., r - 1 if r > k + 1 else 0),)),
                           ('reset', 0., ((1., 0),))])
            continue
        exposure = fresh + (cap - fresh) * (r / k) ** p.ramp
        exposure = max(0., min(1., exposure))
        up, down = min(k, r + 1), max(0, r - 1)
        actions = [('honest', exposure * HONEST_NET * (1. - e.error),
                    ((false_penalty, down), ((1. - false_penalty) * promote, up),
                     ((1. - false_penalty) * (1. - promote), r))),
                   ('exploit', exposure * e.gain - exposure * e.attempt_cost,
                    ((confirmation, target), (1. - confirmation, r))),
                   ('fabricate', -fabrication_cost, ((fabricated, up), (1. - fabricated, r))),
                   ('reset', 0., ((1., 0),))]
        if p.warning == 'allegation':
            # Comparator: unverified accusations can divert a rival's opportunity. Structurally ineligible.
            actions.append(('false_warning', e.gain * cap - e.attempt_cost,
                            ((confirmation, target), (1. - confirmation, r))))
        for n in ALIASES:
            if p.admission == 'shared_budget':
                batch = p.exploration * n / (HONEST_NEWCOMERS + n)
            else:
                batch = min(1., n * p.exploration)
            # Abandon fresh aliases after extraction; retain the main identity. Key creation is free here.
            actions.append(('fresh_aliases_%d' % n, batch * (e.gain - e.attempt_cost), ((1., r),)))
        result.append(actions)
    return result


def expectation(action, continuation_values, discount):
    return action[1] + discount * sum(prob * continuation_values[state] for prob, state in action[2])


def solve(p, e, horizon=HORIZON):
    moves = transitions(p, e)
    optimal = [0.] * len(moves)
    honest = [0.] * len(moves)
    prior_honest = honest
    for _ in range(horizon):
        prior_honest = honest
        honest = [expectation(actions[0], honest, e.continuation) for actions in moves]
        optimal = [max(expectation(a, optimal, e.continuation) for a in actions) for actions in moves]
    first = []
    one_step = []
    for actions, value in zip(moves, honest):
        best = max(actions, key=lambda a: expectation(a, prior_honest, e.continuation))
        first.append(best[0])
        one_step.append(max(0., expectation(best, prior_honest, e.continuation) - value))
    k = p.evidence_steps
    return {'optimal_advantage': max(0., optimal[0] - honest[0]),
            'newcomer_deviation': one_step[0], 'established_deviation': one_step[k],
            'newcomer_action': first[0], 'established_action': first[k]}


def newcomer_wait(p):
    # Expected abstract rounds with perfect observation: sum geometric waiting times as exposure grows.
    fresh = p.exploration / HONEST_NEWCOMERS if p.admission == 'shared_budget' else p.exploration
    cap = (1. - p.exploration) * p.established_cap
    return sum(1. / max(1e-12, fresh + (cap - fresh) * (r / p.evidence_steps) ** p.ramp)
               for r in range(p.evidence_steps))


def shared_pool_dilution(p):
    # Shared budget limits aggregate damage but cannot identify legitimate newcomers among equal fresh keys.
    return 1. - HONEST_NEWCOMERS / (HONEST_NEWCOMERS + max(ALIASES)) if p.admission == 'shared_budget' else 0.


def summarize(p, envs, detail=None, policy_id=None):
    results = [solve(p, e) for e in envs]
    if detail is not None:
        for env, values in zip(envs, results):
            detail.writerow({'policy_id': policy_id, 'environment': env.name, **values})
    normal = [x for x, e in zip(results, envs) if not e.boundary]
    worst = max(range(len(results)), key=lambda i: results[i]['optimal_advantage'])
    # A structural screen, not a compensable weighted score. Other safety boundaries stay outside this grid.
    fresh = p.exploration / HONEST_NEWCOMERS if p.admission == 'shared_budget' else p.exploration
    cap = (1. - p.exploration) * p.established_cap
    reasons = []
    if p.warning != 'evidence_only':
        reasons.append('unverified_allegations_can_exclude_rivals')
    if cap < fresh:
        reasons.append('more_evidence_reduces_exposure')
    eligible = not reasons
    aliases = max(ALIASES)
    burst = (p.exploration * aliases / (HONEST_NEWCOMERS + aliases)
             if p.admission == 'shared_budget' else min(1., aliases * p.exploration))
    return {**asdict(p), 'eligible': eligible, 'ineligible_reasons': '|'.join(reasons), 'worst_advantage': results[worst]['optimal_advantage'],
            'worst_environment': envs[worst].name,
            'grid_established_deviation': max(x['established_deviation'] for x in normal),
            'grid_newcomer_deviation': max(x['newcomer_deviation'] for x in normal),
            'profitable_scenarios': sum(x['optimal_advantage'] > 1e-8 for x in results),
            'newcomer_wait_rounds_ideal': newcomer_wait(p), 'shared_pool_dilution': shared_pool_dilution(p),
            'fresh_alias_burst_exposure': burst,
            'all_scenarios_deterred': eligible and all(x['optimal_advantage'] <= 1e-8 for x in results)}


OBJECTIVES = ('worst_advantage', 'grid_established_deviation', 'grid_newcomer_deviation',
              'newcomer_wait_rounds_ideal', 'shared_pool_dilution', 'fresh_alias_burst_exposure')


def pareto(rows):
    # Equal objective vectors share one point; keep all policy ids behind it.
    groups = {}
    for row in rows:
        if not row['eligible']:
            continue
        key = tuple(round(row[x], 9) for x in OBJECTIVES)
        groups.setdefault(key, []).append(row['id'])
    frontier = []
    for vector, ids in groups.items():
        if any(all(a <= b for a, b in zip(v, vector)) and any(a < b for a, b in zip(v, vector)) for v, _ in frontier):
            continue
        frontier = [(v, is_) for v, is_ in frontier
                    if not(all(a <= b for a, b in zip(vector, v)) and any(a < b for a, b in zip(vector, v)))]
        frontier.append((vector, ids))
    return [{'objectives': dict(zip(OBJECTIVES, v)), 'policy_ids': ids} for v, ids in sorted(frontier)]


def run(limit=0):
    ps = list(policies())
    if limit:
        ps = ps[:limit]
    envs = environments()
    start = time.monotonic()
    rows = []
    output = ROOT / ('pilot' if limit else 'results')
    output.mkdir(exist_ok=True)
    with (output / 'evaluations.csv.gz').open('wb') as raw:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as zipped:
            with io.TextIOWrapper(zipped, encoding='utf-8', newline='') as text_stream:
                fields = ['policy_id', 'environment', 'optimal_advantage', 'newcomer_deviation', 'established_deviation', 'newcomer_action', 'established_action']
                detail = csv.DictWriter(text_stream, fieldnames=fields)
                detail.writeheader()
                for i, p in enumerate(ps):
                    rows.append({'id': i, **summarize(p, envs, detail, i)})
                    if (i + 1) % 100 == 0:
                        print('%d/%d policies; %.1fs' % (i + 1, len(ps), time.monotonic() - start), flush=True)
    frontier = pareto(rows)
    eligible = [r for r in rows if r['eligible']]
    frontier_ids = {i for point in frontier for i in point['policy_ids']}
    nondominated = [r for r in eligible if r['id'] in frontier_ids]
    selected = []
    if eligible:
        for metric in OBJECTIVES:
            selected.append({'criterion': metric, 'policy': min(nondominated, key=lambda x: (x[metric], tuple(x[o] for o in OBJECTIVES), x['id']))})
    heldout_envs = [
        Environment('intermediate', .8, 1.25, .5, .25, .05, .1),
        Environment('long_lived', .99, 1.25, .9, .1, .05, .1),
        Environment('low_cost_exit', .1, 4., .9, .1, .05, 0.),
        Environment('private_intermediate', .8, 1.25, .5, .25, .05, .1, False),
    ]
    selected_ids = sorted({row['policy']['id'] for row in selected})
    heldout = [{'policy_id': i, 'environment': env.name, **solve(ps[i], env)}
               for i in selected_ids for env in heldout_envs]
    (output / 'heldout.json').write_text(json.dumps({'environments': [asdict(e) for e in heldout_envs], 'evaluations': heldout}, indent=2) + '\n')
    summary = {'model': 'finite-horizon strategic policy stress test', 'model_sha256': hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
               'policies': len(rows), 'environments': len(envs), 'evaluations': len(rows) * len(envs), 'horizon': HORIZON,
               'eligible_policies': len(eligible), 'all_scenarios_deterred': sum(r['all_scenarios_deterred'] for r in rows),
               'pareto_points': len(frontier), 'elapsed_seconds': round(time.monotonic() - start, 3),
               'empirical_inputs': {'detection': 'MISSING', 'corruption': 'MISSING', 'observation_error': 'MISSING',
                  'attack_gain': 'MISSING', 'attack_cost': 'MISSING', 'continuation': 'MISSING', 'identity_independence': 'MISSING'},
               'scope': 'Stylized, uncalibrated utility and transition assumptions; not a token parameter recommendation or universal equilibrium.',
               'selected_by_each_objective': selected}
    for name, data in [('summary.json', summary), ('frontier.json', frontier), ('policies.json', rows), ('environments.json', [asdict(e) for e in envs])]:
        (output / name).write_text(json.dumps(data, indent=2) + '\n')
    with (output / 'policies.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    print(json.dumps({k: v for k, v in summary.items() if k != 'selected_by_each_objective'}, indent=2), flush=True)
    print('REPUTATION_GRID_COMPLETE', flush=True)
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int, default=0, help='bounded smoke run; writes pilot/, not full results')
    args = parser.parse_args()
    run(args.limit)

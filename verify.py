"""Exhaustive finite-state traversal with independent contract predicates."""
import argparse
import json
from collections import deque
from arbiter import Input, VARIANTS, step


def inputs(n):
    # Include reset at every state, not only initialization.
    for reset in (False, True):
        for ready in (False, True):
            for requests in range(1 << n):
                yield Input(requests, ready, reset)


def safety_errors(n, pointer, inp, grant, nxt):
    errors = []
    if not 0 <= nxt < n:
        errors.append('pointer_range')
    if not 0 <= grant < 1 << n or grant.bit_count() > 1:
        errors.append('grant_exclusivity')
    if grant & ~inp.requests:
        errors.append('grant_eligibility')
    if inp.reset:
        if grant != 0 or nxt != 0:
            errors.append('reset')
    elif not inp.ready:
        if grant or nxt != pointer:
            errors.append('backpressure')
    elif not inp.requests:
        if grant or nxt != pointer:
            errors.append('idle')
    elif not grant:
        errors.append('work_conservation')
    return errors


def priority_errors(n, pointer, inp, grant, nxt):
    if inp.reset or not inp.ready or not inp.requests:
        return []
    # Independent specification: rank all active indices by modular distance.
    active = [i for i in range(n) if (inp.requests >> i) & 1]
    selected = min(active, key=lambda i: (i - pointer) % n)
    errors = []
    if grant != 2 ** selected:
        errors.append('cyclic_priority')
    if nxt != (selected + 1) % n:
        errors.append('pointer_update')
    return errors


def trace_to(parent, state, last):
    trace = [last]
    while parent[state] is not None:
        previous, edge = parent[state]
        trace.append(edge)
        state = previous
    return list(reversed(trace))


def check(n, variant='reference', mode='safety'):
    if mode not in ('safety', 'priority', 'bounded_service'):
        raise ValueError('Unknown property group')
    # Monitor all persistent requests simultaneously. Counters count ready
    # opportunities missed while continuously requesting; reset cancels them.
    initial = (0, (0,) * n)
    parent = {initial: None}
    queue = deque([initial])
    edges = 0
    while queue:
        state = queue.popleft()
        pointer, waits = state
        for inp in inputs(n):
            edges += 1
            grant, nxt = step(n, pointer, inp, variant)
            updated = tuple(0 if inp.reset or not (inp.requests >> i) & 1
                            or (grant >> i) & 1 else waits[i] + int(inp.ready)
                            for i in range(n)) if mode == 'bounded_service' else (0,) * n
            if mode == 'safety':
                errors = safety_errors(n, pointer, inp, grant, nxt)
            elif mode == 'priority':
                errors = priority_errors(n, pointer, inp, grant, nxt)
            else:
                errors = [f'bounded_service_requester_{i}' for i, w in enumerate(updated) if w >= n]
            edge = {'pointer': pointer, 'waits': list(waits),
                    'input': inp._asdict(), 'grant': grant, 'next_pointer': nxt,
                    'next_waits': list(updated)}
            if errors:
                return {'n': n, 'variant': variant, 'property': mode,
                        'passed': False, 'states_discovered': len(parent),
                        'transitions_checked': edges, 'errors': errors,
                        'counterexample': trace_to(parent, state, edge)}
            target = (nxt, updated)
            if target not in parent:
                parent[target] = (state, edge)
                queue.append(target)
    return {'n': n, 'variant': variant, 'property': mode,
            'passed': True, 'states_discovered': len(parent),
            'transitions_checked': edges, 'errors': [], 'counterexample': []}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--max-n', type=int, default=4)
    parser.add_argument('--output', default='results.json')
    args = parser.parse_args()
    if not 1 <= args.max_n <= 5:
        parser.error('Supported exhaustive demonstration range: 1..5')
    results = [check(n, variant, mode)
               for n in range(1, args.max_n + 1)
               for variant in VARIANTS
               for mode in ('safety', 'priority', 'bounded_service')]
    with open(args.output, 'w') as f:
        json.dump({'schema': 1, 'results': results}, f, indent=2, sort_keys=True)
        f.write('\n')
    reference = [r for r in results if r['variant'] == 'reference']
    assert all(r['passed'] for r in reference)
    if args.max_n >= 2:
        for v in VARIANTS[1:]:
            assert any(not r['passed'] for r in results if r['variant'] == v)
    print(f'{len(reference)} reference checks passed; {len(results)} total checks recorded')


if __name__ == '__main__':
    main()

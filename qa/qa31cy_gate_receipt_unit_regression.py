#!/usr/bin/env python3
"""Synthetic positive/hostile tests for QA31CY gate receipt validation."""
import copy
import qa31cy_gate_receipt as gate


def main():
    positive = rejected = 0
    for queue in (False, True):
        for before in ([9, 0], [0, 9], [7, -2]):
            for opposite in (False, True):
                end = 0 if queue else -1
                after = list(before)
                if opposite:
                    after[end] = 0 if before[end] else 1
                receipt = {"family": "owner", "opposite": opposite,
                           "gate": [[1, before[end], after[end]]]}
                pre = [[951, 1335], [0, -1], [0, 0], False, queue, False]
                event = ["gate", [951, 1335], pre, queue, list(before), list(after)]
                summary, actual_after = gate.verify_event(event, 1, pre, ord("|"), receipt)
                assert summary == receipt["gate"][0] and actual_after == after
                command = ["command", "|", pre, after, 1, None]
                returned = ["return", "|", pre, after[1:] if not queue else after[:-1], 1, None]
                events = [event, command, returned]
                gate.verify_step_events(events, ord("|"), event)
                walk = ["scanwhile", [951, 1334], [0, -1], 32,
                        [[0, 0], [1530, 2014], True], [951, 1334]]
                events_with_walk = [event, command, returned, walk]
                gate.verify_step_events(events_with_walk, ord("|"), event)
                gate.verify_receipt(receipt, [summary])
                positive += 2
                bad_events = []
                x = copy.deepcopy(events_with_walk); x[3][1] = [951, 1333]; bad_events.append(x)
                x = copy.deepcopy(events_with_walk); x[3][2] = [1, 0]; bad_events.append(x)
                x = copy.deepcopy(events_with_walk); x[3][0] = "get"; bad_events.append(x)
                x = copy.deepcopy(events_with_walk); x.append(copy.deepcopy(walk)); bad_events.append(x)
                x = copy.deepcopy(events_with_walk); x[2], x[3] = x[3], x[2]; bad_events.append(x)
                for bad in bad_events:
                    try:
                        gate.verify_step_events(bad, ord("|"), event)
                    except (ValueError, IndexError, TypeError):
                        rejected += 1
                    else:
                        raise AssertionError("hostile post-dispatch event survived")
                mutations = []
                x = copy.deepcopy(event); x[1] = [951, 1334]; mutations.append(x)
                x = copy.deepcopy(event); x[2][0] = [950, 1335]; mutations.append(x)
                x = copy.deepcopy(event); x[3] = not queue; mutations.append(x)
                x = copy.deepcopy(event); x[4][end] = 0 if x[4][end] else 1; mutations.append(x)
                x = copy.deepcopy(event); x[5][end] += 2; mutations.append(x)
                x = copy.deepcopy(event); x[5].append(44); mutations.append(x)
                for bad in mutations:
                    try:
                        gate.verify_event(bad, 1, pre, ord("|"), receipt)
                    except ValueError:
                        rejected += 1
                    else:
                        raise AssertionError("hostile gate event survived")
    pre = [[951, 1335], [1, 0], [0, 0], False, False, False]
    event = ["gate", [951, 1335], pre, False, [5, 0], [5, 0]]
    receipt = {"family": "geometry", "opposite": False, "gate": [[1, 0, 0]]}
    summary, _ = gate.verify_event(event, 1, pre, ord("|"), receipt)
    gate.verify_receipt(receipt, [summary])
    gate.verify_receipt({"family": "geometry", "opposite": False, "gate": []}, [])
    positive += 2
    for bad_receipt in (
        {"family": "owner", "opposite": False, "gate": []},
        {"family": "geometry", "opposite": True, "gate": [[1, 0, 1]]},
        {"family": "geometry", "opposite": False, "gate": [[1, 0, 1]]},
    ):
        try:
            gate.verify_receipt(bad_receipt, [summary])
        except ValueError:
            rejected += 1
        else:
            raise AssertionError("hostile gate receipt survived")
    print("gate_receipt_unit_regression PASS positives=%d hostile_rejected=%d" % (positive, rejected))


if __name__ == "__main__":
    main()

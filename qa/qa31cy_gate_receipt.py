"""Independent QA31CY validation for the external conditional gate intervention."""
GATE = (951, 1335)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def _state(value):
    need(isinstance(value, list) and len(value) == 6, "gate IP snapshot shape")
    need(all(isinstance(v, (list, tuple)) and len(v) == 2 for v in value[:3]),
         "gate IP vector shape")
    need(all(type(v) is bool for v in value[3:]), "gate IP mode types")
    return [tuple(value[0]), tuple(value[1]), tuple(value[2]), *value[3:]]


def verify_event(event, tick, pre, opcode, receipt, expected_gate=GATE):
    """Validate the full before/after TOSS snapshot for one pre-dispatch gate."""
    need(type(tick) is int and tick > 0, "gate tick")
    need(isinstance(event, list) and len(event) == 6 and event[0] == "gate",
         "gate event shape")
    position, snapshot, queue, before, after = event[1:]
    need(position == list(expected_gate) and tuple(pre[0]) == tuple(expected_gate),
         "gate physical position")
    need(opcode == ord("|") and pre[3] is False and _state(snapshot) == _state(pre),
         "gate must precede direct non-string vertical conditional")
    need(type(queue) is bool and queue == pre[4], "gate queue mode")
    need(isinstance(before, list) and isinstance(after, list)
         and before and len(before) == len(after)
         and all(type(v) is int for v in before + after), "gate stack snapshots")
    end = 0 if queue else -1
    expected = list(before)
    family = receipt.get("family")
    opposite = receipt.get("opposite")
    need(type(opposite) is bool, "gate opposite flag")
    if family == "owner" and opposite:
        expected[end] = 0 if before[end] else 1
    elif family in ("owner", "geometry"):
        need(not opposite or family == "owner", "geometry cannot be forced opposite")
    else:
        raise ValueError("unknown gate receipt family")
    need(after == expected, "gate intervention changed wrong stack cell/value")
    return [tick, before[end], after[end]], list(after)


def verify_receipt(receipt, records):
    family = receipt.get("family")
    opposite = receipt.get("opposite")
    need(type(opposite) is bool, "receipt opposite flag")
    if family == "owner":
        need(len(records) == 1, "owner gate event count")
    elif family == "geometry":
        need(not opposite and len(records) <= 1, "geometry gate event count/force")
    else:
        raise ValueError("unknown receipt family")
    need(receipt.get("gate") == records, "gate receipt/event mismatch")


def verify_step_events(events, opcode, gate_event):
    """Bind the gate to its | dispatch pair, allowing its one post-dispatch scanwhile."""
    if gate_event is None:
        return
    need(opcode == ord("|") and len(events) in (3, 4) and events[0] is gate_event
         and events[1][0] == "command" and events[1][1] == "|"
         and events[2][0] == "return" and events[2][1] == "|",
         "gate event not immediately bound to conditional dispatch")
    need(events[1][3] == gate_event[5], "gate after-stack not bound to command snapshot")
    if len(events) == 4:
        walk = events[3]
        need(isinstance(walk, list) and len(walk) == 6 and walk[0] == "scanwhile",
             "unexpected event after gate dispatch")
        returned = events[2][2]
        need(isinstance(returned, list) and len(returned) == 6
             and all(type(v) is int for v in returned[0] + returned[1])
             and walk[1] == [returned[0][0] + returned[1][0],
                             returned[0][1] + returned[1][1]]
             and walk[2] == returned[1],
             "post-dispatch scanwhile does not match conditional successor")

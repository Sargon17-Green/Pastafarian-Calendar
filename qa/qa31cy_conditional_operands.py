"""Local conditional dispatch oracle; snapshots are not stack lineage."""
OPS = "_|w"
SCHEMA = "qa31cy-production-telemetry-v3.1"


def verify_frame(op, start, end, segment, state, need):
    need(len(start) == len(end) == 6 and start[:2] == ["command", op]
         and end[:2] == ["return", op], "conditional frame identity")
    pre, post = state(start[2]), state(end[2])
    need(not pre[3] and not segment, "conditional unexpected mode/events")
    need(type(start[4]) is int and start[4] > 0 and start[4] == end[4]
         and start[5] is None and end[5] is None, "conditional stack frame count")
    need(isinstance(start[3], list) and isinstance(end[3], list)
         and all(type(v) is int for v in start[3] + end[3]), "conditional operand types")
    s = list(start[3])
    p, d, o, sm, q, inv = pre

    def pop():
        return s.pop(0 if q else -1) if s else 0

    b = pop()
    if op == "_":
        d = (-1, 0) if b else (1, 0)
    elif op == "|":
        d = (0, -1) if b else (0, 1)
    elif op == "w":
        a = pop()
        if a < b:
            d = (d[1], -d[0])
        elif a > b:
            d = (-d[1], d[0])
    else:
        raise ValueError("unknown conditional opcode")
    need(post == [p, d, o, sm, q, inv] and end[3] == s,
         "conditional operand/post-stack transition")


def verify_direct(pre, opcode, events, post, mem, bounds, state, walk, need):
    if pre[3] or opcode not in map(ord, OPS):
        return
    op = chr(opcode)
    prefix = 1 if events and events[0][0] == "gate" else 0
    need(prefix == 0 or op == "|", "gate prefix on non-vertical conditional")
    base_len = prefix + 2
    need(len(events) in (base_len, base_len + 1),
         "conditional unexpected direct/post-dispatch events")
    walk_event = events[-1] if len(events) == base_len + 1 else None
    if walk_event is not None:
        need(isinstance(walk_event, list) and len(walk_event) == 6
             and walk_event[0] == "scanwhile",
             "conditional unexpected post-dispatch walk event")
    frames = [(i, e) for i, e in enumerate(events) if e[0] in ("command", "return")]
    need(len(frames) == 2 and frames[0][0] == prefix and frames[1][0] == prefix + 1,
         "conditional missing/extra direct dispatch")
    start, end = frames[0][1], frames[1][1]
    verify_frame(op, start, end, [], state, need)
    need(state(start[2]) == pre, "conditional direct pre-state")
    returned = state(end[2])
    need(post is not None and post[1:] == returned[1:]
         and post[0] == walk(mem, returned[0], returned[1], *bounds[:2]),
         "conditional direct physical successor")
    if walk_event is not None:
        expected_start = (returned[0][0] + returned[1][0],
                          returned[0][1] + returned[1][1])
        need(tuple(walk_event[1]) == expected_start
             and tuple(walk_event[2]) == returned[1],
             "conditional post-dispatch scanwhile not bound to successor")

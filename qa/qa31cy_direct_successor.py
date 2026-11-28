"""Finite direct p/g/x/j endpoint check; not stack lineage or scan completeness."""


def verify(pre, opcode, events, post, mem, b, state, walk, need):
    if pre[3] or opcode not in (112, 103, 120, 106):
        return
    op = chr(opcode)
    frames = [(i, e) for i, e in enumerate(events)
              if e[0] in ("command", "return")]
    need(len(frames) == 2 and frames[0][0] == 0,
         "direct local dispatch must have exactly one frame")
    _, start = frames[0]
    _, end = frames[1]
    need(start[:2] == ["command", op] and end[:2] == ["return", op],
         "direct local dispatch identity")
    need(state(start[2]) == pre, "direct local dispatch pre-state")
    returned = state(end[2])
    need(post is not None, "direct local command cannot halt")
    need(post[1:] == returned[1:], "direct local successor IP modes/delta")
    need(post[0] == walk(mem, returned[0], returned[1], *b[:2]),
         "direct local successor position")


def selftest(state, walk, need):
    from copy import deepcopy
    positive = rejected = 0
    for op in "pgxj":
        pre = [(0, 0), (1, 0), (0, 0), False, False, False]
        returned = deepcopy(pre)
        if op == "x":
            returned[1] = (0, 1)
        if op == "j":
            returned[0] = (1, 0)
        # These endpoints are fixed fixture facts, not derived from walk.
        target = {"p": (1, 0), "g": (1, 0), "x": (0, 1), "j": (2, 0)}[op]
        mem = {(0, 0): ord(op), (1, 0): 64, (2, 0): 64, (0, 1): 64}
        b = [(0, 0), (2, 1), True]
        post = [target, *returned[1:]]
        events = [["command", op, pre, [], 1, None],
                  ["return", op, returned, [], 1, None]]
        verify(pre, ord(op), events, post, mem, b, state, walk, need)
        positive += 1
        forged_pre = deepcopy(events)
        forged_pre[0][2] = [(2, 0), *pre[1:]]
        forged_op = deepcopy(events)
        forged_op[1][1] = "k"
        variants = [(events, None), (events, [(2, 1), *post[1:]]),
                    (events, [post[0], (-1, 0), *post[2:]]),
                    (events, [*post[:4], True, post[5]]),
                    (forged_pre, post), (forged_op, post),
                    (events[:1], post), (events + events, post)]
        for fake_events, fake_post in variants:
            try:
                verify(pre, ord(op), fake_events, fake_post, mem, b, state, walk, need)
            except ValueError:
                rejected += 1
            else:
                raise AssertionError("forged local endpoint survived: " + op)
    return positive, rejected


if __name__ == "__main__":
    from qa31cy_independent_telemetry_core import state, literal_walk, need
    print("direct_successor_positive=%d hostile_rejected=%d" % selftest(state, literal_walk, need))

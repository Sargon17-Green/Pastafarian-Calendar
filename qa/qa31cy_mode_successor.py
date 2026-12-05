"""Finite physical successor checks; no operand lineage or scan completeness."""


def verify(pre, opcode, post, mem, b, walk, scan, need):
    p, d, o, sm, q, inv = pre
    if sm or opcode == 34:
        next_sm = sm != (opcode == 34)
        if next_sm:
            target = (p[0] + d[0], p[1] + d[1])
            if opcode == 32:
                target, _ = scan(mem, target, d, 32, False, *b[:2])
        else:
            target = walk(mem, p, d, *b[:2])
        need(post == [target, d, o, next_sm, q, inv],
             "string physical successor mismatch")
        return
    if opcode not in (95, 124, 119):
        return
    # The current telemetry does not capture operands for these opcodes.
    # Only the set of possible geometrical successors can be proven.
    if opcode == 95:
        choices = ((1, 0), (-1, 0))
    elif opcode == 124:
        choices = ((0, 1), (0, -1))
    else:
        choices = (d, (d[1], -d[0]), (-d[1], d[0]))
    need(post is not None and post[1] in choices and post[2:] == pre[2:],
         "conditional successor direction/modes")
    need(post[0] == walk(mem, p, post[1], *b[:2]),
         "conditional physical successor mismatch")

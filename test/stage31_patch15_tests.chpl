use BigInteger;
use ExactMath only M, FOUNDATION_DAY;
use Patch15SignedGateQuestion;

proc main() {
  const magnitudes: [1..4] bigint = [new bigint(1), new bigint(2), new bigint(5781), M];
  const anchor = patch15GateRequest(new bigint(0));
  if anchor.queried || anchor.questionDay != FOUNDATION_DAY || anchor.gap != 0 then
    halt("Нульові ворота не мають запиту проміжку");
  writeln("STAGE_31_ANCHOR|", anchor.questionDay, "|", anchor.queried, "|", anchor.gap);
  for magnitude in magnitudes {
    for sign in (-1, 1) {
      const step = magnitude * sign;
      const r = patch15GateRequest(step);
      if !r.queried || r.questionDay != FOUNDATION_DAY + step || r.gap < 42 || r.gap > 963 then
        halt("Некоректна квитанція проміжку");
      writeln("STAGE_31_ROW|", step, "|", r.questionDay, "|", r.first, "|",
              r.directionStep, "|", r.accepted, "|", r.rejected, "|", r.rank, "|", r.gap);
    }
  }
  writeln("STAGE_31_PATCH15_GREEN");
}

unit Stage11SeededLegacy;
{$mode objfpc}{$H+}
interface
uses BigInt, Stage02WorkCounts, PastafariCalendar;
function HiddenDropHistorySeededLegacy(const CalculationDay, TargetDay: TBigInt;
  out Trace: THiddenDropTrace): THiddenDropHistory;
implementation
function HiddenDropHistorySeededLegacy(const CalculationDay, TargetDay: TBigInt;
  out Trace: THiddenDropTrace): THiddenDropHistory;
var
  Counts: TWorkCounts;
  Stones: TStoneSnapshotTable;
  X, Raw: TBigInt;
  K, R, J: Integer;
begin
  Counts := ComputeWorkCounts(CalculationDay, TargetDay);
  Stones := StoneSnapshot;
  for K := 1 to 7 do
  begin
    Raw := BigClone(Counts.Action);
    Raw := BigAdd(Raw, BigMultiplyInt64(Counts.Target, 2*K+1));
    Raw := BigAdd(Raw, BigMultiplyInt64(Counts.Distance, 3*K+1));
    Raw := BigAdd(Raw, BigMultiplyInt64(Counts.Connection, 4*K+2));
    Raw := BigAddInt64(Raw, (4*K+4)*Counts.Direction);
    for J := 1 to 5 do
      Raw := BigAdd(Raw, Stones[K][J]);
    X := BigSave(Raw);
    Trace[K][0] := X;
    for R := 1 to 7 do
    begin
      Raw := BigAdd(BigSquare(X), BigMultiplyInt64(X, 3));
      Raw := BigAdd(Raw, Stones[K][((R-1) mod 5)+1]);
      X := BigSave(BigAddInt64(Raw, R));
      Trace[K][R] := X;
    end;
    { DEFEITO INJETADO INTENCIONALMENTE, Stage10, 2026-11-28.
      Autorizacao explicita do utilizador. Nao e defeito historico.
      Guarda k=1 na posicao -6 e k=7 na posicao 0.
      A regra normativa seria posicao 1-K; Stage11 nao autorizado. }
    Result[K-7] := X;
  end;
end;

end.

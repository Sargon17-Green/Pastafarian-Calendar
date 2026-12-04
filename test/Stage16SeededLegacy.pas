unit Stage16SeededLegacy;
{$mode objfpc}{$H+}
interface
uses NormativeOracle;
function Stage16SeededUnrank0(Rank0: Integer): TBowlOrder;
function Stage16SeededBowlOrder(OneBasedOrdinal: Integer): TBowlOrder;
function Stage16CorrectControlBowlOrder(OneBasedOrdinal: Integer): TBowlOrder;
implementation
uses SysUtils;
function FactorialSmall(N: Integer): Integer;
var I: Integer;
begin
  if N < 0 then raise ERangeError.Create('Fatorial com argumento negativo.');
  Result := 1;
  for I := 2 to N do Result := Result * I;
end;
function Stage16SeededUnrank0(Rank0: Integer): TBowlOrder;
var
  Remaining: array[1..6] of Integer;
  RemainingCount, Position, SlotsLeft, BlockSize, Q, I, R: Integer;
begin
  if (Rank0 < 0) or (Rank0 > 719) then
    raise ERangeError.Create('Rank zero-based fora do intervalo 0..719.');
  for I := 1 to 6 do Remaining[I] := I;
  RemainingCount := 6;
  Position := 1;
  R := Rank0;
  for SlotsLeft := 6 downto 1 do
  begin
    BlockSize := FactorialSmall(SlotsLeft - 1);
    Q := R div BlockSize;
    R := R mod BlockSize;
    if (Q < 0) or (Q >= RemainingCount) then
      raise ERangeError.Create('Quociente de unranking fora do intervalo.');
    Result[Position] := Remaining[Q + 1];
    for I := Q + 1 to RemainingCount - 1 do
      Remaining[I] := Remaining[I + 1];
    Dec(RemainingCount);
    Inc(Position);
  end;
end;
function Stage16SeededBowlOrder(OneBasedOrdinal: Integer): TBowlOrder;
begin
  if (OneBasedOrdinal < 1) or (OneBasedOrdinal > 720) then
    raise ERangeError.Create('Ordem one-based fora do intervalo 1..720.');
  { DEFEITO INJETADO INTENCIONALMENTE — Stage16/DISCOVERY08, 2026-12-04.
    A entrada é um ordinal one-based, mas é passada diretamente ao unrank0.
    O ajuste normativo (OneBasedOrdinal - 1) foi omitido deliberadamente.
    Experimento de descoberta isolado e autorizado; não é alegação histórica. }
  Result := Stage16SeededUnrank0(OneBasedOrdinal);
end;
function Stage16CorrectControlBowlOrder(OneBasedOrdinal: Integer): TBowlOrder;
begin
  if (OneBasedOrdinal < 1) or (OneBasedOrdinal > 720) then
    raise ERangeError.Create('Ordem one-based fora do intervalo 1..720.');
  Result := Stage16SeededUnrank0(OneBasedOrdinal - 1);
end;
end.

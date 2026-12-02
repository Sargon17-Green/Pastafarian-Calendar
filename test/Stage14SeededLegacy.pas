unit Stage14SeededLegacy;
{$mode objfpc}{$H+}

interface

uses
  BigInt, NormativeOracle;

function Stage14SeededGrindStep(const X, Previous1, Previous3, Previous7: TBigInt;
  const Stones: TStone; Step: Integer): TBigInt;

implementation

uses
  SysUtils, Stage14GrindSteps;

function Stage14SeededGrindStep(const X, Previous1, Previous3, Previous7: TBigInt;
  const Stones: TStone; Step: Integer): TBigInt;
var
  RowIndex: Integer;
begin
  if (Step < 1) or (Step > 11) then
    raise ERangeError.Create('Passo lógico de moagem fora do intervalo.');
  RowIndex := Step - 1;
  { DEFEITO INJETADO INTENCIONALMENTE, Stage14, 2026-12-02.
    Autorização explícita do proprietário: r=1 escolhe a segunda linha (índice 1)
    em vez da primeira (índice 0). r=2..11 continuam a usar r-1.
    É uma falha artificial de descoberta, não uma alegação histórica. }
  if Step = 1 then
    RowIndex := 1;
  Result := Stage14GrindStepAtRow(X, Previous1, Previous3, Previous7, Stones, RowIndex);
end;

end.

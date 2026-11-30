unit Stage13SeededLegacy;
{$mode objfpc}{$H+}
interface
uses BigInt, PastafariCalendar;
function PriorHistoryReadSeededLegacy(const Hidden: THiddenDropHistory;
  const Visible: TCompletedVisibleHistory; I, Back: Integer): TBigInt;
implementation
uses SysUtils;
function PriorHistoryReadSeededLegacy(const Hidden: THiddenDropHistory;
  const Visible: TCompletedVisibleHistory; I, Back: Integer): TBigInt;
var
  P: Integer;
begin
  if (I < 1) or (I > 46) or not (Back in [1, 3, 7]) then
    raise ERangeError.Create('Coordenada de histórico inválida.');
  P := I - Back;
  { Seed Stage12 preservado somente em teste: H2 em vez de H1 quando P=0. }
  if P = 0 then P := -1;
  if P <= 0 then Result := BigClone(Hidden[P])
  else Result := BigClone(Visible[P]);
end;
end.

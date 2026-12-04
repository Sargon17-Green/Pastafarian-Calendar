unit Stage18SeededLegacy;
{$mode objfpc}{$H+}
interface
uses PastafariCalendar;
function Stage18SeededNextBowl(const Order: TPastafariBowlOrder; QueriedBowlId: Integer): Integer;
implementation
uses SysUtils;

function Wrap1(Position, Size: Integer): Integer;
begin
  Result := ((Position - 1) mod Size + Size) mod Size + 1;
end;

function Stage18SeededNextBowl(const Order: TPastafariBowlOrder; QueriedBowlId: Integer): Integer;
begin
  if (QueriedBowlId < 1) or (QueriedBowlId > 6) then
    raise ERangeError.Create('Identificador de taça fora do intervalo.');
  { Intentional mutation: the bowl identifier is misused as a position. }
  Result := Order[Wrap1(QueriedBowlId + 1, 6)];
end;

end.

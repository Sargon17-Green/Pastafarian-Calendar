unit Stage50MonthDayDiscovery;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt;

function OldContiguousMonthDayGuess(const PrimeiroDia,Alvo:TBigInt;
  Duracao:Integer):Integer;

implementation

function OldContiguousMonthDayGuess(const PrimeiroDia,Alvo:TBigInt;
  Duracao:Integer):Integer;
var Posicao:TBigInt;
begin
  if (Duracao<252) or (Duracao>5778) then
    raise ERangeError.Create('Duração inválida.');
  { Hipótese histórica de continuidade do mês desde o início do ano. }
  Posicao:=BigAddInt64(BigSubtract(Alvo,PrimeiroDia),1);
  if (Posicao.Sign<=0) or (BigCompare(Posicao,BigFromInt64(Duracao))>0) then
    raise ERangeError.Create('Dia fora do ano.');
  Result:=Integer(BigToInt64Exact(Posicao));
end;
end.

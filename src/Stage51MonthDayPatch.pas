unit Stage51MonthDayPatch;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt, Stage46MonthLengthsDiscovery;
type
  TLeituraDiaMensal = record
    PalpiteAntigo, Mes, Dia: Integer;
  end;

function ResolverDiaMensal(const PrimeiroDia,Alvo:TBigInt;
  const Tecedura:TComprimentosLegados):TLeituraDiaMensal;

implementation
uses Stage50MonthDayDiscovery;

function ResolverDiaMensal(const PrimeiroDia,Alvo:TBigInt;
  const Tecedura:TComprimentosLegados):TLeituraDiaMensal;
var I,Posicao,J,K:Integer;
    Frequencia,Ultima:array[1..47] of Integer;
begin
  { O palpite supõe continuidade desde o início do ano. Conservá-lo apenas
    como diagnóstico. A posição dirigida é calculada de forma independente. }
  Result.PalpiteAntigo:=OldContiguousMonthDayGuess(PrimeiroDia,Alvo,Length(Tecedura));
  Posicao:=Integer(BigToInt64Exact(BigSubtract(Alvo,PrimeiroDia)));
  FillChar(Frequencia,SizeOf(Frequencia),0);
  K:=0;
  Result.Mes:=Tecedura[Posicao];
  Result.Dia:=0;
  for I:=0 to High(Tecedura) do begin
    J:=Tecedura[I];
    if (J<1) or (J>47) then raise ERangeError.Create('Mês fora do catálogo.');
    if Frequencia[J]=0 then begin
      Inc(K);
      if J<>K then raise ERangeError.Create('Abertura de mês fora de ordem.');
    end;
    Inc(Frequencia[J]); Ultima[J]:=I;
    { Contar exatamente o fio escolhido, incluindo o próprio alvo. }
    if (I<=Posicao) and (J=Result.Mes) then Inc(Result.Dia);
  end;
  if K<3 then raise ERangeError.Create('Faltam meses na tecedura.');
  for J:=1 to K do begin
    if (Frequencia[J]<4) or (Frequencia[J]>123) then
      raise ERangeError.Create('Multiplicidade mensal inválida.');
    if (J>1) and (Ultima[J]<=Ultima[J-1]) then
      raise ERangeError.Create('Fecho de mês fora de ordem.');
  end;
end;
end.

unit Stage48DailyWeavingDiscovery;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt, Stage46MonthLengthsDiscovery;
function LegacyChooseEachDaySeparately(const Comprimentos:TComprimentosLegados;
  const Primeiro:TBigInt; Passo:Integer):TComprimentosLegados;
implementation

function LegacyChooseEachDaySeparately(const Comprimentos:TComprimentosLegados;
  const Primeiro:TBigInt; Passo:Integer):TComprimentosLegados;
var M,Total,I,J,K,Residuo,UltimoResiduo,Voltas:Integer;
    Restantes:TComprimentosLegados;
    Modulo,Um,Resposta,ModMeses:TBigInt;
begin
  Result:=nil;
  K:=Length(Comprimentos);
  if (K<3) or (K>47) then raise ERangeError.Create('Quantidade de meses inválida.');
  Total:=0;
  for I:=0 to K-1 do begin
    if (Comprimentos[I]<4) or (Comprimentos[I]>123) then
      raise ERangeError.Create('Comprimento mensal inválido.');
    Inc(Total,Comprimentos[I]);
  end;
  if (Total<252) or (Total>5778) then raise ERangeError.Create('Ano fora do domínio.');
  if (Passo<>-1) and (Passo<>1) then raise ERangeError.Create('Direção inválida.');
  Modulo:=BigFromDecimal('170141183460469231731687303715884105727');
  Um:=BigOne;
  if (BigCompare(Primeiro,Um)<0) or (BigCompare(Primeiro,Modulo)>0) then
    raise ERangeError.Create('Primeira resposta fora do anel.');
  ModMeses:=BigFromInt64(K);
  Resposta:=BigClone(Primeiro);
  Residuo:=Integer(BigToInt64Exact(BigRegularModPositive(BigSubtractInt64(Resposta,1),ModMeses)));
  UltimoResiduo:=Integer(BigToInt64Exact(BigRegularModPositive(BigSubtractInt64(Modulo,1),ModMeses)));
  SetLength(Restantes,K);
  for I:=0 to K-1 do Restantes[I]:=Comprimentos[I];
  SetLength(Result,Total);
  { Escolha local histórica: conserva multiplicidades, sem regra
    de abertura/fecho. A atualização incremental da resposta e do
    resíduo equivale ao ringAnswer exato, inclusive nos dois wraps. }
  for I:=0 to Total-1 do begin
    J:=Residuo;
    Voltas:=0;
    while Restantes[J]=0 do begin
      Inc(J); if J=K then J:=0;
      Inc(Voltas);
      if Voltas>=K then raise Exception.Create('Nenhum mês restante.');
    end;
    Result[I]:=J+1;
    Dec(Restantes[J]);
    if Passo=1 then begin
      if BigCompare(Resposta,Modulo)=0 then begin
        Resposta:=BigOne; Residuo:=0;
      end else begin
        Resposta:=BigAddInt64(Resposta,1);
        Inc(Residuo); if Residuo=K then Residuo:=0;
      end;
    end else begin
      if BigCompare(Resposta,Um)=0 then begin
        Resposta:=BigClone(Modulo); Residuo:=UltimoResiduo;
      end else begin
        Resposta:=BigSubtractInt64(Resposta,1);
        Dec(Residuo); if Residuo<0 then Residuo:=K-1;
      end;
    end;
  end;
  for M:=0 to K-1 do if Restantes[M]<>0 then
    raise Exception.Create('Multiplicidades não esgotadas.');
end;
end.

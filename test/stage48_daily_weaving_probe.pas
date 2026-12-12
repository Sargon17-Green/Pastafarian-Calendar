program stage48_daily_weaving_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils,BigInt,Stage46MonthLengthsDiscovery,Stage48DailyWeavingDiscovery;
var Casos,Dias,Ambas,SoPrimeira,SoUltima,Nenhuma,Invalidos:Integer;
    Modulo:TBigInt;

procedure Exigir(Ok:Boolean;const Msg:string);
begin
  if not Ok then raise Exception.Create(Msg);
end;

function Perfil(Id:Integer):TComprimentosLegados;
var K,I,X:Integer;
begin
  Result:=nil;
  case Id of
    1,2,3,4,11:K:=3;
    5,6:K:=4;
    7,8,9:K:=47;
    10:K:=10;
    else raise Exception.Create('Perfil de QA desconhecido.');
  end;
  SetLength(Result,K);
  for I:=0 to K-1 do begin
    case Id of
      1:if I=0 then X:=6 else X:=123;
      2:X:=84;
      3:if I=2 then X:=6 else X:=123;
      4:X:=123;
      5:if I<2 then X:=4 else X:=122;
      6:X:=63;
      7:if I=0 then X:=68 else X:=4;
      8:if I=0 then X:=120 else X:=123;
      9:if I<39 then X:=64 else X:=63;
      10:X:=100;
      11:X:=122;
      else X:=0;
    end;
    Result[I]:=X;
  end;
end;

procedure EscreverVetor(const A:TComprimentosLegados);
var I:Integer;
begin
  for I:=0 to High(A) do begin
    if I>0 then Write(',');
    Write(A[I]);
  end;
end;

procedure Caso(Id:Integer;const A:TComprimentosLegados;const Primeiro:TBigInt;Passo:Integer);
var G,H:TComprimentosLegados; F,U,C:array[1..47] of Integer;
    I,J,K,Total:Integer; PrimeiraOk,UltimaOk:Boolean; Antes:string;
begin
  K:=Length(A); Total:=0;
  for I:=0 to K-1 do Inc(Total,A[I]);
  Antes:=BigToDecimal(Primeiro);
  G:=LegacyChooseEachDaySeparately(A,Primeiro,Passo);
  H:=LegacyChooseEachDaySeparately(A,Primeiro,Passo);
  Exigir((Length(G)=Total) and (Length(H)=Total),'Comprimento do ghost divergente.');
  Exigir(BigToDecimal(Primeiro)=Antes,'Primeira resposta alterada.');
  FillChar(F,SizeOf(F),0); FillChar(U,SizeOf(U),0); FillChar(C,SizeOf(C),0);
  for I:=0 to High(G) do begin
    Exigir(G[I]=H[I],'Ghost não determinístico.');
    J:=G[I]; Exigir((J>=1) and (J<=K),'Identificador mensal inválido.');
    if F[J]=0 then F[J]:=I+1;
    U[J]:=I+1; Inc(C[J]);
  end;
  for J:=1 to K do Exigir(C[J]=A[J-1],'Multiplicidades alteradas.');
  PrimeiraOk:=True; UltimaOk:=True;
  for J:=2 to K do begin
    if F[J]<=F[J-1] then PrimeiraOk:=False;
    if U[J]<=U[J-1] then UltimaOk:=False;
  end;
  if PrimeiraOk and UltimaOk then Inc(Ambas)
  else if PrimeiraOk then Inc(SoPrimeira)
  else if UltimaOk then Inc(SoUltima) else Inc(Nenhuma);
  Inc(Casos); Inc(Dias,Total);
  Write('CASO',#9,Id,#9); EscreverVetor(A);
  Write(#9,Antes,#9,Passo,#9,Ord(PrimeiraOk),#9,Ord(UltimaOk),#9);
  EscreverVetor(G); WriteLn;
end;

procedure Invalido(Id:Integer;const A:TComprimentosLegados;const Primeiro:TBigInt;Passo:Integer);
var G:TComprimentosLegados; R:Boolean;
begin
  G:=nil; R:=False;
  try G:=LegacyChooseEachDaySeparately(A,Primeiro,Passo);
  except on E:ERangeError do R:=True end;
  Exigir(R and (Length(G)=0),'Entrada inválida não recusada.');
  Inc(Invalidos); WriteLn('INVALIDO',#9,Id);
end;

var Id,I,J,Passo:Integer; A,Original:TComprimentosLegados; Primeiros:array[1..6] of TBigInt;
begin
  Modulo:=BigFromDecimal('170141183460469231731687303715884105727');
  Primeiros[1]:=BigOne; Primeiros[2]:=BigFromInt64(2);
  Primeiros[4]:=BigFromDecimal('18446744073709551617');
  Primeiros[5]:=BigSubtractInt64(Modulo,1); Primeiros[6]:=BigClone(Modulo);
  for Id:=1 to 11 do begin
    A:=Perfil(Id); Primeiros[3]:=BigFromInt64(Length(A));
    for J:=1 to 6 do begin
      Passo:=-1; Caso(Id,A,Primeiros[J],Passo);
      Passo:=1; Caso(Id,A,Primeiros[J],Passo);
    end;
    Original:=Perfil(Id);
    for I:=0 to High(A) do Exigir(A[I]=Original[I],'Vetor de entrada alterado.');
  end;
  Invalido(1,nil,BigOne,1);
  SetLength(A,2); A[0]:=123; A[1]:=123; Invalido(2,A,BigOne,1);
  SetLength(A,48); for I:=0 to High(A) do A[I]:=6; Invalido(3,A,BigOne,1);
  A:=Perfil(1); A[0]:=5; Invalido(4,A,BigOne,1);
  A:=Perfil(8); A[0]:=123; Invalido(5,A,BigOne,1);
  A:=Perfil(1); A[0]:=3; Invalido(6,A,BigOne,1);
  A:=Perfil(1); A[1]:=124; Invalido(7,A,BigOne,1);
  A:=Perfil(1); Invalido(8,A,BigOne,0); Invalido(9,A,BigOne,2);
  Invalido(10,A,BigZero,1); Invalido(11,A,BigAddInt64(Modulo,1),-1);
  Invalido(12,A,BigFromInt64(-1),1);
  A[0]:=High(Integer); Invalido(13,A,BigOne,1);
  Exigir((Casos=132) and (Dias=144300) and (Ambas=14) and
    (SoPrimeira=4) and (SoUltima=21) and (Nenhuma=93) and (Invalidos=13),
    'Matriz ou contraste divergente.');
  WriteLn('RESUMO',#9,Casos,#9,Dias,#9,Ambas,#9,SoPrimeira,#9,SoUltima,#9,Nenhuma,#9,Invalidos);
end.

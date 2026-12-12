program stage51_dia_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, Stage46MonthLengthsDiscovery, Stage51MonthDayPatch;
var Casos,Dias,Iguais,Desvios,Recusas:Integer;

procedure Exigir(Condicao:Boolean;const Mensagem:string);
begin
  if not Condicao then raise Exception.Create(Mensagem);
end;

function LerTecedura(const Linha:string):TComprimentosLegados;
var I,J,N:Integer;
begin
  Result:=nil;
  J:=LastDelimiter(#9,Linha)+1;
  N:=1;
  for I:=J to Length(Linha) do if Linha[I]=',' then Inc(N);
  Exigir((N>=252) and (N<=5778),'Duração de prova inválida.');
  SetLength(Result,N); N:=0;
  for I:=J to Length(Linha)+1 do
    if (I>Length(Linha)) or (Linha[I]=',') then begin
      Result[N]:=StrToInt(Copy(Linha,J,I-J));
      Exigir((Result[N]>=1) and (Result[N]<=47),'Mês inválido.');
      Inc(N); J:=I+1;
    end;
end;

procedure Recusar(const Primeiro,Alvo:TBigInt;const V:TComprimentosLegados);
var R:TLeituraDiaMensal;
begin
  try
    R:=ResolverDiaMensal(Primeiro,Alvo,V);
    raise Exception.CreateFmt('Entrada inválida aceite com dia %d.',[R.Dia]);
  except on E:ERangeError do Inc(Recusas) end;
end;

procedure Invalidas;
var V:TComprimentosLegados; I:Integer;
begin
  Recusar(BigZero,BigZero,nil);
  SetLength(V,5779); Recusar(BigZero,BigZero,V);
  SetLength(V,252);
  for I:=0 to 251 do V[I]:=1+I mod 3;
  V[0]:=0; Recusar(BigZero,BigZero,V);
  V[0]:=48; Recusar(BigZero,BigZero,V);
  V[0]:=2; Recusar(BigZero,BigZero,V);
  V[0]:=1; V[251]:=1; Recusar(BigZero,BigZero,V);
  for I:=0 to 251 do V[I]:=1+I mod 2;
  Recusar(BigZero,BigZero,V);
  for I:=0 to 251 do
    if I<3 then V[I]:=1 else if I<126 then V[I]:=2
    else if I<246 then V[I]:=3 else V[I]:=4;
  Recusar(BigZero,BigZero,V);
  for I:=0 to 251 do
    if I<124 then V[I]:=1 else if I<240 then V[I]:=2 else V[I]:=3;
  Recusar(BigZero,BigZero,V);
end;

procedure Caso(const V:TComprimentosLegados);
var I,J,H:Integer; D:TLeituraDiaMensal; Primeiro,Alvo:TBigInt; Ocorrencias:array[1..47] of Integer;
begin
  Inc(Casos);
  case Casos mod 3 of
    0:Primeiro:=BigZero;
    1:Primeiro:=BigFromDecimal('-100000000000000000000000000000000000019');
    else Primeiro:=BigFromDecimal('100000000000000000000000000000000000019');
  end;
  FillChar(Ocorrencias,SizeOf(Ocorrencias),0);
  Recusar(Primeiro,BigSubtractInt64(Primeiro,1),V);
  Recusar(Primeiro,BigAddInt64(Primeiro,Length(V)),V);
  for I:=0 to High(V) do begin
    Alvo:=BigAddInt64(Primeiro,I);
    J:=V[I];
    D:=ResolverDiaMensal(Primeiro,Alvo,V); H:=D.PalpiteAntigo;
    { Contador exclusivo do teste. Não altera o palpite de produção. }
    Inc(Ocorrencias[J]); Inc(Dias);
    Exigir((D.Mes=J) and (D.Dia=Ocorrencias[J]),'Dia mensal errado.');
    Exigir(H=I+1,'Desvio de causa diferente da esperada.');
    if H=Ocorrencias[J] then Inc(Iguais) else Inc(Desvios);
    WriteLn('DIA',#9,Casos,#9,I+1,#9,J,#9,H,#9,D.Dia);
  end;
end;

var Linha:string;
begin
  Casos:=0; Dias:=0; Iguais:=0; Desvios:=0; Recusas:=0;
  while not EOF(Input) do begin
    ReadLn(Linha);
    if (Pos('ITEM'+#9,Linha)=1) or (Pos('FLUXO'+#9,Linha)=1) then
      Caso(LerTecedura(Linha));
  end;
  Exigir((Casos=25) and (Dias=47820) and (Iguais=446) and
    (Desvios=47374) and (Recusas=50),'Regressão histórica inesperada.');
  Invalidas; Exigir(Recusas=59,'Faltam rejeições.');
  WriteLn('RESUMO',#9,Casos,#9,Dias,#9,Iguais,#9,Desvios,#9,Recusas);
end.

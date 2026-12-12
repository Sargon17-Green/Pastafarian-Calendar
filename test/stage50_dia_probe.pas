program stage50_dia_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, Stage46MonthLengthsDiscovery, Stage50MonthDayDiscovery;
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

procedure Recusar(const Primeiro,Alvo:TBigInt;N:Integer);
var R:Integer;
begin
  try
    R:=OldContiguousMonthDayGuess(Primeiro,Alvo,N);
    raise Exception.CreateFmt('Alvo exterior aceite com resultado %d.',[R]);
  except on E:ERangeError do Inc(Recusas) end;
end;

procedure Caso(const V:TComprimentosLegados);
var I,J,H:Integer; Primeiro,Alvo:TBigInt; Ocorrencias:array[1..47] of Integer;
begin
  Inc(Casos);
  case Casos mod 3 of
    0:Primeiro:=BigZero;
    1:Primeiro:=BigFromDecimal('-100000000000000000000000000000000000019');
    else Primeiro:=BigFromDecimal('100000000000000000000000000000000000019');
  end;
  FillChar(Ocorrencias,SizeOf(Ocorrencias),0);
  Recusar(Primeiro,BigSubtractInt64(Primeiro,1),Length(V));
  Recusar(Primeiro,BigAddInt64(Primeiro,Length(V)),Length(V));
  for I:=0 to High(V) do begin
    Alvo:=BigAddInt64(Primeiro,I);
    J:=V[I];
    H:=OldContiguousMonthDayGuess(Primeiro,Alvo,Length(V));
    { Contador exclusivo do teste. Não altera o palpite de produção. }
    Inc(Ocorrencias[J]); Inc(Dias);
    Exigir(H=I+1,'Desvio de causa diferente da esperada.');
    if H=Ocorrencias[J] then Inc(Iguais) else Inc(Desvios);
    WriteLn('DIA',#9,Casos,#9,I+1,#9,J,#9,H,#9,Ocorrencias[J]);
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
  WriteLn('RESUMO',#9,Casos,#9,Dias,#9,Iguais,#9,Desvios,#9,Recusas);
end.

program stage53_portao_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils,BigInt,Stage33YearSelection,Stage52OpeningDiscovery,Stage53OpeningPatch;

var Seletor:TSelecaoAnosPatch16;
    Casos,Duplas,Erros,Recusas:Integer;

procedure Exigir(B:Boolean; const Msg:string);
begin if not B then raise Exception.Create(Msg) end;

procedure Fronteira(Id,Ordem:Integer;const C:TBigInt;const E,D:TAnoSelecionado);
var Alvo,Esperado:TBigInt; A,Fim:TAnoSelecionado; Ref:TSelecaoAno; I:Integer; Esq,Dir,CE,CD:Boolean;
begin
  Exigir((BigCompare(E.Par.Fecho,D.Par.Abertura)=0) and
    (BigCompare(BigAddInt64(E.Numero,1),D.Numero)=0),'Anos não adjacentes.');
  for I:=-1 to 1 do begin
    Alvo:=BigAddInt64(E.Par.Fecho,I);
    Esq:=AnoAntigoInclui(E,Alvo); Dir:=AnoAntigoInclui(D,Alvo);
    Exigir((Esq or Dir) and ((Esq and Dir)=(I=0)),'Dupla pertença inesperada.');
    CE:=AnoInclui(E,Alvo); CD:=AnoInclui(D,Alvo);
    Exigir((CE=(I<=0)) and (CD=(I>0)),'Pertença corrigida inválida.');
    Inc(Casos);
    if Esq and Dir then Inc(Duplas);
    if I>0 then Esperado:=D.Numero else Esperado:=E.Numero;
    Write('LIMITE',#9,Id,#9,Ordem,#9,BigToDecimal(C),#9,BigToDecimal(E.Numero),
      #9,BigToDecimal(E.Par.Abertura),#9,BigToDecimal(E.Par.Fecho),#9,BigToDecimal(D.Par.Fecho),
      #9,I,#9,BigToDecimal(Alvo),#9,Ord(Esq),#9,Ord(Dir),#9,BigToDecimal(Esperado),#9);
    if Id<=3 then begin
      Fim:=ProcurarAnoCorrigido(Seletor,C,Alvo,A);
      Ref:=Seletor.LocateYear(C,Alvo);
      Exigir((BigCompare(Fim.Numero,Esperado)=0) and
        (BigCompare(Fim.Numero,Ref.Ano.Numero)=0) and
        (BigCompare(Fim.Par.Abertura,Ref.Ano.Par.Abertura)=0) and
        (BigCompare(Fim.Par.Fecho,Ref.Ano.Par.Fecho)=0) and
        (Fim.Par.IndiceAbertura=Ref.Ano.Par.IndiceAbertura) and
        (Fim.Par.IndiceFecho=Ref.Ano.Par.IndiceFecho),'Ano corrigido divergente.');
      Exigir((BigCompare(A.Numero,Esperado)<>0)=((Ordem<0) and (I=0)),
        'Divergência histórica sem explicação.');
      if BigCompare(A.Numero,Esperado)<>0 then Inc(Erros);
      WriteLn(BigToDecimal(A.Numero),#9,Ord(CE),#9,Ord(CD),#9,BigToDecimal(Fim.Numero));
    end else WriteLn('SEM_PROCURA',#9,Ord(CE),#9,Ord(CD),#9,'SEM_PROCURA');
  end;
end;

procedure Reais(Id:Integer);
var C:TBigInt; Anos:array[-2..2] of TAnoSelecionado; A:TSelecaoAno; I:Integer;
begin
  C:=BigFromInt64(FOUNDATION+Id-2);
  A:=Seletor.Year5000(C); Anos[0]:=A.Ano;
  for I:=1 to 2 do begin
    A:=Seletor.PreviousYear(C,Anos[1-I]); Anos[-I]:=A.Ano;
    A:=Seletor.NextYear(C,Anos[I-1]); Anos[I]:=A.Ano;
  end;
  for I:=-2 to 1 do Fronteira(Id,I,C,Anos[I],Anos[I+1]);
end;

procedure Sinteticos;
var Id,I:Integer; P:TBigInt; E,D:TAnoSelecionado; B:Boolean;
const L:array[0..3] of Integer=(-1,0,251,5779);
begin
  for Id:=4 to 5 do begin
    P:=BigFromDecimal('100000000000000000000000000000000000000000000000001');
    if Id=4 then P:=BigNegate(P);
    E.Numero:=BigFromInt64(Id-5); D.Numero:=BigAddInt64(E.Numero,1);
    E.Par.Abertura:=BigSubtractInt64(P,252); E.Par.Fecho:=P;
    D.Par.Abertura:=P; D.Par.Fecho:=BigAddInt64(P,5778);
    Fronteira(Id,0,BigZero,E,D);
  end;
  for I:=0 to 3 do begin
    D.Par.Fecho:=BigAddInt64(P,L[I]);
    try
      B:=AnoInclui(D,P);
      raise Exception.CreateFmt('Intervalo inválido aceite %d.',[Ord(B)]);
    except on X:ERangeError do Inc(Recusas) end;
  end;
end;

var Id:Integer;
begin
  Seletor:=TSelecaoAnosPatch16.Create;
  try
    Casos:=0; Duplas:=0; Erros:=0; Recusas:=0;
    for Id:=1 to 3 do Reais(Id);
    Sinteticos;
    Exigir((Casos=42) and (Duplas=14) and (Erros=6) and (Recusas=4),'Matriz incompleta.');
    WriteLn('RESUMO',#9,Casos,#9,Duplas,#9,Erros,#9,Recusas);
  finally Seletor.Free end;
end.

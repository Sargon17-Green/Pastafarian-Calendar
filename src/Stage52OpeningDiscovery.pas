unit Stage52OpeningDiscovery;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt, Stage33YearSelection;

function AnoAntigoInclui(const Ano:TAnoSelecionado; const Alvo:TBigInt):Boolean;
function ProcurarAnoAntigo(Seletor:TSelecaoAnosPatch16;
  const C,Alvo:TBigInt):TAnoSelecionado;

implementation

function AnoAntigoInclui(const Ano:TAnoSelecionado; const Alvo:TBigInt):Boolean;
var L:TBigInt;
begin
  L:=BigSubtract(Ano.Par.Fecho,Ano.Par.Abertura);
  if (BigCompare(L,BigFromInt64(252))<0) or (BigCompare(L,BigFromInt64(5778))>0)
    then raise ERangeError.Create('Intervalo anual inválido.');
  { Hipótese histórica de duas fronteiras inclusivas. }
  Result:=(BigCompare(Alvo,Ano.Par.Abertura)>=0) and
          (BigCompare(Alvo,Ano.Par.Fecho)<=0);
end;

function ProcurarAnoAntigo(Seletor:TSelecaoAnosPatch16;
  const C,Alvo:TBigInt):TAnoSelecionado;
var A:TSelecaoAno; Passos:Integer;
begin
  if Seletor=nil then raise EArgumentException.Create('Seletor ausente.');
  A:=Seletor.Year5000(C);
  Passos:=0;
  while not AnoAntigoInclui(A.Ano,Alvo) do begin
    if Passos>=1024 then raise ERangeError.Create('Limite da procura histórica.');
    if BigCompare(Alvo,A.Ano.Par.Fecho)>0 then A:=Seletor.NextYear(C,A.Ano)
    else A:=Seletor.PreviousYear(C,A.Ano);
    Inc(Passos);
  end;
  Result:=A.Ano;
end;
end.

unit Stage53OpeningPatch;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt, Stage33YearSelection;

function AnoInclui(const Ano:TAnoSelecionado; const Alvo:TBigInt):Boolean;
function ProcurarAnoCorrigido(Seletor:TSelecaoAnosPatch16;
  const C,Alvo:TBigInt; out AnoAntigo:TAnoSelecionado):TAnoSelecionado;

implementation
uses Stage52OpeningDiscovery;

function AnoInclui(const Ano:TAnoSelecionado; const Alvo:TBigInt):Boolean;
begin
  { Preservar a validação e excluir a abertura do intervalo fechado antigo. }
  Result:=AnoAntigoInclui(Ano,Alvo) and (BigCompare(Alvo,Ano.Par.Abertura)>0);
end;

function ProcurarAnoCorrigido(Seletor:TSelecaoAnosPatch16;
  const C,Alvo:TBigInt; out AnoAntigo:TAnoSelecionado):TAnoSelecionado;
var Atual:TAnoSelecionado; Anterior:TSelecaoAno;
begin
  { O percurso histórico já recuou enquanto o alvo era menor.
    Na igualdade falta o passo até ao ano que fecha neste portão. }
  Atual:=ProcurarAnoAntigo(Seletor,C,Alvo);
  AnoAntigo:=Atual;
  if BigCompare(Alvo,Atual.Par.Abertura)<=0 then begin
    Anterior:=Seletor.PreviousYear(C,Atual);
    if (BigCompare(Anterior.Ano.Par.Fecho,Atual.Par.Abertura)<>0) or
       (BigCompare(BigAddInt64(Anterior.Ano.Numero,1),Atual.Numero)<>0) then
      raise Exception.Create('Anos sem continuidade no portão.');
    Atual:=Anterior.Ano;
  end;
  if not AnoInclui(Atual,Alvo) then raise Exception.Create('Alvo fora do ano corrigido.');
  Result:=Atual;
end;
end.

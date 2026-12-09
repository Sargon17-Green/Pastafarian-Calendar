unit Stage44CutletNamesDiscovery;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt, SourceLanguageCatalog;
type
  TIndicesNomesLegados=array of Integer;
  TNomesLegados=array of UnicodeString;
function ContarPosicoesNomes(K:Integer):TBigInt;
function EscolherIndicesNomesLegados(K:Integer; const Posicao:TBigInt):TIndicesNomesLegados;
function EscolherNomesLegados(K:Integer; const Posicao:TBigInt):TNomesLegados;
implementation
function ContarPosicoesNomes(K:Integer):TBigInt;
var I:Integer;
begin
  if (K<6) or (K>CUTLET_NAME_COUNT) then
    raise ERangeError.Create('Quantidade de nomes fora do âmbito.');
  Result:=BigOne;
  for I:=0 to K-1 do Result:=BigMultiplyInt64(Result,CUTLET_NAME_COUNT-I);
end;
function EscolherIndicesNomesLegados(K:Integer; const Posicao:TBigInt):TIndicesNomesLegados;
var I:Integer; Q,Quociente,Resto,Base,Total:TBigInt;
begin
  Total:=ContarPosicoesNomes(K);
  if (BigCompare(Posicao,BigOne)<0) or (BigCompare(Posicao,Total)>0) then
    raise ERangeError.Create('Posição fora da família de nomes.');
  Q:=BigSubtract(Posicao,BigOne); Base:=BigFromInt64(CUTLET_NAME_COUNT);
  Result:=nil; SetLength(Result,K);
  for I:=0 to K-1 do begin
    BigDivModPositive(Q,Base,Quociente,Resto);
    Result[I]:=1+Integer(BigToInt64Exact(Resto));
    Q:=Quociente;
  end;
  { Descoberta 22: os dígitos de menor peso vêm primeiro; o gerador
    antigo permite repetições. Não substituir por permutação nesta etapa. }
end;
function EscolherNomesLegados(K:Integer; const Posicao:TBigInt):TNomesLegados;
var I:Integer; Indices:TIndicesNomesLegados;
begin
  Indices:=EscolherIndicesNomesLegados(K,Posicao);
  Result:=nil; SetLength(Result,K);
  for I:=0 to K-1 do Result[I]:=CutletNameByCanonicalIndex(Indices[I]);
end;
end.

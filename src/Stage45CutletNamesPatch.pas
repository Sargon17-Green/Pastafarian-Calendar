unit Stage45CutletNamesPatch;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt, SourceLanguageCatalog, Stage44CutletNamesDiscovery;
type
  TIndicesNomesPatch22 = TIndicesNomesLegados;
  TNomesPatch22 = TNomesLegados;
function ContarPosicoesNomesPatch22(K:Integer):TBigInt;
function EscolherIndicesNomesDistintos(K:Integer; const Posicao:TBigInt):TIndicesNomesPatch22;
function SequenciasNomesIguais(const A,B:TIndicesNomesPatch22):Boolean;
function SelecionarSequenciaNomes(const Legado,Distinta:TIndicesNomesPatch22;
  out UsouLegado:Boolean):TIndicesNomesPatch22;
function EscolherIndicesNomesPatch22(K:Integer; const Posicao:TBigInt;
  out UsouLegado:Boolean):TIndicesNomesPatch22;
function EscolherNomesPatch22(K:Integer; const Posicao:TBigInt;
  out UsouLegado:Boolean):TNomesPatch22;
implementation

function ContarPosicoesNomesPatch22(K:Integer):TBigInt;
begin
  { O espaço de posições permanece exatamente o da família legada. }
  Result:=ContarPosicoesNomes(K);
end;

function FatorialDescendente(N,K:Integer):TBigInt;
var I:Integer;
begin
  if (K<0) or (K>N) then
    raise ERangeError.Create('Sufixo de permutação fora do domínio.');
  Result:=BigOne;
  for I:=0 to K-1 do
    Result:=BigMultiplyInt64(Result,N-I);
end;

function EscolherIndicesNomesDistintos(K:Integer; const Posicao:TBigInt):TIndicesNomesPatch22;
var
  Disponiveis:array[0..CUTLET_NAME_COUNT-1] of Integer;
  I,Restantes,Sufixo,Escolha,J:Integer;
  Total,Rank0,Bloco,Quociente,Resto:TBigInt;
begin
  Total:=ContarPosicoesNomesPatch22(K);
  if (BigCompare(Posicao,BigOne)<0) or (BigCompare(Posicao,Total)>0) then
    raise ERangeError.Create('Posição fora da família de nomes distintos.');

  for I:=0 to CUTLET_NAME_COUNT-1 do
    Disponiveis[I]:=I+1;
  Restantes:=CUTLET_NAME_COUNT;
  Rank0:=BigSubtract(Posicao,BigOne);
  Result:=nil;
  SetLength(Result,K);

  { Descodificação do rank misto: cada escolha consome um bloco
    P(restantes-1,sufixo), sem materializar a família. }
  for I:=0 to K-1 do begin
    Sufixo:=K-I-1;
    Bloco:=FatorialDescendente(Restantes-1,Sufixo);
    BigDivModPositive(Rank0,Bloco,Quociente,Resto);
    Escolha:=Integer(BigToInt64Exact(Quociente));
    if (Escolha<0) or (Escolha>=Restantes) then
      raise Exception.Create('Dígito de unrank fora do conjunto disponível.');
    Result[I]:=Disponiveis[Escolha];
    for J:=Escolha to Restantes-2 do
      Disponiveis[J]:=Disponiveis[J+1];
    Dec(Restantes);
    Rank0:=Resto;
  end;
  if BigCompare(Rank0,BigZero)<>0 then
    raise Exception.Create('Resto não nulo após o unrank de nomes distintos.');
end;

function SequenciasNomesIguais(const A,B:TIndicesNomesPatch22):Boolean;
var I:Integer;
begin
  Result:=Length(A)=Length(B);
  if not Result then Exit;
  for I:=0 to High(A) do
    if A[I]<>B[I] then Exit(False);
  Result:=True;
end;

function SelecionarSequenciaNomes(const Legado,Distinta:TIndicesNomesPatch22;
  out UsouLegado:Boolean):TIndicesNomesPatch22;
begin
  { O retorno legado é permitido apenas quando comprimento e todos os
    índices coincidem; igualdade de prefixo ou de conjunto não é suficiente. }
  UsouLegado:=SequenciasNomesIguais(Legado,Distinta);
  if UsouLegado then Result:=Legado
  else Result:=Distinta;
end;

function EscolherIndicesNomesPatch22(K:Integer; const Posicao:TBigInt;
  out UsouLegado:Boolean):TIndicesNomesPatch22;
var Legado:TIndicesNomesLegados; Distinta:TIndicesNomesPatch22;
begin
  Legado:=EscolherIndicesNomesLegados(K,Posicao);
  Distinta:=EscolherIndicesNomesDistintos(K,Posicao);
  Result:=SelecionarSequenciaNomes(Legado,Distinta,UsouLegado);
end;

function EscolherNomesPatch22(K:Integer; const Posicao:TBigInt;
  out UsouLegado:Boolean):TNomesPatch22;
var I:Integer; Indices:TIndicesNomesPatch22;
begin
  Indices:=EscolherIndicesNomesPatch22(K,Posicao,UsouLegado);
  Result:=nil;
  SetLength(Result,Length(Indices));
  for I:=0 to High(Indices) do
    Result[I]:=CutletNameByCanonicalIndex(Indices[I]);
end;

end.

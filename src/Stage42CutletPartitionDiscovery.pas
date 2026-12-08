unit Stage42CutletPartitionDiscovery;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt, Stage33YearSelection;
type TComposicaoLegada = array of Integer;
function ContarComposicoesLegadas(G,K:Integer):TBigInt;
function EscolherComposicaoLegada(const Ano:TAnoSelecionado; K:Integer;
  const Rank:TBigInt):TComposicaoLegada;
implementation
function Binomial(N,R:Integer):TBigInt;
var A:array[0..17] of TBigInt; I,J:Integer;
begin
  if (R<0) or (R>N) then Exit(BigZero);
  for J:=0 to 17 do A[J]:=BigZero;
  A[0]:=BigOne;
  for I:=1 to N do
    for J:=R downto 1 do
      A[J]:=BigAdd(A[J],A[J-1]);
  Result:=A[R];
end;
procedure Validar(G,K:Integer);
begin
  if (G<6) or (G>137) or (K<6) or (K>17) or (K>G) then
    raise ERangeError.Create('Dimensões fora do âmbito da descoberta 21.');
end;
function ContarComposicoesLegadas(G,K:Integer):TBigInt;
begin
  Validar(G,K);
  Result:=Binomial(G-1,K-1);
end;
function EscolherComposicaoLegada(const Ano:TAnoSelecionado; K:Integer;
  const Rank:TBigInt):TComposicaoLegada;
var Delta:Int64; G,I,X,Restante:Integer; R,Bloco:TBigInt; Achou:Boolean;
begin
  if (Ano.Par.IndiceAbertura < -4096) or (Ano.Par.IndiceAbertura > 4096)
    or (Ano.Par.IndiceFecho < -4096) or (Ano.Par.IndiceFecho > 4096) then
    raise ERangeError.Create('Índice de portão fora do âmbito.');
  Delta:=Ano.Par.IndiceFecho-Ano.Par.IndiceAbertura;
  if (Delta<6) or (Delta>137) then raise ERangeError.Create('Intervalo de portões inválido.');
  G:=Delta;
  Validar(G,K);
  R:=BigClone(Rank);
  if (BigCompare(R,BigOne)<0) or (BigCompare(R,ContarComposicoesLegadas(G,K))>0) then
    raise ERangeError.Create('Posição fora da família legada.');
  Result:=nil; SetLength(Result,K); Restante:=G;
  for I:=0 to K-2 do begin
    Achou:=False;
    for X:=1 to Restante-(K-I-1) do begin
      Bloco:=Binomial(Restante-X-1,K-I-2);
      if BigCompare(R,Bloco)<=0 then begin
        Result[I]:=X; Dec(Restante,X); Achou:=True; Break;
      end;
      R:=BigSubtract(R,Bloco);
    end;
    if not Achou then raise ERangeError.Create('Falha interna de posição.');
  end;
  Result[K-1]:=Restante;
  { Descoberta: a família antiga ignora o portão interior. Não aplicar o remendo 21. }
end;
end.

unit Stage43CutletPartitionPatch;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt, Stage33YearSelection, Stage42CutletPartitionDiscovery;
function DeslocamentoObrigatorio(const C:TBigInt; const Ano:TAnoSelecionado;
  Portoes:TSelecaoAnosPatch16):Integer;
function ContarComposicoesFiltradas(G,K,Obrigatorio:Integer):TBigInt;
function EscolherComposicaoFiltrada(const Ano:TAnoSelecionado; K,Obrigatorio:Integer;
  const Posicao:TBigInt):TComposicaoLegada;
function EscolherParticaoPatch21(const C:TBigInt; const Ano:TAnoSelecionado;
  K:Integer; const Posicao:TBigInt; Portoes:TSelecaoAnosPatch16):TComposicaoLegada;
implementation
type TBinomios=array[0..136,0..16] of TBigInt;
procedure Validar(G,K,O:Integer);
begin
  if (G<6) or (G>137) or (K<6) or (K>17) or (K>G) or (O<0) or (O>=G) then
    raise ERangeError.Create('Dimensões ou portão obrigatório inválidos.');
end;
function Lacunas(const Ano:TAnoSelecionado):Integer;
var A,B:Int64;
begin
  A:=Ano.Par.IndiceAbertura; B:=Ano.Par.IndiceFecho;
  if (A < -4096) or (A > 4096) or (B < -4096) or (B > 4096) then
    raise ERangeError.Create('Índice de portão inválido.');
  if (B-A<6) or (B-A>137) then
    raise ERangeError.Create('Intervalo inválido.');
  Result:=B-A;
end;
procedure Preparar(var T:TBinomios; G,K:Integer);
var N,R:Integer;
begin
  for N:=0 to G-1 do begin
    T[N,0]:=BigOne;
    for R:=1 to K-1 do begin
      if R>N then T[N,R]:=BigZero
      else if R=N then T[N,R]:=BigOne
      else T[N,R]:=BigAdd(T[N-1,R-1],T[N-1,R]);
    end;
  end;
end;
function C(const T:TBinomios; N,R:Integer):TBigInt;
begin
  if (N<0) or (R<0) or (R>N) then Exit(BigZero);
  Result:=T[N,R];
end;
function DeslocamentoObrigatorio(const C:TBigInt; const Ano:TAnoSelecionado;
  Portoes:TSelecaoAnosPatch16):Integer;
var A,B,L,H,M:Int64; P:TBigInt; G,Comp:Integer;
begin
  G:=Lacunas(Ano);
  if Portoes=nil then raise ERangeError.Create('Fonte de portões ausente.');
  A:=Ano.Par.IndiceAbertura; B:=Ano.Par.IndiceFecho;
  if (BigCompare(Portoes.Portao(A),Ano.Par.Abertura)<>0) or
     (BigCompare(Portoes.Portao(B),Ano.Par.Fecho)<>0) or
     (BigCompare(Ano.Par.Abertura,Ano.Par.Fecho)>=0) then
    raise ERangeError.Create('Extremos do ano inconsistentes.');
  Result:=0;
  if (BigCompare(C,Ano.Par.Abertura)<=0) or (BigCompare(C,Ano.Par.Fecho)>=0) then Exit;
  L:=A+1; H:=B-1;
  while L<=H do begin
    M:=L+(H-L) div 2; P:=Portoes.Portao(M); Comp:=BigCompare(P,C);
    if Comp=0 then Exit(Integer(M-A));
    if Comp<0 then L:=M+1 else H:=M-1;
  end;
end;
function ContarComposicoesFiltradas(G,K,Obrigatorio:Integer):TBigInt;
var T:TBinomios;
begin
  Validar(G,K,Obrigatorio);
  { A família antiga permanece intacta e é utilizada sem filtro. }
  if Obrigatorio=0 then Exit(ContarComposicoesLegadas(G,K));
  Preparar(T,G,K);
  Result:=C(T,G-2,K-2);
end;
function EscolherComposicaoFiltrada(const Ano:TAnoSelecionado; K,Obrigatorio:Integer;
  const Posicao:TBigInt):TComposicaoLegada;
var T:TBinomios; G,I,X,Restante,Prefixo,Corte,Partes:Integer;
  R,Total,Bloco:TBigInt; Cumprido,Achou:Boolean;
begin
  G:=Lacunas(Ano); Validar(G,K,Obrigatorio);
  if Obrigatorio=0 then Exit(EscolherComposicaoLegada(Ano,K,Posicao));
  Preparar(T,G,K); Total:=C(T,G-2,K-2);
  R:=BigClone(Posicao);
  if (BigCompare(R,BigOne)<0) or (BigCompare(R,Total)>0) then
    raise ERangeError.Create('Posição fora da família filtrada.');
  Result:=nil; SetLength(Result,K); Restante:=G; Prefixo:=0; Cumprido:=False;
  for I:=0 to K-2 do begin
    Partes:=K-I-1; Achou:=False;
    for X:=1 to Restante-Partes do begin
      Corte:=Prefixo+X;
      if Cumprido or (Corte=Obrigatorio) then
        Bloco:=C(T,Restante-X-1,Partes-1)
      else if Corte<Obrigatorio then
        Bloco:=C(T,Restante-X-2,Partes-2)
      else Bloco:=BigZero;
      if BigCompare(R,Bloco)<=0 then begin
        Result[I]:=X; Dec(Restante,X); Prefixo:=Corte;
        if Corte=Obrigatorio then Cumprido:=True;
        Achou:=True; Break;
      end;
      R:=BigSubtract(R,Bloco);
    end;
    if not Achou then raise ERangeError.Create('Falha interna na seleção filtrada.');
  end;
  if not Cumprido then raise ERangeError.Create('Portão obrigatório não incluído.');
  Result[K-1]:=Restante;
  { A contagem por blocos equivale ao filtro estável dos separadores legados:
    não se altera a família antiga nem a sua ordem, nem se materializa a lista. }
end;
function EscolherParticaoPatch21(const C:TBigInt; const Ano:TAnoSelecionado;
  K:Integer; const Posicao:TBigInt; Portoes:TSelecaoAnosPatch16):TComposicaoLegada;
begin
  Result:=EscolherComposicaoFiltrada(Ano,K,DeslocamentoObrigatorio(C,Ano,Portoes),Posicao);
end;
end.

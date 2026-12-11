unit Stage46MonthLengthsDiscovery;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt;

const
  LIMITE_LISTA_ETAPA46 = 4096;
  ANO_MIN_ETAPA46 = 252;
  ANO_MAX_ETAPA46 = 5778;
  MESES_MIN_ETAPA46 = 3;
  MESES_MAX_ETAPA46 = 47;
  MES_MIN_ETAPA46 = 4;
  MES_MAX_ETAPA46 = 123;

type
  EStage46LimiteLista = class(ERangeError);
  TComprimentosLegados = array of Integer;
  TListaComprimentosLegada = array of TComprimentosLegados;

{ Contagem diagnóstica exata, apenas para provar a dimensão e impedir OOM.
  Não é um backend de seleção, não há itemAt1 nem lista virtual. }
function ProvarCardinalidadeComprimentos(L,K:Integer):TBigInt;
function ProvarBytesMinimosComprimentos(L,K:Integer; const Cardinalidade:TBigInt):TBigInt;
{ API histórica: materializa todas as possibilidades em ordem lexicográfica.
  O limite rígido é uma proteção da descoberta, não um remendo semântico. }
function ListarTodosComprimentosLegados(L,K:Integer; out Alocadas:Integer):TListaComprimentosLegada;

implementation

procedure ValidarPerfil(L,K:Integer);
begin
  if (L<ANO_MIN_ETAPA46) or (L>ANO_MAX_ETAPA46) or
     (K<MESES_MIN_ETAPA46) or (K>MESES_MAX_ETAPA46) then
    raise ERangeError.Create('Ano ou quantidade de meses fora do domínio.');
  if (L<K*MES_MIN_ETAPA46) or (L>K*MES_MAX_ETAPA46) then
    raise ERangeError.Create('Ano incompatível com os comprimentos permitidos.');
end;

function BinomialDiagnostico(N,K:Integer):TBigInt;
var I:Integer; Q,R,P:TBigInt;
begin
  if (K<0) or (N<K) then Exit(BigZero);
  if K>N-K then K:=N-K;
  Result:=BigOne;
  for I:=1 to K do begin
    P:=BigMultiplyUInt32(Result,UInt32(N-K+I));
    BigDivModPositive(P,BigFromInt64(I),Q,R);
    if not BigIsZero(R) then
      raise Exception.Create('Divisão inexata no coeficiente binomial.');
    Result:=Q;
  end;
end;

function ProvarCardinalidadeComprimentos(L,K:Integer):TBigInt;
var S,J,JMax,Espelho:Integer; Termo:TBigInt;
begin
  ValidarPerfil(L,K);
  S:=L-MES_MIN_ETAPA46*K;
  { A reflexão x -> 119-x conserva a contagem. }
  Espelho:=(MES_MAX_ETAPA46-MES_MIN_ETAPA46)*K-S;
  if Espelho<S then S:=Espelho;
  JMax:=S div (MES_MAX_ETAPA46-MES_MIN_ETAPA46+1);
  if JMax>K then JMax:=K;
  Result:=BigZero;
  { Inclusão-exclusão, sem enumerar ou guardar a família. }
  for J:=0 to JMax do begin
    Termo:=BigMultiply(BinomialDiagnostico(K,J),
      BinomialDiagnostico(S-120*J+K-1,K-1));
    if Odd(J) then Result:=BigSubtract(Result,Termo)
    else Result:=BigAdd(Result,Termo);
  end;
  if BigCompare(Result,BigOne)<0 then
    raise Exception.Create('Cardinalidade impossível num perfil válido.');
end;

function ProvarBytesMinimosComprimentos(L,K:Integer; const Cardinalidade:TBigInt):TBigInt;
begin
  ValidarPerfil(L,K);
  if BigCompare(Cardinalidade,BigOne)<0 then
    raise ERangeError.Create('Cardinalidade não positiva.');
  { Só células Integer; não inclui referências, cabeçalhos ou alocador. }
  Result:=BigMultiplyInt64(Cardinalidade,Int64(K)*SizeOf(Integer));
end;

function ListarTodosComprimentosLegados(L,K:Integer; out Alocadas:Integer):TListaComprimentosLegada;
var
  Total:TBigInt;
  Esperadas,Usadas:Integer;
  Caminho:TComprimentosLegados;
  Lista:TListaComprimentosLegada;

  procedure Enumerar(Posicao,Restante:Integer);
  var X,Lo,Hi,Restantes,I:Integer;
  begin
    if Posicao=K then begin
      if Restante<>0 then Exit;
      if Usadas>=Esperadas then
        raise Exception.Create('Enumeração excedeu a contagem provada.');
      SetLength(Lista[Usadas],K);
      for I:=0 to K-1 do Lista[Usadas][I]:=Caminho[I];
      Inc(Usadas);
      Alocadas:=Usadas;
      Exit;
    end;
    Restantes:=K-Posicao-1;
    Lo:=Restante-Restantes*MES_MAX_ETAPA46;
    if Lo<MES_MIN_ETAPA46 then Lo:=MES_MIN_ETAPA46;
    Hi:=Restante-Restantes*MES_MIN_ETAPA46;
    if Hi>MES_MAX_ETAPA46 then Hi:=MES_MAX_ETAPA46;
    for X:=Lo to Hi do begin
      Caminho[Posicao]:=X;
      Enumerar(Posicao+1,Restante-X);
    end;
  end;

begin
  Result:=nil;
  Alocadas:=0;
  Total:=ProvarCardinalidadeComprimentos(L,K);
  if BigCompare(Total,BigFromInt64(LIMITE_LISTA_ETAPA46))>0 then
    raise EStage46LimiteLista.Create('A lista materializada excede o limite de segurança.');
  { Nenhuma linha, vetor de caminhos ou lista é alocada antes da porta. }
  Esperadas:=Integer(BigToInt64Exact(Total));
  Lista:=nil;
  Caminho:=nil;
  SetLength(Lista,Esperadas);
  SetLength(Caminho,K);
  Usadas:=0;
  Enumerar(0,L);
  if Usadas<>Esperadas then
    raise Exception.Create('Enumeração incompleta.');
  Result:=Lista;
end;

end.

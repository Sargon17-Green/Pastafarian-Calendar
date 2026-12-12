unit Stage47VirtualLegacyList;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt, Stage46MonthLengthsDiscovery;

const LIMITE_CELULAS_DP = 134256;

type
  TVirtualLegacyList = class
  private
    FL, FK, FCap, FCelulas: Integer;
    FEspelho: Boolean;
    FTabela: array of array of TBigInt;
    function Bloco(J, Soma: Integer): TBigInt;
  public
    constructor Create(L, K: Integer);
    function Count: TBigInt;
    function ItemAt1(const Rank: TBigInt): TComprimentosLegados;
    property CelulasDP: Integer read FCelulas;
  end;

implementation

constructor TVirtualLegacyList.Create(L, K: Integer);
var J, S, MaxS: Integer; Janela: TBigInt;
begin
  inherited Create;
  if (L < ANO_MIN_ETAPA46) or (L > ANO_MAX_ETAPA46) or
     (K < MESES_MIN_ETAPA46) or (K > MESES_MAX_ETAPA46) then
    raise ERangeError.Create('Perfil virtual fora do domínio.');
  if (L < 4*K) or (L > 123*K) then
    raise ERangeError.Create('Soma incompatível com o perfil virtual.');
  FL:=L; FK:=K;
  FCap:=L-4*K;
  FEspelho:=123*K-L < FCap;
  if FEspelho then FCap:=123*K-L;
  { A reflexão de cada componente preserva contagens, não altera
    a ordem de seleção: itemAt1 continua a percorrer valores crescentes. }
  if (K+1)*(FCap+1)>LIMITE_CELULAS_DP then
    raise ERangeError.Create('Limite de células DP excedido.');
  SetLength(FTabela,K+1);
  SetLength(FTabela[0],1);
  FTabela[0][0]:=BigOne;
  FCelulas:=1;
  for J:=1 to K do begin
    MaxS:=119*J;
    if MaxS>FCap then MaxS:=FCap;
    SetLength(FTabela[J],MaxS+1);
    Inc(FCelulas,MaxS+1);
    Janela:=BigZero;
    for S:=0 to MaxS do begin
      if S<=High(FTabela[J-1]) then
        Janela:=BigAdd(Janela,FTabela[J-1][S]);
      if (S>=120) and (S-120<=High(FTabela[J-1])) then
        Janela:=BigSubtract(Janela,FTabela[J-1][S-120]);
      FTabela[J][S]:=BigClone(Janela);
    end;
  end;
  if BigCompare(FTabela[K][FCap],BigOne)<0 then
    raise Exception.Create('Cardinalidade DP impossível.');
end;

function TVirtualLegacyList.Bloco(J, Soma: Integer): TBigInt;
var S: Integer;
begin
  if (Soma<4*J) or (Soma>123*J) then Exit(BigZero);
  if FEspelho then S:=123*J-Soma else S:=Soma-4*J;
  if S>High(FTabela[J]) then
    raise Exception.Create('Sufixo viável fora da tabela DP.');
  Result:=BigClone(FTabela[J][S]);
end;

function TVirtualLegacyList.Count: TBigInt;
begin
  Result:=BigClone(FTabela[FK][FCap]);
end;

function TVirtualLegacyList.ItemAt1(const Rank: TBigInt): TComprimentosLegados;
var R, N: TBigInt; Posicao, Soma, X, Lo, Hi, J: Integer; Achou: Boolean;
begin
  Result:=nil;
  if (BigCompare(Rank,BigOne)<0) or
     (BigCompare(Rank,FTabela[FK][FCap])>0) then
    raise ERangeError.Create('Rank virtual fora de 1..count.');
  R:=BigClone(Rank);
  SetLength(Result,FK);
  Soma:=FL;
  for Posicao:=0 to FK-1 do begin
    J:=FK-Posicao-1;
    Lo:=Soma-123*J;
    if Lo<4 then Lo:=4;
    Hi:=Soma-4*J;
    if Hi>123 then Hi:=123;
    Achou:=False;
    for X:=Lo to Hi do begin
      N:=Bloco(J,Soma-X);
      if BigCompare(R,N)>0 then R:=BigSubtract(R,N)
      else begin
        Result[Posicao]:=X;
        Dec(Soma,X);
        Achou:=True;
        Break;
      end;
    end;
    if not Achou then raise Exception.Create('Rank não localizado.');
  end;
  if (Soma<>0) or (BigCompare(R,BigOne)<>0) then
    raise Exception.Create('Invariante final do unrank violada.');
end;

end.

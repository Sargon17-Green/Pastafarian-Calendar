unit Stage49LegalWeaving;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}

interface

uses SysUtils, BigInt, PastafariCalendar, Stage46MonthLengthsDiscovery;

const
  MAX_CELULAS_TECEDURA = 131929;

type
  TListaTeceduras = class
  private
    FTamanhos: TComprimentosLegados;
    FTotal, FCelulas: Integer;
    FTabela: array of array of TBigInt;
    procedure ValidarRank(const Rank: TBigInt);
  public
    constructor Create(const A: TComprimentosLegados);
    function Count: TBigInt;
    function ItemAt1(const Rank: TBigInt): TComprimentosLegados;
    { Posição explícita para verificar a decisão sobre o legado. }
    function PorPosicao(const Fluxo: TPastafariAnswerStream; const Rank: TBigInt;
      out UsouGhost: Boolean): TComprimentosLegados;
    function PorFluxo(const Fluxo: TPastafariAnswerStream; out Rank: TBigInt;
      out UsouGhost: Boolean): TComprimentosLegados;
    function PorMolho(const Molho: TPastafariSauceState; out Rank: TBigInt;
      out UsouGhost: Boolean): TComprimentosLegados;
    property CelulasDP: Integer read FCelulas;
  end;

implementation

uses Stage48DailyWeavingDiscovery;

{ Todos os fatores e divisores escalares são positivos e menores que 5779.
  O resto vezes BIG_BASE mais um membro cabe em UInt64. }
function RazaoExata(const A: TBigInt; Cima, Baixo: Integer): TBigInt;
var
  V: TBigInt;
  I: Integer;
  R: UInt64;
begin
  if (Cima<1) or (Baixo<1) or (Cima>5778) or (Baixo>5778) or (A.Sign<=0) then
    raise Exception.Create('Razão da tecedura fora do domínio.');
  if Cima=Baixo then Exit(A);
  V:=BigMultiplyUInt32(A,UInt32(Cima));
  R:=0;
  for I:=High(V.Digits) downto 0 do begin
    R:=R*BIG_BASE+V.Digits[I];
    V.Digits[I]:=UInt32(R div UInt64(Baixo));
    R:=R mod UInt64(Baixo);
  end;
  if R<>0 then raise Exception.Create('Divisão inexata na tecedura.');
  if V.Digits[High(V.Digits)]=0 then SetLength(V.Digits,Length(V.Digits)-1);
  Result:=V;
end;

function Intercalacoes(N,M: Integer): TBigInt;
var I: Integer;
begin
  Result:=BigOne;
  if N>0 then
    for I:=1 to M-2 do Result:=RazaoExata(Result,N+I,I);
end;

constructor TListaTeceduras.Create(const A: TComprimentosLegados);
var
  J, N, M, Limite: Integer;
  Coef, Termo: TBigInt;
begin
  inherited Create;
  if (Length(A)<3) or (Length(A)>47) then
    raise ERangeError.Create('Quantidade de meses inválida.');
  FTotal:=0;
  FCelulas:=0;
  for J:=0 to High(A) do begin
    if (A[J]<4) or (A[J]>123) then
      raise ERangeError.Create('Comprimento mensal inválido.');
    Inc(FCelulas,FTotal-J+1);
    Inc(FTotal,A[J]);
  end;
  if (FTotal<252) or (FTotal>5778) then
    raise ERangeError.Create('Duração do ano inválida.');
  if FCelulas>MAX_CELULAS_TECEDURA then
    raise Exception.Create('Limite da tabela triangular excedido.');
  FTamanhos:=Copy(A,0,Length(A));
  SetLength(FTabela,Length(A));
  Limite:=FTotal-Length(A);
  for J:=High(A) downto 0 do begin
    M:=A[J];
    Dec(Limite,M-1);
    SetLength(FTabela[J],Limite+1);
    Coef:=BigOne;
    for N:=0 to Limite do begin
      { F(j,n) conta inserções dos meses por abrir numa projeção fixa.
        A última linha implícita F(K,n) vale sempre 1. }
      if N>0 then Coef:=RazaoExata(Coef,N+M-2,N);
      if J=High(A) then Termo:=Coef
      else Termo:=BigMultiply(Coef,FTabela[J+1][N+M-1]);
      if N=0 then FTabela[J][N]:=Termo
      else FTabela[J][N]:=BigAdd(FTabela[J][N-1],Termo);
    end;
  end;
end;

function TListaTeceduras.Count: TBigInt;
begin
  Result:=BigClone(FTabela[0][0]);
end;

procedure TListaTeceduras.ValidarRank(const Rank: TBigInt);
begin
  if (Rank.Sign<=0) or (BigCompare(Rank,FTabela[0][0])>0) then
    raise ERangeError.Create('Posição fora da família de teceduras.');
end;

function TListaTeceduras.ItemAt1(const Rank: TBigInt): TComprimentosLegados;
var
  Restam: TComprimentosLegados;
  R, A, B, MenorA, MenorB: TBigInt;
  P, I, J, N, S, K, Fechados: Integer;
begin
  Result:=nil;
  ValidarRank(Rank);
  R:=BigClone(Rank);
  K:=Length(FTamanhos);
  SetLength(Restam,K);
  SetLength(Result,FTotal);
  J:=0; Fechados:=0; N:=0; A:=BigOne;
  for P:=0 to FTotal-1 do begin
    { A conta as projeções ativas. B conta todas as continuações que
      começam por um ativo, bloco anterior à próxima abertura. }
    if N=0 then B:=BigZero
    else if J=K then B:=A
    else B:=BigMultiply(A,FTabela[J][N-1]);
    if BigCompare(R,B)>0 then begin
      if J=K then raise Exception.Create('Abertura além do último mês.');
      R:=BigSubtract(R,B);
      A:=BigMultiply(Intercalacoes(N,FTamanhos[J]),A);
      Restam[J]:=FTamanhos[J]-1;
      Inc(N,Restam[J]);
      Inc(J);
      Result[P]:=J;
      Continue;
    end;

    I:=J-1; S:=N;
    while I>Fechados do begin
      { Reservar também a primeira posição para um mês menor.
        Se resta uma só cópia de I, o bloco de I é vazio. }
      MenorA:=RazaoExata(A,S-Restam[I],S-1);
      if J=K then MenorB:=MenorA
      else MenorB:=RazaoExata(B,S-Restam[I],S-1);
      if BigCompare(R,MenorB)>0 then begin
        R:=BigSubtract(R,MenorB);
        A:=BigSubtract(A,MenorA);
        Break;
      end;
      A:=MenorA; B:=MenorB;
      Dec(S,Restam[I]); Dec(I);
    end;
    if (I<Fechados) or (Restam[I]<=0) or (A.Sign<=0) then
      raise Exception.Create('Projeção ativa inconsistente.');
    Result[P]:=I+1;
    Dec(Restam[I]); Dec(N);
    if Restam[I]=0 then begin
      if I<>Fechados then raise Exception.Create('Fecho prematuro.');
      Inc(Fechados);
    end;
  end;
  if (N<>0) or (J<>K) or (Fechados<>K) or
     (BigCompare(R,BigOne)<>0) or (BigCompare(A,BigOne)<>0) then
    raise Exception.Create('Estado terminal inválido na tecedura.');
end;

function TListaTeceduras.PorPosicao(const Fluxo: TPastafariAnswerStream;
  const Rank: TBigInt; out UsouGhost: Boolean): TComprimentosLegados;
var
  Antiga, Correta: TComprimentosLegados;
  I: Integer;
begin
  UsouGhost:=False;
  ValidarRank(Rank);
  Antiga:=LegacyChooseEachDaySeparately(FTamanhos,Fluxo.First,Fluxo.DirectionStep);
  Correta:=ItemAt1(Rank);
  if Length(Antiga)<>Length(Correta) then Exit(Correta);
  for I:=0 to High(Correta) do
    if Antiga[I]<>Correta[I] then Exit(Correta);
  UsouGhost:=True;
  Result:=Antiga;
end;

function TListaTeceduras.PorFluxo(const Fluxo: TPastafariAnswerStream;
  out Rank: TBigInt; out UsouGhost: Boolean): TComprimentosLegados;
begin
  if BigCompare(FTabela[0][0],BigFromDecimal('170141183460469231731687303715884105727'))<=0
  then Rank:=ChooseRankShort(Fluxo,FTabela[0][0])
  else Rank:=ChooseRankWide(Fluxo,FTabela[0][0]);
  Result:=PorPosicao(Fluxo,Rank,UsouGhost);
end;

function TListaTeceduras.PorMolho(const Molho: TPastafariSauceState;
  out Rank: TBigInt; out UsouGhost: Boolean): TComprimentosLegados;
begin
  Result:=PorFluxo(AskBowlInSauceState(Molho,4,32),Rank,UsouGhost);
end;

end.

unit Stage33YearSelection;
{$IFDEF FPC}
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$ENDIF}
interface
uses SysUtils, BigInt, Stage02WorkCounts, PastafariCalendar, Stage33YearLimitPatch;
const
  FOUNDATION = -15055671;
  MAX_GATE_INDEX = 4096; { bounded scope, not arbitrary-date support }
type
  TAnoSelecionado = record
    Numero: TBigInt;
    Par: TCandidatoAno;
  end;
  TSelecaoAno = record
    Candidatos: TCandidatosAno;
    Contagem, Rank: TBigInt;
    Pergunta: TBigInt;
    Selo: Integer;
    Ano: TAnoSelecionado;
  end;
  TSelecaoAnosPatch16 = class
  private
    FPos, FNeg: array of TBigInt;
{$ifdef QA_ETAPA55_TRECHOS}
  protected
    function PosicaoAnual(const C,Q:TBigInt; Selo:Integer; const N:TBigInt):TBigInt; virtual;
  private
{$endif}
    function Selecionar(const C, Pergunta, Numero: TBigInt;
      Selo: Integer; const Entrada: TCandidatosAno): TSelecaoAno;
  public
    constructor Create;
    function Portao(K: Int64): TBigInt; virtual; { overridable gate source for bounded differential QA }
    function Year5000(const C: TBigInt): TSelecaoAno;
    function NextYear(const C: TBigInt; const Conhecido: TAnoSelecionado): TSelecaoAno;
    function PreviousYear(const C: TBigInt; const Conhecido: TAnoSelecionado): TSelecaoAno;
    function LocateYear(const C, TargetDay: TBigInt): TSelecaoAno;
  end;
function MolhoProducaoPatch16(const C,T: TBigInt): TPastafariSauceState;
implementation
const
  { Gate indices are bounded to +/-4096; this cap safely exceeds the maximum
    one-year steps possible inside that bounded gate envelope. }
  MAX_YEAR_STEPS = 1024;

function MolhoProducaoPatch16(const C,T: TBigInt): TPastafariSauceState;
const Primos: array[1..6] of Integer = (17,19,23,29,31,37);
var W:TWorkCounts; S:TStoneSnapshotTable; H:THiddenDropHistory;
  HT:THiddenDropTrace; V:TCompletedVisibleHistory;
  BT:TPastafariBowlStateTrace; PT:TPastafariPostStirTrace;
  P1,P3,P7,X:TBigInt; I,J:Integer;
begin
  W:=ComputeWorkCounts(C,T);
  S:=StoneSnapshot;
  H:=HiddenDropHistory(C,T,HT);
  for I:=1 to 46 do begin
    P1:=PriorHistoryRead(H,V,I,1);
    P3:=PriorHistoryRead(H,V,I,3);
    P7:=PriorHistoryRead(H,V,I,7);
    X:=BigMultiply(S[I][1],W.Action);
    X:=BigAdd(X,BigMultiply(S[I][2],W.Target));
    X:=BigAdd(X,BigMultiply(S[I][3],W.Distance));
    X:=BigAdd(X,BigMultiply(S[I][4],W.Connection));
    X:=BigAdd(X,BigMultiplyInt64(S[I][5],W.Direction));
    X:=BigAdd(X,P1);
    X:=BigAdd(X,BigMultiplyInt64(P3,3));
    X:=BigAdd(X,BigMultiplyInt64(P7,5));
    X:=BigSave(BigAddInt64(X,I));
    for J:=1 to 11 do X:=VisibleGrindStep(X,P1,P3,P7,S[I],J);
    V[I]:=X;
  end;
  for I:=1 to 6 do begin
    X:=BigAdd(W.Action,BigMultiplyInt64(W.Target,I));
    X:=BigAdd(X,W.Distance);
    X:=BigAdd(X,W.Connection);
    X:=BigAddInt64(X,W.Direction+Primos[I]*Primos[I]);
    Result.Bowls[I]:=BigSave(BigAddInt64(BigSquare(X),I));
  end;
  ApplyVisibleDropsToBowls(Result.Bowls,V,S,Result.OrderAtDrop46,BT);
  ApplyPostStir12(Result,PT);
end;
function PerguntarRank(const C,T:TBigInt; Selo:Integer; const N:TBigInt):TBigInt;
var Molho:TPastafariSauceState; Fluxo:TPastafariAnswerStream;
begin
  Molho:=MolhoProducaoPatch16(C,T);
  Fluxo:=AskBowlInSauceState(Molho,1,Selo);
  Result:=ChooseRankShort(Fluxo,N);
end;
{$ifdef QA_ETAPA55_TRECHOS}
function TSelecaoAnosPatch16.PosicaoAnual(const C,Q:TBigInt; Selo:Integer;
  const N:TBigInt):TBigInt;
begin
  Result:=PerguntarRank(C,Q,Selo,N);
end;
{$endif}
constructor TSelecaoAnosPatch16.Create;
begin
  inherited Create;
  SetLength(FPos,1); SetLength(FNeg,1);
  FPos[0]:=BigFromInt64(FOUNDATION); FNeg[0]:=BigClone(FPos[0]);
end;
function TSelecaoAnosPatch16.Portao(K:Int64):TBigInt;
var N,Gap:Integer; F,Q:TBigInt;
begin
  if (K < -MAX_GATE_INDEX) or (K > MAX_GATE_INDEX) then
    raise ERangeError.Create('Limite de portoes Stage33.');
  F:=BigFromInt64(FOUNDATION);
  if K>=0 then begin
    while Length(FPos)<=K do begin
      N:=Length(FPos); Q:=BigAddInt64(F,N);
      Gap:=41+BigToInt64Exact(PerguntarRank(F,Q,1,BigFromInt64(922)));
      SetLength(FPos,N+1); FPos[N]:=BigAddInt64(FPos[N-1],Gap);
    end;
    Result:=BigClone(FPos[K]);
  end else begin
    while Length(FNeg)<=-K do begin
      N:=Length(FNeg); Q:=BigSubtractInt64(F,N);
      Gap:=41+BigToInt64Exact(PerguntarRank(F,Q,1,BigFromInt64(922)));
      SetLength(FNeg,N+1); FNeg[N]:=BigSubtractInt64(FNeg[N-1],Gap);
    end;
    Result:=BigClone(FNeg[-K]);
  end;
end;
procedure Anexar(var A:TCandidatosAno; I,J:Int64; const P,Q:TBigInt);
var N:SizeInt;
begin
  N:=Length(A); SetLength(A,N+1);
  A[N].IndiceAbertura:=I; A[N].IndiceFecho:=J;
  A[N].Abertura:=BigClone(P); A[N].Fecho:=BigClone(Q);
end;
function Comprimento(const P:TCandidatoAno):TBigInt;
begin Result:=BigSubtract(P.Fecho,P.Abertura); end;
function TSelecaoAnosPatch16.Selecionar(const C,Pergunta,Numero:TBigInt;
  Selo:Integer; const Entrada:TCandidatosAno):TSelecaoAno;
var I,J,L,H:SizeInt; X:TCandidatoAno; R:Int64; RunLength:TBigInt;
begin
  Result.Candidatos:=PrepararCandidatosAnoPatch16(Entrada);
  if Length(Result.Candidatos)=0 then raise ERangeError.Create('Sem candidatos de ano.');
  { Stable length-only insertion sort: PATCH17 intentionally absent. }
  for I:=1 to High(Result.Candidatos) do begin
    X:=Result.Candidatos[I]; J:=I;
    while J>0 do begin
      if BigCompare(Comprimento(Result.Candidatos[J-1]),Comprimento(X))<=0 then Break;
      Result.Candidatos[J]:=Result.Candidatos[J-1]; Dec(J);
    end;
    Result.Candidatos[J]:=X;
  end;
  { PATCH17: preserve the stable length-only pass, then sort only each
    equal-length run by earlier opening gate. Never use a global two-key sort. }
  I:=0;
  while I<Length(Result.Candidatos) do begin
    RunLength:=Comprimento(Result.Candidatos[I]);
    J:=I+1;
    while J<Length(Result.Candidatos) do begin
      if BigCompare(RunLength,Comprimento(Result.Candidatos[J]))<>0 then Break;
      Inc(J);
    end;
    for L:=I+1 to J-1 do begin
      X:=Result.Candidatos[L]; H:=L;
      while H>I do begin
        if BigCompare(Result.Candidatos[H-1].Abertura,X.Abertura)<=0 then Break;
        Result.Candidatos[H]:=Result.Candidatos[H-1]; Dec(H);
      end;
      Result.Candidatos[H]:=X;
    end;
    I:=J;
  end;
  Result.Contagem:=BigFromInt64(Length(Result.Candidatos));
  Result.Pergunta:=BigClone(Pergunta); Result.Selo:=Selo;
{$ifdef QA_ETAPA55_TRECHOS}
  Result.Rank:=PosicaoAnual(C,Pergunta,Selo,Result.Contagem);
{$else}
  Result.Rank:=PerguntarRank(C,Pergunta,Selo,Result.Contagem);
{$endif}
  R:=BigToInt64Exact(Result.Rank);
  if (R<1) or (R>Length(Result.Candidatos)) then raise ERangeError.Create('Rank fora da lista.');
  Result.Ano.Numero:=BigClone(Numero); Result.Ano.Par:=Result.Candidatos[R-1];
end;
function TSelecaoAnosPatch16.Year5000(const C:TBigInt):TSelecaoAno;
var I,J,L,H:Int64; P,Q,LowDay,HighDay:TBigInt; A:TCandidatosAno;
begin
  A:=nil; L:=0; H:=0;
  LowDay:=BigSubtractInt64(C,LEGACY_YEAR_MAX);
  HighDay:=BigAddInt64(C,LEGACY_YEAR_MAX);
  while BigCompare(Portao(L),LowDay)>0 do Dec(L);
  while BigCompare(Portao(H),HighDay)<0 do Inc(H);
  { Canonical nested ascending indices, but not the future tie repair. }
  for I:=L to H-1 do begin
    P:=Portao(I);
    if BigCompare(P,C)>=0 then Break;
    if BigCompare(P,LowDay)<0 then Continue;
    for J:=I+1 to H do begin
      Q:=Portao(J);
      if BigCompare(BigSubtract(Q,P),BigFromInt64(LEGACY_YEAR_MAX))>0 then Break;
      if BigCompare(Q,C)>=0 then Anexar(A,I,J,P,Q);
    end;
  end;
  Result:=Selecionar(C,C,BigFromInt64(5000),10,A);
end;
function TSelecaoAnosPatch16.NextYear(const C:TBigInt; const Conhecido:TAnoSelecionado):TSelecaoAno;
var I,J:Int64; P,Q:TBigInt; A:TCandidatosAno;
begin
  A:=nil; I:=Conhecido.Par.IndiceFecho; P:=Portao(I);
  if BigCompare(P,Conhecido.Par.Fecho)<>0 then raise ERangeError.Create('Fecho inconsistente.');
  J:=I+1;
  while True do begin
    Q:=Portao(J);
    if BigCompare(BigSubtract(Q,P),BigFromInt64(LEGACY_YEAR_MAX))>0 then Break;
    Anexar(A,I,J,P,Q); Inc(J);
  end;
  Result:=Selecionar(C,P,BigAddInt64(Conhecido.Numero,1),11,A);
end;
function TSelecaoAnosPatch16.PreviousYear(const C:TBigInt; const Conhecido:TAnoSelecionado):TSelecaoAno;
var I,J:Int64; P,Q:TBigInt; A:TCandidatosAno;
begin
  A:=nil; J:=Conhecido.Par.IndiceAbertura; Q:=Portao(J);
  if BigCompare(Q,Conhecido.Par.Abertura)<>0 then raise ERangeError.Create('Abertura inconsistente.');
  I:=J-1;
  while True do begin
    P:=Portao(I);
    if BigCompare(BigSubtract(Q,P),BigFromInt64(LEGACY_YEAR_MAX))>0 then Break;
    Anexar(A,I,J,P,Q); Dec(I);
  end;
  Result:=Selecionar(C,Q,BigSubtractInt64(Conhecido.Numero,1),12,A);
end;

function TSelecaoAnosPatch16.LocateYear(const C,TargetDay:TBigInt):TSelecaoAno;
var Steps:Int64; PreviousBoundary:TBigInt;
begin
  Result:=Year5000(C); Steps:=0;
  while BigCompare(TargetDay,Result.Ano.Par.Fecho)>0 do begin
    if Steps>=MAX_YEAR_STEPS then
      raise ERangeError.Create('LocateYear exceeded the bounded forward walk.');
    PreviousBoundary:=BigClone(Result.Ano.Par.Fecho);
    Result:=NextYear(C,Result.Ano);
    if BigCompare(Result.Ano.Par.Fecho,PreviousBoundary)<=0 then
      raise ERangeError.Create('NextYear did not advance the closing gate.');
    Inc(Steps);
  end;
  while BigCompare(TargetDay,Result.Ano.Par.Abertura)<=0 do begin
    if Steps>=MAX_YEAR_STEPS then
      raise ERangeError.Create('LocateYear exceeded the bounded backward walk.');
    PreviousBoundary:=BigClone(Result.Ano.Par.Abertura);
    Result:=PreviousYear(C,Result.Ano);
    if BigCompare(Result.Ano.Par.Abertura,PreviousBoundary)>=0 then
      raise ERangeError.Create('PreviousYear did not retreat the opening gate.');
    Inc(Steps);
  end;
  if not ((BigCompare(Result.Ano.Par.Abertura,TargetDay)<0) and
          (BigCompare(TargetDay,Result.Ano.Par.Fecho)<=0)) then
    raise ERangeError.Create('LocateYear did not converge to (open,close].');
end;
end.

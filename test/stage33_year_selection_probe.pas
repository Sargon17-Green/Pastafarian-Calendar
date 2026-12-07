program stage33_year_selection_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, PastafariCalendar, Stage33YearSelection,
  Stage33YearLimitPatch, NormativeOracle, NormativeCalendarOracle;
type TPair = record I,J,L:Int64; end;
  TSyntheticGates = class(TSelecaoAnosPatch16)
    EmptyMode:Boolean;
    function Portao(K:Int64):TBigInt; override;
  end;
const SyntheticOffsets:array[0..10] of Int64=(0,42,84,126,168,251,252,5778,5779,5781,5782);
var D:TSelecaoAnosPatch16; O:TGateCache; C:TBigInt; Base,Next,Prev:TSelecaoAno;
  Checks:Int64; Synthetic:Boolean;
function FixtureDay(K:Int64; EmptyMode:Boolean):Int64;
var N,Offset:Int64;
begin
  if (K < -12) or (K > 12) then raise ERangeError.Create('fixture envelope');
  N:=Abs(K);
  if EmptyMode then Offset:=6000*N
  else if N<=10 then Offset:=SyntheticOffsets[N]
  else Offset:=5782+6000*(N-10);
  if K<0 then Offset:=-Offset;
  Result:=FOUNDATION+Offset;
end;
function TSyntheticGates.Portao(K:Int64):TBigInt;
begin Result:=BigFromInt64(FixtureDay(K,EmptyMode)); end;
procedure Require(B:Boolean; const Msg:string);
begin Inc(Checks); if not B then raise Exception.Create(Msg); end;
function Day(K:Int64):Int64;
var A,B:TBigInt;
begin
  if Synthetic then A:=BigFromInt64(FixtureDay(K,False)) else A:=O.Gate(K);
  B:=D.Portao(K);
  Require(BigCompare(A,B)=0,'gate '+IntToStr(K));
  Result:=BigToInt64Exact(A);
end;
procedure CheckSauce(const C,T:TBigInt);
var A:TPastafariSauceState; B:TSauceResult; I:Integer;
begin
  A:=MolhoProducaoPatch16(C,T); B:=NormativeOracle.Sauce(C,T);
  for I:=1 to 6 do begin
    Require(BigCompare(A.Bowls[I],B.Bowls[I])=0,'Sauce bowl');
    Require(A.OrderAtDrop46[I]=B.OrderAtDrop46[I],'Sauce order');
  end;
end;
procedure CheckSelection(const S:TSelecaoAno; Mode:Integer; Anchor:Int64);
var L,H,I,J,K,N,R,CD,P,Q,LengthDays,ExpectDay:Int64;
  Pairs:array of TPair; X:TPair; B:TSauceResult; Stream:TAnswerStream;
  ExpectedRank,ExpectedNumber:TBigInt;
  procedure Add(A,B,Len:Int64);
  var Z:SizeInt;
  begin Z:=Length(Pairs); SetLength(Pairs,Z+1);
    Pairs[Z].I:=A; Pairs[Z].J:=B; Pairs[Z].L:=Len; end;
begin
  Pairs:=nil; CD:=BigToInt64Exact(C);
  if Mode=10 then begin
    L:=0; H:=0;
    while Day(L)>CD-5778 do Dec(L);
    while Day(H)<CD+5778 do Inc(H);
    for I:=L to H-1 do begin
      P:=Day(I);
      for J:=I+1 to H do begin
        Q:=Day(J); LengthDays:=Q-P;
        if (J-I>=6) and (LengthDays>=252) and (LengthDays<=5778)
           and (P<CD) and (CD<=Q) then Add(I,J,LengthDays);
      end;
    end;
    ExpectDay:=CD;
  end else if Mode=11 then begin
    I:=Anchor; P:=Day(I); J:=I+1;
    repeat Q:=Day(J); LengthDays:=Q-P;
      if LengthDays>5778 then Break;
      if (J-I>=6) and (LengthDays>=252) then Add(I,J,LengthDays);
      Inc(J);
    until False;
    ExpectDay:=P;
  end else begin
    J:=Anchor; Q:=Day(J); I:=J-1;
    repeat P:=Day(I); LengthDays:=Q-P;
      if LengthDays>5778 then Break;
      if (J-I>=6) and (LengthDays>=252) then Add(I,J,LengthDays);
      Dec(I);
    until False;
    ExpectDay:=Q;
  end;
  { Independent stable length-only ordering, then PATCH17 tie-run repair. }
  for K:=High(Pairs) downto 1 do
    for I:=0 to K-1 do
      if Pairs[I].L>Pairs[I+1].L then begin
        X:=Pairs[I]; Pairs[I]:=Pairs[I+1]; Pairs[I+1]:=X;
      end;
  K:=0;
  while K<N do begin
    L:=K+1;
    while L<N do begin
      if Pairs[L].L<>Pairs[K].L then Break;
      Inc(L);
    end;
    for J:=K+1 to L-1 do begin
      X:=Pairs[J]; H:=J;
      while H>K do begin
        if Day(Pairs[H-1].I)<=Day(X.I) then Break;
        Pairs[H]:=Pairs[H-1]; Dec(H);
      end;
      Pairs[H]:=X;
    end;
    K:=L;
  end;
  N:=Length(Pairs);
  Require(N>0,'oracle empty');
  Require(Length(S.Candidatos)=N,'candidate count');
  Require(BigCompare(S.Contagem,BigFromInt64(N))=0,'rank count');
  Require(S.Selo=Mode,'seal');
  Require(BigCompare(S.Pergunta,BigFromInt64(ExpectDay))=0,'question day');
  for I:=0 to N-1 do begin
    Require(S.Candidatos[I].IndiceAbertura=Pairs[I].I,'open order');
    Require(S.Candidatos[I].IndiceFecho=Pairs[I].J,'close order');
    Require(BigToInt64Exact(S.Candidatos[I].Abertura)=Day(Pairs[I].I),'open day');
    Require(BigToInt64Exact(S.Candidatos[I].Fecho)=Day(Pairs[I].J),'close day');
  end;
  B:=NormativeOracle.Sauce(C,BigFromInt64(ExpectDay));
  Stream:=NormativeOracle.AskBowl(B,1,Mode);
  ExpectedRank:=NormativeOracle.ChooseRank(Stream,BigFromInt64(N));
  Require(BigCompare(S.Rank,ExpectedRank)=0,'rank');
  R:=BigToInt64Exact(ExpectedRank);
  Require(S.Ano.Par.IndiceAbertura=Pairs[R-1].I,'selected open');
  Require(S.Ano.Par.IndiceFecho=Pairs[R-1].J,'selected close');
  if Mode=10 then ExpectedNumber:=BigFromInt64(5000)
  else if Mode=11 then ExpectedNumber:=BigFromInt64(5001)
  else ExpectedNumber:=BigFromInt64(4999);
  Require(BigCompare(S.Ano.Numero,ExpectedNumber)=0,'year number');
  WriteLn(Mode,#9,N,#9,R,#9,S.Ano.Par.IndiceAbertura,#9,S.Ano.Par.IndiceFecho);
  if Synthetic then
    for I:=0 to N-1 do WriteLn('SYN_PAIR',#9,Mode,#9,I+1,#9,Pairs[I].I,#9,Pairs[I].J,#9,Pairs[I].L);
end;
procedure CheckBoundary(const S:TSelecaoAno; Mode:Integer);
var I,J,K:Integer; Found:Boolean; P:TCandidatoAno;
const Lens:array[0..4] of Int64=(251,252,5778,5779,5781);
begin
  for K:=0 to High(Lens) do begin
    J:=K+5; Found:=False;
    for I:=0 to High(S.Candidatos) do begin
      P:=S.Candidatos[I];
      if ((Mode=12) and (P.IndiceAbertura=-J) and (P.IndiceFecho=0)) or
         ((Mode<>12) and (P.IndiceAbertura=0) and (P.IndiceFecho=J)) then Found:=True;
    end;
    Require(FixtureDay(J,False)-FOUNDATION=Lens[K],'fixture length');
    Require(Found=((K=1) or (K=2)),'boundary through selector '+IntToStr(Mode)+' '+IntToStr(Lens[K]));
    WriteLn('SYN_BOUNDARY',#9,Mode,#9,Lens[K],#9,Ord(Found));
  end;
end;
procedure SyntheticSuite;
var G:TSyntheticGates; A,B:TAnoSelecionado; S:TSelecaoAno; Mode:Integer; Rejected:Boolean;
  procedure Known(var Y:TAnoSelecionado; I,J:Int64; EmptyMode:Boolean);
  begin
    Y.Numero:=BigFromInt64(5000); Y.Par.IndiceAbertura:=I; Y.Par.IndiceFecho:=J;
    Y.Par.Abertura:=BigFromInt64(FixtureDay(I,EmptyMode));
    Y.Par.Fecho:=BigFromInt64(FixtureDay(J,EmptyMode));
  end;
begin
  G:=TSyntheticGates.Create; D:=G; Synthetic:=True;
  try
    C:=BigFromInt64(FOUNDATION+1);
    S:=D.Year5000(C); CheckSelection(S,10,0); CheckBoundary(S,10);
    Known(A,-6,0,False); Known(B,0,6,False);
    S:=D.NextYear(C,A); CheckSelection(S,11,0); CheckBoundary(S,11);
    Require(BigCompare(S.Ano.Par.Abertura,A.Par.Fecho)=0,'synthetic shared forward');
    S:=D.PreviousYear(C,B); CheckSelection(S,12,0); CheckBoundary(S,12);
    Require(BigCompare(S.Ano.Par.Fecho,B.Par.Abertura)=0,'synthetic shared backward');
    A.Par.Fecho:=BigAddInt64(A.Par.Fecho,1); B.Par.Abertura:=BigAddInt64(B.Par.Abertura,1);
    for Mode:=11 to 12 do begin
      Rejected:=False;
      try
        if Mode=11 then S:=D.NextYear(C,A) else S:=D.PreviousYear(C,B);
      except on E:ERangeError do Rejected:=((Mode=11) and (E.Message='Fecho inconsistente.')) or ((Mode=12) and (E.Message='Abertura inconsistente.')); end;
      Require(Rejected,'inconsistent anchor refusal'); WriteLn('SYN_INVALID',#9,Mode,#9,1);
    end;
    G.EmptyMode:=True; Known(A,-6,0,True); Known(B,0,6,True);
    for Mode:=10 to 12 do begin
      Rejected:=False;
      try
        case Mode of
          10:S:=D.Year5000(C);
          11:S:=D.NextYear(C,A);
          12:S:=D.PreviousYear(C,B);
        end;
      except on E:ERangeError do Rejected:=E.Message='Sem candidatos de ano.'; end;
      Require(Rejected,'empty selection refusal '+IntToStr(Mode)); WriteLn('SYN_EMPTY',#9,Mode,#9,1);
    end;
  finally G.Free; D:=nil; Synthetic:=False; end;
end;
var K:Integer; Dummy:TBigInt; Rejected:Boolean;
begin
  Checks:=0; D:=TSelecaoAnosPatch16.Create; O:=TGateCache.Create;
  try
    for K:=-1 to 1 do CheckSauce(BigFromInt64(-15055671),BigFromInt64(-15055671+K));
    for K:=-1 to 1 do begin
      C:=BigFromInt64(-15055671+K);
      Base:=D.Year5000(C); CheckSelection(Base,10,0);
      Next:=D.NextYear(C,Base.Ano); CheckSelection(Next,11,Base.Ano.Par.IndiceFecho);
      Prev:=D.PreviousYear(C,Base.Ano); CheckSelection(Prev,12,Base.Ano.Par.IndiceAbertura);
      Require(BigCompare(Next.Ano.Par.Abertura,Base.Ano.Par.Fecho)=0,'forward shared gate');
      Require(BigCompare(Prev.Ano.Par.Fecho,Base.Ano.Par.Abertura)=0,'backward shared gate');
    end;
    Rejected:=False;
    try Dummy:=D.Portao(4097); except on E:ERangeError do Rejected:=True; end;
    Require(Rejected,'bounded refusal');
    WriteLn('REAL_CHECKS',#9,Checks);
  finally O.Free; D.Free; end;
  SyntheticSuite;
  WriteLn('CHECKS',#9,Checks);
end.

program stage33_year_selection_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, PastafariCalendar, Stage33YearSelection,
  Stage33YearLimitPatch, NormativeOracle, NormativeCalendarOracle;
type TPair = record I,J,L:Int64; end;
var D:TSelecaoAnosPatch16; O:TGateCache; C:TBigInt; Base,Next,Prev:TSelecaoAno;
  Checks:Int64;
procedure Require(B:Boolean; const Msg:string);
begin Inc(Checks); if not B then raise Exception.Create(Msg); end;
function Day(K:Int64):Int64;
var A,B:TBigInt;
begin
  A:=O.Gate(K); B:=D.Portao(K);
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
  { Independent stable bubble ordering, no future tie repair. }
  for K:=High(Pairs) downto 1 do
    for I:=0 to K-1 do
      if Pairs[I].L>Pairs[I+1].L then begin
        X:=Pairs[I]; Pairs[I]:=Pairs[I+1]; Pairs[I+1]:=X;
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
    WriteLn('CHECKS',#9,Checks);
  finally O.Free; D.Free; end;
end.

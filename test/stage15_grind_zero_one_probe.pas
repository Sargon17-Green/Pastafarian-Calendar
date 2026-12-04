program stage15_grind_zero_one_probe;
{$mode objfpc}{$H+}

uses
  SysUtils, Classes, BigInt, NormativeOracle, PastafariCalendar, Stage14SeededLegacy;

type
  TStringArray9 = array[1..9] of string;

const
  CANONICAL_HIDDEN: TStringArray9 = (
    '119390830530032782664128530203002080344',
    '11877236279154673426874867061566696749',
    '24217814924229232987463457533828175476',
    '166629231917547214614573522551290204247',
    '81202913407267092008896220686064041568',
    '73551520026920072430116213847585486272',
    '6164285870955721082771365327359496898',
    '56644603826892212324764499696091907135',
    '141872771689426650819909896585756512282'
  );
  FOUNDATION_DECIMAL = '-15055671';

var
  ExpectedSteps, ExpectedChains: TextFile;
  NativeSteps, NativeChains, NativeAnchors, Negative: TextFile;
  Fields: TStringList;
  Line, CText, TText: string;
  PairNo, I, R, Slot, Count, ChainCount, CanonicalCount: Integer;
  CDay, TDay: TBigInt;
  Counts: TWorkCounts;
  Stones: TStoneTable;
  Hidden: THiddenDrops;
  FullVisible, Visible: TVisibleDrops;
  P1, P3, P7, X, NormativeValue, SeededValue: TBigInt;
  IsCanonical: Boolean;

procedure RequireEqual(const Actual, Expected, LabelText: string);
begin
  if Actual <> Expected then
  begin
    WriteLn(StdErr, 'MISMATCH ', LabelText, ' actual=', Actual, ' expected=', Expected);
    Halt(2);
  end;
end;

procedure LoadFields(const SourceLine: string; ExpectedCount: Integer);
begin
  Fields.DelimitedText := SourceLine;
  if Fields.Count <> ExpectedCount then
  begin
    WriteLn(StdErr, 'FIELD_COUNT expected=', ExpectedCount, ' actual=', Fields.Count);
    Halt(2);
  end;
end;

function PriorValue(const AHidden: THiddenDrops; const AVisible: TVisibleDrops;
  Position: Integer): TBigInt;
begin
  if Position >= 1 then
    Result := BigClone(AVisible[Position])
  else
    Result := BigClone(AHidden[1 - Position]);
end;

function ProductionStep(const X, Previous1, Previous3, Previous7: TBigInt;
  const Stones: TStone; Step: Integer): TBigInt;
var
  Snapshot: TStoneSnapshot;
  J: Integer;
begin
  for J := 1 to 5 do
    Snapshot[J] := BigClone(Stones[J]);
  Result := PastafariCalendar.VisibleGrindStep(X, Previous1, Previous3, Previous7,
    Snapshot, Step);
end;

procedure ExpectRejectedNormative(Step: Integer; const AStone: TStone);
var
  Rejected: Boolean;
  V: TBigInt;
begin
  Rejected := False;
  try
    V := ProductionStep(BigFromInt64(5), BigFromInt64(7),
      BigFromInt64(11), BigFromInt64(13), AStone, Step);
  except
    on E: ERangeError do Rejected := True;
  end;
  if not Rejected then Halt(3);
end;

procedure ExpectRejectedSeeded(Step: Integer; const AStone: TStone);
var
  Rejected: Boolean;
  V: TBigInt;
begin
  Rejected := False;
  try
    V := Stage14SeededGrindStep(BigFromInt64(5), BigFromInt64(7),
      BigFromInt64(11), BigFromInt64(13), AStone, Step);
  except
    on E: ERangeError do Rejected := True;
  end;
  if not Rejected then Halt(3);
end;

begin
  if ParamCount <> 6 then Halt(2);
  Fields := TStringList.Create;
  Fields.StrictDelimiter := True;
  Fields.Delimiter := #9;
  Fields.QuoteChar := #0;

  AssignFile(ExpectedSteps, ParamStr(1));
  Reset(ExpectedSteps);
  AssignFile(ExpectedChains, ParamStr(2));
  Reset(ExpectedChains);
  AssignFile(NativeSteps, ParamStr(3));
  Rewrite(NativeSteps);
  AssignFile(NativeChains, ParamStr(4));
  Rewrite(NativeChains);
  AssignFile(NativeAnchors, ParamStr(5));
  Rewrite(NativeAnchors);
  AssignFile(Negative, ParamStr(6));
  Rewrite(Negative);

  if EOF(ExpectedSteps) or EOF(ExpectedChains) then Halt(2);
  ReadLn(ExpectedSteps, Line);
  RequireEqual(Line,
    'pair'#9'c'#9't'#9'i'#9'r'#9'x'#9'p1'#9'p3'#9'p7'#9'wheat'#9'barley'#9'salt'#9'bitter'#9'red'#9'normative'#9'seeded',
    'step header');
  ReadLn(ExpectedChains, Line);
  RequireEqual(Line, 'pair'#9'c'#9't'#9'i'#9'final', 'chain header');
  WriteLn(NativeSteps, 'pair'#9'c'#9't'#9'i'#9'r'#9'normative_actual'#9'seeded_actual');
  WriteLn(NativeChains, 'pair'#9'c'#9't'#9'i'#9'actual');
  WriteLn(NativeAnchors, 'kind'#9'index'#9'value');

  Count := 0;
  ChainCount := 0;
  CanonicalCount := 0;
  for PairNo := 1 to 144 do
  begin
    if EOF(ExpectedSteps) then Halt(2);
    ReadLn(ExpectedSteps, Line);
    LoadFields(Line, 16);
    RequireEqual(Fields[0], IntToStr(PairNo), 'first pair id');
    RequireEqual(Fields[3], '1', 'first drop index');
    RequireEqual(Fields[4], '1', 'first grind step');
    CText := Fields[1];
    TText := Fields[2];
    CDay := BigFromDecimal(CText);
    TDay := BigFromDecimal(TText);
    Counts := NormativeOracle.WorkCounts(CDay, TDay);
    Stones := NormativeOracle.BuildStones;
    Hidden := NormativeOracle.BuildHiddenDrops(Counts, Stones);
    FullVisible := NormativeOracle.BuildVisibleDrops(Counts, Stones, Hidden);
    IsCanonical := (CText = FOUNDATION_DECIMAL) and (TText = FOUNDATION_DECIMAL);
    if IsCanonical then
    begin
      for Slot := 1 to 7 do
        RequireEqual(BigToDecimal(Hidden[Slot]), CANONICAL_HIDDEN[Slot], 'hidden anchor ' + IntToStr(Slot));
      Inc(CanonicalCount);
      for Slot := 1 to 7 do
        WriteLn(NativeAnchors, 'hidden', #9, Slot, #9, BigToDecimal(Hidden[Slot]));
    end;

    for I := 1 to 46 do
    begin
      P1 := PriorValue(Hidden, Visible, I - 1);
      P3 := PriorValue(Hidden, Visible, I - 3);
      P7 := PriorValue(Hidden, Visible, I - 7);
      X := BigMultiply(Stones[I][1], Counts.Action);
      X := BigAdd(X, BigMultiply(Stones[I][2], Counts.Target));
      X := BigAdd(X, BigMultiply(Stones[I][3], Counts.Distance));
      X := BigAdd(X, BigMultiply(Stones[I][4], Counts.Connection));
      X := BigAdd(X, BigMultiply(Stones[I][5], Counts.Direction));
      X := BigAdd(X, P1);
      X := BigAdd(X, BigMultiplyInt64(P3, 3));
      X := BigAdd(X, BigMultiplyInt64(P7, 5));
      X := BigAddInt64(X, I);
      X := NormativeOracle.NormativeSave(X);

      for R := 1 to 11 do
      begin
        if (I <> 1) or (R <> 1) then
        begin
          if EOF(ExpectedSteps) then Halt(2);
          ReadLn(ExpectedSteps, Line);
          LoadFields(Line, 16);
        end;
        RequireEqual(Fields[0], IntToStr(PairNo), 'pair key');
        RequireEqual(Fields[1], CText, 'calculation day key');
        RequireEqual(Fields[2], TText, 'target day key');
        RequireEqual(Fields[3], IntToStr(I), 'drop key');
        RequireEqual(Fields[4], IntToStr(R), 'step key');
        RequireEqual(Fields[5], BigToDecimal(X), 'identical input x');
        RequireEqual(Fields[6], BigToDecimal(P1), 'input p1');
        RequireEqual(Fields[7], BigToDecimal(P3), 'input p3');
        RequireEqual(Fields[8], BigToDecimal(P7), 'input p7');
        RequireEqual(Fields[9], BigToDecimal(Stones[I][1]), 'wheat stone');
        RequireEqual(Fields[10], BigToDecimal(Stones[I][2]), 'barley stone');
        RequireEqual(Fields[11], BigToDecimal(Stones[I][3]), 'salt stone');
        RequireEqual(Fields[12], BigToDecimal(Stones[I][4]), 'bitter stone');
        RequireEqual(Fields[13], BigToDecimal(Stones[I][5]), 'red stone');

        NormativeValue := ProductionStep(X, P1, P3, P7, Stones[I], R);
        SeededValue := Stage14SeededGrindStep(X, P1, P3, P7, Stones[I], R);
        RequireEqual(Fields[14], BigToDecimal(NormativeValue), 'independent production step');
        RequireEqual(Fields[15], BigToDecimal(SeededValue), 'independent seeded step');
        WriteLn(NativeSteps, PairNo, #9, CText, #9, TText, #9, I, #9, R, #9,
          BigToDecimal(NormativeValue), #9, BigToDecimal(SeededValue));
        X := NormativeValue;
        Inc(Count);
      end;

      if EOF(ExpectedChains) then Halt(2);
      ReadLn(ExpectedChains, Line);
      LoadFields(Line, 5);
      RequireEqual(Fields[0], IntToStr(PairNo), 'chain pair key');
      RequireEqual(Fields[1], CText, 'chain calculation day');
      RequireEqual(Fields[2], TText, 'chain target day');
      RequireEqual(Fields[3], IntToStr(I), 'chain drop key');
      RequireEqual(Fields[4], BigToDecimal(X), 'Python full-chain expected');
      RequireEqual(BigToDecimal(X), BigToDecimal(FullVisible[I]), 'NormativeOracle full-chain comparison');
      WriteLn(NativeChains, PairNo, #9, CText, #9, TText, #9, I, #9, BigToDecimal(X));
      Inc(ChainCount);
      Visible[I] := X;
    end;

    if IsCanonical then
    begin
      RequireEqual(BigToDecimal(Visible[1]), CANONICAL_HIDDEN[8], 'visible anchor 1');
      RequireEqual(BigToDecimal(Visible[46]), CANONICAL_HIDDEN[9], 'visible anchor 46');
      WriteLn(NativeAnchors, 'visible', #9, 1, #9, BigToDecimal(Visible[1]));
      WriteLn(NativeAnchors, 'visible', #9, 46, #9, BigToDecimal(Visible[46]));
    end;
  end;

  if not EOF(ExpectedSteps) or not EOF(ExpectedChains) then Halt(2);
  if (Count <> 72864) or (ChainCount <> 6624) or (CanonicalCount <> 1) then Halt(2);

  ExpectRejectedNormative(0, Stones[1]);
  ExpectRejectedNormative(12, Stones[1]);
  ExpectRejectedSeeded(0, Stones[1]);
  ExpectRejectedSeeded(12, Stones[1]);
  WriteLn(Negative, '4/4 invalid logical grind steps rejected before table access');

  CloseFile(ExpectedSteps);
  CloseFile(ExpectedChains);
  CloseFile(NativeSteps);
  CloseFile(NativeChains);
  CloseFile(NativeAnchors);
  CloseFile(Negative);
  Fields.Free;
  WriteLn('rows=72864 pairs=144 chains=6624 canonical_anchors=9 invalid_steps=4/4');
end.

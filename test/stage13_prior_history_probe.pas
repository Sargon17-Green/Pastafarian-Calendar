program stage13_prior_history_probe;
{$mode objfpc}{$H+}
uses SysUtils, Classes, BigInt, Stage02WorkCounts, PastafariCalendar, Stage13SeededLegacy;
var
  Expected, Production, Legacy, Negative: TextFile;
  Fields: TStringList;
  Line, C, T, LastC, LastT, ProductionValue, LegacyValue: string;
  I, Back, Count, PairCount, Slot: Integer;
  Hidden: THiddenDropHistory;
  Trace: THiddenDropTrace;
  Visible: TCompletedVisibleHistory;

procedure ExpectRejected(const AHidden: THiddenDropHistory;
  const AVisible: TCompletedVisibleHistory; AI, ABack: Integer);
var
  Value: TBigInt;
  WasRejected: Boolean;
begin
  WasRejected := False;
  try
    Value := PriorHistoryRead(AHidden, AVisible, AI, ABack);
  except
    on E: ERangeError do WasRejected := True;
  end;
  if not WasRejected then Halt(3);

  WasRejected := False;
  try
    Value := PriorHistoryReadSeededLegacy(AHidden, AVisible, AI, ABack);
  except
    on E: ERangeError do WasRejected := True;
  end;
  if not WasRejected then Halt(3);
end;

begin
  if ParamCount <> 4 then Halt(2);
  Fields := TStringList.Create;
  Fields.StrictDelimiter := True;
  Fields.Delimiter := #9;
  Fields.QuoteChar := #0;
  AssignFile(Expected, ParamStr(1));
  Reset(Expected);
  AssignFile(Production, ParamStr(2));
  Rewrite(Production);
  AssignFile(Legacy, ParamStr(3));
  Rewrite(Legacy);
  AssignFile(Negative, ParamStr(4));
  Rewrite(Negative);
  if EOF(Expected) then Halt(2);
  ReadLn(Expected, Line);
  if Line <> 'c'#9't'#9'i'#9'back'#9'previous'#9'normative'#9'seeded' then Halt(2);
  WriteLn(Production, 'c'#9't'#9'i'#9'back'#9'actual');
  WriteLn(Legacy, 'c'#9't'#9'i'#9'back'#9'actual');
  Count := 0;
  PairCount := 0;
  LastC := '';
  LastT := '';
  while not EOF(Expected) do
  begin
    ReadLn(Expected, Line);
    Fields.DelimitedText := Line;
    if Fields.Count <> 7 then Halt(2);
    C := Fields[0];
    T := Fields[1];
    I := StrToInt(Fields[2]);
    Back := StrToInt(Fields[3]);
    if (C <> LastC) or (T <> LastT) then
    begin
      if (I <> 1) or (Back <> 1) or ((Count mod 138) <> 0) then Halt(2);
      Hidden := HiddenDropHistory(ParseCanonicalDay(C), ParseCanonicalDay(T), Trace);
      for Slot := 1 to 46 do Visible[Slot] := BigFromInt64(0);
      LastC := C;
      LastT := T;
      Inc(PairCount);
    end;
    if I <> ((Count mod 138) div 3) + 1 then Halt(2);
    case Count mod 3 of
      0: if Back <> 1 then Halt(2);
      1: if Back <> 3 then Halt(2);
      2: if Back <> 7 then Halt(2);
    end;
    if I > 1 then Visible[I-1] := BigFromDecimal(Fields[4]);
    ProductionValue := BigToDecimal(PriorHistoryRead(Hidden, Visible, I, Back));
    LegacyValue := BigToDecimal(PriorHistoryReadSeededLegacy(Hidden, Visible, I, Back));
    WriteLn(Production, C, #9, T, #9, I, #9, Back, #9, ProductionValue);
    WriteLn(Legacy, C, #9, T, #9, I, #9, Back, #9, LegacyValue);
    Inc(Count);
  end;
  CloseFile(Expected);
  CloseFile(Production);
  CloseFile(Legacy);
  Fields.Free;
  if (Count <> 19872) or (PairCount <> 144) then Halt(2);
  ExpectRejected(Hidden, Visible, 0, 1);
  ExpectRejected(Hidden, Visible, 47, 1);
  ExpectRejected(Hidden, Visible, 1, 2);
  WriteLn(Negative, '3/3 invalid coordinates rejected by production and test-only legacy readers');
  CloseFile(Negative);
  WriteLn('rows=19872 pairs=144 invalid_coordinates=3/3');
end.

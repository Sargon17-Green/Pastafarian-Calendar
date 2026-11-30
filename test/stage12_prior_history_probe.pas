program stage12_prior_history_probe;
{$mode objfpc}{$H+}
uses SysUtils, Classes, BigInt, Stage02WorkCounts, PastafariCalendar;
var
  Input: TextFile;
  Fields: TStringList;
  Line, C, T, LastC, LastT, Actual: string;
  I, Back, Count, PairCount, Slot: Integer;
  Hidden: THiddenDropHistory;
  Trace: THiddenDropTrace;
  Visible: TCompletedVisibleHistory;
  Red: Boolean;
begin
  if ParamCount <> 1 then Halt(2);
  Fields := TStringList.Create;
  Fields.StrictDelimiter := True;
  Fields.Delimiter := #9;
  Fields.QuoteChar := #0;
  AssignFile(Input, ParamStr(1));
  Reset(Input);
  if EOF(Input) then Halt(2);
  ReadLn(Input, Line);
  if Line <> 'c'#9't'#9'i'#9'back'#9'previous'#9'normative'#9'seeded' then Halt(2);
  WriteLn('c'#9't'#9'i'#9'back'#9'actual');
  Count := 0; PairCount := 0; Red := False;
  LastC := ''; LastT := '';
  while not EOF(Input) do
  begin
    ReadLn(Input, Line);
    Fields.DelimitedText := Line;
    if Fields.Count <> 7 then Halt(2);
    C := Fields[0]; T := Fields[1];
    I := StrToInt(Fields[2]); Back := StrToInt(Fields[3]);
    if (C <> LastC) or (T <> LastT) then
    begin
      if (I <> 1) or (Back <> 1) or (Count mod 138 <> 0) then Halt(2);
      Hidden := HiddenDropHistory(ParseCanonicalDay(C), ParseCanonicalDay(T), Trace);
      for Slot := 1 to 46 do Visible[Slot] := BigFromInt64(0);
      LastC := C; LastT := T; Inc(PairCount);
    end;
    if I <> ((Count mod 138) div 3)+1 then Halt(2);
    case Count mod 3 of
      0: if Back <> 1 then Halt(2);
      1: if Back <> 3 then Halt(2);
      2: if Back <> 7 then Halt(2);
    end;
    { Visible fixtures are independently generated completed history only.
      The native reader consumes actual production HiddenDropHistory. }
    if I > 1 then Visible[I-1] := BigFromDecimal(Fields[4]);
    Actual := BigToDecimal(PriorHistoryRead(Hidden, Visible, I, Back));
    WriteLn(C,#9,T,#9,I,#9,Back,#9,Actual);
    if Actual <> Fields[5] then Red := True;
    Inc(Count);
  end;
  CloseFile(Input);
  Fields.Free;
  if (Count <> 19872) or (PairCount <> 144) then Halt(2);
  if Red then Halt(1);
  Halt(0);
end.

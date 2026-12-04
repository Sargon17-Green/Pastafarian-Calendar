program stage18_position_bowl_id_probe;
{$mode objfpc}{$H+}
uses
  SysUtils, BigInt, PastafariCalendar, Stage18SeededLegacy;
const
  BASE_QUOTIENTS: array[1..9] of string = (
    '-3', '-2', '-1', '0', '1', '2', '3',
    '100000000000000000000000000000000000',
    '-100000000000000000000000000000000000'
  );
var
  NativeRows, InvalidChecks: TextFile;
  QIndex, Offset, BowlId, DropCase, CaseId: Integer;
  RedCount, MatchCount, InvalidCount, Unexpected: Integer;
  QText, Classification: string;
  QBig, BaseValue, DropValue: TBigInt;
  Order: TPastafariBowlOrder;
  CorrectNext, SeededNext: Integer;

function Wrap1(Position, Size: Integer): Integer;
begin
  Result := ((Position - 1) mod Size + Size) mod Size + 1;
end;

function OrderText(const AOrder: TPastafariBowlOrder): string;
var
  I: Integer;
begin
  Result := '';
  for I := 1 to 6 do Result := Result + IntToStr(AOrder[I]);
end;

function CorrectNextBowlById(const AOrder: TPastafariBowlOrder; QueriedBowlId: Integer): Integer;
var
  Position: Integer;
begin
  if (QueriedBowlId < 1) or (QueriedBowlId > 6) then
    raise ERangeError.Create('Identificador de taça fora do intervalo.');
  for Position := 1 to 6 do
    if AOrder[Position] = QueriedBowlId then
      Exit(AOrder[Wrap1(Position + 1, 6)]);
  raise Exception.Create('Taça consultada não encontrada na ordem.');
end;

function ControlRejects(Value: Integer): Boolean;
var
  I: Integer;
  EmptyOrder: TPastafariBowlOrder;
begin
  for I := 1 to 6 do EmptyOrder[I] := 0;
  Result := False;
  try
    CorrectNextBowlById(EmptyOrder, Value);
  except
    on E: ERangeError do Result := True;
  end;
end;

function SeededRejects(Value: Integer): Boolean;
var
  I: Integer;
  EmptyOrder: TPastafariBowlOrder;
begin
  for I := 1 to 6 do EmptyOrder[I] := 0;
  Result := False;
  try
    Stage18SeededNextBowl(EmptyOrder, Value);
  except
    on E: ERangeError do Result := True;
  end;
end;

procedure RecordInvalid(const LabelText: string; Rejected: Boolean);
begin
  if Rejected then
  begin
    WriteLn(InvalidChecks, LabelText, '=REJECTED');
    Inc(InvalidCount);
  end
  else
  begin
    WriteLn(InvalidChecks, LabelText, '=ACCEPTED');
    Inc(Unexpected);
  end;
end;

begin
  if ParamCount <> 2 then Halt(2);
  AssignFile(NativeRows, ParamStr(1)); Rewrite(NativeRows);
  AssignFile(InvalidChecks, ParamStr(2)); Rewrite(InvalidChecks);
  WriteLn(NativeRows,
    'case_id'#9'drop_case'#9'quotient'#9'offset'#9'drop_value'#9'order'#9 +
    'queried_bowl_id'#9'correct_next'#9'seeded_next'#9'classification');

  RedCount := 0;
  MatchCount := 0;
  Unexpected := 0;
  DropCase := 0;
  CaseId := 0;
  for QIndex := 1 to 9 do
  begin
    QText := BASE_QUOTIENTS[QIndex];
    QBig := BigFromDecimal(QText);
    BaseValue := BigMultiplyInt64(QBig, 720);
    for Offset := 1 to 720 do
    begin
      Inc(DropCase);
      DropValue := BigAddInt64(BaseValue, Offset);
      Order := BowlOrderForDropValue(DropValue);
      for BowlId := 1 to 6 do
      begin
        Inc(CaseId);
        CorrectNext := CorrectNextBowlById(Order, BowlId);
        SeededNext := Stage18SeededNextBowl(Order, BowlId);
        if CorrectNext = SeededNext then
        begin
          Classification := 'SEEDED_MATCH';
          Inc(MatchCount);
        end
        else
        begin
          Classification := 'SEEDED_RED';
          Inc(RedCount);
        end;
        if (CorrectNext < 1) or (CorrectNext > 6) or
           (SeededNext < 1) or (SeededNext > 6) then
          Inc(Unexpected);
        WriteLn(NativeRows, CaseId, #9, DropCase, #9, QText, #9, Offset, #9,
          BigToDecimal(DropValue), #9, OrderText(Order), #9, BowlId, #9,
          CorrectNext, #9, SeededNext, #9, Classification);
      end;
    end;
  end;

  InvalidCount := 0;
  RecordInvalid('control_query_0', ControlRejects(0));
  RecordInvalid('control_query_7', ControlRejects(7));
  RecordInvalid('seeded_query_0', SeededRejects(0));
  RecordInvalid('seeded_query_7', SeededRejects(7));
  CloseFile(NativeRows);
  CloseFile(InvalidChecks);
  WriteLn('drop_values=', DropCase, ' permutations=720 query_cases=', CaseId,
    ' seeded_red=', RedCount, ' seeded_match=', MatchCount,
    ' invalid=', InvalidCount, '/4 unexpected=', Unexpected);
  if (DropCase = 6480) and (CaseId = 38880) and
     (RedCount = 32400) and (MatchCount = 6480) and
     (InvalidCount = 4) and (Unexpected = 0) then
  begin
    Flush(Output);
    Halt(1);
  end;
  Halt(2);
end.

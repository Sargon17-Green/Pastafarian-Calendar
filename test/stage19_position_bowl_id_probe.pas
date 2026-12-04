program stage19_position_bowl_id_probe;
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
  NativeRows, NativeOrdinals, InvalidChecks: TextFile;
  QIndex, Offset, BowlId, DropCase, CaseId, N: Integer;
  RedCount, MatchCount, InvalidCount, Unexpected: Integer;
  QText, Classification: string;
  QBig, BaseValue, DropValue: TBigInt;
  Order: TPastafariBowlOrder;
  ProductionNext, SeededNext: Integer;

function OrderText(const AOrder: TPastafariBowlOrder): string;
var I: Integer;
begin
  Result := '';
  for I := 1 to 6 do Result := Result + IntToStr(AOrder[I]);
end;

function ProductionRejects(Value: Integer): Boolean;
var I: Integer; EmptyOrder: TPastafariBowlOrder;
begin
  for I := 1 to 6 do EmptyOrder[I] := 0;
  Result := False;
  try
    NextBowlInDrop46Order(EmptyOrder, Value);
  except
    on E: ERangeError do Result := True;
  end;
end;

function SeededRejects(Value: Integer): Boolean;
var I: Integer; EmptyOrder: TPastafariBowlOrder;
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
  if ParamCount <> 3 then Halt(2);
  AssignFile(NativeOrdinals, ParamStr(1)); Rewrite(NativeOrdinals);
  AssignFile(NativeRows, ParamStr(2)); Rewrite(NativeRows);
  AssignFile(InvalidChecks, ParamStr(3)); Rewrite(InvalidChecks);

  WriteLn(NativeOrdinals, 'ordinal'#9'production_order');
  for N := 1 to 720 do
    WriteLn(NativeOrdinals, N, #9, OrderText(BowlOrderForOrdinal(N)));

  WriteLn(NativeRows,
    'case_id'#9'drop_case'#9'quotient'#9'offset'#9'drop_value'#9'order'#9 +
    'queried_bowl_id'#9'production_next'#9'seeded_next'#9'classification');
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
        ProductionNext := NextBowlInDrop46Order(Order, BowlId);
        SeededNext := Stage18SeededNextBowl(Order, BowlId);
        if ProductionNext = SeededNext then
        begin
          Classification := 'SEEDED_MATCH';
          Inc(MatchCount);
        end
        else
        begin
          Classification := 'SEEDED_RED';
          Inc(RedCount);
        end;
        if (ProductionNext < 1) or (ProductionNext > 6) or
           (SeededNext < 1) or (SeededNext > 6) then Inc(Unexpected);
        WriteLn(NativeRows, CaseId, #9, DropCase, #9, QText, #9, Offset, #9,
          BigToDecimal(DropValue), #9, OrderText(Order), #9, BowlId, #9,
          ProductionNext, #9, SeededNext, #9, Classification);
      end;
    end;
  end;
  InvalidCount := 0;
  RecordInvalid('production_query_0', ProductionRejects(0));
  RecordInvalid('production_query_7', ProductionRejects(7));
  RecordInvalid('seeded_query_0', SeededRejects(0));
  RecordInvalid('seeded_query_7', SeededRejects(7));
  CloseFile(NativeOrdinals);
  CloseFile(NativeRows);
  CloseFile(InvalidChecks);
  WriteLn('ordinals=720 drop_values=', DropCase, ' query_cases=', CaseId,
    ' production_rows=', CaseId, ' seeded_red=', RedCount,
    ' seeded_match=', MatchCount, ' invalid=', InvalidCount, '/4 unexpected=', Unexpected);
  if (DropCase = 6480) and (CaseId = 38880) and
     (RedCount = 32400) and (MatchCount = 6480) and
     (InvalidCount = 4) and (Unexpected = 0) then
  begin
    Flush(Output);
    Halt(0);
  end;
  Halt(2);
end.

program stage17_permutation_rank_base_probe;
{$mode objfpc}{$H+}
uses
  SysUtils, BigInt, PastafariCalendar;
const
  BASE_QUOTIENTS: array[1..9] of string = (
    '-3', '-2', '-1', '0', '1', '2', '3',
    '100000000000000000000000000000000000',
    '-100000000000000000000000000000000000'
  );
var
  NativeRanks, NativeDrops, InvalidChecks: TextFile;
  N, QIndex, Offset, DropCount, InvalidCount, Unexpected: Integer;
  OrdinalOrder, DropOrdinalOrder, DropOrder: TPastafariBowlOrder;
  QText: string;
  QBig, BaseValue, DropValue: TBigInt;

function OrderText(const AOrder: TPastafariBowlOrder): string;
var I: Integer;
begin
  Result := '';
  for I := 1 to 6 do
    Result := Result + IntToStr(AOrder[I]);
end;

function ProductionOrdinalRejects(Value: Integer): Boolean;
var AOrder: TPastafariBowlOrder;
begin
  Result := False;
  try
    AOrder := BowlOrderForOrdinal(Value);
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
  AssignFile(NativeRanks, ParamStr(1)); Rewrite(NativeRanks);
  AssignFile(NativeDrops, ParamStr(2)); Rewrite(NativeDrops);
  AssignFile(InvalidChecks, ParamStr(3)); Rewrite(InvalidChecks);
  WriteLn(NativeRanks, 'ordinal'#9'production_order'#9'drop_value_order');
  Unexpected := 0;
  for N := 1 to 720 do
  begin
    OrdinalOrder := BowlOrderForOrdinal(N);
    DropOrdinalOrder := BowlOrderForDropValue(BigFromInt64(N));
    if OrderText(OrdinalOrder) <> OrderText(DropOrdinalOrder) then
      Inc(Unexpected);
    WriteLn(NativeRanks, N, #9, OrderText(OrdinalOrder), #9, OrderText(DropOrdinalOrder));
  end;
  WriteLn(NativeDrops, 'case_id'#9'quotient'#9'offset'#9'drop_value'#9'production_order');
  DropCount := 0;
  for QIndex := 1 to 9 do
  begin
    QText := BASE_QUOTIENTS[QIndex];
    QBig := BigFromDecimal(QText);
    BaseValue := BigMultiplyInt64(QBig, 720);
    for Offset := 1 to 720 do
    begin
      DropValue := BigAddInt64(BaseValue, Offset);
      DropOrder := BowlOrderForDropValue(DropValue);
      Inc(DropCount);
      WriteLn(NativeDrops, DropCount, #9, QText, #9, Offset, #9,
        BigToDecimal(DropValue), #9, OrderText(DropOrder));
    end;
  end;
  InvalidCount := 0;
  RecordInvalid('production_ordinal_0', ProductionOrdinalRejects(0));
  RecordInvalid('production_ordinal_721', ProductionOrdinalRejects(721));
  CloseFile(NativeRanks);
  CloseFile(NativeDrops);
  CloseFile(InvalidChecks);
  WriteLn('ordinals=720 production=720 drop_value_ordinals=720 drop_mappings=',
    DropCount, ' invalid=', InvalidCount, '/2 unexpected=', Unexpected);
  if (DropCount = 6480) and (InvalidCount = 2) and (Unexpected = 0) then
  begin
    Flush(Output);
    Halt(0);
  end;
  Halt(2);
end.

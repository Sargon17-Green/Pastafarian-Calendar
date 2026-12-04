program stage16_permutation_rank_base_probe;
{$mode objfpc}{$H+}
uses
  SysUtils, BigInt, NormativeOracle, Stage16SeededLegacy;
const
  BASE_QUOTIENTS: array[1..9] of string = (
    '-3', '-2', '-1', '0', '1', '2', '3',
    '100000000000000000000000000000000000',
    '-100000000000000000000000000000000000'
  );
var
  NativeRanks, NativeDrops, InvalidChecks: TextFile;
  N, SeededRed, SeededMatch, RangeReject, DropCount, InvalidCount,
    Unexpected, QIndex, Offset, MappedRank: Integer;
  NormativeOrder, ControlOrder, LegacyOrder, DropOrder: TBowlOrder;
  NormativeText, ControlText, LegacyText, LegacyStatus, QText: string;
  QBig, BaseValue, DropValue, Remainder: TBigInt;
function OrderText(const AOrder: TBowlOrder): string;
var I: Integer;
begin
  Result := '';
  for I := 1 to 6 do Result := Result + IntToStr(AOrder[I]);
end;
function SeededOrdinalRejects(Value: Integer): Boolean;
var AOrder: TBowlOrder;
begin
  Result := False;
  try AOrder := Stage16SeededBowlOrder(Value);
  except on E: ERangeError do Result := True; end;
end;
function RawUnrankRejects(Value: Integer): Boolean;
var AOrder: TBowlOrder;
begin
  Result := False;
  try AOrder := Stage16SeededUnrank0(Value);
  except on E: ERangeError do Result := True; end;
end;
function CorrectControlRejects(Value: Integer): Boolean;
var AOrder: TBowlOrder;
begin
  Result := False;
  try AOrder := Stage16CorrectControlBowlOrder(Value);
  except on E: ERangeError do Result := True; end;
end;
function NormativeRejects(Value: Integer): Boolean;
var AOrder: TBowlOrder;
begin
  Result := False;
  try AOrder := NormativeOracle.BowlOrderFromNumber(Value);
  except on E: ERangeError do Result := True; end;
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
  WriteLn(NativeRanks,
    'ordinal'#9'normative_order'#9'control_order'#9'legacy_status'#9'legacy_order');
  SeededRed := 0;
  SeededMatch := 0;
  RangeReject := 0;
  Unexpected := 0;
  for N := 1 to 720 do
  begin
    NormativeOrder := NormativeOracle.BowlOrderFromNumber(N);
    ControlOrder := Stage16CorrectControlBowlOrder(N);
    NormativeText := OrderText(NormativeOrder);
    ControlText := OrderText(ControlOrder);
    LegacyText := '';
    LegacyStatus := 'RETURNED';
    try
      LegacyOrder := Stage16SeededBowlOrder(N);
      LegacyText := OrderText(LegacyOrder);
    except
      on E: ERangeError do
      begin
        LegacyStatus := 'RANGE_ERROR';
        LegacyText := '';
      end;
    end;
    if ControlText <> NormativeText then Inc(Unexpected);
    if N < 720 then
    begin
      if LegacyStatus <> 'RETURNED' then Inc(Unexpected)
      else if LegacyText <> NormativeText then Inc(SeededRed)
      else Inc(SeededMatch);
    end
    else if LegacyStatus = 'RANGE_ERROR' then Inc(RangeReject)
    else Inc(Unexpected);
    WriteLn(NativeRanks, N, #9, NormativeText, #9, ControlText, #9,
      LegacyStatus, #9, LegacyText);
  end;
  WriteLn(NativeDrops,
    'case_id'#9'quotient'#9'offset'#9'drop_value'#9'mapped_rank'#9'order');
  DropCount := 0;
  for QIndex := 1 to 9 do
  begin
    QText := BASE_QUOTIENTS[QIndex];
    QBig := BigFromDecimal(QText);
    BaseValue := BigMultiplyInt64(QBig, 720);
    for Offset := 1 to 720 do
    begin
      DropValue := BigAddInt64(BaseValue, Offset);
      Remainder := BigRegularModPositive(
        BigSubtractInt64(DropValue, 1), BigFromInt64(720));
      MappedRank := Integer(BigToInt64Exact(Remainder)) + 1;
      DropOrder := NormativeOracle.BowlOrderFromDrop(DropValue);
      Inc(DropCount);
      WriteLn(NativeDrops, DropCount, #9, QText, #9, Offset, #9,
        BigToDecimal(DropValue), #9, MappedRank, #9, OrderText(DropOrder));
    end;
  end;
  InvalidCount := 0;
  RecordInvalid('seeded_wrapper_0', SeededOrdinalRejects(0));
  RecordInvalid('seeded_wrapper_721', SeededOrdinalRejects(721));
  RecordInvalid('zero_based_unrank_minus1', RawUnrankRejects(-1));
  RecordInvalid('zero_based_unrank_720', RawUnrankRejects(720));
  RecordInvalid('correct_control_0', CorrectControlRejects(0));
  RecordInvalid('correct_control_721', CorrectControlRejects(721));
  RecordInvalid('normative_0', NormativeRejects(0));
  RecordInvalid('normative_721', NormativeRejects(721));
  CloseFile(NativeRanks);
  CloseFile(NativeDrops);
  CloseFile(InvalidChecks);
  WriteLn('rows=720 normative=720 control=720 seeded_red=', SeededRed,
    ' seeded_match=', SeededMatch, ' range_reject=', RangeReject,
    ' drop_mappings=', DropCount, ' invalid=', InvalidCount,
    '/8 unexpected=', Unexpected);
  if (SeededRed = 719) and (SeededMatch = 0) and (RangeReject = 1) and
     (DropCount = 6480) and (InvalidCount = 8) and (Unexpected = 0) then
  begin
    Flush(Output);
    Halt(1); { Expected seeded RED; independent oracle adjudicates the rows. }
  end;
  Halt(2);
end.

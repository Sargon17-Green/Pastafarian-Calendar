program stage25_ask_bowl_circular_probe;
{$IFDEF FPC}
{$MODE OBJFPC}{$H+}
{$CODEPAGE UTF8}
{$ENDIF}
uses
  Classes, SysUtils, BigInt, PastafariCalendar, NormativeOracle;

function ProductionOrderText(const A: TPastafariBowlOrder): string;
var P: Integer;
begin
  Result := '';
  for P := 1 to 6 do
  begin
    if P > 1 then Result := Result + ',';
    Result := Result + IntToStr(A[P]);
  end;
end;

function OrdersEqual(const A: TPastafariBowlOrder; const B: TBowlOrder): Boolean;
var P: Integer;
begin
  Result := True;
  for P := 1 to 6 do
    if A[P] <> B[P] then Exit(False);
end;

procedure CheckInvalidProduction(const Sauce: TPastafariSauceState;
  QueriedBowlId: Integer; var Passed, Unexpected: Integer);
var Raised: Boolean; Dummy: TPastafariAnswerStream;
begin
  Raised := False;
  try
    Dummy := PastafariCalendar.AskBowlInSauceState(Sauce, QueriedBowlId, 1);
  except
    on E: ERangeError do Raised := True;
  end;
  if Raised then Inc(Passed) else Inc(Unexpected);
end;

procedure CheckInvalidLegacy(const Sauce: TSauceResult;
  QueriedBowlId: Integer; var Passed, Unexpected: Integer);
var Raised: Boolean; Dummy: TAnswerStream;
begin
  Raised := False;
  try
    Dummy := NormativeOracle.AskBowl(Sauce, QueriedBowlId, 1);
  except
    on E: ERangeError do Raised := True;
  end;
  if Raised then Inc(Passed) else Inc(Unexpected);
end;

var
  InputLines, Fields: TStringList;
  NativeRows: TextFile;
  LineIndex, ScenarioId, ScenarioCount, Stir, BowlId, Kind: Integer;
  QueryCount, FinalChecks, LatchChecks, ProductionNextChecks: Integer;
  ProductionFirstChecks, ProductionStepChecks: Integer;
  InvalidProduction, InvalidLegacy, Unexpected: Integer;
  CalculationDay, TargetDay: TBigInt;
  Counts: TWorkCounts;
  Stones: TStoneTable;
  Hidden: THiddenDrops;
  Visible: TVisibleDrops;
  Initial: TBowls;
  ProdVisible: TCompletedVisibleHistory;
  ProdStones: TStoneSnapshotTable;
  ProductionSauce: TPastafariSauceState;
  ProductionOrder: TPastafariBowlOrder;
  ProductionStates: TPastafariBowlStateTrace;
  StirTrace: TPastafariPostStirTrace;
  LegacySauce: TSauceResult;
  ProductionStream: TPastafariAnswerStream;
  LegacyStream: TAnswerStream;
  ProductionNext, LegacyNext, Seal: Integer;
begin
  if ParamCount <> 3 then
  begin
    WriteLn(StdErr, 'usage: stage25_ask_bowl_circular_probe INPUT_TSV NATIVE_TSV INVALID_TXT');
    Halt(2);
  end;
  InputLines := TStringList.Create;
  Fields := TStringList.Create;
  try
    InputLines.LoadFromFile(ParamStr(1));
    if InputLines.Count <> 13 then
      raise Exception.CreateFmt('Expected header plus 12 scenarios, got %d lines.', [InputLines.Count]);
    Fields.Delimiter := #9;
    Fields.StrictDelimiter := True;
    Fields.QuoteChar := #0;
    AssignFile(NativeRows, ParamStr(2));
    Rewrite(NativeRows);
    try
      WriteLn(NativeRows, 'scenario_id', #9, 'bowl_id', #9, 'seal', #9,
        'latched_order', #9, 'production_next', #9, 'legacy_next', #9,
        'queried_value', #9, 'next_value', #9,
        'production_first', #9, 'legacy_first', #9,
        'production_step', #9, 'legacy_step');
      ScenarioCount := 0;
      QueryCount := 0;
      FinalChecks := 0;
      LatchChecks := 0;
      ProductionNextChecks := 0;
      ProductionFirstChecks := 0;
      ProductionStepChecks := 0;
      InvalidProduction := 0;
      InvalidLegacy := 0;
      Unexpected := 0;
      Seal := 1;
      for LineIndex := 1 to InputLines.Count - 1 do
      begin
        Fields.DelimitedText := InputLines[LineIndex];
        if Fields.Count <> 62 then
          raise Exception.CreateFmt('Expected 62 input fields, got %d on row %d.', [Fields.Count, LineIndex + 1]);
        ScenarioId := StrToInt(Fields[0]);
        CalculationDay := BigFromDecimal(Fields[3]);
        TargetDay := BigFromDecimal(Fields[4]);
        Counts := NormativeOracle.WorkCounts(CalculationDay, TargetDay);
        Stones := NormativeOracle.BuildStones;
        Hidden := NormativeOracle.BuildHiddenDrops(Counts, Stones);
        Visible := NormativeOracle.BuildVisibleDrops(Counts, Stones, Hidden);
        Initial := NormativeOracle.InitialBowls(Counts);
        LegacySauce := NormativeOracle.Sauce(CalculationDay, TargetDay);

        for BowlId := 1 to 6 do
          ProductionSauce.Bowls[BowlId] := BigClone(Initial[BowlId]);
        for Stir := 1 to 46 do
        begin
          ProdVisible[Stir] := BigClone(Visible[Stir]);
          for Kind := 1 to 5 do
            ProdStones[Stir][Kind] := BigClone(Stones[Stir][Kind]);
        end;
        PastafariCalendar.ApplyVisibleDropsToBowls(
          ProductionSauce.Bowls, ProdVisible, ProdStones,
          ProductionOrder, ProductionStates);
        ProductionSauce.OrderAtDrop46 := ProductionOrder;
        PastafariCalendar.ApplyPostStir12(ProductionSauce, StirTrace);

        if OrdersEqual(ProductionSauce.OrderAtDrop46, LegacySauce.OrderAtDrop46) then
          Inc(LatchChecks)
        else
          Inc(Unexpected);
        for BowlId := 1 to 6 do
        begin
          if BigCompare(ProductionSauce.Bowls[BowlId], LegacySauce.Bowls[BowlId]) = 0 then
            Inc(FinalChecks)
          else
            Inc(Unexpected);
          ProductionNext := PastafariCalendar.NextBowlInSauceState(ProductionSauce, BowlId);
          LegacyNext := NormativeOracle.NextBowlInDrop46Order(LegacySauce, BowlId);
          if ProductionNext = LegacyNext then Inc(ProductionNextChecks) else Inc(Unexpected);
          ProductionStream := PastafariCalendar.AskBowlInSauceState(ProductionSauce, BowlId, Seal);
          LegacyStream := NormativeOracle.AskBowl(LegacySauce, BowlId, Seal);
          if BigCompare(ProductionStream.First, LegacyStream.First) = 0 then
            Inc(ProductionFirstChecks)
          else
            Inc(Unexpected);
          if ProductionStream.DirectionStep = LegacyStream.DirectionStep then
            Inc(ProductionStepChecks)
          else
            Inc(Unexpected);
          WriteLn(NativeRows, ScenarioId, #9, BowlId, #9, Seal, #9,
            ProductionOrderText(ProductionSauce.OrderAtDrop46), #9,
            ProductionNext, #9, LegacyNext, #9,
            BigToDecimal(ProductionSauce.Bowls[BowlId]), #9,
            BigToDecimal(LegacySauce.Bowls[LegacyNext]), #9,
            BigToDecimal(ProductionStream.First), #9,
            BigToDecimal(LegacyStream.First), #9,
            ProductionStream.DirectionStep, #9, LegacyStream.DirectionStep);
          Inc(QueryCount);
        end;
        if ScenarioCount = 0 then
        begin
          CheckInvalidProduction(ProductionSauce, 0, InvalidProduction, Unexpected);
          CheckInvalidProduction(ProductionSauce, 7, InvalidProduction, Unexpected);
          CheckInvalidLegacy(LegacySauce, 0, InvalidLegacy, Unexpected);
          CheckInvalidLegacy(LegacySauce, 7, InvalidLegacy, Unexpected);
        end;
        Inc(ScenarioCount);
      end;
    finally
      CloseFile(NativeRows);
    end;
    AssignFile(NativeRows, ParamStr(3));
    Rewrite(NativeRows);
    WriteLn(NativeRows, 'INVALID_PRODUCTION=', InvalidProduction, '/2');
    WriteLn(NativeRows, 'INVALID_LEGACY=', InvalidLegacy, '/2');
    CloseFile(NativeRows);
    if (ScenarioCount <> 12) or (QueryCount <> 72) or (FinalChecks <> 72) or
       (LatchChecks <> 12) or (ProductionNextChecks <> 72) or
       (ProductionFirstChecks <> 72) or (ProductionStepChecks <> 72) or
       (InvalidProduction <> 2) or (InvalidLegacy <> 2) then Inc(Unexpected);
    WriteLn('scenarios=', ScenarioCount, ' queries=', QueryCount,
      ' production_next=', ProductionNextChecks, '/72',
      ' production_first=', ProductionFirstChecks, '/72',
      ' production_step=', ProductionStepChecks, '/72',
      ' final_bowls=', FinalChecks, '/72',
      ' latch=', LatchChecks, '/12',
      ' invalid_production=', InvalidProduction, '/2',
      ' invalid_legacy=', InvalidLegacy, '/2',
      ' unexpected=', Unexpected);
    if Unexpected <> 0 then Halt(1);
  finally
    Fields.Free;
    InputLines.Free;
  end;
end.

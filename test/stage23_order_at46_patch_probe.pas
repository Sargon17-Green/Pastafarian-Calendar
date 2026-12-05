program stage23_order_at46_patch_probe;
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

procedure CheckInvalidQuery(const Sauce: TPastafariSauceState;
  QueriedBowlId: Integer; var Passed, Unexpected: Integer);
var
  Raised: Boolean;
  Dummy: Integer;
begin
  Raised := False;
  try
    Dummy := NextBowlInSauceState(Sauce, QueriedBowlId);
  except
    on E: ERangeError do Raised := True;
  end;
  if Raised then Inc(Passed) else Inc(Unexpected);
end;

var
  InputLines, Fields: TStringList;
  StirRows, QueryRows, InvalidFile: TextFile;
  LineIndex, ScenarioId, ScenarioCount, Stir, BowlId, Kind: Integer;
  StirCells, PreStirChecks, FinalChecks, LatchChecks, NextChecks: Integer;
  InvalidChecks, Unexpected: Integer;
  CalculationDay, TargetDay: TBigInt;
  Counts: TWorkCounts;
  Stones: TStoneTable;
  Hidden: THiddenDrops;
  Visible: TVisibleDrops;
  Initial, NormativePreStir: TBowls;
  ProdVisible: TCompletedVisibleHistory;
  ProdStones: TStoneSnapshotTable;
  ProductionBowls: TPastafariBowls;
  ProductionOrder: TPastafariBowlOrder;
  ProductionStates: TPastafariBowlStateTrace;
  NormativeOrder: TBowlOrder;
  LegacySauce: TSauceResult;
  SauceState: TPastafariSauceState;
  StirTrace: TPastafariPostStirTrace;
  ProductionNext, LegacyNext: Integer;
begin
  if ParamCount <> 4 then
  begin
    WriteLn(StdErr, 'usage: stage23_order_at46_patch_probe INPUT_TSV STIRS_TSV QUERIES_TSV INVALID_TXT');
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
    AssignFile(StirRows, ParamStr(2));
    Rewrite(StirRows);
    AssignFile(QueryRows, ParamStr(3));
    Rewrite(QueryRows);
    try
      WriteLn(StirRows, 'scenario_id', #9, 'stir', #9, 'bowl_id', #9, 'production_value');
      WriteLn(QueryRows, 'scenario_id', #9, 'bowl_id', #9, 'latched_order', #9, 'production_next', #9, 'legacy_next', #9, 'production_final', #9, 'legacy_final');
      ScenarioCount := 0;
      StirCells := 0;
      PreStirChecks := 0;
      FinalChecks := 0;
      LatchChecks := 0;
      NextChecks := 0;
      InvalidChecks := 0;
      Unexpected := 0;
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
        NormativePreStir := Initial;
        NormativeOracle.ApplyVisibleDropsToBowls(NormativePreStir, Visible, Stones, NormativeOrder);
        LegacySauce := NormativeOracle.Sauce(CalculationDay, TargetDay);
        for BowlId := 1 to 6 do
          ProductionBowls[BowlId] := BigClone(Initial[BowlId]);
        for Stir := 1 to 46 do
        begin
          ProdVisible[Stir] := BigClone(Visible[Stir]);
          for Kind := 1 to 5 do
            ProdStones[Stir][Kind] := BigClone(Stones[Stir][Kind]);
        end;
        PastafariCalendar.ApplyVisibleDropsToBowls(ProductionBowls, ProdVisible, ProdStones, ProductionOrder, ProductionStates);
        if not OrdersEqual(ProductionOrder, NormativeOrder) or
           not OrdersEqual(ProductionOrder, LegacySauce.OrderAtDrop46) then Inc(Unexpected);
        for BowlId := 1 to 6 do
        begin
          if BigCompare(ProductionBowls[BowlId], NormativePreStir[BowlId]) = 0 then Inc(PreStirChecks) else Inc(Unexpected);
          if BigCompare(ProductionStates[46][BowlId], ProductionBowls[BowlId]) <> 0 then Inc(Unexpected);
          SauceState.Bowls[BowlId] := BigClone(ProductionBowls[BowlId]);
        end;
        SauceState.OrderAtDrop46 := ProductionOrder;
        PastafariCalendar.ApplyPostStir12(SauceState, StirTrace);
        if OrdersEqual(SauceState.OrderAtDrop46, ProductionOrder) and
           OrdersEqual(SauceState.OrderAtDrop46, LegacySauce.OrderAtDrop46) then Inc(LatchChecks) else Inc(Unexpected);
        for Stir := 1 to 12 do
          for BowlId := 1 to 6 do
          begin
            WriteLn(StirRows, ScenarioId, #9, Stir, #9, BowlId, #9, BigToDecimal(StirTrace[Stir][BowlId]));
            Inc(StirCells);
          end;
        for BowlId := 1 to 6 do
        begin
          if BigCompare(SauceState.Bowls[BowlId], LegacySauce.Bowls[BowlId]) = 0 then Inc(FinalChecks) else Inc(Unexpected);
          if BigCompare(StirTrace[12][BowlId], SauceState.Bowls[BowlId]) <> 0 then Inc(Unexpected);
          ProductionNext := PastafariCalendar.NextBowlInSauceState(SauceState, BowlId);
          LegacyNext := NormativeOracle.NextBowlInDrop46Order(LegacySauce, BowlId);
          if ProductionNext = LegacyNext then Inc(NextChecks) else Inc(Unexpected);
          WriteLn(QueryRows, ScenarioId, #9, BowlId, #9, ProductionOrderText(SauceState.OrderAtDrop46), #9, ProductionNext, #9, LegacyNext, #9, BigToDecimal(SauceState.Bowls[BowlId]), #9, BigToDecimal(LegacySauce.Bowls[BowlId]));
        end;
        if ScenarioCount = 0 then
        begin
          CheckInvalidQuery(SauceState, 0, InvalidChecks, Unexpected);
          CheckInvalidQuery(SauceState, 7, InvalidChecks, Unexpected);
        end;
        Inc(ScenarioCount);
      end;
    finally
      CloseFile(QueryRows);
      CloseFile(StirRows);
    end;
    AssignFile(InvalidFile, ParamStr(4));
    Rewrite(InvalidFile);
    WriteLn(InvalidFile, 'INVALID_QUERIES_REJECTED=', InvalidChecks, '/2');
    CloseFile(InvalidFile);
    if (ScenarioCount <> 12) or (StirCells <> 864) or (PreStirChecks <> 72) or
       (FinalChecks <> 72) or (LatchChecks <> 12) or (NextChecks <> 72) or
       (InvalidChecks <> 2) then Inc(Unexpected);
    WriteLn('scenarios=', ScenarioCount, ' stirs=144 stir_cells=', StirCells, '/864',
      ' pre_stir_bowls=', PreStirChecks, '/72', ' final_bowls=', FinalChecks, '/72',
      ' latch_retained=', LatchChecks, '/12', ' next_queries=', NextChecks, '/72',
      ' invalid_queries=', InvalidChecks, '/2', ' unexpected=', Unexpected);
    if Unexpected <> 0 then Halt(1);
  finally
    Fields.Free;
    InputLines.Free;
  end;
end.

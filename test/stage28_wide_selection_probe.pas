program stage28_wide_selection_probe;
{$IFDEF FPC}
{$MODE OBJFPC}{$H+}
{$CODEPAGE UTF8}
{$ENDIF}
uses
  Classes, SysUtils, BigInt, PastafariCalendar, NormativeOracle;

procedure BuildSauce(const CalculationDay, TargetDay: TBigInt;
  out ProductionSauce: TPastafariSauceState; out LegacySauce: TSauceResult);
var
  Counts: TWorkCounts;
  Stones: TStoneTable;
  Hidden: THiddenDrops;
  Visible: TVisibleDrops;
  Initial: TBowls;
  ProdVisible: TCompletedVisibleHistory;
  ProdStones: TStoneSnapshotTable;
  ProductionOrder: TPastafariBowlOrder;
  ProductionStates: TPastafariBowlStateTrace;
  StirTrace: TPastafariPostStirTrace;
  Stir, BowlId, Kind: Integer;
begin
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
end;

procedure NormalMode(const InputPath, NativePath, InvalidPath: string);
var
  InputLines, Fields: TStringList;
  NativeRows, InvalidRows: TextFile;
  LineIndex, ScenarioId, ScenarioCount, BowlId, SafeIndex, InvalidIndex: Integer;
  StreamCount, SafeQueries, SafeResults, InvalidWide, Unexpected: Integer;
  CalculationDay, TargetDay, M: TBigInt;
  SafeNs: array[1..2] of TBigInt;
  InvalidNs: array[1..3] of TBigInt;
  ProductionSauce: TPastafariSauceState;
  LegacySauce: TSauceResult;
  ProductionStream: TPastafariAnswerStream;
  LegacyStream: TAnswerStream;
  LegacyRank: TBigInt;
  Raised: Boolean;
  ExceptionText: string;
begin
  InputLines := TStringList.Create;
  Fields := TStringList.Create;
  try
    InputLines.LoadFromFile(InputPath);
    if InputLines.Count <> 13 then
      raise Exception.CreateFmt('Expected header plus 12 scenarios, got %d lines.', [InputLines.Count]);
    Fields.Delimiter := #9;
    Fields.StrictDelimiter := True;
    Fields.QuoteChar := #0;
    M := BigFromDecimal('170141183460469231731687303715884105727');
    SafeNs[1] := BigAddInt64(M, 1);
    SafeNs[2] := BigMultiply(M, M);
    InvalidNs[1] := BigZero;
    InvalidNs[2] := BigFromInt64(-1);
    InvalidNs[3] := BigClone(M);
    AssignFile(NativeRows, NativePath);
    Rewrite(NativeRows);
    AssignFile(InvalidRows, InvalidPath);
    Rewrite(InvalidRows);
    try
      WriteLn(NativeRows, 'scenario_id', #9, 'bowl_id', #9, 'n_index', #9, 'N', #9,
        'production_first', #9, 'legacy_first', #9, 'production_step', #9,
        'legacy_step', #9, 'legacy_rank');
      WriteLn(InvalidRows, 'scenario_id', #9, 'bowl_id', #9, 'n_index', #9, 'N', #9,
        'legacy_exception');
      ScenarioCount := 0;
      StreamCount := 0;
      SafeQueries := 0;
      SafeResults := 0;
      InvalidWide := 0;
      Unexpected := 0;
      for LineIndex := 1 to InputLines.Count - 1 do
      begin
        Fields.DelimitedText := InputLines[LineIndex];
        if Fields.Count <> 62 then
          raise Exception.CreateFmt('Expected 62 fields on row %d, got %d.', [LineIndex + 1, Fields.Count]);
        ScenarioId := StrToInt(Fields[0]);
        CalculationDay := BigFromDecimal(Fields[3]);
        TargetDay := BigFromDecimal(Fields[4]);
        BuildSauce(CalculationDay, TargetDay, ProductionSauce, LegacySauce);
        for BowlId := 1 to 6 do
        begin
          ProductionStream := PastafariCalendar.AskBowlInSauceState(ProductionSauce, BowlId, 1);
          LegacyStream := NormativeOracle.AskBowl(LegacySauce, BowlId, 1);
          if (BigCompare(ProductionStream.First, LegacyStream.First) = 0) and
             (ProductionStream.DirectionStep = LegacyStream.DirectionStep) then
            Inc(StreamCount)
          else
            Inc(Unexpected);
          for SafeIndex := 1 to 2 do
          begin
            LegacyRank := NormativeOracle.ChooseRankWide(LegacyStream, SafeNs[SafeIndex]);
            WriteLn(NativeRows, ScenarioId, #9, BowlId, #9, SafeIndex, #9,
              BigToDecimal(SafeNs[SafeIndex]), #9, BigToDecimal(ProductionStream.First), #9,
              BigToDecimal(LegacyStream.First), #9, ProductionStream.DirectionStep, #9,
              LegacyStream.DirectionStep, #9, BigToDecimal(LegacyRank));
            Inc(SafeQueries);
            Inc(SafeResults);
          end;
          for InvalidIndex := 1 to 3 do
          begin
            Raised := False;
            try
              LegacyRank := NormativeOracle.ChooseRankWide(LegacyStream, InvalidNs[InvalidIndex]);
            except
              on E: ERangeError do Raised := True;
            end;
            if Raised then Inc(InvalidWide) else Inc(Unexpected);
            if Raised then ExceptionText := 'ERangeError' else ExceptionText := 'NO_EXCEPTION';
            WriteLn(InvalidRows, ScenarioId, #9, BowlId, #9, InvalidIndex, #9,
              BigToDecimal(InvalidNs[InvalidIndex]), #9, ExceptionText);
          end;
        end;
        Inc(ScenarioCount);
      end;
    finally
      CloseFile(NativeRows);
      CloseFile(InvalidRows);
    end;
    if (ScenarioCount <> 12) or (StreamCount <> 72) or (SafeQueries <> 144) or
       (SafeResults <> 144) or (InvalidWide <> 216) then
      Inc(Unexpected);
    WriteLn('scenarios=', ScenarioCount, ' streams=', StreamCount, '/72',
      ' safe_queries=', SafeQueries, ' safe_results=', SafeResults, '/144',
      ' invalid_wide=', InvalidWide, '/216', ' unexpected=', Unexpected);
    if Unexpected <> 0 then Halt(1);
  finally
    Fields.Free;
    InputLines.Free;
  end;
end;

procedure StallMode(const InputPath: string);
var
  InputLines, Fields: TStringList;
  LineIndex, ScenarioId: Integer;
  CalculationDay, TargetDay, M, M2, Two, HighN, Rank: TBigInt;
  ProductionSauce: TPastafariSauceState;
  LegacySauce: TSauceResult;
  ProductionStream: TPastafariAnswerStream;
  LegacyStream: TAnswerStream;
  Found: Boolean;
begin
  InputLines := TStringList.Create;
  Fields := TStringList.Create;
  try
    InputLines.LoadFromFile(InputPath);
    Fields.Delimiter := #9;
    Fields.StrictDelimiter := True;
    Fields.QuoteChar := #0;
    Found := False;
    for LineIndex := 1 to InputLines.Count - 1 do
    begin
      Fields.DelimitedText := InputLines[LineIndex];
      if Fields.Count <> 62 then
        raise Exception.CreateFmt('Expected 62 fields on row %d, got %d.', [LineIndex + 1, Fields.Count]);
      ScenarioId := StrToInt(Fields[0]);
      if ScenarioId = 9 then
      begin
        CalculationDay := BigFromDecimal(Fields[3]);
        TargetDay := BigFromDecimal(Fields[4]);
        BuildSauce(CalculationDay, TargetDay, ProductionSauce, LegacySauce);
        ProductionStream := PastafariCalendar.AskBowlInSauceState(ProductionSauce, 3, 1);
        LegacyStream := NormativeOracle.AskBowl(LegacySauce, 3, 1);
        if (BigCompare(ProductionStream.First, LegacyStream.First) <> 0) or
           (ProductionStream.DirectionStep <> LegacyStream.DirectionStep) then
          raise Exception.Create('Production and legacy AskBowl stream mismatch in selected case.');
        M := BigFromDecimal('170141183460469231731687303715884105727');
        M2 := BigMultiply(M, M);
        Two := BigFromInt64(2);
        HighN := BigAddInt64(BigFloorDivPositive(M2, Two), 1);
        WriteLn('ENTER_LEGACY_CHOOSE_RANK_WIDE scenario=9 bowl=3 seal=1 N=',
          BigToDecimal(HighN), ' first=', BigToDecimal(LegacyStream.First),
          ' step=', LegacyStream.DirectionStep);
        Flush(Output);
        Rank := NormativeOracle.ChooseRankWide(LegacyStream, HighN);
        WriteLn('UNEXPECTED_LEGACY_WIDE_COMPLETION rank=', BigToDecimal(Rank));
        Halt(3);
      end;
    end;
    if not Found then
      raise Exception.Create('Scenario 9 not found in frozen Stage20 input.');
  finally
    Fields.Free;
    InputLines.Free;
  end;
end;

begin
  if (ParamCount = 4) and (ParamStr(1) = 'normal') then
    NormalMode(ParamStr(2), ParamStr(3), ParamStr(4))
  else if (ParamCount = 2) and (ParamStr(1) = 'stall') then
    StallMode(ParamStr(2))
  else
  begin
    WriteLn(StdErr, 'usage: stage28_wide_selection_probe normal INPUT_TSV NATIVE_TSV INVALID_TSV');
    WriteLn(StdErr, '   or: stage28_wide_selection_probe stall INPUT_TSV');
    Halt(2);
  end;
end.

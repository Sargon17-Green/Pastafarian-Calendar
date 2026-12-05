program stage26_short_rejection_probe;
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
  StreamCount, SafeQueries, SafeRank, InvalidShort, ProductionStreams, Unexpected: Integer;
  CalculationDay, TargetDay, M: TBigInt;
  NValues: array[1..3] of TBigInt;
  InvalidNs: array[1..3] of TBigInt;
  Counts: TWorkCounts;
  ProductionSauce: TPastafariSauceState;
  LegacySauce: TSauceResult;
  ProductionStream: TPastafariAnswerStream;
  LegacyStream: TAnswerStream;
  Rank: TBigInt;
  Raised: Boolean;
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
    M := NormativeOracle.NormativeM;
    NValues[1] := BigFromInt64(1);
    NValues[2] := BigFromInt64(7);
    NValues[3] := BigClone(M);
    InvalidNs[1] := BigZero;
    InvalidNs[2] := BigFromInt64(-1);
    InvalidNs[3] := BigAddInt64(M, 1);
    AssignFile(NativeRows, NativePath);
    Rewrite(NativeRows);
    AssignFile(InvalidRows, InvalidPath);
    Rewrite(InvalidRows);
    try
      WriteLn(NativeRows, 'scenario_id', #9, 'bowl_id', #9, 'seal', #9,
        'n_index', #9, 'N', #9, 'production_first', #9, 'legacy_first', #9,
        'production_step', #9, 'legacy_step', #9, 'rank');
      WriteLn(InvalidRows, 'scenario_id', #9, 'bowl_id', #9, 'n_index', #9, 'N', #9, 'exception');
      ScenarioCount := 0;
      StreamCount := 0;
      SafeQueries := 0;
      SafeRank := 0;
      InvalidShort := 0;
      ProductionStreams := 0;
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
            Inc(ProductionStreams)
          else
            Inc(Unexpected);
          Inc(StreamCount);
          for SafeIndex := 1 to 3 do
          begin
            Rank := NormativeOracle.ChooseRankShort(LegacyStream, NValues[SafeIndex]);
            if (BigCompare(Rank, BigOne) >= 0) and
               (BigCompare(Rank, NValues[SafeIndex]) <= 0) then
              Inc(SafeRank)
            else
              Inc(Unexpected);
            WriteLn(NativeRows, ScenarioId, #9, BowlId, #9, 1, #9,
              SafeIndex, #9, BigToDecimal(NValues[SafeIndex]), #9,
              BigToDecimal(ProductionStream.First), #9,
              BigToDecimal(LegacyStream.First), #9,
              ProductionStream.DirectionStep, #9, LegacyStream.DirectionStep, #9,
              BigToDecimal(Rank));
            Inc(SafeQueries);
          end;
          for InvalidIndex := 1 to 3 do
          begin
            Raised := False;
            try
              Rank := NormativeOracle.ChooseRankShort(LegacyStream, InvalidNs[InvalidIndex]);
            except
              on E: ERangeError do Raised := True;
            end;
            if Raised then
            begin
              Inc(InvalidShort);
              WriteLn(InvalidRows, ScenarioId, #9, BowlId, #9, InvalidIndex, #9,
                BigToDecimal(InvalidNs[InvalidIndex]), #9, 'ERangeError');
            end
            else
            begin
              Inc(Unexpected);
              WriteLn(InvalidRows, ScenarioId, #9, BowlId, #9, InvalidIndex, #9,
                BigToDecimal(InvalidNs[InvalidIndex]), #9, 'NO_EXCEPTION');
            end;
          end;
        end;
        Inc(ScenarioCount);
      end;
    finally
      CloseFile(NativeRows);
      CloseFile(InvalidRows);
    end;
    if (ScenarioCount <> 12) or (StreamCount <> 72) or
       (ProductionStreams <> 72) or (SafeQueries <> 216) or
       (SafeRank <> 216) or (InvalidShort <> 216) then Inc(Unexpected);
    WriteLn('scenarios=', ScenarioCount, ' streams=', StreamCount,
      ' production_stream=', ProductionStreams, '/72',
      ' safe_queries=', SafeQueries,
      ' safe_rank=', SafeRank, '/216',
      ' invalid_short=', InvalidShort, '/216',
      ' unexpected=', Unexpected);
    if Unexpected <> 0 then Halt(1);
  finally
    Fields.Free;
    InputLines.Free;
  end;
end;

procedure StallMode(const InputPath: string);
var
  InputLines, Fields: TStringList;
  I, ScenarioId: Integer;
  CalculationDay, TargetDay, N, Rank: TBigInt;
  LegacySauce: TSauceResult;
  Stream: TAnswerStream;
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
    for I := 1 to InputLines.Count - 1 do
    begin
      Fields.DelimitedText := InputLines[I];
      ScenarioId := StrToInt(Fields[0]);
      if ScenarioId = 9 then
      begin
        CalculationDay := BigFromDecimal(Fields[3]);
        TargetDay := BigFromDecimal(Fields[4]);
        LegacySauce := NormativeOracle.Sauce(CalculationDay, TargetDay);
        Stream := NormativeOracle.AskBowl(LegacySauce, 3, 1);
        N := BigFromDecimal('85070591730234615865843651857942052864');
        WriteLn('ENTER_LEGACY_CHOOSE_RANK_SHORT scenario=9 bowl=3 seal=1 N=',
          BigToDecimal(N), ' first=', BigToDecimal(Stream.First),
          ' step=', Stream.DirectionStep);
        Flush(Output);
        Found := True;
        Rank := NormativeOracle.ChooseRankShort(Stream, N);
        WriteLn('UNEXPECTED_COMPLETION rank=', BigToDecimal(Rank));
        Halt(1);
      end;
    end;
    if not Found then raise Exception.Create('Scenario 9 not found in frozen corpus.');
  finally
    Fields.Free;
    InputLines.Free;
  end;
end;

begin
  if (ParamCount = 2) and (ParamStr(1) = 'stall') then
    StallMode(ParamStr(2))
  else if (ParamCount = 4) and (ParamStr(1) = 'normal') then
    NormalMode(ParamStr(2), ParamStr(3), ParamStr(4))
  else
  begin
    WriteLn(StdErr, 'usage: stage26_short_rejection_probe normal INPUT_TSV NATIVE_TSV INVALID_TSV');
    WriteLn(StdErr, '   or: stage26_short_rejection_probe stall INPUT_TSV');
    Halt(2);
  end;
end.

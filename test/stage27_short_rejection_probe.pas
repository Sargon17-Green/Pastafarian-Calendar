program stage27_short_rejection_probe;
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

procedure NormalMode(const InputPath, NativePath, InvalidPath, InvalidStreamPath: string);
var
  InputLines, Fields: TStringList;
  NativeRows, InvalidRows, InvalidStreamRows: TextFile;
  LineIndex, ScenarioId, ScenarioCount, BowlId, SafeIndex, InvalidIndex: Integer;
  StreamCount, SafeQueries, SafeDifferential, HighQueries, HighValid: Integer;
  InvalidProduction, InvalidLegacy, InvalidStream, Unexpected: Integer;
  CalculationDay, TargetDay, M, HighN: TBigInt;
  SafeNs: array[1..3] of TBigInt;
  InvalidNs: array[1..3] of TBigInt;
  ProductionSauce: TPastafariSauceState;
  LegacySauce: TSauceResult;
  ProductionStream: TPastafariAnswerStream;
  LegacyStream: TAnswerStream;
  ProductionRank, LegacyRank: TBigInt;
  BadStream: TPastafariAnswerStream;
  ProdRaised, LegacyRaised: Boolean;
  ProdExceptionText, LegacyExceptionText: string;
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
    HighN := BigFromDecimal('85070591730234615865843651857942052864');
    SafeNs[1] := BigFromInt64(1);
    SafeNs[2] := BigFromInt64(7);
    SafeNs[3] := BigClone(M);
    InvalidNs[1] := BigZero;
    InvalidNs[2] := BigFromInt64(-1);
    InvalidNs[3] := BigAddInt64(M, 1);
    AssignFile(NativeRows, NativePath);
    Rewrite(NativeRows);
    AssignFile(InvalidRows, InvalidPath);
    Rewrite(InvalidRows);
    AssignFile(InvalidStreamRows, InvalidStreamPath);
    Rewrite(InvalidStreamRows);
    try
      WriteLn(NativeRows, 'scenario_id', #9, 'bowl_id', #9, 'kind', #9, 'n_index', #9,
        'N', #9, 'production_first', #9, 'legacy_first', #9,
        'production_step', #9, 'legacy_step', #9, 'production_rank', #9, 'legacy_rank');
      WriteLn(InvalidRows, 'scenario_id', #9, 'bowl_id', #9, 'n_index', #9, 'N', #9,
        'production_exception', #9, 'legacy_exception');
      WriteLn(InvalidStreamRows, 'case', #9, 'exception');
      ScenarioCount := 0;
      StreamCount := 0;
      SafeQueries := 0;
      SafeDifferential := 0;
      HighQueries := 0;
      HighValid := 0;
      InvalidProduction := 0;
      InvalidLegacy := 0;
      InvalidStream := 0;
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

          for SafeIndex := 1 to 3 do
          begin
            ProductionRank := PastafariCalendar.ChooseRankShort(ProductionStream, SafeNs[SafeIndex]);
            LegacyRank := NormativeOracle.ChooseRankShort(LegacyStream, SafeNs[SafeIndex]);
            if BigCompare(ProductionRank, LegacyRank) = 0 then
              Inc(SafeDifferential)
            else
              Inc(Unexpected);
            WriteLn(NativeRows, ScenarioId, #9, BowlId, #9, 'SAFE', #9, SafeIndex, #9,
              BigToDecimal(SafeNs[SafeIndex]), #9, BigToDecimal(ProductionStream.First), #9,
              BigToDecimal(LegacyStream.First), #9, ProductionStream.DirectionStep, #9,
              LegacyStream.DirectionStep, #9, BigToDecimal(ProductionRank), #9,
              BigToDecimal(LegacyRank));
            Inc(SafeQueries);
          end;

          ProductionRank := PastafariCalendar.ChooseRankShort(ProductionStream, HighN);
          WriteLn(NativeRows, ScenarioId, #9, BowlId, #9, 'HIGH', #9, 4, #9,
            BigToDecimal(HighN), #9, BigToDecimal(ProductionStream.First), #9,
            BigToDecimal(LegacyStream.First), #9, ProductionStream.DirectionStep, #9,
            LegacyStream.DirectionStep, #9, BigToDecimal(ProductionRank), #9, 'NOT_RUN');
          Inc(HighQueries);
          if (BigCompare(ProductionRank, BigOne) >= 0) and
             (BigCompare(ProductionRank, HighN) <= 0) then Inc(HighValid) else Inc(Unexpected);

          for InvalidIndex := 1 to 3 do
          begin
            ProdRaised := False;
            try
              ProductionRank := PastafariCalendar.ChooseRankShort(ProductionStream, InvalidNs[InvalidIndex]);
            except
              on E: ERangeError do ProdRaised := True;
            end;
            LegacyRaised := False;
            try
              LegacyRank := NormativeOracle.ChooseRankShort(LegacyStream, InvalidNs[InvalidIndex]);
            except
              on E: ERangeError do LegacyRaised := True;
            end;
            if ProdRaised then Inc(InvalidProduction) else Inc(Unexpected);
            if LegacyRaised then Inc(InvalidLegacy) else Inc(Unexpected);
            if ProdRaised then ProdExceptionText := 'ERangeError' else ProdExceptionText := 'NO_EXCEPTION';
            if LegacyRaised then LegacyExceptionText := 'ERangeError' else LegacyExceptionText := 'NO_EXCEPTION';
            WriteLn(InvalidRows, ScenarioId, #9, BowlId, #9, InvalidIndex, #9,
              BigToDecimal(InvalidNs[InvalidIndex]), #9,
              ProdExceptionText, #9, LegacyExceptionText);
          end;
        end;
        Inc(ScenarioCount);
      end;
      BadStream := ProductionStream;
      BadStream.DirectionStep := 0;
      ProdRaised := False;
      try
        ProductionRank := PastafariCalendar.ChooseRankShort(BadStream, BigOne);
      except
        on E: ERangeError do ProdRaised := True;
      end;
      if ProdRaised then
      begin
        Inc(InvalidStream);
        WriteLn(InvalidStreamRows, 'BAD_DIRECTION', #9, 'ERangeError');
      end
      else
      begin
        Inc(Unexpected);
        WriteLn(InvalidStreamRows, 'BAD_DIRECTION', #9, 'NO_EXCEPTION');
      end;
      BadStream := ProductionStream;
      BadStream.First := BigZero;
      ProdRaised := False;
      try
        ProductionRank := PastafariCalendar.ChooseRankShort(BadStream, BigOne);
      except
        on E: ERangeError do ProdRaised := True;
      end;
      if ProdRaised then
      begin
        Inc(InvalidStream);
        WriteLn(InvalidStreamRows, 'BAD_FIRST', #9, 'ERangeError');
      end
      else
      begin
        Inc(Unexpected);
        WriteLn(InvalidStreamRows, 'BAD_FIRST', #9, 'NO_EXCEPTION');
      end;
    finally
      CloseFile(NativeRows);
      CloseFile(InvalidRows);
      CloseFile(InvalidStreamRows);
    end;
    if (ScenarioCount <> 12) or (StreamCount <> 72) or (SafeQueries <> 216) or
       (SafeDifferential <> 216) or (HighQueries <> 72) or (HighValid <> 72) or
       (InvalidProduction <> 216) or (InvalidLegacy <> 216) or (InvalidStream <> 2) then
      Inc(Unexpected);
    WriteLn('scenarios=', ScenarioCount, ' streams=', StreamCount, '/72',
      ' safe_queries=', SafeQueries, ' safe_differential=', SafeDifferential, '/216',
      ' high_n_queries=', HighQueries, ' high_n_valid=', HighValid, '/72',
      ' invalid_production=', InvalidProduction, '/216',
      ' invalid_legacy=', InvalidLegacy, '/216',
      ' invalid_stream=', InvalidStream, '/2',
      ' unexpected=', Unexpected);
    if Unexpected <> 0 then Halt(1);
  finally
    Fields.Free;
    InputLines.Free;
  end;
end;

begin
  if (ParamCount = 5) and (ParamStr(1) = 'normal') then
    NormalMode(ParamStr(2), ParamStr(3), ParamStr(4), ParamStr(5))
  else
  begin
    WriteLn(StdErr, 'usage: stage27_short_rejection_probe normal INPUT_TSV NATIVE_TSV INVALID_TSV INVALID_STREAM_TSV');
    Halt(2);
  end;
end.

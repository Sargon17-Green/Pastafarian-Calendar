program stage29_wide_selection_probe;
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

procedure NormalMode(const InputPath, NativePath, InvalidPath, InvalidStreamPath, EdgePath: string);
var
  InputLines, Fields: TStringList;
  NativeRows, InvalidRows, InvalidStreamRows, EdgeRows: TextFile;
  LineIndex, ScenarioId, ScenarioCount, BowlId, NIndex, InvalidIndex: Integer;
  FirstIndex, StepIndex, CaseId: Integer;
  StreamCount, WideQueries, LegacySafe, HighOnly, InvalidN, InvalidStream, EdgeCount, Unexpected: Integer;
  CalculationDay, TargetDay, M, M2, M3, Two, HighN: TBigInt;
  WideNs: array[1..5] of TBigInt;
  InvalidNs: array[1..3] of TBigInt;
  ProductionSauce: TPastafariSauceState;
  LegacySauce: TSauceResult;
  ProductionStream: TPastafariAnswerStream;
  LegacyStream: TAnswerStream;
  ProductionRank, LegacyRank: TBigInt;
  ProductionRaised, LegacyRaised: Boolean;
  ProductionException, LegacyException, LegacyStatus, LegacyRankText: string;
  EdgeStream: TPastafariAnswerStream;
  LegacyEdgeStream: TAnswerStream;
  BadStream: TPastafariAnswerStream;
  EdgeFirst: TBigInt;
  EdgeStep: Integer;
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
    M2 := BigMultiply(M, M);
    M3 := BigMultiply(M2, M);
    Two := BigFromInt64(2);
    HighN := BigAddInt64(BigFloorDivPositive(M2, Two), 1);
    WideNs[1] := BigAddInt64(M, 1);
    WideNs[2] := BigClone(M2);
    WideNs[3] := BigAddInt64(M2, 1);
    WideNs[4] := BigClone(M3);
    WideNs[5] := BigClone(HighN);
    InvalidNs[1] := BigZero;
    InvalidNs[2] := BigFromInt64(-1);
    InvalidNs[3] := BigClone(M);
    AssignFile(NativeRows, NativePath);
    Rewrite(NativeRows);
    AssignFile(InvalidRows, InvalidPath);
    Rewrite(InvalidRows);
    AssignFile(InvalidStreamRows, InvalidStreamPath);
    Rewrite(InvalidStreamRows);
    AssignFile(EdgeRows, EdgePath);
    Rewrite(EdgeRows);
    try
      WriteLn(NativeRows, 'scenario_id', #9, 'bowl_id', #9, 'n_index', #9, 'N', #9,
        'production_first', #9, 'production_step', #9, 'production_rank', #9,
        'legacy_status', #9, 'legacy_rank');
      WriteLn(InvalidRows, 'scenario_id', #9, 'bowl_id', #9, 'n_index', #9, 'N', #9,
        'production_exception', #9, 'legacy_exception');
      WriteLn(InvalidStreamRows, 'case_id', #9, 'first', #9, 'direction_step', #9, 'production_exception');
      WriteLn(EdgeRows, 'case_id', #9, 'first', #9, 'direction_step', #9, 'N', #9,
        'production_rank', #9, 'legacy_rank');
      ScenarioCount := 0;
      StreamCount := 0;
      WideQueries := 0;
      LegacySafe := 0;
      HighOnly := 0;
      InvalidN := 0;
      InvalidStream := 0;
      EdgeCount := 0;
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
          for NIndex := 1 to 5 do
          begin
            ProductionRank := PastafariCalendar.ChooseRankWide(ProductionStream, WideNs[NIndex]);
            if NIndex <= 4 then
            begin
              LegacyRank := NormativeOracle.ChooseRankWide(LegacyStream, WideNs[NIndex]);
              LegacyStatus := 'RAN';
              LegacyRankText := BigToDecimal(LegacyRank);
              if BigCompare(ProductionRank, LegacyRank) = 0 then Inc(LegacySafe) else Inc(Unexpected);
            end
            else
            begin
              LegacyStatus := 'NOT_RUN_EXPECTED_RED';
              LegacyRankText := 'NOT_RUN';
              Inc(HighOnly);
            end;
            WriteLn(NativeRows, ScenarioId, #9, BowlId, #9, NIndex, #9,
              BigToDecimal(WideNs[NIndex]), #9, BigToDecimal(ProductionStream.First), #9,
              ProductionStream.DirectionStep, #9, BigToDecimal(ProductionRank), #9,
              LegacyStatus, #9, LegacyRankText);
            Inc(WideQueries);
          end;
          for InvalidIndex := 1 to 3 do
          begin
            ProductionRaised := False;
            LegacyRaised := False;
            try
              ProductionRank := PastafariCalendar.ChooseRankWide(ProductionStream, InvalidNs[InvalidIndex]);
            except
              on E: ERangeError do ProductionRaised := True;
            end;
            try
              LegacyRank := NormativeOracle.ChooseRankWide(LegacyStream, InvalidNs[InvalidIndex]);
            except
              on E: ERangeError do LegacyRaised := True;
            end;
            if ProductionRaised then ProductionException := 'ERangeError' else ProductionException := 'NO_EXCEPTION';
            if LegacyRaised then LegacyException := 'ERangeError' else LegacyException := 'NO_EXCEPTION';
            if ProductionRaised and LegacyRaised then Inc(InvalidN) else Inc(Unexpected);
            WriteLn(InvalidRows, ScenarioId, #9, BowlId, #9, InvalidIndex, #9,
              BigToDecimal(InvalidNs[InvalidIndex]), #9, ProductionException, #9, LegacyException);
          end;
        end;
        Inc(ScenarioCount);
      end;
      CaseId := 0;
      for FirstIndex := 1 to 2 do
        for StepIndex := 1 to 2 do
        begin
          Inc(CaseId);
          if FirstIndex = 1 then EdgeFirst := BigOne else EdgeFirst := BigClone(M);
          if StepIndex = 1 then EdgeStep := 1 else EdgeStep := -1;
          EdgeStream.First := BigClone(EdgeFirst);
          EdgeStream.DirectionStep := EdgeStep;
          LegacyEdgeStream.First := BigClone(EdgeFirst);
          LegacyEdgeStream.DirectionStep := EdgeStep;
          ProductionRank := PastafariCalendar.ChooseRankWide(EdgeStream, WideNs[1]);
          LegacyRank := NormativeOracle.ChooseRankWide(LegacyEdgeStream, WideNs[1]);
          if BigCompare(ProductionRank, LegacyRank) = 0 then Inc(EdgeCount) else Inc(Unexpected);
          WriteLn(EdgeRows, CaseId, #9, BigToDecimal(EdgeFirst), #9, EdgeStep, #9,
            BigToDecimal(WideNs[1]), #9, BigToDecimal(ProductionRank), #9, BigToDecimal(LegacyRank));
        end;
      for CaseId := 1 to 4 do
      begin
        case CaseId of
          1: begin BadStream.First := BigZero; BadStream.DirectionStep := 1; end;
          2: begin BadStream.First := BigAddInt64(M, 1); BadStream.DirectionStep := 1; end;
          3: begin BadStream.First := BigOne; BadStream.DirectionStep := 0; end;
          4: begin BadStream.First := BigOne; BadStream.DirectionStep := 2; end;
        end;
        ProductionRaised := False;
        try
          ProductionRank := PastafariCalendar.ChooseRankWide(BadStream, WideNs[1]);
        except
          on E: ERangeError do ProductionRaised := True;
        end;
        if ProductionRaised then Inc(InvalidStream) else Inc(Unexpected);
        if ProductionRaised then ProductionException := 'ERangeError' else ProductionException := 'NO_EXCEPTION';
        WriteLn(InvalidStreamRows, CaseId, #9, BigToDecimal(BadStream.First), #9,
          BadStream.DirectionStep, #9, ProductionException);
      end;
    finally
      CloseFile(NativeRows);
      CloseFile(InvalidRows);
      CloseFile(InvalidStreamRows);
      CloseFile(EdgeRows);
    end;
    if (ScenarioCount <> 12) or (StreamCount <> 72) or (WideQueries <> 360) or
       (LegacySafe <> 288) or (HighOnly <> 72) or (InvalidN <> 216) or
       (InvalidStream <> 4) or (EdgeCount <> 4) then
      Inc(Unexpected);
    WriteLn('scenarios=', ScenarioCount, ' streams=', StreamCount, '/72',
      ' wide_queries=', WideQueries, '/360', ' legacy_safe=', LegacySafe, '/288',
      ' high_oracle_only=', HighOnly, '/72', ' invalid_n=', InvalidN, '/216',
      ' invalid_stream=', InvalidStream, '/4', ' edge=', EdgeCount, '/4',
      ' unexpected=', Unexpected);
    if Unexpected <> 0 then Halt(1);
  finally
    Fields.Free;
    InputLines.Free;
  end;
end;

begin
  if (ParamCount = 6) and (ParamStr(1) = 'normal') then
    NormalMode(ParamStr(2), ParamStr(3), ParamStr(4), ParamStr(5), ParamStr(6))
  else
  begin
    WriteLn(StdErr, 'usage: stage29_wide_selection_probe normal INPUT_TSV NATIVE_TSV INVALID_TSV INVALID_STREAM_TSV EDGE_TSV');
    Halt(2);
  end;
end.

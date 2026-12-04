program stage22_order_at46_latch_probe;

{$IFDEF FPC}
{$MODE OBJFPC}{$H+}
{$CODEPAGE UTF8}
{$ENDIF}

uses
  Classes, SysUtils, BigInt, PastafariCalendar, NormativeOracle;

type
  TNativeRowFile = TextFile;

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

function LegacyOrderText(const A: TBowlOrder): string;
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

procedure WriteNativeRow(var F: TNativeRowFile; ScenarioId, BowlId: Integer;
  const ProductionOrder: TPastafariBowlOrder;
  const LegacyOrder: TBowlOrder;
  ProductionNext, LegacyNext: Integer;
  const PreStirValue, FinalBowlValue: TBigInt);
begin
  WriteLn(F,
    ScenarioId, #9, BowlId, #9,
    ProductionOrderText(ProductionOrder), #9,
    LegacyOrderText(LegacyOrder), #9,
    ProductionNext, #9, LegacyNext, #9,
    BigToDecimal(PreStirValue), #9,
    BigToDecimal(FinalBowlValue));
end;

var
  InputLines, Fields: TStringList;
  Native: TNativeRowFile;
  InputPath, OutputPath: string;
  LineIndex, ScenarioId, ScenarioCount: Integer;
  BowlId, Kind, I, ProductionLatchMatches, LegacyLatchMatches: Integer;
  ProductionNextChecks, LegacyNextChecks, PostStirFinalChecks, Unexpected: Integer;
  CalculationDay, TargetDay: TBigInt;
  Counts: TWorkCounts;
  Stones: TStoneTable;
  Hidden: THiddenDrops;
  Visible: TVisibleDrops;
  Initial: TBowls;
  ProdVisible: TCompletedVisibleHistory;
  ProdStones: TStoneSnapshotTable;
  ProductionBowls: TPastafariBowls;
  NormativePostStir: TBowls;
  ProductionOrder: TPastafariBowlOrder;
  ProductionStates: TPastafariBowlStateTrace;
  LegacySauce: TSauceResult;
  NormativeOrder: TBowlOrder;
  ProductionNext, LegacyNext: Integer;
begin
  if ParamCount <> 2 then
  begin
    WriteLn(StdErr, 'usage: stage22_order_at46_latch_probe INPUT_TSV OUTPUT_TSV');
    Halt(2);
  end;
  InputPath := ParamStr(1);
  OutputPath := ParamStr(2);
  InputLines := TStringList.Create;
  Fields := TStringList.Create;
  try
    InputLines.LoadFromFile(InputPath);
    if InputLines.Count <> 13 then
      raise Exception.CreateFmt('Expected header plus 12 scenarios, got %d lines.', [InputLines.Count]);
    Fields.Delimiter := #9;
    Fields.StrictDelimiter := True;
    Fields.QuoteChar := #0;

    AssignFile(Native, OutputPath);
    Rewrite(Native);
    try
      WriteLn(Native,
        'scenario_id', #9, 'bowl_id', #9, 'latched_order', #9, 'legacy_order', #9,
        'production_next', #9, 'legacy_next', #9, 'pre_stir_value', #9, 'final_bowl_value');

      ScenarioCount := 0;
      ProductionLatchMatches := 0;
      LegacyLatchMatches := 0;
      ProductionNextChecks := 0;
      LegacyNextChecks := 0;
      PostStirFinalChecks := 0;
      Unexpected := 0;

      for LineIndex := 1 to InputLines.Count - 1 do
      begin
        Fields.DelimitedText := InputLines[LineIndex];
        if Fields.Count < 5 then
          raise Exception.CreateFmt('Malformed input row %d: %d fields.', [LineIndex + 1, Fields.Count]);
        ScenarioId := StrToInt(Fields[0]);
        CalculationDay := BigFromDecimal(Fields[3]);
        TargetDay := BigFromDecimal(Fields[4]);

        Counts := NormativeOracle.WorkCounts(CalculationDay, TargetDay);
        Stones := NormativeOracle.BuildStones;
        Hidden := NormativeOracle.BuildHiddenDrops(Counts, Stones);
        Visible := NormativeOracle.BuildVisibleDrops(Counts, Stones, Hidden);
        Initial := NormativeOracle.InitialBowls(Counts);

        for I := 1 to 46 do
        begin
          ProdVisible[I] := BigClone(Visible[I]);
          for Kind := 1 to 5 do
            ProdStones[I][Kind] := BigClone(Stones[I][Kind]);
        end;
        for BowlId := 1 to 6 do
          ProductionBowls[BowlId] := BigClone(Initial[BowlId]);

        PastafariCalendar.ApplyVisibleDropsToBowls(
          ProductionBowls, ProdVisible, ProdStones, ProductionOrder, ProductionStates);
        LegacySauce := NormativeOracle.Sauce(CalculationDay, TargetDay);
        NormativeOrder := NormativeOracle.BowlOrderFromDrop(Visible[46]);

        if OrdersEqual(ProductionOrder, NormativeOrder) then
          Inc(ProductionLatchMatches)
        else
          Inc(Unexpected);
        if OrdersEqual(LegacySauce.OrderAtDrop46, NormativeOrder) then
          Inc(LegacyLatchMatches)
        else
          Inc(Unexpected);
        if not OrdersEqual(ProductionOrder, LegacySauce.OrderAtDrop46) then
          Inc(Unexpected);

        for BowlId := 1 to 6 do
          NormativePostStir[BowlId] := BigClone(ProductionBowls[BowlId]);
        NormativeOracle.PostStir12(NormativePostStir);
        for BowlId := 1 to 6 do
        begin
          if BigCompare(ProductionStates[46][BowlId], ProductionBowls[BowlId]) <> 0 then
            Inc(Unexpected);
          if BigCompare(NormativePostStir[BowlId], LegacySauce.Bowls[BowlId]) = 0 then
            Inc(PostStirFinalChecks)
          else
            Inc(Unexpected);

          ProductionNext := PastafariCalendar.NextBowlInDrop46Order(ProductionOrder, BowlId);
          LegacyNext := NormativeOracle.NextBowlInDrop46Order(LegacySauce, BowlId);
          if ProductionNext = LegacyNext then
          begin
            Inc(ProductionNextChecks);
            Inc(LegacyNextChecks);
          end
          else
            Inc(Unexpected);

          WriteNativeRow(Native, ScenarioId, BowlId, ProductionOrder,
            LegacySauce.OrderAtDrop46, ProductionNext, LegacyNext,
            ProductionBowls[BowlId], LegacySauce.Bowls[BowlId]);
        end;
        Inc(ScenarioCount);
      end;
    finally
      CloseFile(Native);
    end;

    if (ScenarioCount <> 12) or (ProductionLatchMatches <> 12) or
       (LegacyLatchMatches <> 12) or (ProductionNextChecks <> 72) or
       (LegacyNextChecks <> 72) or (PostStirFinalChecks <> 72) then
      Inc(Unexpected);

    WriteLn('scenarios=', ScenarioCount,
      ' bowls=72 production_latch=', ProductionLatchMatches, '/12',
      ' live_legacy_latch=', LegacyLatchMatches, '/12',
      ' production_next=', ProductionNextChecks, '/72',
      ' legacy_next=', LegacyNextChecks, '/72',
      ' poststir_final=', PostStirFinalChecks, '/72',
      ' unexpected=', Unexpected);
    if Unexpected <> 0 then Halt(1);
  finally
    Fields.Free;
    InputLines.Free;
  end;
end.

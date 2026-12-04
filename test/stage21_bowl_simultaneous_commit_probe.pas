program stage21_bowl_simultaneous_commit_probe;

{$mode objfpc}{$H+}

uses
  SysUtils, BigInt, PastafariCalendar, NormativeOracle, Stage20BowlCommitAdapters;

const
  CALC_OFFSETS: array[1..12] of string = (
    '0', '0', '1', '0', '-1', '-3', '7', '123456789',
    '-1000000000000000000', '1000000000000000000',
    '9223372036854775807', '-9223372036854775807'
  );
  TARGET_OFFSETS: array[1..12] of string = (
    '0', '1', '0', '-1', '0', '7', '-3', '-987654321',
    '1000000000000000000', '-1000000000000000000',
    '9223372036854775806', '-9223372036854775806'
  );

var
  NativeRows, NativeInputs, NativeCanonical: TextFile;
  Scenario, I, BowlId, Kind, RedCount, MatchCount, Unexpected: Integer;
  Counts: TWorkCounts;
  Stones: TStoneTable;
  Hidden: THiddenDrops;
  Visible: TVisibleDrops;
  Initial, NormativeFinal, SnapshotFinal, SequentialFinal: TBowls;
  ProdVisible: TCompletedVisibleHistory;
  ProdStones: TStoneSnapshotTable;
  ProdInitial, ProductionFinal: TPastafariBowls;
  ProductionOrderAtDrop46: TPastafariBowlOrder;
  ProductionOrders: TStage20OrderTrace;
  ProductionStates: TPastafariBowlStateTrace;
  NormativeOrderAtDrop46: TBowlOrder;
  NormativeOrder: TBowlOrder;
  SnapshotOrders, SequentialOrders: TStage20OrderTrace;
  SnapshotStates, SequentialStates: TStage20BowlStateTrace;
  CalculationDay, TargetDay: TBigInt;
  InputLine, OrderString, Classification: string;
  NextId: Integer;
  SnapshotValue, SequentialValue: TBigInt;

procedure AppendField(var Line: string; const Value: string);
begin
  if Line <> '' then Line := Line + #9;
  Line := Line + Value;
end;

function OrderText(const Order: TPastafariBowlOrder): string;
var P: Integer;
begin
  Result := '';
  for P := 1 to 6 do Result := Result + IntToStr(Order[P]);
end;

function OrdersEqual(const A: TPastafariBowlOrder; const B: TBowlOrder): Boolean;
var P: Integer;
begin
  Result := True;
  for P := 1 to 6 do
    if A[P] <> B[P] then Exit(False);
end;

function ProductionOrdersEqual(const A, B: TPastafariBowlOrder): Boolean;
var P: Integer;
begin
  Result := True;
  for P := 1 to 6 do
    if A[P] <> B[P] then Exit(False);
end;

function ProductionNextByPosition(const Order: TPastafariBowlOrder; BowlId: Integer): Integer;
var P: Integer;
begin
  for P := 1 to 6 do
    if Order[P] = BowlId then
      Exit(Order[(P mod 6) + 1]);
  raise Exception.Create('Bowl identifier absent from production order.');
end;

begin
  if ParamCount <> 3 then Halt(2);
  AssignFile(NativeInputs, ParamStr(1)); Rewrite(NativeInputs);
  AssignFile(NativeRows, ParamStr(2)); Rewrite(NativeRows);
  AssignFile(NativeCanonical, ParamStr(3)); Rewrite(NativeCanonical);

  InputLine := '';
  AppendField(InputLine, 'scenario_id');
  AppendField(InputLine, 'calc_offset');
  AppendField(InputLine, 'target_offset');
  AppendField(InputLine, 'calc_day');
  AppendField(InputLine, 'target_day');
  AppendField(InputLine, 'action');
  AppendField(InputLine, 'target');
  AppendField(InputLine, 'distance');
  AppendField(InputLine, 'connection');
  AppendField(InputLine, 'direction');
  for BowlId := 1 to 6 do AppendField(InputLine, 'initial_bowl_' + IntToStr(BowlId));
  for I := 1 to 46 do AppendField(InputLine, 'visible_drop_' + IntToStr(I));
  WriteLn(NativeInputs, InputLine);

  WriteLn(NativeRows,
    'scenario_id'#9'step'#9'drop_value'#9'order'#9'queried_bowl_id'#9 +
    'next_bowl_id'#9'snapshot_value'#9'sequential_value'#9'classification');
  WriteLn(NativeCanonical,
    'scenario_id'#9'bowl_id'#9'normative_snapshot_final'#9 +
    'snapshot_trace_final'#9'seeded_final');

  RedCount := 0;
  MatchCount := 0;
  Unexpected := 0;

  for Scenario := 1 to 12 do
  begin
    CalculationDay := BigAdd(FoundationDay, BigFromDecimal(CALC_OFFSETS[Scenario]));
    TargetDay := BigAdd(FoundationDay, BigFromDecimal(TARGET_OFFSETS[Scenario]));
    Counts := WorkCounts(CalculationDay, TargetDay);
    Stones := BuildStones;
    Hidden := BuildHiddenDrops(Counts, Stones);
    Visible := BuildVisibleDrops(Counts, Stones, Hidden);
    Initial := InitialBowls(Counts);

    for I := 1 to 46 do
    begin
      ProdVisible[I] := BigClone(Visible[I]);
      for Kind := 1 to 5 do
        ProdStones[I][Kind] := BigClone(Stones[I][Kind]);
    end;
    for BowlId := 1 to 6 do
      ProdInitial[BowlId] := BigClone(Initial[BowlId]);

    NormativeFinal := Initial;
    NormativeOracle.ApplyVisibleDropsToBowls(
      NormativeFinal, Visible, Stones, NormativeOrderAtDrop46);

    SnapshotFinal := Initial;
    Stage20ApplySnapshotTrace(SnapshotFinal, Visible, Stones, SnapshotOrders, SnapshotStates);

    SequentialFinal := Initial;
    Stage20ApplySequentialSeed(SequentialFinal, Visible, Stones, SequentialOrders, SequentialStates);

    ProductionFinal := ProdInitial;
    PastafariCalendar.ApplyVisibleDropsToBowls(
      ProductionFinal, ProdVisible, ProdStones, ProductionOrderAtDrop46, ProductionStates);

    InputLine := '';
    AppendField(InputLine, IntToStr(Scenario));
    AppendField(InputLine, CALC_OFFSETS[Scenario]);
    AppendField(InputLine, TARGET_OFFSETS[Scenario]);
    AppendField(InputLine, BigToDecimal(CalculationDay));
    AppendField(InputLine, BigToDecimal(TargetDay));
    AppendField(InputLine, BigToDecimal(Counts.Action));
    AppendField(InputLine, BigToDecimal(Counts.Target));
    AppendField(InputLine, BigToDecimal(Counts.Distance));
    AppendField(InputLine, BigToDecimal(Counts.Connection));
    AppendField(InputLine, BigToDecimal(Counts.Direction));
    for BowlId := 1 to 6 do AppendField(InputLine, BigToDecimal(Initial[BowlId]));
    for I := 1 to 46 do AppendField(InputLine, BigToDecimal(Visible[I]));
    WriteLn(NativeInputs, InputLine);

    for I := 1 to 46 do
    begin
      NormativeOrder := NormativeOracle.BowlOrderFromDrop(Visible[I]);
      ProductionOrders[I] := PastafariCalendar.BowlOrderForDropValue(ProdVisible[I]);
      if not OrdersEqual(ProductionOrders[I], NormativeOrder) then Inc(Unexpected);
      if not ProductionOrdersEqual(ProductionOrders[I], SnapshotOrders[I]) then Inc(Unexpected);
      if not OrdersEqual(SnapshotOrders[I], NormativeOrder) then Inc(Unexpected);
      if not OrdersEqual(SequentialOrders[I], NormativeOrder) then Inc(Unexpected);
      if OrderText(ProductionOrders[I]) <> OrderText(SequentialOrders[I]) then Inc(Unexpected);

      OrderString := OrderText(ProductionOrders[I]);
      for BowlId := 1 to 6 do
      begin
        NextId := PastafariCalendar.NextBowlInDrop46Order(ProductionOrders[I], BowlId);
        if NextId <> ProductionNextByPosition(ProductionOrders[I], BowlId) then
          Inc(Unexpected);
        SnapshotValue := ProductionStates[I][BowlId];
        SequentialValue := SequentialStates[I][BowlId];
        if BigCompare(SnapshotValue, SnapshotStates[I][BowlId]) <> 0 then
          Inc(Unexpected);
        if BigCompare(SnapshotValue, SequentialValue) = 0 then
        begin
          Classification := 'SEEDED_MATCH';
          Inc(MatchCount);
        end
        else
        begin
          Classification := 'SEEDED_RED';
          Inc(RedCount);
        end;
        WriteLn(NativeRows,
          Scenario, #9, I, #9, BigToDecimal(Visible[I]), #9, OrderString, #9,
          BowlId, #9, NextId, #9, BigToDecimal(SnapshotValue), #9,
          BigToDecimal(SequentialValue), #9, Classification);
      end;
    end;

    if not OrdersEqual(ProductionOrderAtDrop46, NormativeOrderAtDrop46) then
      Inc(Unexpected);
    if not ProductionOrdersEqual(ProductionOrders[46], SnapshotOrders[46]) then
      Inc(Unexpected);
    for BowlId := 1 to 6 do
    begin
      if BigCompare(NormativeFinal[BowlId], SnapshotFinal[BowlId]) <> 0 then
        Inc(Unexpected);
      if BigCompare(NormativeFinal[BowlId], ProductionFinal[BowlId]) <> 0 then
        Inc(Unexpected);
      if BigCompare(ProductionFinal[BowlId], ProductionStates[46][BowlId]) <> 0 then
        Inc(Unexpected);
      if BigCompare(SnapshotFinal[BowlId], SnapshotStates[46][BowlId]) <> 0 then
        Inc(Unexpected);
      if BigCompare(SequentialFinal[BowlId], SequentialStates[46][BowlId]) <> 0 then
        Inc(Unexpected);
      WriteLn(NativeCanonical,
        Scenario, #9, BowlId, #9, BigToDecimal(NormativeFinal[BowlId]), #9,
        BigToDecimal(ProductionFinal[BowlId]), #9, BigToDecimal(SequentialFinal[BowlId]));
    end;
  end;

  CloseFile(NativeInputs);
  CloseFile(NativeRows);
  CloseFile(NativeCanonical);

  WriteLn('scenarios=12 events=552 cells=3312 production_snapshot_cells=3312 stage19_next_checks=3312 production_internal_next_calls=3312 ',
    'seeded_red=', RedCount, ' seeded_match=', MatchCount,
    ' canonical_final=72/72 unexpected=', Unexpected);
  if (RedCount = 3300) and (MatchCount = 12) and (Unexpected = 0) then
  begin
    Flush(Output);
    Halt(0);
  end;
  Halt(2);
end.

unit PastafariCalendar;

{$IFDEF FPC}
{$MODE OBJFPC}{$H+}
{$CODEPAGE UTF8}
{$ENDIF}

interface

uses
  BigInt, MonsterBootstrap, Stage02WorkCounts;

type
  TStoneSnapshot = array[1..5] of TBigInt;
  TStoneSnapshotTable = array[1..46] of TStoneSnapshot;

  THiddenDropTrace = array[1..7, 0..7] of TBigInt;
  THiddenDropHistory = array[-6..0] of TBigInt;
  TCompletedVisibleHistory = array[1..46] of TBigInt;
  TPastafariBowlOrder = array[1..6] of Integer;
  TPastafariBowls = array[1..6] of TBigInt;
  TPastafariBowlStateTrace = array[1..46] of TPastafariBowls;
  TPastafariPostStirTrace = array[1..12] of TPastafariBowls;

  TPastafariSauceState = record
    Bowls: TPastafariBowls;
    OrderAtDrop46: TPastafariBowlOrder;
  end;

  TPastafariAnswerStream = record
    First: TBigInt;
    DirectionStep: Integer;
  end;

  TBootstrapResult = record
    ContextCompleted: Boolean;
    SourceCatalogVersion: string;
  end;

function BootstrapProbe(const CalculationDay, TargetDay: TBigInt): TBootstrapResult;
function WorkCountsForContext(Context: TMonsterContext): TWorkCounts;

{ Stage09: all cells read the immutable preceding row. }
function StoneSnapshot: TStoneSnapshotTable;

{ Stage11: ordem cronologica normativa; k=1 corresponde a 0. }
function HiddenDropHistory(const CalculationDay, TargetDay: TBigInt;
  out Trace: THiddenDropTrace): THiddenDropHistory;

{ Stage13: prior reader; p=0 is H1 at index 0. }
function PriorHistoryRead(const Hidden: THiddenDropHistory;
  const Visible: TCompletedVisibleHistory; I, Back: Integer): TBigInt;

{ Stage15/PATCH07: passo lógico 1..11, índice de tabela 0..10. }
function VisibleGrindStep(const X, Previous1, Previous3, Previous7: TBigInt;
  const Stones: TStoneSnapshot; Step: Integer): TBigInt;
function BowlOrderForOrdinal(OneBasedOrdinal: Integer): TPastafariBowlOrder;
function BowlOrderForDropValue(const DropValue: TBigInt): TPastafariBowlOrder;
function NextBowlInDrop46Order(const Order: TPastafariBowlOrder; QueriedBowlId: Integer): Integer;
procedure ApplyVisibleDropsToBowls(
  var Bowls: TPastafariBowls;
  const Visible: TCompletedVisibleHistory;
  const Stones: TStoneSnapshotTable;
  out OrderAtDrop46: TPastafariBowlOrder;
  out States: TPastafariBowlStateTrace);
procedure ApplyPostStir12(var Sauce: TPastafariSauceState;
  out States: TPastafariPostStirTrace);
function NextBowlInSauceState(const Sauce: TPastafariSauceState;
  QueriedBowlId: Integer): Integer;
function AskBowlInSauceState(const Sauce: TPastafariSauceState;
  QueriedBowlId, Seal: Integer): TPastafariAnswerStream;
function ChooseRankShort(const Stream: TPastafariAnswerStream;
  const N: TBigInt): TBigInt;
function ChooseRankWide(const Stream: TPastafariAnswerStream;
  const N: TBigInt): TBigInt;

implementation

uses
  SourceLanguageCatalog, SysUtils;

const
  BOWL_STIR_STONE_BY_POSITION: array[1..6] of Integer = (1, 2, 3, 4, 5, 1);

function BootstrapProbe(const CalculationDay, TargetDay: TBigInt): TBootstrapResult;
var
  Context: TMonsterContext;
  Manager: TMonsterManager;
begin
  Context := TMonsterContext.Create(CalculationDay, TargetDay);
  Manager := TMonsterManager.Create;
  try
    Manager.ExecuteBootstrap(Context);
    Result.ContextCompleted := Context.Status = msCompleted;
    Result.SourceCatalogVersion := SOURCE_LANGUAGE_CATALOG_VERSION;
  finally
    Manager.Free;
    Context.Free;
  end;
end;

function WorkCountsForContext(Context: TMonsterContext): TWorkCounts;
begin
  if Context = nil then
    raise Exception.Create('Contexto de invocação ausente.');
  Result := ComputeWorkCounts(Context.CalculationDay, Context.TargetDay);
end;


function StoneSnapshot: TStoneSnapshotTable;
const
  Seeds: array[1..5] of Integer = (17, 29, 43, 71, 101);
  Coefficients: array[1..5] of Integer = (3, 5, 7, 11, 13);
var
  Row, Kind, Neighbour: Integer;
  Extra, Raw: TBigInt;
begin
  for Kind := 1 to 5 do
    Result[1][Kind] := BigFromInt64(Seeds[Kind]);
  for Row := 2 to 46 do
    for Kind := 1 to 5 do
    begin
      Neighbour := (Kind mod 5) + 1;
      if Kind = 1 then
        Extra := BigFromInt64(Row)
      else
        Extra := Result[Row - 1][Kind - 1];
      Raw := BigAdd(BigAdd(BigSquare(Result[Row - 1][Kind]),
        BigMultiplyInt64(Result[Row - 1][Neighbour], Coefficients[Kind])), Extra);
      Result[Row][Kind] := BigSave(Raw);
    end;
end;

function HiddenDropHistory(const CalculationDay, TargetDay: TBigInt;
  out Trace: THiddenDropTrace): THiddenDropHistory;
var
  Counts: TWorkCounts;
  Stones: TStoneSnapshotTable;
  X, Raw: TBigInt;
  K, R, J: Integer;
begin
  Counts := ComputeWorkCounts(CalculationDay, TargetDay);
  Stones := StoneSnapshot;
  for K := 1 to 7 do
  begin
    Raw := BigClone(Counts.Action);
    Raw := BigAdd(Raw, BigMultiplyInt64(Counts.Target, 2*K+1));
    Raw := BigAdd(Raw, BigMultiplyInt64(Counts.Distance, 3*K+1));
    Raw := BigAdd(Raw, BigMultiplyInt64(Counts.Connection, 4*K+2));
    Raw := BigAddInt64(Raw, (4*K+4)*Counts.Direction);
    for J := 1 to 5 do
      Raw := BigAdd(Raw, Stones[K][J]);
    X := BigSave(Raw);
    Trace[K][0] := X;
    for R := 1 to 7 do
    begin
      Raw := BigAdd(BigSquare(X), BigMultiplyInt64(X, 3));
      Raw := BigAdd(Raw, Stones[K][((R-1) mod 5)+1]);
      X := BigSave(BigAddInt64(Raw, R));
      Trace[K][R] := X;
    end;
    { Stage11: guarda k=1 em 0 e k=7 em -6. }
    Result[1-K] := X;
  end;
end;

function PriorHistoryRead(const Hidden: THiddenDropHistory;
  const Visible: TCompletedVisibleHistory; I, Back: Integer): TBigInt;
var
  P: Integer;
begin
  if (I < 1) or (I > 46) or not (Back in [1, 3, 7]) then
    raise ERangeError.Create('Coordenada de histórico inválida.');
  P := I - Back;
  { Stage13: p=0 is H1 at index 0; negative positions map H2..H7. }
  if P <= 0 then Result := BigClone(Hidden[P])
  else Result := BigClone(Visible[P]);
end;

function VisibleGrindStep(const X, Previous1, Previous3, Previous7: TBigInt;
  const Stones: TStoneSnapshot; Step: Integer): TBigInt;
const
  A: array[0..10] of Integer = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37);
  B: array[0..10] of Integer = (5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41);
  C: array[0..10] of Integer = (7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43);
  D: array[0..10] of Integer = (11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47);
  StoneKind: array[0..10] of Integer = (1, 2, 3, 4, 5, 1, 2, 3, 4, 5, 1);
var
  RowIndex: Integer;
  Raw: TBigInt;
begin
  if (Step < 1) or (Step > 11) then
    raise ERangeError.Create('Passo lógico de moagem fora do intervalo.');
  RowIndex := Step - 1;
  Raw := BigSquare(X);
  Raw := BigAdd(Raw, BigMultiplyInt64(X, A[RowIndex]));
  Raw := BigAdd(Raw, BigMultiplyInt64(Previous1, B[RowIndex]));
  Raw := BigAdd(Raw, BigMultiplyInt64(Previous3, C[RowIndex]));
  Raw := BigAdd(Raw, BigMultiplyInt64(Previous7, D[RowIndex]));
  Raw := BigAdd(Raw, Stones[StoneKind[RowIndex]]);
  Result := BigSave(Raw);
end;


function BowlOrderForOrdinal(OneBasedOrdinal: Integer): TPastafariBowlOrder;
const
  FactorialBlock: array[1..6] of Integer = (120, 24, 6, 2, 1, 1);
var
  Available: array[1..6] of Integer;
  Rank0, Remaining, Choice, I, J: Integer;
begin
  if (OneBasedOrdinal < 1) or (OneBasedOrdinal > 720) then
    raise ERangeError.Create('Ordinal de permutação fora do intervalo 1..720.');
  for I := 1 to 6 do
    Available[I] := I;
  Rank0 := OneBasedOrdinal - 1;
  Remaining := 6;
  for I := 1 to 6 do
  begin
    Choice := Rank0 div FactorialBlock[I];
    Rank0 := Rank0 mod FactorialBlock[I];
    if (Choice < 0) or (Choice >= Remaining) then
      raise Exception.Create('Falha interna na seleção fatorádica.');
    Result[I] := Available[Choice + 1];
    for J := Choice + 1 to Remaining - 1 do
      Available[J] := Available[J + 1];
    Dec(Remaining);
  end;
end;

function BowlOrderForDropValue(const DropValue: TBigInt): TPastafariBowlOrder;
var
  Remainder: TBigInt;
  OneBasedOrdinal: Integer;
begin
  { BigRegularModPositive is the nonnegative remainder for signed inputs. }
  Remainder := BigRegularModPositive(
    BigSubtractInt64(DropValue, 1), BigFromInt64(720));
  OneBasedOrdinal := Integer(BigToInt64Exact(Remainder)) + 1;
  Result := BowlOrderForOrdinal(OneBasedOrdinal);
end;



function NextBowlInDrop46Order(const Order: TPastafariBowlOrder; QueriedBowlId: Integer): Integer;
var
  Position, NextPosition: Integer;
begin
  if (QueriedBowlId < 1) or (QueriedBowlId > 6) then
    raise ERangeError.Create('Identificador de taça fora do intervalo 1..6.');
  for Position := 1 to 6 do
    if Order[Position] = QueriedBowlId then
    begin
      NextPosition := (Position mod 6) + 1;
      Exit(Order[NextPosition]);
    end;
  raise Exception.Create('Identificador de taça não encontrado na ordem.');
end;



function NextBowlInSauceState(const Sauce: TPastafariSauceState;
  QueriedBowlId: Integer): Integer;
begin
  Result := NextBowlInDrop46Order(Sauce.OrderAtDrop46, QueriedBowlId);
end;

function AskBowlInSauceState(const Sauce: TPastafariSauceState;
  QueriedBowlId, Seal: Integer): TPastafariAnswerStream;
var
  NextId: Integer;
  X, DirectionNumber, R2: TBigInt;
begin
  NextId := NextBowlInSauceState(Sauce, QueriedBowlId);
  X := BigAddInt64(Sauce.Bowls[QueriedBowlId], Seal + 181);
  X := BigSquare(X);
  X := BigAdd(X, BigMultiplyInt64(Sauce.Bowls[NextId], 179));
  X := BigAddInt64(X, Seal);
  Result.First := BigSave(X);

  DirectionNumber := BigAddInt64(Result.First, Seal + 1 + 193);
  DirectionNumber := BigSquare(DirectionNumber);
  DirectionNumber := BigAdd(DirectionNumber, BigMultiplyInt64(Result.First, 193));
  DirectionNumber := BigAdd(DirectionNumber, BigMultiplyInt64(Sauce.Bowls[6], 197));
  DirectionNumber := BigSave(DirectionNumber);
  R2 := BigRegularModPositive(DirectionNumber, BigFromInt64(2));
  if BigToInt64Exact(R2) = 1 then
    Result.DirectionStep := 1
  else
    Result.DirectionStep := -1;
end;

function ChooseRankShort(const Stream: TPastafariAnswerStream;
  const N: TBigInt): TBigInt;
var
  M, Q, Limit: TBigInt;
begin
  M := BigFromDecimal('170141183460469231731687303715884105727');
  if (BigCompare(N, BigZero) <= 0) or (BigCompare(N, M) > 0) then
    raise ERangeError.Create('N must be in 1..M.');
  if (Stream.DirectionStep <> -1) and (Stream.DirectionStep <> 1) then
    raise ERangeError.Create('DirectionStep must be -1 or +1.');
  if (BigCompare(Stream.First, BigOne) < 0) or (BigCompare(Stream.First, M) > 0) then
    raise ERangeError.Create('First must be in 1..M.');

  Q := BigFloorDivPositive(M, N);
  Limit := BigMultiply(Q, N);
  if BigCompare(Stream.First, Limit) > 0 then
  begin
    if Stream.DirectionStep = 1 then
      Exit(BigOne);
    Exit(BigClone(N));
  end;
  Result := BigAddInt64(
    BigRegularModPositive(BigSubtractInt64(Stream.First, 1), N), 1);
end;

{ Stage29/PATCH14: O(Places) base-M selection; never iterate over rejected ranks. }
{ Closed form: rejection count never controls runtime; only Places does. }
function ChooseRankWide(const Stream: TPastafariAnswerStream;
  const N: TBigInt): TBigInt;
var
  M, Space, Wide, Weight, Offset, DigitValue, Digit, Q, Limit: TBigInt;
  Places, J: Integer;
begin
  M := BigFromDecimal('170141183460469231731687303715884105727');
  if BigCompare(N, M) <= 0 then
    raise ERangeError.Create('N must be greater than M for wide selection.');
  if (Stream.DirectionStep <> -1) and (Stream.DirectionStep <> 1) then
    raise ERangeError.Create('DirectionStep must be -1 or +1.');
  if (BigCompare(Stream.First, BigOne) < 0) or (BigCompare(Stream.First, M) > 0) then
    raise ERangeError.Create('First must be in 1..M.');

  Places := 1;
  Space := BigClone(M);
  while BigCompare(Space, N) < 0 do
  begin
    if Places = High(Integer) then
      raise ERangeError.Create('N requires too many base-M places.');
    Inc(Places);
    Space := BigMultiply(Space, M);
  end;

  Wide := BigOne;
  Weight := BigOne;
  for J := 0 to Places - 1 do
  begin
    Offset := BigMultiplyInt64(BigFromInt64(J), Stream.DirectionStep);
    DigitValue := BigAdd(BigSubtractInt64(Stream.First, 1), Offset);
    Digit := BigRegularModPositive(DigitValue, M);
    Wide := BigAdd(Wide, BigMultiply(Digit, Weight));
    Weight := BigMultiply(Weight, M);
  end;

  Q := BigFloorDivPositive(Space, N);
  Limit := BigMultiply(Q, N);
  { If rejected, +1 wraps to 1; -1 descends to Limit. }
  if BigCompare(Wide, Limit) > 0 then
  begin
    if Stream.DirectionStep = 1 then
      Exit(BigOne);
    Exit(BigClone(N));
  end;
  Result := BigAddInt64(
    BigRegularModPositive(BigSubtractInt64(Wide, 1), N), 1);
end;


function Wrap1(Position, Size: Integer): Integer;
begin
  Result := ((Position - 1) mod Size + Size) mod Size + 1;
end;

procedure ApplyPostStir12(var Sauce: TPastafariSauceState;
  out States: TPastafariPostStirTrace);
var
  Stir, Position, BowlId, PreviousId, NextId: Integer;
  Snapshot, Updated: TPastafariBowls;
  SavedBowlSum, S, CrossTerm, X: TBigInt;
  Order: TPastafariBowlOrder;
begin
  for Stir := 1 to 12 do
  begin
    { Every position in a stir reads the same immutable six-bowl snapshot. }
    Snapshot := Sauce.Bowls;
    SavedBowlSum := BigZero;
    for BowlId := 1 to 6 do
      SavedBowlSum := BigAdd(SavedBowlSum, Snapshot[BowlId]);
    SavedBowlSum := BigSave(BigAddInt64(SavedBowlSum, 149 * Stir));
    Order := BowlOrderForDropValue(SavedBowlSum);
    for Position := 1 to 6 do
    begin
      BowlId := Order[Position];
      PreviousId := Order[Wrap1(Position - 1, 6)];
      NextId := Order[Wrap1(Position + 1, 6)];
      S := BigClone(Snapshot[BowlId]);
      S := BigAdd(S, BigMultiplyInt64(Snapshot[PreviousId], 3));
      S := BigAdd(S, BigMultiplyInt64(Snapshot[NextId], 5));
      S := BigAdd(S, SavedBowlSum);
      S := BigAddInt64(S, Stir + Position * Position);
      CrossTerm := BigMultiply(Snapshot[PreviousId], Snapshot[NextId]);
      X := BigSquare(S);
      X := BigAdd(X, BigMultiplyInt64(CrossTerm, 7));
      Updated[BowlId] := BigSave(X);
    end;
    { Commit all six new bowl values together; the drop-46 order stays latched. }
    Sauce.Bowls := Updated;
    States[Stir] := Sauce.Bowls;
  end;
end;

procedure ApplyVisibleDropsToBowls(
  var Bowls: TPastafariBowls;
  const Visible: TCompletedVisibleHistory;
  const Stones: TStoneSnapshotTable;
  out OrderAtDrop46: TPastafariBowlOrder;
  out States: TPastafariBowlStateTrace);
var
  I, Position, BowlId, PrevId, NextId: Integer;
  Order: TPastafariBowlOrder;
  Old, NextBowls: TPastafariBowls;
  Pour: array[1..6] of TBigInt;
  S, X: TBigInt;
begin
  for I := 1 to 46 do
  begin
    Order := BowlOrderForDropValue(Visible[I]);
    Old := Bowls;

    Pour[1] := BigSave(BigAddInt64(
      BigAdd(BigSquare(Visible[I]), BigMultiply(Stones[I][1], Old[Order[1]])), 3 * I));
    Pour[2] := BigSave(BigAddInt64(
      BigAdd(BigSquare(Visible[I]), BigMultiply(Stones[I][2], Old[Order[2]])), 5 * I));
    Pour[3] := BigSave(BigAddInt64(
      BigAdd(BigSquare(Visible[I]), BigMultiply(Stones[I][3], Old[Order[3]])), 7 * I));
    Pour[4] := BigZero;
    Pour[5] := BigZero;
    Pour[6] := BigZero;

    for Position := 1 to 6 do
    begin
      BowlId := Order[Position];
      PrevId := Order[Wrap1(Position - 1, 6)];
      NextId := NextBowlInDrop46Order(Order, BowlId);

      S := BigClone(Old[BowlId]);
      S := BigAdd(S, BigMultiplyInt64(Old[PrevId], 2));
      S := BigAdd(S, BigMultiplyInt64(Old[NextId], 3));
      S := BigAdd(S, Pour[Position]);
      S := BigAdd(S, Visible[I]);
      S := BigAdd(S, Stones[I][BOWL_STIR_STONE_BY_POSITION[Position]]);
      X := BigSquare(S);
      X := BigAdd(X, BigMultiplyInt64(BigMultiply(Old[PrevId], Old[NextId]), 5));
      X := BigAddInt64(X, I * Position);
      NextBowls[BowlId] := BigSave(X);
    end;

    { Atomic six-bowl commit: every New value above was calculated from Old. }
    Bowls := NextBowls;
    States[I] := Bowls;
    if I = 46 then OrderAtDrop46 := Order;
  end;
end;

end.

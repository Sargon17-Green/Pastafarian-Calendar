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

implementation

uses
  SourceLanguageCatalog, SysUtils;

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


end.

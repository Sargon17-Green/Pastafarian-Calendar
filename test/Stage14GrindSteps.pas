unit Stage14GrindSteps;
{$mode objfpc}{$H+}

interface

uses
  BigInt, NormativeOracle;

function Stage14GrindStepAtRow(const X, Previous1, Previous3, Previous7: TBigInt;
  const Stones: TStone; RowIndex: Integer): TBigInt;
function Stage14NormativeGrindStep(const X, Previous1, Previous3, Previous7: TBigInt;
  const Stones: TStone; Step: Integer): TBigInt;

implementation

uses
  SysUtils;

const
  { Zero-based storage: logical grind step r uses row r-1. }
  GRIND_A: array[0..10] of Integer = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37);
  GRIND_B: array[0..10] of Integer = (5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41);
  GRIND_C: array[0..10] of Integer = (7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43);
  GRIND_D: array[0..10] of Integer = (11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47);
  GRIND_STONE: array[0..10] of Integer = (1, 2, 3, 4, 5, 1, 2, 3, 4, 5, 1);

function Stage14GrindStepAtRow(const X, Previous1, Previous3, Previous7: TBigInt;
  const Stones: TStone; RowIndex: Integer): TBigInt;
var
  Raw: TBigInt;
begin
  if (RowIndex < 0) or (RowIndex > 10) then
    raise ERangeError.Create('Índice de linha de moagem fora do intervalo.');
  Raw := BigSquare(X);
  Raw := BigAdd(Raw, BigMultiplyInt64(X, GRIND_A[RowIndex]));
  Raw := BigAdd(Raw, BigMultiplyInt64(Previous1, GRIND_B[RowIndex]));
  Raw := BigAdd(Raw, BigMultiplyInt64(Previous3, GRIND_C[RowIndex]));
  Raw := BigAdd(Raw, BigMultiplyInt64(Previous7, GRIND_D[RowIndex]));
  Raw := BigAdd(Raw, Stones[GRIND_STONE[RowIndex]]);
  Result := NormativeSave(Raw);
end;

function Stage14NormativeGrindStep(const X, Previous1, Previous3, Previous7: TBigInt;
  const Stones: TStone; Step: Integer): TBigInt;
begin
  if (Step < 1) or (Step > 11) then
    raise ERangeError.Create('Passo lógico de moagem fora do intervalo.');
  Result := Stage14GrindStepAtRow(X, Previous1, Previous3, Previous7, Stones, Step - 1);
end;

end.

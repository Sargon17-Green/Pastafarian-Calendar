unit Stage20BowlCommitAdapters;

{$mode objfpc}{$H+}

interface

uses
  PastafariCalendar, NormativeOracle;

type
  TStage20OrderTrace = array[1..46] of TPastafariBowlOrder;
  TStage20BowlStateTrace = array[1..46] of TBowls;

procedure Stage20ApplySnapshotTrace(
  var Bowls: TBowls;
  const Visible: TVisibleDrops;
  const Stones: TStoneTable;
  out Orders: TStage20OrderTrace;
  out States: TStage20BowlStateTrace);

procedure Stage20ApplySequentialSeed(
  var Bowls: TBowls;
  const Visible: TVisibleDrops;
  const Stones: TStoneTable;
  out Orders: TStage20OrderTrace;
  out States: TStage20BowlStateTrace);

implementation

uses
  BigInt, SysUtils;

const
  STIR_STONE_BY_POSITION: array[1..6] of Integer = (1, 2, 3, 4, 5, 1);

function Wrap1(Position, Size: Integer): Integer;
begin
  Result := ((Position - 1) mod Size + Size) mod Size + 1;
end;

procedure Stage20ApplySnapshotTrace(
  var Bowls: TBowls;
  const Visible: TVisibleDrops;
  const Stones: TStoneTable;
  out Orders: TStage20OrderTrace;
  out States: TStage20BowlStateTrace);
var
  I, Position, BowlId, PrevId, NextId: Integer;
  Order: TPastafariBowlOrder;
  Old, NextBowls: TBowls;
  Pour: array[1..6] of TBigInt;
  S, X: TBigInt;
begin
  for I := 1 to 46 do
  begin
    Order := BowlOrderForDropValue(Visible[I]);
    Orders[I] := Order;
    Old := Bowls;
    Pour[1] := NormativeSave(BigAddInt64(
      BigAdd(BigSquare(Visible[I]), BigMultiply(Stones[I][WHEAT], Old[Order[1]])), 3 * I));
    Pour[2] := NormativeSave(BigAddInt64(
      BigAdd(BigSquare(Visible[I]), BigMultiply(Stones[I][BARLEY], Old[Order[2]])), 5 * I));
    Pour[3] := NormativeSave(BigAddInt64(
      BigAdd(BigSquare(Visible[I]), BigMultiply(Stones[I][SALT], Old[Order[3]])), 7 * I));
    Pour[4] := BigZero;
    Pour[5] := BigZero;
    Pour[6] := BigZero;

    for Position := 1 to 6 do
    begin
      BowlId := Order[Position];
      PrevId := Order[Wrap1(Position - 1, 6)];
      NextId := Order[Wrap1(Position + 1, 6)];
      S := BigClone(Old[BowlId]);
      S := BigAdd(S, BigMultiplyInt64(Old[PrevId], 2));
      S := BigAdd(S, BigMultiplyInt64(Old[NextId], 3));
      S := BigAdd(S, Pour[Position]);
      S := BigAdd(S, Visible[I]);
      S := BigAdd(S, Stones[I][STIR_STONE_BY_POSITION[Position]]);
      X := BigSquare(S);
      X := BigAdd(X, BigMultiplyInt64(BigMultiply(Old[PrevId], Old[NextId]), 5));
      X := BigAddInt64(X, I * Position);
      NextBowls[BowlId] := NormativeSave(X);
    end;

    Bowls := NextBowls;
    States[I] := Bowls;
  end;
end;

procedure Stage20ApplySequentialSeed(
  var Bowls: TBowls;
  const Visible: TVisibleDrops;
  const Stones: TStoneTable;
  out Orders: TStage20OrderTrace;
  out States: TStage20BowlStateTrace);
var
  I, Position, BowlId, PrevId, NextId: Integer;
  Order: TPastafariBowlOrder;
  EventStart: TBowls;
  Pour: array[1..6] of TBigInt;
  S, X: TBigInt;
begin
  for I := 1 to 46 do
  begin
    Order := BowlOrderForDropValue(Visible[I]);
    Orders[I] := Order;
    EventStart := Bowls;
    Pour[1] := NormativeSave(BigAddInt64(
      BigAdd(BigSquare(Visible[I]), BigMultiply(Stones[I][WHEAT], EventStart[Order[1]])), 3 * I));
    Pour[2] := NormativeSave(BigAddInt64(
      BigAdd(BigSquare(Visible[I]), BigMultiply(Stones[I][BARLEY], EventStart[Order[2]])), 5 * I));
    Pour[3] := NormativeSave(BigAddInt64(
      BigAdd(BigSquare(Visible[I]), BigMultiply(Stones[I][SALT], EventStart[Order[3]])), 7 * I));
    Pour[4] := BigZero;
    Pour[5] := BigZero;
    Pour[6] := BigZero;

    for Position := 1 to 6 do
    begin
      BowlId := Order[Position];
      PrevId := Order[Wrap1(Position - 1, 6)];
      NextId := Order[Wrap1(Position + 1, 6)];
      { Seeded mutation: read the current, possibly already updated, bowl state. }
      S := BigClone(Bowls[BowlId]);
      S := BigAdd(S, BigMultiplyInt64(Bowls[PrevId], 2));
      S := BigAdd(S, BigMultiplyInt64(Bowls[NextId], 3));
      S := BigAdd(S, Pour[Position]);
      S := BigAdd(S, Visible[I]);
      S := BigAdd(S, Stones[I][STIR_STONE_BY_POSITION[Position]]);
      X := BigSquare(S);
      X := BigAdd(X, BigMultiplyInt64(BigMultiply(Bowls[PrevId], Bowls[NextId]), 5));
      X := BigAddInt64(X, I * Position);
      { Intentional test-only sequential commit; not production code or a historical-defect claim. }
      Bowls[BowlId] := NormativeSave(X);
    end;

    States[I] := Bowls;
  end;
end;

end.

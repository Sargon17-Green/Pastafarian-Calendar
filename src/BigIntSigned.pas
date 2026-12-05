unit BigIntSigned;

{$IFDEF FPC}
{$MODE OBJFPC}{$H+}
{$ENDIF}

interface

uses
  BigInt;

procedure BigDivModSigned(const A, B: TBigInt; out Q, R: TBigInt);

implementation

uses
  SysUtils;

procedure BigDivModSigned(const A, B: TBigInt; out Q, R: TBigInt);
var
  AbsA, AbsB, QAbs, RAbs: TBigInt;
begin
  if BigIsZero(B) then
    raise EDivByZero.Create('Divisão assinada recebeu divisor zero.');

  AbsA := BigAbs(A);
  AbsB := BigAbs(B);
  BigDivModPositive(AbsA, AbsB, QAbs, RAbs);

  if A.Sign >= 0 then
  begin
    if B.Sign < 0 then
      Q := BigNegate(QAbs)
    else
      Q := BigClone(QAbs);
    R := BigClone(RAbs);
    Exit;
  end;

  if BigIsZero(RAbs) then
  begin
    if B.Sign < 0 then
      Q := BigClone(QAbs)
    else
      Q := BigNegate(QAbs);
    R := BigZero;
    Exit;
  end;

  QAbs := BigAddInt64(QAbs, 1);
  if B.Sign < 0 then
    Q := BigClone(QAbs)
  else
    Q := BigNegate(QAbs);
  R := BigSubtract(AbsB, RAbs);
end;

end.

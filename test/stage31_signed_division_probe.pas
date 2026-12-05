program Stage31SignedDivisionProbe;

{$IFDEF FPC}
{$MODE OBJFPC}{$H+}
{$ENDIF}

uses
  SysUtils, BigInt, BigIntSigned;

const
  Values: array[0..16] of string = (
    '-170141183460469231731687303715884105728',
    '-170141183460469231731687303715884105727',
    '-9223372036854775809',
    '-9223372036854775808',
    '-4294967296',
    '-2',
    '-1',
    '-0',
    '0',
    '1',
    '2',
    '4294967295',
    '4294967296',
    '9223372036854775807',
    '9223372036854775808',
    '170141183460469231731687303715884105727',
    '170141183460469231731687303715884105728'
  );

  Divisors: array[0..7] of string = (
    '-170141183460469231731687303715884105727',
    '-7',
    '-2',
    '-1',
    '1',
    '2',
    '7',
    '170141183460469231731687303715884105727'
  );

  ZeroGateValues: array[0..2] of string = ('-1', '0', '1');

var
  I, J: Integer;
  A, B, Q, R, AbsB, Product, Reconstructed: TBigInt;

begin
  for I := Low(Values) to High(Values) do
    for J := Low(Divisors) to High(Divisors) do
    begin
      A := BigFromDecimal(Values[I]);
      B := BigFromDecimal(Divisors[J]);
      BigDivModSigned(A, B, Q, R);
      AbsB := BigAbs(B);
      Product := BigMultiply(Q, B);
      Reconstructed := BigAdd(Product, R);

      if BigCompare(Reconstructed, A) <> 0 then
        Writeln('DIVSIGNED|', Values[I], '|', Divisors[J], '|FAIL|IDENTITY')
      else if BigCompare(R, BigZero) < 0 then
        Writeln('DIVSIGNED|', Values[I], '|', Divisors[J], '|FAIL|NEGATIVE_REMAINDER')
      else if BigCompare(R, AbsB) >= 0 then
        Writeln('DIVSIGNED|', Values[I], '|', Divisors[J], '|FAIL|REMAINDER_RANGE')
      else
        Writeln('DIVSIGNED|', Values[I], '|', Divisors[J], '|OK|',
          BigToDecimal(Q), '|', BigToDecimal(R));
    end;

  for I := Low(ZeroGateValues) to High(ZeroGateValues) do
  begin
    A := BigFromDecimal(ZeroGateValues[I]);
    B := BigZero;
    try
      BigDivModSigned(A, B, Q, R);
      Writeln('ZERO_GATE|', ZeroGateValues[I], '|0|UNEXPECTED_ACCEPT');
    except
      on E: EDivByZero do
        Writeln('ZERO_GATE|', ZeroGateValues[I], '|0|ERR|EDivByZero');
    end;
  end;
end.

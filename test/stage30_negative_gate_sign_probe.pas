program Stage30NegativeGateSignProbe;
{$IFDEF FPC}
{$MODE OBJFPC}{$H+}
{$ENDIF}
uses SysUtils, BigInt;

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
  Divisors: array[0..3] of string = (
    '1', '2', '7', '170141183460469231731687303715884105727'
  );
  Multipliers: array[0..3] of Int64 = (-2, -1, 1, 2);
  InvalidDecimals: array[0..3] of string = ('', '-', '--1', '+1');
  NonPositiveDivisors: array[0..1] of string = ('0', '-1');

var
  I, J: Integer;
  A, B, Q, R, T: TBigInt;
  U32Value: UInt32;
  I64Value: Int64;

procedure RunNormal;
begin
  for I := Low(Values) to High(Values) do
  begin
    A := BigFromDecimal(Values[I]);
    Writeln('SIGN|', Values[I], '|', A.Sign, '|', BigToDecimal(A));
    Writeln('CMPZERO|', Values[I], '|', BigCompare(A, BigZero));
  end;

  for I := Low(Values) to High(Values) do
    for J := Low(Values) to High(Values) do
      Writeln('CMP|', Values[I], '|', Values[J], '|',
        BigCompare(BigFromDecimal(Values[I]), BigFromDecimal(Values[J])));

  for I := Low(Values) to High(Values) do
    for J := Low(Divisors) to High(Divisors) do
    begin
      A := BigFromDecimal(Values[I]);
      B := BigFromDecimal(Divisors[J]);
      R := BigRegularModPositive(A, B);
      Writeln('MOD|', Values[I], '|', Divisors[J], '|', BigToDecimal(R));
    end;

  for I := Low(Values) to High(Values) do
    for J := Low(Divisors) to High(Divisors) do
    begin
      A := BigFromDecimal(Values[I]);
      B := BigFromDecimal(Divisors[J]);
      try
        BigDivModPositive(A, B, Q, R);
        Writeln('DIV|', Values[I], '|', Divisors[J], '|OK|',
          BigToDecimal(Q), '|', BigToDecimal(R));
      except
        on E: ERangeError do
          Writeln('DIV|', Values[I], '|', Divisors[J], '|ERR|ERangeError');
      end;
    end;

  for I := Low(NonPositiveDivisors) to High(NonPositiveDivisors) do
  begin
    B := BigFromDecimal(NonPositiveDivisors[I]);
    try
      BigDivModPositive(BigOne, B, Q, R);
      Writeln('DIVISOR_GATE|1|', NonPositiveDivisors[I], '|OK');
    except
      on E: EDivByZero do
        Writeln('DIVISOR_GATE|1|', NonPositiveDivisors[I], '|ERR|EDivByZero');
    end;
  end;

  for I := Low(Values) to High(Values) do
  begin
    A := BigFromDecimal(Values[I]);
    try
      U32Value := BigToUInt32Exact(A);
      Writeln('U32|', Values[I], '|OK|', IntToStr(Int64(U32Value)));
    except
      on E: ERangeError do
        Writeln('U32|', Values[I], '|ERR|ERangeError');
    end;
  end;

  for I := Low(Values) to High(Values) do
  begin
    A := BigFromDecimal(Values[I]);
    try
      I64Value := BigToInt64Exact(A);
      Writeln('I64|', Values[I], '|OK|', IntToStr(I64Value));
    except
      on E: ERangeError do
        Writeln('I64|', Values[I], '|ERR|ERangeError');
    end;
  end;

  for I := Low(Values) to High(Values) do
    for J := Low(Multipliers) to High(Multipliers) do
    begin
      A := BigFromDecimal(Values[I]);
      T := BigMultiplyInt64(A, Multipliers[J]);
      Writeln('MUL|', Values[I], '|', Multipliers[J], '|', BigToDecimal(T));
    end;

  A := BigFromInt64(Low(Int64));
  B := BigFromDecimal('-9223372036854775808');
  Writeln('FROMI64|LOW64|', BigToDecimal(A), '|', BigCompare(A, B));

  for I := Low(InvalidDecimals) to High(InvalidDecimals) do
  begin
    try
      A := BigFromDecimal(InvalidDecimals[I]);
      Writeln('PARSE|', InvalidDecimals[I], '|OK|', BigToDecimal(A));
    except
      on E: EConvertError do
        Writeln('PARSE|', InvalidDecimals[I], '|ERR|EConvertError');
    end;
  end;
end;

begin
  if (ParamCount = 1) and (ParamStr(1) = '--negative-gate-red') then
  begin
    A := BigFromDecimal('-1');
    B := BigOne;
    BigDivModPositive(A, B, Q, R);
    Writeln('UNEXPECTED_ACCEPT');
    Halt(0);
  end;
  RunNormal;
end.

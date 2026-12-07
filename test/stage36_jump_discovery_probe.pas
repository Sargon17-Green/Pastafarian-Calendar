program stage36_jump_discovery_probe;
{$IFDEF FPC}
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$ENDIF}
uses SysUtils, BigInt, Stage33YearSelection, NormativeCalendarOracle;

const
  MAX_STEP_COUNT = 64;
  GateIndexes: array[0..3] of Int64 = (-240,-120,120,240);
  Deltas: array[0..2] of Int64 = (-1,0,1);

procedure Require(Condition: Boolean; const MessageText: string);
begin
  if not Condition then raise Exception.Create(MessageText);
end;

function TelemetryGuess365(const CalculationDay, TargetDay: TBigInt): Int64;
var Delta: Int64;
begin
  Delta := BigToInt64Exact(BigSubtract(TargetDay, CalculationDay));
  Result := 5000 + (Delta div 365);
end;

procedure VerifyTarget(G: TSelecaoAnosPatch16; O: TNormativeCalendar;
  const CalculationDay, GateDay: TBigInt; GateIndex, Delta: Int64;
  CaseNo: Integer; var TotalNext, TotalPrevious, TelemetryMismatch,
  MaxSteps: Int64);
var
  TargetDay, PreviousYearNumber: TBigInt;
  Current: TSelecaoAno;
  OracleYear: TYear;
  Steps, NextSteps, PreviousSteps: Int64;
  YearNumber, Guess365, GuessError: Int64;
  OracleOpenIndex, OracleCloseIndex, OracleTargetGateIndex: Int64;
begin
  Require(O.Gates.ExactGateIndex(GateDay, OracleTargetGateIndex),
    'target gate day is absent from independent oracle gate cache');
  Require(OracleTargetGateIndex = GateIndex,
    'target gate index differs between production and oracle');
  Require(BigCompare(O.Gates.Gate(OracleTargetGateIndex), GateDay) = 0,
    'target gate day differs between production and oracle');

  TargetDay := BigAddInt64(GateDay, Delta);
  Current := G.Year5000(CalculationDay);
  Steps := 0; NextSteps := 0; PreviousSteps := 0;

  { Authoritative path: start at Year5000 and advance exactly one year per call. }
  while BigCompare(TargetDay, Current.Ano.Par.Fecho) > 0 do begin
    Require(Steps < MAX_STEP_COUNT, 'forward step bound exceeded');
    PreviousYearNumber := BigClone(Current.Ano.Numero);
    Current := G.NextYear(CalculationDay, Current.Ano);
    Require(BigCompare(Current.Ano.Numero, BigAddInt64(PreviousYearNumber, 1)) = 0,
      'NextYear did not advance exactly one year');
    Inc(Steps); Inc(NextSteps);
  end;
  while BigCompare(TargetDay, Current.Ano.Par.Abertura) <= 0 do begin
    Require(Steps < MAX_STEP_COUNT, 'backward step bound exceeded');
    PreviousYearNumber := BigClone(Current.Ano.Numero);
    Current := G.PreviousYear(CalculationDay, Current.Ano);
    Require(BigCompare(Current.Ano.Numero, BigSubtractInt64(PreviousYearNumber, 1)) = 0,
      'PreviousYear did not retreat exactly one year');
    Inc(Steps); Inc(PreviousSteps);
  end;

  Require((BigCompare(Current.Ano.Par.Abertura, TargetDay) < 0) and
          (BigCompare(TargetDay, Current.Ano.Par.Fecho) <= 0),
    'stepwise result does not contain target in (open,close]');

  { Independent oracle resolves the target year through its own recursive path. }
  OracleYear := O.LocateYear(CalculationDay, TargetDay);
  Require(BigCompare(OracleYear.Number, Current.Ano.Numero) = 0,
    'stepwise year number differs from NormativeCalendarOracle');
  Require(OracleYear.OpenGateIndex = Current.Ano.Par.IndiceAbertura,
    'opening gate index differs from oracle');
  Require(OracleYear.CloseGateIndex = Current.Ano.Par.IndiceFecho,
    'closing gate index differs from oracle');
  Require(BigCompare(OracleYear.OpenGateDay, Current.Ano.Par.Abertura) = 0,
    'opening gate day differs from oracle');
  Require(BigCompare(OracleYear.CloseGateDay, Current.Ano.Par.Fecho) = 0,
    'closing gate day differs from oracle');
  Require(O.Gates.ExactGateIndex(OracleYear.OpenGateDay, OracleOpenIndex) and
          (OracleOpenIndex = OracleYear.OpenGateIndex),
    'oracle opening day is not its exact cached gate');
  Require(O.Gates.ExactGateIndex(OracleYear.CloseGateDay, OracleCloseIndex) and
          (OracleCloseIndex = OracleYear.CloseGateIndex),
    'oracle closing day is not its exact cached gate');

  YearNumber := BigToInt64Exact(Current.Ano.Numero);
  Require(Steps = Abs(YearNumber - 5000),
    'step count is not exactly the year-number distance from 5000');
  Require(Steps <= MAX_STEP_COUNT, 'step count exceeds fixed bound');

  { Diagnostic only: the /365 estimate is never used to choose or skip a year. }
  Guess365 := TelemetryGuess365(CalculationDay, TargetDay);
  GuessError := Guess365 - YearNumber;
  if GuessError <> 0 then Inc(TelemetryMismatch);
  Inc(TotalNext, NextSteps); Inc(TotalPrevious, PreviousSteps);
  if Steps > MaxSteps then MaxSteps := Steps;

  WriteLn('CASE', #9, CaseNo, #9, GateIndex, #9, Delta, #9,
    BigToDecimal(GateDay), #9, BigToDecimal(TargetDay), #9, YearNumber, #9,
    Current.Ano.Par.IndiceAbertura, #9, Current.Ano.Par.IndiceFecho, #9,
    BigToDecimal(Current.Ano.Par.Abertura), #9,
    BigToDecimal(Current.Ano.Par.Fecho), #9, Steps, #9, NextSteps, #9,
    PreviousSteps, #9, Guess365, #9, GuessError);
end;

var
  G: TSelecaoAnosPatch16;
  O: TNormativeCalendar;
  CalculationDay, GateDay: TBigInt;
  KI, DI, CaseNo: Integer;
  TotalNext, TotalPrevious, TelemetryMismatch, MaxSteps: Int64;
begin
  G := TSelecaoAnosPatch16.Create;
  O := TNormativeCalendar.Create;
  CalculationDay := BigFromInt64(FOUNDATION);
  TotalNext := 0; TotalPrevious := 0; TelemetryMismatch := 0; MaxSteps := 0;
  CaseNo := 0;
  try
    WriteLn('CASE', #9, 'case_no', #9, 'gate_index', #9, 'delta', #9,
      'gate_day', #9, 'target_day', #9, 'year_number', #9,
      'open_index', #9, 'close_index', #9, 'open_day', #9, 'close_day', #9,
      'steps', #9, 'next_steps', #9, 'previous_steps', #9,
      'telemetry_guess_365', #9, 'guess_error');
    for KI := Low(GateIndexes) to High(GateIndexes) do begin
      GateDay := G.Portao(GateIndexes[KI]);
      for DI := Low(Deltas) to High(Deltas) do begin
        Inc(CaseNo);
        VerifyTarget(G, O, CalculationDay, GateDay, GateIndexes[KI],
          Deltas[DI], CaseNo, TotalNext, TotalPrevious,
          TelemetryMismatch, MaxSteps);
      end;
    end;
    Require(CaseNo = 12, 'unexpected case count');
    Require(TelemetryMismatch > 0, '365-day telemetry produced no observable mismatch');
    WriteLn('SUMMARY', #9, CaseNo, #9, TotalNext, #9, TotalPrevious, #9,
      TelemetryMismatch, #9, MaxSteps);
  finally
    O.Free;
    G.Free;
  end;
end.

program stage38_boundary_envelope_probe;
{$IFDEF FPC}
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$ENDIF}
uses SysUtils, BigInt, Stage33YearSelection, NormativeCalendarOracle;

const
  MAX_STEP_COUNT = 128;
  MIN_YEAR_GATE_SPAN = 6;
  GateIndexes: array[0..2] of Int64 = (-768,0,768);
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
  Current, Located: TSelecaoAno;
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
    'manual stepwise result does not contain target in (open,close]');

  { Production PATCH18 locator must equal the explicit one-year walk. }
  Located := G.LocateYear(CalculationDay, TargetDay);
  Require(BigCompare(Located.Ano.Numero, Current.Ano.Numero) = 0,
    'production LocateYear year number differs from explicit stepwise path');
  Require(Located.Ano.Par.IndiceAbertura = Current.Ano.Par.IndiceAbertura,
    'production LocateYear opening index differs from explicit stepwise path');
  Require(Located.Ano.Par.IndiceFecho = Current.Ano.Par.IndiceFecho,
    'production LocateYear closing index differs from explicit stepwise path');
  Require(BigCompare(Located.Ano.Par.Abertura, Current.Ano.Par.Abertura) = 0,
    'production LocateYear opening day differs from explicit stepwise path');
  Require(BigCompare(Located.Ano.Par.Fecho, Current.Ano.Par.Fecho) = 0,
    'production LocateYear closing day differs from explicit stepwise path');
  Require(BigCompare(Located.Contagem, Current.Contagem) = 0,
    'production LocateYear candidate count differs from explicit stepwise path');
  Require(Length(Located.Candidatos) = Length(Current.Candidatos),
    'production LocateYear candidate array length differs from explicit stepwise path');
  Require(BigCompare(Located.Rank, Current.Rank) = 0,
    'production LocateYear rank differs from explicit stepwise path');
  Require(BigCompare(Located.Pergunta, Current.Pergunta) = 0,
    'production LocateYear question day differs from explicit stepwise path');
  Require(Located.Selo = Current.Selo,
    'production LocateYear selector seal differs from explicit stepwise path');

  { Independent oracle resolves the target year through its own recursive path. }
  OracleYear := O.LocateYear(CalculationDay, TargetDay);
  Require(BigCompare(OracleYear.Number, Located.Ano.Numero) = 0,
    'production LocateYear year number differs from NormativeCalendarOracle');
  Require(OracleYear.OpenGateIndex = Located.Ano.Par.IndiceAbertura,
    'production LocateYear opening index differs from oracle');
  Require(OracleYear.CloseGateIndex = Located.Ano.Par.IndiceFecho,
    'production LocateYear closing index differs from oracle');
  Require(BigCompare(OracleYear.OpenGateDay, Located.Ano.Par.Abertura) = 0,
    'production LocateYear opening day differs from oracle');
  Require(BigCompare(OracleYear.CloseGateDay, Located.Ano.Par.Fecho) = 0,
    'production LocateYear closing day differs from oracle');
  Require(O.Gates.ExactGateIndex(OracleYear.OpenGateDay, OracleOpenIndex),
    'oracle opening day is not an exact cached gate');
  Require(OracleOpenIndex = OracleYear.OpenGateIndex,
    'oracle opening gate cache index mismatch');
  Require(O.Gates.ExactGateIndex(OracleYear.CloseGateDay, OracleCloseIndex),
    'oracle closing day is not an exact cached gate');
  Require(OracleCloseIndex = OracleYear.CloseGateIndex,
    'oracle closing gate cache index mismatch');

  YearNumber := BigToInt64Exact(Located.Ano.Numero);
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
    Located.Ano.Par.IndiceAbertura, #9, Located.Ano.Par.IndiceFecho, #9,
    BigToDecimal(Located.Ano.Par.Abertura), #9,
    BigToDecimal(Located.Ano.Par.Fecho), #9, Steps, #9, NextSteps, #9,
    PreviousSteps, #9, Guess365, #9, GuessError);
end;

var
  G: TSelecaoAnosPatch16;
  O: TNormativeCalendar;
  CalculationDay, GateDay: TBigInt;
  BaseYear: TSelecaoAno;
  OracleBaseYear: TYear;
  KI, DI, CaseNo: Integer;
  TotalNext, TotalPrevious, TelemetryMismatch, MaxSteps: Int64;
  ForwardDistance, BackwardDistance, ForwardBound, BackwardBound,
  TheoreticalBound: Int64;
begin
  G := TSelecaoAnosPatch16.Create;
  O := TNormativeCalendar.Create;
  CalculationDay := BigFromInt64(FOUNDATION);
  TotalNext := 0; TotalPrevious := 0; TelemetryMismatch := 0; MaxSteps := 0;
  CaseNo := 0;
  try
    BaseYear := G.Year5000(CalculationDay);
    { Stage37 exact Native artifact 16089311675, CASE 7..9. }
    OracleBaseYear := O.LocateYear(CalculationDay, CalculationDay);
    Require((BaseYear.Ano.Par.IndiceAbertura = -4) and
            (BaseYear.Ano.Par.IndiceFecho = 4),
      'Year5000 anchor differs from verified Stage37 Native vector');
    Require((OracleBaseYear.OpenGateIndex = BaseYear.Ano.Par.IndiceAbertura) and
            (OracleBaseYear.CloseGateIndex = BaseYear.Ano.Par.IndiceFecho) and
            (BigCompare(OracleBaseYear.OpenGateDay, BaseYear.Ano.Par.Abertura) = 0) and
            (BigCompare(OracleBaseYear.CloseGateDay, BaseYear.Ano.Par.Fecho) = 0),
      'Year5000 anchor differs from independent calendar oracle');
    ForwardDistance := MAX_GATE_INDEX - BaseYear.Ano.Par.IndiceFecho;
    BackwardDistance := MAX_GATE_INDEX + BaseYear.Ano.Par.IndiceAbertura;
    ForwardBound := ForwardDistance div MIN_YEAR_GATE_SPAN;
    BackwardBound := BackwardDistance div MIN_YEAR_GATE_SPAN;
    TheoreticalBound := ForwardBound;
    if BackwardBound > TheoreticalBound then TheoreticalBound := BackwardBound;
    Require(TheoreticalBound = 682,
      'theoretical gate-envelope step bound changed unexpectedly');
    Require(TheoreticalBound < 1024,
      'production 1024-step guard is not above the derived gate-envelope bound');
    WriteLn('BOUND', #9, BaseYear.Ano.Par.IndiceAbertura, #9,
      BaseYear.Ano.Par.IndiceFecho, #9, MAX_GATE_INDEX, #9,
      MIN_YEAR_GATE_SPAN, #9, ForwardBound, #9, BackwardBound, #9,
      TheoreticalBound, #9, 1024);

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
    Require(CaseNo = 9, 'unexpected case count');
    Require(MaxSteps > 64, 'stress vectors did not exceed the prior 64-year test envelope');
    Require(MaxSteps <= MAX_STEP_COUNT, 'stress vector exceeded its fixed 128-year bound');
    Require(TelemetryMismatch > 0, '365-day telemetry produced no observable mismatch');
    WriteLn('SUMMARY', #9, CaseNo, #9, TotalNext, #9, TotalPrevious, #9,
      TelemetryMismatch, #9, MaxSteps);
  finally
    O.Free;
    G.Free;
  end;
end.

program stage39_cache_guard_probe;

{$IFDEF FPC}
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$ENDIF}

uses
  {$IFDEF UNIX}cthreads,{$ENDIF}
  SysUtils, Classes, BigInt, Stage33YearSelection, Stage39YearStructureCache;

type
  TProbeValue = class(TInterfacedObject, IYearStructureCacheValue)
  end;

  TCacheRaceThread = class(TThread)
  private
    FWorkerId: Integer;
    FIterations: Integer;
  public
    WrongHits: Integer;
    Misses: Integer;
    Failed: Boolean;
    ErrorText: string;
    constructor Create(AThreadId, AIterations: Integer);
    procedure Execute; override;
  end;

constructor TCacheRaceThread.Create(AThreadId, AIterations: Integer);
begin
  inherited Create(True);
  FreeOnTerminate := False;
  FWorkerId := AThreadId;
  FIterations := AIterations;
  WrongHits := 0;
  Misses := 0;
  Failed := False;
  ErrorText := '';
end;

procedure TCacheRaceThread.Execute;
var
  Year: TSelecaoAno;
  CalculationDay, OpenGate, CloseGate: TBigInt;
  Value, Cached: IYearStructureCacheValue;
  I: Integer;
begin
  try
    Year.Ano.Numero := BigFromInt64(5000);
    for I := 1 to FIterations do
    begin
      CalculationDay := BigFromInt64(
        1000000000 + FWorkerId * 100000 + I);
      OpenGate := BigFromInt64(
        -2000000000 - FWorkerId * 100000 - I);
      CloseGate := BigAddInt64(OpenGate, 10000);
      Year.Ano.Par.Abertura := OpenGate;
      Year.Ano.Par.Fecho := CloseGate;

      Value := TProbeValue.Create;
      CachePutWithGuard(Year, CalculationDay, Value);
      Cached := CacheGetWithActionGuard(Year, CalculationDay);

      if Cached = nil then
        Inc(Misses)
      else if Cached <> Value then
        Inc(WrongHits);

      Cached := nil;
      Value := nil;
    end;
  except
    on E: Exception do
    begin
      Failed := True;
      ErrorText := E.ClassName + ': ' + E.Message;
    end;
  end;
end;

procedure EmitCase(const Name, Actual: string; Passed: Boolean);
begin
  if not Passed then
    raise Exception.Create('ASSERTION FAILED: ' + Name + ' actual=' + Actual);
  Writeln('CASE', #9, Name, #9, Actual);
end;

function HitOrMiss(const A, B: IYearStructureCacheValue): string;
begin
  if (A <> nil) and (A = B) then
    Result := 'HIT'
  else
    Result := 'MISS';
end;

var
  Cache: TYearStructureCache;
  Selector: TSelecaoAnosPatch16;
  CalculationDay, CalculationDay2: TBigInt;
  Year5000, Year5000OpenChanged, Year5000CloseChanged, Year5001: TSelecaoAno;
  Value1, Value2, Value3, Value4, Cached: IYearStructureCacheValue;
  Threads: array of TCacheRaceThread;
  I, TotalWrongHits, TotalMisses: Integer;
  AnchorText, NextYearText: string;
begin
  Cache := GlobalYearStructureCache;
  Selector := TSelecaoAnosPatch16.Create;
  try
    Cache.Clear;
    CalculationDay := BigFromInt64(FOUNDATION);
    Year5000 := Selector.Year5000(CalculationDay);
    AnchorText :=
      IntToStr(BigToInt64Exact(Year5000.Ano.Numero)) + ',' +
      IntToStr(BigToInt64Exact(Year5000.Ano.Par.Abertura)) + ',' +
      IntToStr(BigToInt64Exact(Year5000.Ano.Par.Fecho));
    EmitCase('year5000_anchor', AnchorText,
      AnchorText = '5000,-15057703,-15053459');

    Year5001 := Selector.NextYear(CalculationDay, Year5000.Ano);
    NextYearText := IntToStr(BigToInt64Exact(Year5001.Ano.Numero));
    EmitCase('next_year_number', NextYearText, NextYearText = '5001');

    Value1 := TProbeValue.Create;
    CachePutWithGuard(Year5000, CalculationDay, Value1);
    EmitCase('initial_count', IntToStr(Cache.Count), Cache.Count = 1);

    Cached := CacheGetWithActionGuard(Year5000, CalculationDay);
    EmitCase('exact_hit', HitOrMiss(Cached, Value1), Cached = Value1);

    CalculationDay2 := BigAddInt64(CalculationDay, 1);
    Cached := CacheGetWithActionGuard(Year5000, CalculationDay2);
    EmitCase('calculation_day_guard_miss', HitOrMiss(Cached, nil), Cached = nil);

    Year5000OpenChanged := Year5000;
    Year5000OpenChanged.Ano.Par.Abertura :=
      BigAddInt64(Year5000.Ano.Par.Abertura, 1);
    Cached := CacheGetWithActionGuard(Year5000OpenChanged, CalculationDay);
    EmitCase('open_gate_guard_miss', HitOrMiss(Cached, nil), Cached = nil);

    Year5000CloseChanged := Year5000;
    Year5000CloseChanged.Ano.Par.Fecho :=
      BigAddInt64(Year5000.Ano.Par.Fecho, 1);
    Cached := CacheGetWithActionGuard(Year5000CloseChanged, CalculationDay);
    EmitCase('close_gate_guard_miss', HitOrMiss(Cached, nil), Cached = nil);

    Cached := CacheGetWithActionGuard(Year5000, CalculationDay);
    EmitCase('mismatch_non_evicting', HitOrMiss(Cached, Value1), Cached = Value1);

    Value2 := TProbeValue.Create;
    CachePutWithGuard(Year5000, CalculationDay2, Value2);
    EmitCase('same_key_replace_count', IntToStr(Cache.Count), Cache.Count = 1);

    Cached := CacheGetWithActionGuard(Year5000, CalculationDay);
    EmitCase('old_fingerprint_miss', HitOrMiss(Cached, nil), Cached = nil);

    Cached := CacheGetWithActionGuard(Year5000, CalculationDay2);
    EmitCase('new_fingerprint_hit', HitOrMiss(Cached, Value2), Cached = Value2);

    Value3 := TProbeValue.Create;
    CachePutWithGuard(Year5001, CalculationDay, Value3);
    EmitCase('distinct_year_key_count', IntToStr(Cache.Count), Cache.Count = 2);

    Cached := CacheGetWithActionGuard(Year5001, CalculationDay);
    EmitCase('distinct_year_hit', HitOrMiss(Cached, Value3), Cached = Value3);

    Cached := CacheGetWithActionGuard(Year5000, CalculationDay2);
    EmitCase('old_year_hit', HitOrMiss(Cached, Value2), Cached = Value2);

    Value4 := TProbeValue.Create;
    CachePutWithGuard(Year5000, CalculationDay2, Value4);
    Cached := CacheGetWithActionGuard(Year5000, CalculationDay2);
    EmitCase('same_guard_replace_value', HitOrMiss(Cached, Value4), Cached = Value4);

    Cache.Clear;
    EmitCase('clear_count', IntToStr(Cache.Count), Cache.Count = 0);

    Cache.Clear;
    SetLength(Threads, 8);
    for I := 0 to High(Threads) do
      Threads[I] := TCacheRaceThread.Create(I + 1, 1000);
    try
      for I := 0 to High(Threads) do
        Threads[I].Start;
      for I := 0 to High(Threads) do
        Threads[I].WaitFor;

      TotalWrongHits := 0;
      TotalMisses := 0;
      for I := 0 to High(Threads) do
      begin
        if Threads[I].Failed then
          raise Exception.Create('THREAD FAILED: ' + Threads[I].ErrorText);
        Inc(TotalWrongHits, Threads[I].WrongHits);
        Inc(TotalMisses, Threads[I].Misses);
      end;

      if TotalWrongHits <> 0 then
        raise Exception.Create('Concurrent guard returned a wrong value.');
      if Cache.Count <> 1 then
        raise Exception.Create('Year-number-only key count changed under concurrency.');

      Writeln('THREADS', #9, '8', #9, '1000', #9,
        IntToStr(TotalWrongHits), #9, IntToStr(TotalMisses), #9,
        IntToStr(Cache.Count));
      Writeln('SUMMARY', #9, '16', #9, '8', #9, '1000', #9,
        IntToStr(TotalWrongHits), #9, IntToStr(Cache.Count));
    finally
      for I := 0 to High(Threads) do
        Threads[I].Free;
    end;
    Cache.Clear;
  finally
    Selector.Free;
  end;
end.

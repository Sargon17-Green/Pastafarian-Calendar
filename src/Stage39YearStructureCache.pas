unit Stage39YearStructureCache;

{$IFDEF FPC}
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$ENDIF}

interface

uses
  Classes, SysUtils, SyncObjs, BigInt, Stage33YearSelection;

type
  { Implementations must be immutable after construction. The full structure
    class will implement this interface in the later structure-building stage. }
  IYearStructureCacheValue = interface
    ['{B7D1D3B4-6C43-4B83-9B4D-2C3A9B1F7E52}']
  end;

  TYearStructureCache = class
  private
    FEntries: TStringList;
    FLock: TCriticalSection;
    function KeyOf(const Year: TSelecaoAno): string;
  public
    constructor Create;
    destructor Destroy; override;
    function TryGetWithActionGuard(const Year: TSelecaoAno;
      const CalculationDayFingerprint: TBigInt;
      out Value: IYearStructureCacheValue): Boolean;
    procedure PutWithGuard(const Year: TSelecaoAno;
      const CalculationDayFingerprint: TBigInt;
      const Value: IYearStructureCacheValue);
    procedure Clear;
    function Count: Integer;
  end;

function GlobalYearStructureCache: TYearStructureCache;

function CacheGetWithActionGuard(const Year: TSelecaoAno;
  const CalculationDayFingerprint: TBigInt): IYearStructureCacheValue;

procedure CachePutWithGuard(const Year: TSelecaoAno;
  const CalculationDayFingerprint: TBigInt;
  const Value: IYearStructureCacheValue);

implementation

type
  TYearStructureCacheEntry = class
  public
    CalculationDayFingerprint: TBigInt;
    OpenGate: TBigInt;
    CloseGate: TBigInt;
    Value: IYearStructureCacheValue;
    constructor Create(const AYear: TSelecaoAno;
      const ACalculationDayFingerprint: TBigInt;
      const AValue: IYearStructureCacheValue);
  end;

var
  GGlobalYearStructureCache: TYearStructureCache = nil;

constructor TYearStructureCacheEntry.Create(const AYear: TSelecaoAno;
  const ACalculationDayFingerprint: TBigInt;
  const AValue: IYearStructureCacheValue);
begin
  inherited Create;
  CalculationDayFingerprint := BigClone(ACalculationDayFingerprint);
  OpenGate := BigClone(AYear.Ano.Par.Abertura);
  CloseGate := BigClone(AYear.Ano.Par.Fecho);
  Value := AValue;
end;

constructor TYearStructureCache.Create;
begin
  inherited Create;
  FEntries := TStringList.Create;
  FEntries.Sorted := True;
  FEntries.Duplicates := dupError;
  FLock := TCriticalSection.Create;
end;

destructor TYearStructureCache.Destroy;
begin
  Clear;
  FLock.Free;
  FEntries.Free;
  inherited Destroy;
end;

function TYearStructureCache.KeyOf(const Year: TSelecaoAno): string;
begin
  { Deliberately retain the legacy key: year.number only. }
  Result := IntToStr(BigToInt64Exact(Year.Ano.Numero));
end;

function TYearStructureCache.TryGetWithActionGuard(const Year: TSelecaoAno;
  const CalculationDayFingerprint: TBigInt;
  out Value: IYearStructureCacheValue): Boolean;
var
  Key: string;
  Index: Integer;
  Entry: TYearStructureCacheEntry;
begin
  Value := nil;
  Result := False;
  Key := KeyOf(Year);

  FLock.Acquire;
  try
    Index := FEntries.IndexOf(Key);
    if Index < 0 then
      Exit(False);

    Entry := TYearStructureCacheEntry(FEntries.Objects[Index]);

    if BigCompare(Entry.CalculationDayFingerprint,
      CalculationDayFingerprint) <> 0 then
      Exit(False);

    if BigCompare(Entry.OpenGate, Year.Ano.Par.Abertura) <> 0 then
      Exit(False);

    if BigCompare(Entry.CloseGate, Year.Ano.Par.Fecho) <> 0 then
      Exit(False);

    { A guard mismatch is a MISS, not an eviction. }
    Value := Entry.Value;
    Result := True;
  finally
    FLock.Release;
  end;
end;

procedure TYearStructureCache.PutWithGuard(const Year: TSelecaoAno;
  const CalculationDayFingerprint: TBigInt;
  const Value: IYearStructureCacheValue);
var
  Key: string;
  Index: Integer;
  NewEntry, OldEntry: TYearStructureCacheEntry;
begin
  if Value = nil then
    raise EArgumentException.Create('Year-structure cache value must not be nil.');

  Key := KeyOf(Year);
  NewEntry := TYearStructureCacheEntry.Create(
    Year, CalculationDayFingerprint, Value);
  try
    FLock.Acquire;
    try
      Index := FEntries.IndexOf(Key);
      if Index < 0 then
        FEntries.AddObject(Key, NewEntry)
      else
      begin
        OldEntry := TYearStructureCacheEntry(FEntries.Objects[Index]);
        FEntries.Objects[Index] := NewEntry;
        OldEntry.Free;
      end;
      NewEntry := nil;
    finally
      FLock.Release;
    end;
  finally
    if Assigned(NewEntry) then
      NewEntry.Free;
  end;
end;

procedure TYearStructureCache.Clear;
var
  I: Integer;
begin
  FLock.Acquire;
  try
    for I := 0 to FEntries.Count - 1 do
      FEntries.Objects[I].Free;
    FEntries.Clear;
  finally
    FLock.Release;
  end;
end;

function TYearStructureCache.Count: Integer;
begin
  FLock.Acquire;
  try
    Result := FEntries.Count;
  finally
    FLock.Release;
  end;
end;

function GlobalYearStructureCache: TYearStructureCache;
begin
  Result := GGlobalYearStructureCache;
end;

function CacheGetWithActionGuard(const Year: TSelecaoAno;
  const CalculationDayFingerprint: TBigInt): IYearStructureCacheValue;
begin
  if not GGlobalYearStructureCache.TryGetWithActionGuard(
    Year, CalculationDayFingerprint, Result) then
    Result := nil;
end;

procedure CachePutWithGuard(const Year: TSelecaoAno;
  const CalculationDayFingerprint: TBigInt;
  const Value: IYearStructureCacheValue);
begin
  GGlobalYearStructureCache.PutWithGuard(
    Year, CalculationDayFingerprint, Value);
end;

initialization
  GGlobalYearStructureCache := TYearStructureCache.Create;

finalization
  FreeAndNil(GGlobalYearStructureCache);

end.

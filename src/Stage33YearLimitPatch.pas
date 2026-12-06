unit Stage33YearLimitPatch;
{$IFDEF FPC}
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$ENDIF}
interface
uses BigInt;
const
  LEGACY_YEAR_MAX = 5781;
  REAL_YEAR_MAX_PATCH = 5778;
  YEAR_MIN_PATCH16 = 252;
type
  TCandidatoAno = record
    Abertura, Fecho: TBigInt;
    IndiceAbertura, IndiceFecho: Int64;
  end;
  TCandidatosAno = array of TCandidatoAno;
function CandidatoAnoLegacy(const C: TCandidatoAno): Boolean;
function CandidatoAnoPatch16(const C: TCandidatoAno): Boolean;
function PrepararCandidatosAnoPatch16(const Entrada: TCandidatosAno): TCandidatosAno;
implementation
function DistanciaPortoesValida(const C: TCandidatoAno): Boolean;
begin
  { Avoid signed Int64 overflow when subtracting two gate indices. }
  Result := BigCompare(BigSubtract(BigFromInt64(C.IndiceFecho),
    BigFromInt64(C.IndiceAbertura)), BigFromInt64(6)) >= 0;
end;
function CandidatoAnoLegacy(const C: TCandidatoAno): Boolean;
var L: TBigInt;
begin
  L := BigSubtract(C.Fecho, C.Abertura);
  Result := DistanciaPortoesValida(C) and
    (BigCompare(L, BigFromInt64(YEAR_MIN_PATCH16)) >= 0) and
    (BigCompare(L, BigFromInt64(LEGACY_YEAR_MAX)) <= 0);
end;
function CandidatoAnoPatch16(const C: TCandidatoAno): Boolean;
var L: TBigInt;
begin
  { A chamada antiga permanece real; o teto antigo nao e reescrito. }
  Result := CandidatoAnoLegacy(C);
  if not Result then Exit;
  L := BigSubtract(C.Fecho, C.Abertura);
  if BigCompare(L, BigFromInt64(REAL_YEAR_MAX_PATCH)) > 0 then
    Result := False;
end;
function PrepararCandidatosAnoPatch16(const Entrada: TCandidatosAno): TCandidatosAno;
var I, N: SizeInt;
begin
  { Filtrar antes de ordenar ou selecionar. Preservar a ordem original. }
  Result := nil;
  SetLength(Result, Length(Entrada));
  N := 0;
  for I := 0 to High(Entrada) do
    if CandidatoAnoPatch16(Entrada[I]) then
    begin
      Result[N] := Entrada[I];
      Inc(N);
    end;
  SetLength(Result, N);
end;
end.

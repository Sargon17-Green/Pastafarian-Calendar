program stage33_year_limit_patch_probe;
{$mode objfpc}{$H+}{$codepage utf8}
uses SysUtils, BigInt, Stage33YearLimitPatch;
const
  Bases: array[0..2] of string = ('0','-15055671','100000000000000000000000000000000000000000000000000000000000000000000000000');
  Lengths: array[0..12] of Int64 = (-1,0,251,252,253,5776,5777,5778,5779,5780,5781,5782,100000);
  Spans: array[0..3] of Int64 = (-1,5,6,7);
var B, L, S, I, N: Integer;
  C: TCandidatoAno;
  Input, Filtered: TCandidatosAno;
begin
  WriteLn('base',#9,'length',#9,'span',#9,'legacy',#9,'patched');
  for B := Low(Bases) to High(Bases) do
    for L := Low(Lengths) to High(Lengths) do
      for S := Low(Spans) to High(Spans) do
      begin
        C.Abertura := BigFromDecimal(Bases[B]);
        C.Fecho := BigAddInt64(C.Abertura, Lengths[L]);
        C.IndiceAbertura := -3;
        C.IndiceFecho := -3 + Spans[S];
        WriteLn(B,#9,Lengths[L],#9,Spans[S],#9,Ord(CandidatoAnoLegacy(C)),#9,Ord(CandidatoAnoPatch16(C)));
        N := Length(Input);
        SetLength(Input, N+1);
        Input[N] := C;
      end;
  Filtered := PrepararCandidatosAnoPatch16(Input);
  WriteLn('FILTER_BEGIN');
  for I := 0 to High(Filtered) do
    WriteLn(BigToDecimal(Filtered[I].Abertura),#9,BigToDecimal(BigSubtract(Filtered[I].Fecho, Filtered[I].Abertura)),#9,Filtered[I].IndiceFecho-Filtered[I].IndiceAbertura);
  WriteLn('FILTER_END');
  C.Abertura := BigZero; C.Fecho := BigFromInt64(5778);
  C.IndiceAbertura := Low(Int64); C.IndiceFecho := High(Int64);
  WriteLn('INDEX_EXTREME_FORWARD',#9,Ord(CandidatoAnoPatch16(C)));
  C.IndiceAbertura := High(Int64); C.IndiceFecho := Low(Int64);
  WriteLn('INDEX_EXTREME_REVERSE',#9,Ord(CandidatoAnoPatch16(C)));
  SetLength(Input,0);
  Filtered := PrepararCandidatosAnoPatch16(Input);
  WriteLn('EMPTY',#9,Length(Filtered));
end.

unit Stage41StructureSaucePatch;
{$IFDEF FPC}
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$ENDIF}
interface
uses SysUtils, BigInt, PastafariCalendar, Stage33YearSelection,
  Stage40StructureSauceDiscovery;
type
  TSeletorMolhoEstrutural = function(const Entrada: TPastafariSauceState): TPastafariSauceState;
  TRespostaMolhoEstrutural = record
    Fantasma, Semantico, Selecionado: TPastafariSauceState;
    FantasmaExecutado, FantasmaIgnorado: Boolean;
  end;
function CopiarMolhoEstrutural(const Entrada: TPastafariSauceState): TPastafariSauceState;
function RemendoMolhoEstrutural(const C, AlvoOriginal: TBigInt;
  const Ano: TAnoSelecionado; Seletor: TSeletorMolhoEstrutural): TRespostaMolhoEstrutural;
implementation
function CopiarMolhoEstrutural(const Entrada: TPastafariSauceState): TPastafariSauceState;
var I: Integer;
begin
  for I := 1 to 6 do Result.Bowls[I] := BigClone(Entrada.Bowls[I]);
  Result.OrderAtDrop46 := Entrada.OrderAtDrop46;
end;
function RemendoMolhoEstrutural(const C, AlvoOriginal: TBigInt;
  const Ano: TAnoSelecionado; Seletor: TSeletorMolhoEstrutural): TRespostaMolhoEstrutural;
var Primeiro: TBigInt;
begin
  if not Assigned(Seletor) then
    raise EArgumentException.Create('Seletor estrutural ausente.');
  Primeiro := BigAddInt64(Ano.Par.Abertura, 1);
  if BigCompare(Primeiro, Ano.Par.Fecho)>0 then
    raise ERangeError.Create('Ano sem intervalo válido.');
  Result.FantasmaExecutado := False;
  Result.FantasmaIgnorado := False;
  Result.Fantasma := MolhoEstruturalAntigo(C, AlvoOriginal, Ano);
  Result.FantasmaExecutado := True;
  { Recalcular mesmo quando o alvo coincide; conservar registos separados. }
  Result.Semantico := MolhoProducaoPatch16(C, Primeiro);
  Result.Selecionado := CopiarMolhoEstrutural(Seletor(Result.Semantico));
  Result.FantasmaIgnorado := True;
end;
end.

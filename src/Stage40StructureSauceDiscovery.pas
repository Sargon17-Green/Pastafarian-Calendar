unit Stage40StructureSauceDiscovery;
{$IFDEF FPC}
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$ENDIF}
interface
uses BigInt, PastafariCalendar, Stage33YearSelection;
function MolhoEstruturalAntigo(const C, AlvoOriginal: TBigInt;
  const Ano: TAnoSelecionado): TPastafariSauceState;
implementation
function MolhoEstruturalAntigo(const C, AlvoOriginal: TBigInt;
  const Ano: TAnoSelecionado): TPastafariSauceState;
begin
  { Reprodução da chamada antiga, ainda dependente do alvo original.
    O ano não altera o argumento; não guardar este resultado na cache. }
  Result := MolhoProducaoPatch16(C, AlvoOriginal);
end;
end.

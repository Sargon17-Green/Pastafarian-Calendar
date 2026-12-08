program stage41_structure_sauce_probe;
{$IFDEF FPC}
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$ENDIF}
uses SysUtils, BigInt, PastafariCalendar, Stage33YearSelection,
  Stage41StructureSaucePatch, NormativeOracle;
var Chamadas: Integer;
    Recebido: TPastafariSauceState;
function ObservarSeletor(const Entrada: TPastafariSauceState): TPastafariSauceState;
begin
  Inc(Chamadas);
  Recebido := CopiarMolhoEstrutural(Entrada);
  Result := CopiarMolhoEstrutural(Entrada);
end;
procedure Exigir(Condicao: Boolean; const Mensagem: string);
begin
  if not Condicao then raise Exception.Create(Mensagem);
end;
procedure Caso(Grupo, I: Integer; const C,T: TBigInt; const Ano: TAnoSelecionado);
var R: TRespostaMolhoEstrutural; O,F: TSauceResult;
    J, D: Integer; Primeiro: TBigInt;
begin
  Primeiro := BigAddInt64(Ano.Par.Abertura,1);
  Chamadas := 0;
  R := RemendoMolhoEstrutural(C,T,Ano,@ObservarSeletor);
  Exigir(R.FantasmaExecutado and R.FantasmaIgnorado and (Chamadas=1),'Proveniência inválida.');
  O := Sauce(C,Primeiro);
  F := Sauce(C,T);
  D := 0;
  for J := 1 to 6 do begin
    Writeln('TIGELA',#9,Grupo,#9,I,#9,J,#9,BigToDecimal(R.Fantasma.Bowls[J]),#9,
      BigToDecimal(F.Bowls[J]),#9,BigToDecimal(R.Semantico.Bowls[J]),#9,
      BigToDecimal(R.Selecionado.Bowls[J]),#9,BigToDecimal(Recebido.Bowls[J]),#9,BigToDecimal(O.Bowls[J]));
    Writeln('ORDEM',#9,Grupo,#9,I,#9,J,#9,R.Fantasma.OrderAtDrop46[J],#9,
      F.OrderAtDrop46[J],#9,R.Semantico.OrderAtDrop46[J],#9,R.Selecionado.OrderAtDrop46[J],#9,
      Recebido.OrderAtDrop46[J],#9,O.OrderAtDrop46[J]);
    if BigCompare(R.Fantasma.Bowls[J],O.Bowls[J])<>0 then Inc(D);
    if R.Fantasma.OrderAtDrop46[J]<>O.OrderAtDrop46[J] then Inc(D);
  end;
  if BigCompare(T,Primeiro)=0 then begin
    for J := 1 to 6 do begin
      R.Fantasma.Bowls[J] := BigAddInt64(R.Fantasma.Bowls[J],1);
      R.Fantasma.OrderAtDrop46[J] := 0;
    end;
    for J := 1 to 6 do begin
      Exigir(BigCompare(R.Fantasma.Bowls[J],O.Bowls[J])<>0,'Mutação não realizada.');
      Exigir(BigCompare(R.Semantico.Bowls[J],O.Bowls[J])=0,'Fantasma alterou o semântico.');
      Exigir(BigCompare(R.Selecionado.Bowls[J],O.Bowls[J])=0,'Fantasma alterou o selecionado.');
      Exigir(R.Semantico.OrderAtDrop46[J]=O.OrderAtDrop46[J],'Ordem semântica alterada.');
      Exigir(R.Selecionado.OrderAtDrop46[J]=O.OrderAtDrop46[J],'Ordem selecionada alterada.');
    end;
    Writeln('ISOLAMENTO',#9,Grupo,#9,I,#9,6);
  end;
  Writeln('CASO',#9,Grupo,#9,I,#9,BigToDecimal(C),#9,BigToDecimal(T),#9,
    BigToDecimal(Primeiro),#9,D,#9,Chamadas);
end;
var S: TSelecaoAnosPatch16; Y: TSelecaoAno; A: TAnoSelecionado;
    C,P: TBigInt;
begin
  C := BigFromInt64(FOUNDATION+100);
  A.Numero := BigFromInt64(5000);
  A.Par.Abertura := BigFromInt64(FOUNDATION+10);
  A.Par.Fecho := BigAddInt64(C,900);
  A.Par.IndiceAbertura := 0; A.Par.IndiceFecho := 6;
  Caso(0,0,C,C,A);
  Caso(0,1,C,BigAddInt64(C,265),A);
  Caso(0,2,C,BigAddInt64(C,900),A);
  Caso(0,3,C,BigAddInt64(A.Par.Abertura,1),A);
  S := TSelecaoAnosPatch16.Create;
  try
    C := BigFromInt64(FOUNDATION);
    Y := S.Year5000(C);
    P := BigAddInt64(Y.Ano.Par.Abertura,1);
    Caso(1,0,C,P,Y.Ano);
    Caso(1,1,C,BigAddInt64(P,1),Y.Ano);
    Caso(1,2,C,BigAddInt64(P,16),Y.Ano);
    Caso(1,3,C,Y.Ano.Par.Fecho,Y.Ano);
  finally S.Free; end;
  Writeln('ETAPA41_FIM');
end.

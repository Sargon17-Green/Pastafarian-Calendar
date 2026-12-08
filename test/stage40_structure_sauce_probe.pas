program stage40_structure_sauce_probe;
{$IFDEF FPC}
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$ENDIF}
uses SysUtils, BigInt, PastafariCalendar, Stage33YearSelection,
  Stage40StructureSauceDiscovery, NormativeOracle;
var
  S: TSelecaoAnosPatch16;
  Y: TSelecaoAno;
  C, T, Primeiro: TBigInt;
  A: TPastafariSauceState;
  O, R: TSauceResult;
  I, J, D, Total: Integer;
begin
  S := TSelecaoAnosPatch16.Create;
  try
    C := BigFromInt64(FOUNDATION);
    Y := S.Year5000(C);
    Primeiro := BigAddInt64(Y.Ano.Par.Abertura, 1);
    if BigCompare(Primeiro, Y.Ano.Par.Fecho) >= 0 then
      raise Exception.Create('Ano sem intervalo válido.');
    R := Sauce(C, Primeiro);
    Writeln('ANO',#9,BigToDecimal(C),#9,BigToDecimal(Y.Ano.Numero),
      #9,BigToDecimal(Y.Ano.Par.Abertura),#9,BigToDecimal(Y.Ano.Par.Fecho));
    Total := 0;
    for I := 0 to 3 do begin
      case I of
        0: T := BigClone(Primeiro);
        1: T := BigAddInt64(Primeiro,1);
        2: T := BigAddInt64(Primeiro,16);
        3: T := BigClone(Y.Ano.Par.Fecho);
      end;
      if BigCompare(T,Y.Ano.Par.Fecho)>0 then
        raise Exception.Create('Alvo fora do ano.');
      A := MolhoEstruturalAntigo(C,T,Y.Ano);
      O := Sauce(C,T);
      D := 0;
      for J := 1 to 6 do begin
        Writeln('TIGELA',#9,I,#9,BigToDecimal(T),#9,J,#9,
          BigToDecimal(A.Bowls[J]),#9,BigToDecimal(O.Bowls[J]),#9,BigToDecimal(R.Bowls[J]));
        if BigCompare(A.Bowls[J],O.Bowls[J])<>0 then
          raise Exception.Create('Diferença inesperada entre produção e oráculo.');
        if BigCompare(A.Bowls[J],R.Bowls[J])<>0 then Inc(D);
        Writeln('ORDEM',#9,I,#9,BigToDecimal(T),#9,J,#9,
          A.OrderAtDrop46[J],#9,O.OrderAtDrop46[J],#9,R.OrderAtDrop46[J]);
        if A.OrderAtDrop46[J]<>O.OrderAtDrop46[J] then
          raise Exception.Create('Ordem inesperada.');
        if A.OrderAtDrop46[J]<>R.OrderAtDrop46[J] then Inc(D);
      end;
      if (I=0) and (D<>0) then raise Exception.Create('Controlo do primeiro dia falhou.');
      if D>0 then Inc(Total);
      Writeln('CASO',#9,I,#9,D);
    end;
    if Total=0 then raise Exception.Create('Nenhuma divergência estrutural observada.');
    Writeln('ETAPA40_DIVERGENCIA_REPRODUZIDA',#9,Total);
  finally
    S.Free;
  end;
end.

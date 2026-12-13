program rever_fluxos;
{$mode objfpc}{$H+}{$codepage UTF8}
uses Classes, SysUtils, BigInt, Stage33YearSelection, Etapa55Memoria;
var S:TMemoriaTrechos; L,T:TStringList; I,J,K,Linhas,Selo:Integer; Q,N,R,C:TBigInt;
begin
  S:=TMemoriaTrechos.Create;
  L:=TStringList.Create; T:=TStringList.Create;
  try
    C:=BigFromInt64(FOUNDATION); Linhas:=0;
    T.StrictDelimiter:=True; T.Delimiter:=#9;
    for J:=0 to 5 do begin
      L.LoadFromFile('entrada/trechos/'+IntToStr(J)+'.tsv');
      for I:=2 to L.Count-2 do begin
        T.DelimitedText:=L[I]; K:=StrToInt(T[1]);
        if (K<>Linhas) or (T[0]<>'A') then raise EConvertError.Create('Ordem anual divergente.');
        Selo:=StrToInt(T[4]); Q:=BigFromDecimal(T[3]);
        N:=BigFromDecimal(T[5]); R:=BigFromDecimal(T[6]);
        if BigCompare(R,S.Escolher(C,Q,Selo,N))<>0 then
          raise EConvertError.Create('Escolha do fluxo divergente.');
        Inc(Linhas);
      end;
    end;
    if Linhas<>5002 then Halt(1);
    WriteLn('FLUXOS_PASS',#9,Linhas);
  finally T.Free; L.Free; S.Free end;
end.

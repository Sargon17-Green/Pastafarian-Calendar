program preparar_fluxos;
{$mode objfpc}{$H+}{$codepage UTF8}
uses SysUtils,Classes,BigInt,PastafariCalendar,Stage33YearSelection;

{ A campanha certificada fornece apenas a agenda das perguntas. Não se
  transmite ao calendário uma posição, ano escolhido ou dia de resposta. }
var I,J,K,D,F,Selo:Integer; L,T:TStringList; Q,C:TBigInt;
    Molho:TPastafariSauceState; Fluxo:TPastafariAnswerStream;
begin
  if ParamCount<>1 then Halt(2);
  D:=StrToInt(ParamStr(1));
  if (D<0) or (D>5001) or (D mod 128<>0) then Halt(2);
  F:=D+127; if F>5001 then F:=5001;
  J:=D div 896;
  C:=BigFromInt64(FOUNDATION);
  L:=TStringList.Create; T:=TStringList.Create;
  try
    L.LoadFromFile('entrada/trechos/'+IntToStr(J)+'.tsv');
    T.StrictDelimiter:=True; T.Delimiter:=#9;
    for I:=D to F do begin
      K:=I-J*896+2;
      T.DelimitedText:=L[K];
      if I=0 then Selo:=10 else Selo:=12;
      if (T.Count<15) or (T[0]<>'A') or (StrToInt(T[1])<>I) or
         (StrToInt(T[4])<>Selo) then raise EConvertError.Create('Agenda divergente.');
      Q:=BigFromDecimal(T[3]);
      Molho:=MolhoProducaoPatch16(C,Q);
      Fluxo:=AskBowlInSauceState(Molho,1,Selo);
      WriteLn(BigToDecimal(C),#9,BigToDecimal(Q),#9,Selo,#9,
        BigToDecimal(Fluxo.First),#9,Fluxo.DirectionStep);
    end;
  finally T.Free; L.Free end;
end.

program recusar_distante;
{$mode objfpc}{$H+}{$codepage UTF8}
uses cthreads, SysUtils, BigInt, Stage33YearSelection, Stage39YearStructureCache,
  Stage54Calendar, Etapa55Memoria;
var M:TMemoriaTrechos; S:TSelecaoAnosPatch16; X,F:TBigInt; D:TDataPastafariana;
    N:Integer;
begin
  if ParamCount<>1 then Halt(2);
  GlobalYearStructureCache.Clear;
  N:=0; F:=BigFromInt64(FOUNDATION);
  S:=TSelecaoAnosPatch16.Create;
  try
    try X:=S.Portao(-4097); except on E:ERangeError do Inc(N) end;
  finally S.Free end;
  M:=TMemoriaTrechos.Create;
  try
    try X:=M.Dia(-45362); except on E:ERangeError do Inc(N) end;
    try X:=M.Dia(65); except on E:ERangeError do Inc(N) end;
    try X:=M.Escolher(BigAddInt64(F,1),F,10,BigOne);
    except on E:EConvertError do Inc(N) end;
    try X:=M.Escolher(F,F,12,BigOne);
    except on E:EConvertError do Inc(N) end;
  finally M.Free end;
  { A abertura de −1 exigiria mais um passo até ao ano −2. }
  try D:=CalendarDateSpaghetti(F,BigFromDecimal(ParamStr(1)));
  except on E:ERangeError do
    if E.Message='Fim dos trechos confirmados.' then Inc(N) else raise end;
  if (N<>6) or (GlobalYearStructureCache.Count<>0) then Halt(1);
  WriteLn('RECUSAS_PASS',#9,N,#9,GlobalYearStructureCache.Count);
end.

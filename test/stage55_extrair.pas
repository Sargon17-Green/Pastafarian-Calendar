program stage55_extrair;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses cthreads, SysUtils, BigInt, Stage33YearSelection, Stage39YearStructureCache,
  Stage54YearBuilder, Stage54Calendar, SourceLanguageCatalog, Etapa55Perfis;

procedure Exigir(Ok:Boolean);
begin
  if not Ok then raise Exception.Create('Inconsistência na extração da estrutura.');
end;

var
  Id,Calculo,Alvo,I,Dias,IC,DC,IM,DM,P:Integer;
  S:TSelecaoAnosPatch16;
  Y:TSelecaoAno;
  C,T,Dia:TBigInt;
  A:ICalendarioAno;
  Guarda:IYearStructureCacheValue;
  R:TDataPastafariana;
  Assinatura:string;
  Consultas:Integer;
begin
  ObterPerfil(Id,Calculo,Alvo);
  C:=BigFromInt64(Calculo); T:=BigFromInt64(Alvo);
  GlobalYearStructureCache.Clear;
  R:=CalendarDateSpaghetti(C,T);
  S:=TSelecaoAnosPatch16.Create;
  try Y:=S.LocateYear(C,T) finally S.Free end;
  Exigir(BigCompare(R.Ano,Y.Ano.Numero)=0);
  Guarda:=CacheGetWithActionGuard(Y,C);
  Exigir(Supports(Guarda,ICalendarioAno,A));
  Assinatura:=A.Assinatura;
  Dias:=Integer(BigToInt64Exact(BigSubtract(Y.Ano.Par.Fecho,Y.Ano.Par.Abertura)));
  Exigir((Dias>=252) and (Dias<=5778));
  WriteLn(Assinatura);
  Consultas:=0;
  for I:=1 to Dias do begin
    Dia:=BigAddInt64(Y.Ano.Par.Abertura,I);
    A.Ler(Dia,IC,DC,IM,DM,P);
    if (I=1) or (I=Dias) or (BigCompare(Dia,T)=0) then begin
      R:=CalendarDateSpaghetti(C,Dia);
      Exigir((BigCompare(R.Ano,Y.Ano.Numero)=0) and
        (CutletNameByCanonicalIndex(IC)=R.NomeCosteleta) and (DC=R.DiaCosteleta) and
        (MonthNameByCanonicalIndex(IM)=R.NomeMes) and (DM=R.DiaMes));
      Inc(Consultas);
    end;
    WriteLn(I,#9,IC,#9,DC,#9,IM,#9,DM,#9,P);
  end;
  Exigir((Assinatura=A.Assinatura) and (GlobalYearStructureCache.Count=1));
  WriteLn('FIM',#9,Id,#9,Consultas+1);
end.

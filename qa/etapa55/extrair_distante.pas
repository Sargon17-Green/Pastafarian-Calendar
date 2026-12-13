program extrair_distante;
{$mode objfpc}{$H+}{$codepage UTF8}
uses cthreads, SysUtils, BigInt, Stage33YearSelection, Stage39YearStructureCache,
  Stage54YearBuilder, Stage54Calendar, SourceLanguageCatalog;

procedure Exigir(Ok:Boolean);
begin
  if not Ok then raise Exception.Create('Consulta pública distante divergente.');
end;

var I,Dias,IC,DC,IM,DM,P,Id,Consultas:Integer;
    C,T,Dia:TBigInt; Y:TSelecaoAno; R,Fria:TDataPastafariana;
    A:ICalendarioAno; Valor:IYearStructureCacheValue;
    D:TDiagnosticoCalendario; Assinatura:string;
begin
  if ParamCount<>5 then Halt(2);
  {$ifdef QA_ETAPA55_EXTREMOS}
  Id:=StrToInt(ParamStr(1)); Exigir((Id=472) or (Id=1179) or (Id=1116));
  {$else}
  Id:=StrToInt(ParamStr(1)); Exigir((Id>=-1) and (Id<=1));
  {$endif}
  C:=BigFromInt64(FOUNDATION);
  T:=BigFromDecimal(ParamStr(5));
  GlobalYearStructureCache.Clear;
  Exigir(GlobalYearStructureCache.Count=0);
  { A consulta recebe exclusivamente C e o alvo. Apenas depois da
    resposta se monta a chave esperada para inspecionar a estrutura. }
  Fria:=CalendarDateSpaghetti(C,T);
  Exigir((BigCompare(Fria.Ano,BigFromInt64(Id))=0) and
    (GlobalYearStructureCache.Count=1));
  Y.Ano.Numero:=BigFromInt64(Id);
  Y.Ano.Par.IndiceAbertura:=StrToInt64(ParamStr(2));
  Y.Ano.Par.IndiceFecho:=StrToInt64(ParamStr(3));
  Y.Ano.Par.Abertura:=BigFromDecimal(ParamStr(4)); Y.Ano.Par.Fecho:=T;
  Valor:=CacheGetWithActionGuard(Y,C);
  Exigir(Supports(Valor,ICalendarioAno,A));
  Assinatura:=A.Assinatura;
  Dias:=Integer(BigToInt64Exact(BigSubtract(T,Y.Ano.Par.Abertura)));
  Exigir((Dias>=252) and (Dias<=5778));
  WriteLn(Assinatura); Consultas:=1;
  for I:=1 to Dias do begin
    Dia:=BigAddInt64(Y.Ano.Par.Abertura,I);
    A.Ler(Dia,IC,DC,IM,DM,P);
    if (I=1) or (I=Dias div 2) or (I=Dias) then begin
      R:=ResolverComDiagnostico(C,Dia,D);
      Exigir(D.DaCache and (D.Recuperacoes=0) and (D.CorrigiuAno=(I=Dias)));
      Exigir((BigCompare(R.Ano,Y.Ano.Numero)=0) and
        (CutletNameByCanonicalIndex(IC)=R.NomeCosteleta) and (DC=R.DiaCosteleta) and
        (MonthNameByCanonicalIndex(IM)=R.NomeMes) and (DM=R.DiaMes));
      if I=Dias then Exigir((BigCompare(Fria.Ano,R.Ano)=0) and
        (Fria.NomeCosteleta=R.NomeCosteleta) and (Fria.DiaCosteleta=R.DiaCosteleta) and
        (Fria.NomeMes=R.NomeMes) and (Fria.DiaMes=R.DiaMes));
      Inc(Consultas);
    end;
    WriteLn(I,#9,IC,#9,DC,#9,IM,#9,DM,#9,P);
  end;
  Exigir((Consultas=4) and (A.Assinatura=Assinatura) and (GlobalYearStructureCache.Count=1));
  WriteLn('FIM',#9,Id,#9,Consultas);
end.

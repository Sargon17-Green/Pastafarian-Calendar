program stage54_integracao_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses cthreads, SysUtils, BigInt, PastafariCalendar, Stage33YearSelection,
  SourceLanguageCatalog, Stage39YearStructureCache, Stage54Sauce, Stage54Calendar;

const
  Calculos:array[1..9] of Integer=(0,0,0,0,0,0,0,1,-1);
  Alvos:array[1..9] of Integer=(0,-1,1,0,-2032,2212,2213,-1,1);
  Acertos:array[1..9] of Boolean=(False,True,True,True,False,True,False,False,False);

procedure Exigir(Ok:Boolean; const Mensagem:string);
begin if not Ok then raise Exception.Create(Mensagem) end;

function Igual(const A,B:TDataPastafariana):Boolean;
begin
  Result:=(BigCompare(A.Ano,B.Ano)=0) and (A.NomeCosteleta=B.NomeCosteleta) and
    (A.DiaCosteleta=B.DiaCosteleta) and (A.NomeMes=B.NomeMes) and (A.DiaMes=B.DiaMes);
end;

var
  I:Integer;
  C,T:TBigInt;
  D:TDiagnosticoCalendario;
  Data,Inicial,Verificacao:TDataPastafariana;
  Antigo,Novo:TPastafariSauceState;
begin
  GlobalYearStructureCache.Clear;
  Exigir(SourceLanguageCatalogSelfCheck,'Catálogo inválido.');
  for I:=1 to 9 do begin
    C:=BigFromInt64(FOUNDATION+Calculos[I]);
    T:=BigFromInt64(FOUNDATION+Alvos[I]);
    Data:=ResolverComDiagnostico(C,T,D);
    Exigir((D.DaCache=Acertos[I]) and (D.MolhoAntigoExecutado<>D.DaCache)
       and (D.Recuperacoes=0) and (D.Resumo<>'') and (D.Percurso<>''),'Trajeto divergente.');
    Exigir((Data.NomeMes=MonthNameByCanonicalIndex(D.IndiceMes)) and
      (Data.NomeCosteleta=CutletNameByCanonicalIndex(D.IndiceCosteleta)),'Nome incorreto.');
    Exigir(D.CorrigiuAno=(I=5),'Intervalo incorreto.');
    WriteLn('DATA',#9,I,#9,BigToDecimal(C),#9,BigToDecimal(T),#9,BigToDecimal(Data.Ano),
      #9,D.IndiceCosteleta,#9,Data.DiaCosteleta,#9,D.IndiceMes,#9,Data.DiaMes,#9,
      Ord(D.DaCache),#9,D.Palpite);
    if I=5 then Exigir(D.EstimativaIgnorada='4999','Divisão inferior no salto negativo.');
    if I=1 then begin
      Exigir((D.EstimativaIgnorada='5005') and (BigToInt64Exact(Data.Ano)=5000),
        'O salto antigo não pode decidir o ano.');
      Inicial:=Data;
      Verificacao:=CalendarDateSpaghetti(C,T);
      Exigir(Igual(Verificacao,Inicial),'A entrada pública alterou a resposta.');
    end;
    if I=4 then Exigir(Igual(Data,Inicial),'Resposta dependente do histórico.');
  end;
  Exigir(GlobalYearStructureCache.Count=3,'Chaves da cache incorretas.');
  Antigo:=MolhoProducaoPatch16(C,T);
  Novo:=SauceWithScars(C,T);
  for I:=1 to 6 do
    Exigir((BigCompare(Antigo.Bowls[I],Novo.Bowls[I])=0) and
      (Antigo.OrderAtDrop46[I]=Novo.OrderAtDrop46[I]),'Molho divergente.');
  WriteLn('RESUMO',#9,9,#9,3);
end.

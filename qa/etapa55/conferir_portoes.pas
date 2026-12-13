program conferir_portoes;
{$mode objfpc}{$H+}{$codepage UTF8}
{$ifndef QA_ETAPA55_TRECHOS}
  {$fatal Os portoes distantes exigem QA_ETAPA55_TRECHOS}
{$endif}
uses cthreads,SysUtils,Classes,BigInt,Stage33YearSelection,Stage39YearStructureCache,
  Stage54Calendar,SourceLanguageCatalog,Etapa55Memoria;

procedure Exigir(Ok:Boolean);
begin
  if not Ok then raise EConvertError.Create('Falha no controlo de um portão interior.');
end;

var
  Memoria:TMemoriaTrechos;
  Dias,Valores:TStringList;
  Id,Inicio,Fim,K,J,I,N,Fria,Quente,IC,DC,IM,DM:Integer;
  C,T,Abertura,Fecho,Portao:TBigInt;
  R:TDataPastafariana;
  D:TDiagnosticoCalendario;
  Assinatura:string;
begin
  if ParamCount<>1 then Halt(2);
  Id:=StrToInt(ParamStr(1));
  Exigir((Id>=-1) and (Id<=1));
  C:=BigFromInt64(FOUNDATION);
  Dias:=TStringList.Create;
  Valores:=TStringList.Create;
  Memoria:=TMemoriaTrechos.Create;
  try
    Dias.LoadFromFile('campanha/extrair-'+IntToStr(Id)+'.tsv');
    Exigir((Dias.Count>=254) and (Dias.Count<=5780));
    Valores.StrictDelimiter:=True;
    Valores.Delimiter:='|'; Valores.DelimitedText:=Dias[0];
    Exigir((Valores.Count=12) and (Valores[0]=BigToDecimal(C)) and
      (Valores[1]=IntToStr(Id)));
    Inicio:=StrToInt(Valores[2]); Fim:=StrToInt(Valores[3]);
    Abertura:=Memoria.Dia(Inicio); Fecho:=Memoria.Dia(Fim);
    N:=Integer(BigToInt64Exact(BigSubtract(Fecho,Abertura)));
    Exigir((Valores[4]=BigToDecimal(Abertura)) and (Valores[5]=BigToDecimal(Fecho))
      and (N=Dias.Count-2) and (Fim-Inicio>=6) and (Fim-Inicio<=137)
      and (Dias[N+1]='FIM'+#9+IntToStr(Id)+#9+'4'));
    Valores.Delimiter:=#9;
    GlobalYearStructureCache.Clear;
    Exigir(GlobalYearStructureCache.Count=0);
    Fria:=0; Quente:=0;
    for K:=Inicio+1 to Fim-1 do begin
      Portao:=Memoria.Dia(K);
      for J:=-1 to 1 do begin
        T:=BigAddInt64(Portao,J);
        I:=Integer(BigToInt64Exact(BigSubtract(T,Abertura)));
        Exigir((I>1) and (I<N));
        R:=ResolverComDiagnostico(C,T,D);
        Exigir((D.Recuperacoes=0) and not D.CorrigiuAno and
          (GlobalYearStructureCache.Count=1));
        if (K=Inicio+1) and (J=-1) then begin
          Exigir(not D.DaCache);
          Assinatura:=D.Resumo; Inc(Fria);
        end else begin
          Exigir(D.DaCache and (D.Resumo=Assinatura)); Inc(Quente);
        end;
        Valores.DelimitedText:=Dias[I];
        Exigir((Valores.Count=6) and (Valores[0]=IntToStr(I)) and (Valores[5]=IntToStr(I)));
        IC:=StrToInt(Valores[1]); DC:=StrToInt(Valores[2]);
        IM:=StrToInt(Valores[3]); DM:=StrToInt(Valores[4]);
        Exigir((IC=D.IndiceCosteleta) and (IM=D.IndiceMes) and
          (BigCompare(R.Ano,BigFromInt64(Id))=0) and
          (R.NomeCosteleta=CutletNameByCanonicalIndex(IC)) and
          (R.DiaCosteleta=DC) and (R.NomeMes=MonthNameByCanonicalIndex(IM)) and
          (R.DiaMes=DM));
        WriteLn('DIA',#9,Id,#9,K,#9,J,#9,BigToDecimal(T),#9,IC,#9,DC,#9,IM,#9,DM);
      end;
    end;
    Exigir((Fria=1) and (Fria+Quente=3*(Fim-Inicio-1)));
    WriteLn('PORTOES_PASS',#9,Id,#9,Fim-Inicio-1,#9,Fria,#9,Quente);
  finally Memoria.Free; Valores.Free; Dias.Free end;
end.

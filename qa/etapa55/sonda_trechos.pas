program sonda_trechos;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, Stage33YearSelection, Stage33YearLimitPatch,
  Stage55PortoesEmTrechos, NormativeOracle;

procedure Exigir(Ok:Boolean; const S:string);
begin
  if not Ok then raise Exception.Create(S);
end;

function IgualPar(const A,B:TCandidatoAno):Boolean;
begin
  Result:=(A.IndiceAbertura=B.IndiceAbertura) and (A.IndiceFecho=B.IndiceFecho)
    and (BigCompare(A.Abertura,B.Abertura)=0) and (BigCompare(A.Fecho,B.Fecho)=0);
end;

procedure Conferir(const A,B:TSelecaoAno);
var I:Integer;
begin
  Exigir((BigCompare(A.Ano.Numero,B.Ano.Numero)=0) and IgualPar(A.Ano.Par,B.Ano.Par)
    and (BigCompare(A.Pergunta,B.Pergunta)=0) and (A.Selo=B.Selo)
    and (BigCompare(A.Rank,B.Rank)=0) and (BigCompare(A.Contagem,B.Contagem)=0)
    and (Length(A.Candidatos)=Length(B.Candidatos)),'Seleção divergente.');
  for I:=0 to High(A.Candidatos) do
    Exigir(IgualPar(A.Candidatos[I],B.Candidatos[I]),'Família ordenada divergente.');
end;

function IntervaloReferencia(Sentido:Integer; N:Int64):Integer;
var Q:TBigInt; R:TSauceResult; F:TAnswerStream;
begin
  Q:=BigAddInt64(FoundationDay,Sentido*N);
  R:=Sauce(FoundationDay,Q);
  F:=AskBowl(R,1,1);
  Result:=41+Integer(BigToInt64Exact(NormativeOracle.ChooseRank(F,BigFromInt64(922))));
end;

procedure Intervalos;
var D,I,J,Casos,Rejeicoes:Integer; N:Int64; A,B,C:TLoteIntervalos;
begin
  Casos:=0; Rejeicoes:=0;
  for D:=-1 to 1 do if D<>0 then
    for J:=0 to 1 do begin
      if J=0 then N:=1 else N:=4093;
      A:=CalcularLote(D,N,8);
      B:=CalcularLote(D,N,3);
      C:=CalcularLote(D,N+3,5);
      Exigir((A.Direcao=D) and (A.Primeiro=N) and (Length(A.Valores)=8),'Identidade.');
      for I:=0 to 7 do begin
        if I<3 then Exigir(A.Valores[I]=B.Valores[I],'Primeiro fragmento.')
        else Exigir(A.Valores[I]=C.Valores[I-3],'Segundo fragmento.');
        Exigir(A.Valores[I]=IntervaloReferencia(D,N+I),'Referência independente.');
        WriteLn('I',#9,D,#9,N+I,#9,A.Valores[I]);
        Inc(Casos);
      end;
    end;
  try A:=CalcularLote(0,1,1); except on E:ERangeError do Inc(Rejeicoes); end;
  try A:=CalcularLote(1,0,1); except on E:ERangeError do Inc(Rejeicoes); end;
  try A:=CalcularLote(-1,1,0); except on E:ERangeError do Inc(Rejeicoes); end;
  try A:=CalcularLote(1,1,65); except on E:ERangeError do Inc(Rejeicoes); end;
  try A:=CalcularLote(-1,High(Int64),2); except on E:ERangeError do Inc(Rejeicoes); end;
  Exigir((Casos=32) and (Rejeicoes=5),'Contagem de provas.');
  WriteLn('INTERVALOS_PASS',#9,Casos,#9,Rejeicoes);
end;

procedure Percurso;
var D,I,J,Tam,Casos,Portoes,Rejeicoes:Integer;
    Base:TSelecaoAnosPatch16; Novo:TSeletorEmTrechos; Cursor:TCursorEmTrechos;
    C:TBigInt; A,B:TSelecaoAno;
begin
  C:=BigFromInt64(FOUNDATION); Casos:=0; Portoes:=0; Rejeicoes:=0;
  Base:=TSelecaoAnosPatch16.Create;
  try
    for J:=0 to 1 do begin
      if J=0 then begin Tam:=5; D:=-1 end else begin Tam:=13; D:=1 end;
      Novo:=TSeletorEmTrechos.Create(Tam,256);
      try
        Cursor:=TCursorEmTrechos.Create(Novo,C);
        try
          A:=Base.Year5000(C);
          Conferir(A,Cursor.Ler);
          Inc(Casos);
          for I:=1 to 3 do begin
            if D=1 then A:=Base.NextYear(C,A.Ano) else A:=Base.PreviousYear(C,A.Ano);
            Cursor.Andar(D,1);
            B:=Cursor.Ler;
            Conferir(A,B);
            Exigir(Cursor.Passos=I,'Contador de transições.');
            WriteLn('A',#9,D,#9,I,#9,BigToDecimal(B.Ano.Numero),#9,
              B.Ano.Par.IndiceAbertura,#9,B.Ano.Par.IndiceFecho,#9,
              BigToDecimal(B.Ano.Par.Abertura),#9,BigToDecimal(B.Ano.Par.Fecho),#9,
              BigToDecimal(B.Contagem),#9,BigToDecimal(B.Rank));
            Inc(Casos);
          end;
          for I:=-24 to 24 do begin
            Exigir(BigCompare(Novo.Portao(I),Base.Portao(I))=0,'Portão acumulado divergente.');
            Inc(Portoes);
          end;
          Exigir(Novo.Lotes>1,'Lotes não exercitados.');
          try Cursor.Andar(D,1025); except on E:ERangeError do Inc(Rejeicoes); end;
          try B.Ano.Par.Abertura:=Novo.Portao(257); except on E:ERangeError do Inc(Rejeicoes); end;
          Exigir(Cursor.Passos=3,'Recusa alterou cursor.');
          Conferir(A,Cursor.Ler);
        finally Cursor.Free end;
      finally Novo.Free end;
    end;
  finally Base.Free end;
  Exigir((Casos=8) and (Portoes=98) and (Rejeicoes=4),'Contagem de percurso.');
  WriteLn('PERCURSO_PASS',#9,Casos,#9,Portoes,#9,Rejeicoes);
end;

begin
  if ParamCount<>1 then Halt(2);
  if ParamStr(1)='intervalos' then Intervalos
  else if ParamStr(1)='percurso' then Percurso
  else Halt(2);
end.

program sonda_prefixos;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, Classes, BigInt, Stage33YearSelection, Stage33YearLimitPatch,
  Stage55PortoesEmTrechos, NormativeOracle;

const
  IDENTIDADE='PC-BRANCH-OBJECT-PASCAL-PORTUGUESE|prefixos-v2|src=3a24e82d194bbfa4b3a99104207f9ac92bbad74e|test=bb088bb404feb89edce6eb7a671abab887f406b2|F=-15055671';
  TAM=32;
  LIMITE_SONDA=94;
  MAX_BYTES=16384;

type
  TSeletorPrefixo=class(TSelecaoAnosPatch16)
  private
    FPos,FNeg:TPortoesExtra;
    FLotes,FSobreposicoes:Integer;
  public
    constructor Create; reintroduce;
    procedure Receber(L:TStrings; D:Integer);
    function Portao(K:Int64):TBigInt; override;
    function Comprimento(D:Integer):Integer;
    property Lotes:Integer read FLotes;
    property Sobreposicoes:Integer read FSobreposicoes;
  end;

procedure Exigir(Ok:Boolean; const S:string);
begin
  if not Ok then raise Exception.Create(S);
end;

function Cabecalho(D:Integer; N:Int64):string;
begin
  Result:=IDENTIDADE+'|D='+IntToStr(D)+'|primeiro='+IntToStr(N)+'|quantidade='+IntToStr(TAM);
end;

function Linha(D:Integer; N:Int64; V:Integer):string;
begin
  Result:='I|'+IntToStr(D)+'|'+IntToStr(N)+'|'+IntToStr(V);
end;

function IntervaloReferencia(D:Integer; N:Int64):Integer;
var Q:TBigInt; R:TSauceResult; F:TAnswerStream;
begin
  Q:=BigAddInt64(FoundationDay,D*N);
  R:=Sauce(FoundationDay,Q);
  F:=AskBowl(R,1,1);
  Result:=41+Integer(BigToInt64Exact(NormativeOracle.ChooseRank(F,BigFromInt64(922))));
end;

procedure Emitir(D:Integer; N:Int64);
var A:TLoteIntervalos; I:Integer;
begin
  if ((D<>1) and (D<>-1)) or (N<1) or (N>LIMITE_SONDA-TAM+1) then
    raise ERangeError.Create('Pedido de sonda fora do limite.');
  A:=CalcularLote(D,N,TAM);
  Exigir((A.Direcao=D) and (A.Primeiro=N) and (Length(A.Valores)=TAM),'Lote produtor divergente.');
  WriteLn(Cabecalho(D,N));
  for I:=0 to TAM-1 do WriteLn(Linha(D,N+I,A.Valores[I]));
end;

constructor TSeletorPrefixo.Create;
begin
  inherited Create;
  SetLength(FPos,1); SetLength(FNeg,1);
  FPos[0]:=BigFromInt64(FOUNDATION);
  FNeg[0]:=BigClone(FPos[0]);
  FLotes:=0; FSobreposicoes:=0;
end;

function TSeletorPrefixo.Comprimento(D:Integer):Integer;
begin
  if D=1 then Result:=Length(FPos)-1
  else if D=-1 then Result:=Length(FNeg)-1
  else raise ERangeError.Create('Sentido inválido.');
end;

function TSeletorPrefixo.Portao(K:Int64):TBigInt;
begin
  if (K < -Int64(Comprimento(-1))) or (K > Comprimento(1)) then
    raise ERangeError.Create('Portão sem prefixo confirmado.');
  if K>=0 then Result:=BigClone(FPos[K])
  else Result:=BigClone(FNeg[-K]);
end;

procedure TSeletorPrefixo.Receber(L:TStrings; D:Integer);
var Antigo,N,I,V,Indice:Integer; Novo:TPortoesExtra; P:TBigInt;
begin
  Antigo:=Comprimento(D);
  if Antigo=0 then N:=1 else N:=Antigo;
  if (N+TAM-1>LIMITE_SONDA) or (L.Count<>TAM+1) then
    raise ERangeError.Create('Tamanho de lote ou prefixo inválido.');
  if L[0]<>Cabecalho(D,N) then
    raise ERangeError.Create('Identidade, direção, início ou contagem inválidos.');
  { A sombra só se confirma depois da conferência independente de cada linha.
    Nenhum dia absoluto ou cursor externo é recebido. }
  SetLength(Novo,N+TAM);
  for I:=0 to Antigo do Novo[I]:=Portao(D*I);
  for I:=0 to TAM-1 do begin
    Indice:=N+I;
    V:=IntervaloReferencia(D,Indice);
    if (V<42) or (V>963) or (L[I+1]<>Linha(D,Indice,V)) then
      raise ERangeError.Create('Linha de intervalo rejeitada.');
    P:=BigAddInt64(Novo[Indice-1],D*V);
    if Indice<=Antigo then begin
      if BigCompare(P,Novo[Indice])<>0 then
        raise ERangeError.Create('Sobreposição de portão divergente.');
    end else Novo[Indice]:=P;
  end;
  if D=1 then FPos:=Novo else FNeg:=Novo;
  Inc(FLotes);
  if Antigo<>0 then Inc(FSobreposicoes);
end;

function LerLote(const Nome:string):TStringList;
var F:TFileStream;
begin
  Result:=TStringList.Create;
  try
    F:=TFileStream.Create(Nome,fmOpenRead or fmShareDenyWrite);
    try
      if (F.Size<1) or (F.Size>MAX_BYTES) then
        raise ERangeError.Create('Ficheiro de lote fora do orçamento.');
      Result.LoadFromStream(F);
    finally F.Free end;
  except Result.Free; raise end;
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
    and (Length(A.Candidatos)=Length(B.Candidatos)),'Seleção anual divergente.');
  for I:=0 to High(A.Candidatos) do
    Exigir(IgualPar(A.Candidatos[I],B.Candidatos[I]),'Família ordenada divergente.');
end;

procedure Verificar;
var L:array[1..6] of TStringList; X:TStringList; S:TSeletorPrefixo;
    Base:TSelecaoAnosPatch16; Cursor:TCursorEmTrechos;
    C:TBigInt; A,B:TSelecaoAno;
    I,D,J,Recusas,RecusasPortao,Selecoes,Portoes:Integer;
    V:string;
  procedure Recusar(T:TStrings; Sentido:Integer);
  var P,N,NL,NS:Integer; AP,AN:TBigInt; Falhou:Boolean;
  begin
    P:=S.Comprimento(1); N:=S.Comprimento(-1);
    NL:=S.Lotes; NS:=S.Sobreposicoes;
    AP:=S.Portao(P); AN:=S.Portao(-N);
    Falhou:=False;
    try S.Receber(T,Sentido); except on E:ERangeError do Falhou:=True end;
    Exigir(Falhou,'Lote adverso aceite.');
    Exigir((P=S.Comprimento(1)) and (N=S.Comprimento(-1)) and
      (NL=S.Lotes) and (NS=S.Sobreposicoes) and
      (BigCompare(AP,S.Portao(P))=0) and (BigCompare(AN,S.Portao(-N))=0),
      'Recusa alterou o prefixo.');
    Inc(Recusas);
  end;
  procedure RecusarPortao(K:Int64);
  var Falhou:Boolean; P:TBigInt;
  begin
    Falhou:=False;
    try P:=S.Portao(K); except on E:ERangeError do Falhou:=True end;
    Exigir(Falhou,'Portão não confirmado aceite.');
    Inc(RecusasPortao);
  end;
begin
  if ParamCount<>7 then Halt(2);
  for I:=1 to 6 do L[I]:=nil;
  X:=TStringList.Create; S:=TSeletorPrefixo.Create;
  Base:=TSelecaoAnosPatch16.Create;
  try
    for I:=1 to 6 do L[I]:=LerLote(ParamStr(I+1));
    Recusas:=0; RecusasPortao:=0; Selecoes:=0; Portoes:=0;
    Recusar(L[2],1); Recusar(L[4],1);
    S.Receber(L[1],1);
    RecusarPortao(33); RecusarPortao(-1);
    Recusar(L[1],1);
    X.Assign(L[2]); X[0]:=StringReplace(X[0],'src=3','src=4',[]); Recusar(X,1);
    X.Assign(L[2]); X[0]:=StringReplace(X[0],'|D=1|','|D=-1|',[]); Recusar(X,1);
    X.Assign(L[2]); X.Delete(1); Recusar(X,1);
    X.Assign(L[2]); X[2]:=X[1]; Recusar(X,1);
    X.Assign(L[2]); V:=Linha(1,32,42); if X[1]=V then V:=Linha(1,32,43);
    X[1]:=V; Recusar(X,1);
    X.Assign(L[2]); X.Exchange(1,2); Recusar(X,1);
    X.Assign(L[2]); X.Add('extra'); Recusar(X,1);
    X.Assign(L[2]); X[0]:=StringReplace(X[0],'|primeiro=32|','|primeiro=33|',[]); Recusar(X,1);
    S.Receber(L[2],1); S.Receber(L[3],1);
    for I:=4 to 6 do S.Receber(L[I],-1);
    Exigir((S.Lotes=6) and (S.Sobreposicoes=4) and
      (S.Comprimento(1)=94) and (S.Comprimento(-1)=94),'Cobertura incompleta.');
    for I:=-94 to 94 do begin
      Exigir(BigCompare(S.Portao(I),Base.Portao(I))=0,'Portão absoluto divergente.');
      WriteLn('P',#9,I,#9,BigToDecimal(S.Portao(I)));
      Inc(Portoes);
    end;
    C:=BigFromInt64(FOUNDATION);
    for D:=-1 to 1 do if D<>0 then begin
      Cursor:=TCursorEmTrechos.Create(S,C);
      try
        A:=Base.Year5000(C); Conferir(A,Cursor.Ler); Inc(Selecoes);
        for J:=1 to 3 do begin
          if D=1 then A:=Base.NextYear(C,A.Ano) else A:=Base.PreviousYear(C,A.Ano);
          Cursor.Andar(D,1); B:=Cursor.Ler; Conferir(A,B);
          Exigir(Cursor.Passos=J,'Contador de transições divergente.');
          WriteLn('A',#9,D,#9,J,#9,BigToDecimal(B.Ano.Numero),#9,
            B.Ano.Par.IndiceAbertura,#9,B.Ano.Par.IndiceFecho,#9,
            BigToDecimal(B.Contagem),#9,BigToDecimal(B.Rank));
          Inc(Selecoes);
        end;
      finally Cursor.Free end;
    end;
    Exigir((Recusas=11) and (RecusasPortao=2) and (Selecoes=8) and (Portoes=189),
      'Contagem de provas divergente.');
    WriteLn('PREFIXOS_PASS',#9,S.Lotes,#9,188,#9,S.Sobreposicoes,#9,
      Recusas,#9,RecusasPortao,#9,Portoes,#9,Selecoes);
  finally
    Base.Free; S.Free; X.Free;
    for I:=1 to 6 do L[I].Free;
  end;
end;

begin
  if ParamCount<1 then Halt(2);
  if (ParamStr(1)='emitir') and (ParamCount=3) then
    Emitir(StrToInt(ParamStr(2)),StrToInt64(ParamStr(3)))
  else if ParamStr(1)='verificar' then Verificar
  else Halt(2);
end.

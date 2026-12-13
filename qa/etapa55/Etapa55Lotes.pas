unit Etapa55Lotes;
{$mode objfpc}{$H+}{$codepage UTF8}
interface
uses SysUtils, Classes, BigInt, Stage33YearSelection, Stage55PortoesEmTrechos;
const
  LARGURA = 64;
  {$ifdef QA_CADEIA_V4}
  LOTES_NEGATIVOS = 720;
  {$else}
  LOTES_NEGATIVOS = 148;
  {$endif}
  TETO = 1+LOTES_NEGATIVOS*(LARGURA-1);
  {$ifdef QA_CADEIA_V4}
  RECUOS = 5001;
  {$else}
  RECUOS = 1025;
  {$endif}
  FATIA = 128;
  {$ifdef QA_CADEIA_V4}
  ORIGEM = 'PC-BRANCH-OBJECT-PASCAL-PORTUGUESE|v4|3a24e82d194bbfa4b3a99104207f9ac92bbad74e|bb088bb404feb89edce6eb7a671abab887f406b2|F=-15055671|C=-15055671|';
  {$else}
  ORIGEM = 'PC-BRANCH-OBJECT-PASCAL-PORTUGUESE|v3|3a24e82d194bbfa4b3a99104207f9ac92bbad74e|bb088bb404feb89edce6eb7a671abab887f406b2|F=-15055671|C=-15055671|';
  {$endif}
type
  EFaltaPortao = class(ERangeError);
  TPrefixos = class(TSelecaoAnosPatch16)
  private
    FPos,FNeg:TPortoesExtra;
    FN,FP,FAte:Integer;
    procedure Anexar(D,N:Integer; P,R:TStrings);
  public
    constructor Create; reintroduce;
    procedure Reconstituir(Adversos:Boolean);
    procedure JanelaAntiga(Ativa:Boolean);
    function Portao(K:Int64):TBigInt; override;
  end;
procedure Exigir(Ok:Boolean; const Msg:string);
function Identidade:string;
procedure Produzir(D,N:Integer; Referencia:Boolean);
function LerLimitado(const Nome:string; Limite:Int64):TStringList;

implementation
uses NormativeOracle;
procedure Exigir(Ok:Boolean; const Msg:string);
begin
  if not Ok then raise EConvertError.Create(Msg);
end;

function Identidade:string;
var S:string; I:Integer;
begin
  S:=GetEnvironmentVariable('GITHUB_SHA');
  Exigir(Length(S)=40,'SHA da execução ausente.');
  for I:=1 to 40 do Exigir(S[I] in ['0'..'9','a'..'f'],'SHA inválido.');
  Result:=ORIGEM+S+'|'+GetEnvironmentVariable('GITHUB_RUN_ID')+'|1';
  Exigir((GetEnvironmentVariable('GITHUB_RUN_ID')<>'') and
    (GetEnvironmentVariable('GITHUB_RUN_ATTEMPT')='1'),'Origem da execução inválida.');
end;

function LerLimitado(const Nome:string; Limite:Int64):TStringList;
var F:TFileStream; S:RawByteString;
begin
  Result:=TStringList.Create;
  try
    F:=TFileStream.Create(Nome,fmOpenRead or fmShareDenyWrite);
    try
      Exigir((F.Size>0) and (F.Size<=Limite),'Tamanho de prova inválido.');
      SetLength(S,F.Size);
      F.ReadBuffer(S[1],Length(S));
      Exigir((S[Length(S)]=#10) and (Pos(#0,S)=0) and (Pos(#13,S)=0),
        'Codificação da prova inválida.');
      Result.Text:=S;
      Exigir(Result.Text=S,'Linhas não canónicas.');
    finally F.Free end;
  except Result.Free; raise end;
end;

function Cabecalho(D,N:Integer):string;
begin
  Result:='H|'+Identidade+'|'+IntToStr(D)+'|'+IntToStr(N)+'|'+IntToStr(LARGURA);
end;

function Linha(D,N,V:Integer):string;
begin
  Result:='I|'+IntToStr(D*N)+'|'+IntToStr(V);
end;

procedure Produzir(D,N:Integer; Referencia:Boolean);
var L:TLoteIntervalos; I,V:Integer; R:TSauceResult; B:TAnswerStream;
begin
  Exigir(((D=1) and (N=1)) or ((D=-1) and (N>=1) and
    (N<=TETO-LARGURA+1) and ((N-1) mod (LARGURA-1)=0)),'Pedido fora da matriz.');
  if not Referencia then begin
    L:=CalcularLote(D,N,LARGURA);
    Exigir((L.Direcao=D) and (L.Primeiro=N) and (Length(L.Valores)=LARGURA),
      'Lote produzido com identidade incorreta.');
  end;
  WriteLn(Cabecalho(D,N));
  for I:=0 to LARGURA-1 do begin
    if Referencia then begin
      R:=NormativeOracle.Sauce(FoundationDay,BigAddInt64(FoundationDay,D*(N+I)));
      B:=NormativeOracle.AskBowl(R,1,1);
      V:=41+Integer(BigToInt64Exact(NormativeOracle.ChooseRank(B,BigFromInt64(922))));
    end else V:=L.Valores[I];
    Exigir((V>=42) and (V<=963),'Intervalo inválido.');
    WriteLn(Linha(D,N+I,V));
  end;
end;

constructor TPrefixos.Create;
begin
  inherited Create;
  SetLength(FPos,LARGURA+1); SetLength(FNeg,TETO+1);
  FPos[0]:=BigFromInt64(FOUNDATION); FNeg[0]:=BigClone(FPos[0]);
  FN:=0; FP:=0; FAte:=TETO;
end;

procedure TPrefixos.JanelaAntiga(Ativa:Boolean);
begin
  if Ativa then FAte:=MAX_GATE_INDEX else FAte:=TETO;
end;

function TPrefixos.Portao(K:Int64):TBigInt;
begin
  if (K < -Int64(FN)) or (K > FP) or (K < -Int64(FAte)) then
    raise EFaltaPortao.Create(IntToStr(K));
  if K<0 then Result:=BigClone(FNeg[-K]) else Result:=BigClone(FPos[K]);
end;

procedure TPrefixos.Anexar(D,N:Integer; P,R:TStrings);
var I,Antigo,V:Integer; S:array[0..LARGURA] of TBigInt; L:string;
begin
  if D=1 then Antigo:=FP else Antigo:=FN;
  Exigir(((D=1) and (Antigo=0)) or ((D=-1) and (FP=LARGURA)),
    'Direção ou ordem de lotes inválida.');
  Exigir((N>=1) and (N<=TETO-LARGURA+1) and
    (((Antigo=0) and (N=1)) or ((Antigo>0) and (N=Antigo))),
    'Lote fora da sequência.');
  Exigir((P.Count=LARGURA+1) and (R.Count=P.Count),'Lote incompleto.');
  Exigir((P[0]=Cabecalho(D,N)) and (P[0]=R[0]),'Proveniência do lote divergente.');
  S[0]:=Portao(D*(N-1));
  for I:=1 to LARGURA do begin
    L:=P[I];
    Exigir(L=R[I],'Divergência entre produtor e oráculo.');
    V:=StrToInt(Copy(L,LastDelimiter('|',L)+1,Length(L)));
    Exigir((V>=42) and (V<=963) and (L=Linha(D,N+I-1,V)),'Linha fora do contrato.');
    S[I]:=BigAddInt64(S[I-1],D*V);
    if (Antigo>0) and (I=1) then
      Exigir(BigCompare(S[I],Portao(D*Antigo))=0,'Portão de sobreposição divergente.');
  end;
  { Nenhum extremo se torna visível antes da validação integral. }
  for I:=1 to LARGURA do
    if D=1 then FPos[N+I-1]:=S[I] else FNeg[N+I-1]:=S[I];
  if D=1 then FP:=N+LARGURA-1 else FN:=N+LARGURA-1;
end;

procedure TPrefixos.Reconstituir(Adversos:Boolean);
var P,R,X:TStringList; D,N,J,Recusas:Integer; Nome:string;
  procedure Recusar(Sentido,Inicio:Integer; A,B:TStrings);
  var AntesN,AntesP,I:Integer; Dias:TPortoesExtra; Erro:Boolean;
  begin
    AntesN:=FN; AntesP:=FP;
    SetLength(Dias,FN+FP+1);
    for I:=-FN to FP do Dias[I+FN]:=Portao(I);
    Erro:=False;
    try Anexar(Sentido,Inicio,A,B); except on E:EConvertError do Erro:=True end;
    Exigir(Erro and (FN=AntesN) and (FP=AntesP),'Falha na rejeição atómica.');
    for I:=-FN to FP do
      Exigir(BigCompare(Dias[I+FN],Portao(I))=0,'Prefixo alterado na recusa.');
    Inc(Recusas);
  end;
begin
  Exigir((FN=0) and (FP=0),'É obrigatório partir da fundação.');
  Recusas:=0;
  for J:=0 to LOTES_NEGATIVOS do begin
    if J=0 then begin D:=1; N:=1 end
    else begin D:=-1; N:=1+(J-1)*(LARGURA-1) end;
    Nome:='evidence/lotes/'+IntToStr(J);
    P:=LerLimitado(Nome+'.p.tsv',16384);
    try
      R:=LerLimitado(Nome+'.r.tsv',16384);
      try
        if Adversos and (J=2) then begin
          X:=TStringList.Create;
          try
            Recusar(1,N,P,R); Recusar(D,1,P,R); Recusar(D,N+1,P,R);
            X.Assign(P); X[0]:=X[0]+'x'; Recusar(D,N,X,X);
            X.Assign(P); X[0]:=StringReplace(X[0],'C=-15055671','C=-15055670',[]); Recusar(D,N,X,X);
            X.Assign(P); X.Delete(2); Recusar(D,N,X,X);
            X.Assign(P); X.Exchange(3,4); Recusar(D,N,X,X);
            X.Assign(P); X[4]:=X[3]; Recusar(D,N,X,X);
            X.Assign(P); X[1]:=Linha(D,N,42);
            if X[1]=P[1] then X[1]:=Linha(D,N,43);
            Recusar(D,N,X,X);
            X.Assign(P); X[LARGURA]:=X[LARGURA]+'1'; Recusar(D,N,P,X);
            X.Assign(P); X[LARGURA]:=Linha(D,N+LARGURA-1,964); Recusar(D,N,X,X);
          finally X.Free end;
        end;
        Anexar(D,N,P,R);
      finally R.Free end;
    finally P.Free end;
  end;
  Exigir((FN=TETO) and (FP=LARGURA),'Prefixo insuficiente.');
  if Adversos then Exigir(Recusas=11,'Recusas de lote incompletas.');
end;
end.

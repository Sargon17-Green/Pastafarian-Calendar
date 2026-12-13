program validar_agenda;
{$mode objfpc}{$H+}{$codepage UTF8}
uses SysUtils, Classes;

{ Auditoria posterior. Nenhum dado deste programa regressa ao gerador. }
const
  FUNDACAO=-15055671;
  MODULO='170141183460469231731687303715884105727';
  ORIGEM='PC-BRANCH-OBJECT-PASCAL-PORTUGUESE|v4|3a24e82d194bbfa4b3a99104207f9ac92bbad74e|'+
    'bb088bb404feb89edce6eb7a671abab887f406b2|F=-15055671|C=-15055671|'+
    'c2606bae5fed719e0276ecbac3ad798d843f01e0|49106282877|1';
  ULTIMO=5001;
var
  Portoes:array[-45361..64] of Integer;

procedure Exigir(Ok:Boolean; const Mensagem:string);
begin
  if not Ok then raise EConvertError.Create(Mensagem);
end;

procedure ContarFicheiros(const Pasta:string; Esperados:Integer);
var Busca:TSearchRec; N:Integer;
begin
  N:=0;
  if FindFirst(Pasta+'*.tsv',faAnyFile,Busca)=0 then
    try
      repeat Inc(N) until FindNext(Busca)<>0;
    finally FindClose(Busca) end;
  Exigir(N=Esperados,'Quantidade de ficheiros divergente em '+Pasta);
end;

procedure Ler(L:TStringList; const Nome:string; Quantidade:Integer);
var F:TFileStream; S:RawByteString;
begin
  F:=TFileStream.Create(Nome,fmOpenRead or fmShareDenyWrite);
  try
    Exigir((F.Size>0) and (F.Size<=1048576),'Erro de tamanho em '+Nome);
    SetLength(S,F.Size);
    F.ReadBuffer(S[1],Length(S));
    Exigir((S[Length(S)]=#10) and (Pos(#13,S)=0) and (Pos(#0,S)=0) and
      (Pos('"',S)=0),'Erro de formato em '+Nome);
    L.Text:=S;
    Exigir((L.Count=Quantidade) and (L.Text=S),'Linhas em falta ou excedentes em '+Nome);
  finally F.Free end;
end;

procedure CompararV5(Fluxos:TStringList);
var Parte:TStringList; D,N,I:Integer;
begin
  ContarFicheiros('referencia/perguntas/',40);
  Ler(Fluxos,'producao/fluxos.tsv',ULTIMO+1);
  Parte:=TStringList.Create;
  try
    D:=0;
    while D<=ULTIMO do begin
      N:=128;
      if D+N>ULTIMO+1 then N:=ULTIMO+1-D;
      Ler(Parte,'referencia/perguntas/'+IntToStr(D)+'.tsv',N);
      for I:=0 to N-1 do
        Exigir(Fluxos[D+I]=Parte[I],'Fluxo diferente da V5 no passo '+IntToStr(D+I));
      Inc(D,N);
    end;
    Exigir(D=Fluxos.Count,'Concatenação incompleta.');
  finally Parte.Free end;
end;

function Inteiro(const S:string):Integer;
begin
  Result:=StrToInt(S);
  Exigir(IntToStr(Result)=S,'Inteiro não canónico.');
end;

function Resto(const S:string; N:Integer):Integer;
var I:Integer;
begin
  Result:=0;
  for I:=1 to Length(S) do begin
    Exigir(S[I] in ['0'..'9'],'Algarismo inválido.');
    Result:=(10*Result+Ord(S[I])-Ord('0')) mod N;
  end;
end;

{ A cauda rejeitada tem r=M mod N valores. Para N até 512 basta
  comparar o prefixo de M e os últimos seis algarismos, pois 105727>r.
  Qualquer resposta rejeitada avança unidade a unidade no anel. }
function Posicao(const Primeiro,Sentido:string; N:Integer):Integer;
var Tam,Inicio,Fim,Valor,Passo:Integer;
begin
  Tam:=Length(MODULO);
  Exigir((Length(Primeiro)>0) and (Length(Primeiro)<=Tam),'Tamanho da resposta.');
  Exigir((Primeiro[1]<>'0') and ((Length(Primeiro)<Tam) or
    (CompareStr(Primeiro,MODULO)<=0)),'Resposta fora do anel.');
  Exigir((Sentido='1') or (Sentido='-1'),'Sentido inválido.');
  Result:=Resto(Primeiro,N);
  if Result=0 then Result:=N;
  if (Length(Primeiro)<Tam) or (Copy(Primeiro,1,Tam-6)<>Copy(MODULO,1,Tam-6)) then Exit;
  Fim:=StrToInt(Copy(MODULO,Tam-5,6));
  Inicio:=Fim-Resto(MODULO,N);
  Valor:=StrToInt(Copy(Primeiro,Tam-5,6));
  Passo:=StrToInt(Sentido);
  while Valor>Inicio do begin
    Inc(Valor,Passo);
    if Valor>Fim then Exit(1);
    if Valor=Inicio then Exit(N);
  end;
end;

procedure Registar(K,Dia:Integer);
begin
  Exigir((K>=Low(Portoes)) and (K<=High(Portoes)),'Índice fora do prefixo.');
  Exigir((Dia>=FUNDACAO-45361*963) and (Dia<=FUNDACAO+64*963),'Dia fora do prefixo.');
  if Portoes[K]=0 then Portoes[K]:=Dia;
  Exigir(Portoes[K]=Dia,'Portão com dias diferentes.');
end;

procedure ConfirmarV4(Fluxos:TStringList);
var
  Trecho,A,P:TStringList;
  J,D,F,I,N,R,K,H,IA,IFe,DA,DF,Duracao,Anterior,Esquerda:Integer;
  Pergunta,Fecho,Selo,Total,Passos,Costuras:Integer;
  Ultima:string;
begin
  ContarFicheiros('entrada/trechos/',6);
  Trecho:=TStringList.Create; A:=TStringList.Create; P:=TStringList.Create;
  try
    A.StrictDelimiter:=True; A.Delimiter:=#9;
    P.StrictDelimiter:=True; P.Delimiter:=#9;
    Passos:=0; Total:=0; Costuras:=0; Ultima:='';
    Pergunta:=FUNDACAO; Fecho:=0; Registar(0,FUNDACAO);
    for J:=0 to 5 do begin
      D:=J*896; F:=D+895; if F>ULTIMO then F:=ULTIMO;
      Ler(Trecho,'entrada/trechos/'+IntToStr(J)+'.tsv',F-D+4);
      Exigir(Trecho[0]='H'+#9+ORIGEM+#9+IntToStr(J)+#9+IntToStr(D)+#9+
        IntToStr(F)+#9+'45361','Cabeçalho V4 divergente.');
      if J=0 then Exigir(Trecho[1]='ORIGEM','Início da cadeia.')
      else begin
        Exigir(Trecho[1]='S'+#9+Ultima,'Sobreposição anual incorreta.');
        Inc(Costuras);
      end;
      for I:=D to F do begin
        Ultima:=Trecho[I-D+2];
        Exigir((I=Passos) and (Length(Ultima)<=32768) and
          (Length(Fluxos[I])<=128),'Cobertura ou extensão de linha.');
        A.DelimitedText:=Ultima;
        P.DelimitedText:=Fluxos[I];
        Exigir((A.Count>=15) and (P.Count=5),'Número de campos.');
        Exigir((A[0]='A') and (A[1]=IntToStr(I)) and
          (A[2]=IntToStr(5000-I)),'Numeração anual.');
        if I=0 then Selo:=10 else Selo:=12;
        Exigir((P[0]=IntToStr(FUNDACAO)) and (P[1]=IntToStr(Pergunta)) and
          (P[2]=IntToStr(Selo)) and (A[3]=P[1]) and (A[4]=P[2]),
          'Pergunta ou selo divergente no passo '+IntToStr(I));
        N:=Inteiro(A[5]); R:=Inteiro(A[6]);
        Exigir((N>=1) and (N<=512) and (R>=1) and (R<=N),'Limites da escolha.');
        Exigir((A.Count=11+4*N) and (Posicao(P[3],P[4],N)=R),'Posição do fluxo.');
        for K:=0 to 3 do
          Exigir(A[7+K]=A[11+4*(R-1)+K],'Par escolhido fora da posição.');
        Anterior:=0; Esquerda:=0;
        for K:=1 to N do begin
          H:=11+4*(K-1);
          IA:=Inteiro(A[H]); IFe:=Inteiro(A[H+1]);
          DA:=Inteiro(A[H+2]); DF:=Inteiro(A[H+3]);
          Registar(IA,DA); Registar(IFe,DF);
          Duracao:=DF-DA;
          Exigir((IFe-IA>=6) and (IFe-IA<=137) and (Duracao>=252) and
            (Duracao<=5778) and (Duracao>=(IFe-IA)*42) and (Duracao<=(IFe-IA)*963),
            'Dimensão de candidato inválida.');
          Exigir((Duracao>Anterior) or ((Duracao=Anterior) and (DA>Esquerda)),
            'Família fora de ordem.');
          if I=0 then
            Exigir((N=43) and (IA<0) and (IFe>=0) and (DA<FUNDACAO) and
              (DF>=FUNDACAO),'Família da âncora.')
          else
            Exigir((IFe=Fecho) and (DF=Pergunta) and (IA=Fecho-5-K),
              'Descontinuidade anual.');
          Anterior:=Duracao; Esquerda:=DA;
        end;
        Fecho:=Inteiro(A[7]); Pergunta:=Inteiro(A[9]);
        Inc(Passos); Inc(Total,N);
      end;
      Exigir(Trecho[Trecho.Count-1]='T'+#9+IntToStr(F)+#9+IntToStr(Total),
        'Total acumulado divergente.');
    end;
    Exigir((Passos=5002) and (Total=30211) and (Costuras=5),'Balanço da agenda.');
    WriteLn('AGENDA_PASS',#9,Passos,#9,Total,#9,Costuras);
  finally P.Free; A.Free; Trecho.Free end;
end;

var Fluxos:TStringList;
begin
  if ParamCount<>0 then Halt(2);
  Fluxos:=TStringList.Create;
  try
    CompararV5(Fluxos);
    ConfirmarV4(Fluxos);
  finally Fluxos.Free end;
end.

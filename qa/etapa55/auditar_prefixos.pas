program auditar_prefixos;
{$mode objfpc}{$H+}{$codepage UTF8}
uses SysUtils, Classes;

{ Receção da prova V6. O transporte confere os resumos SHA256 antes
  desta leitura. Depois da exportação, validar_agenda da V6 confronta
  os cinco campos com a V5 e audita cada seleção da V4. }
const
  TOTAL=5002;
  LARGURA=448;
  EXTENSOES=12;
  RECUSAS=5;
  DESTINO='producao/fluxos.tsv';
  PROVISORIO='producao/fluxos.tsv.parcial';

procedure Exigir(Ok:Boolean; const Motivo:string);
begin
  if not Ok then raise EConvertError.Create(Motivo);
end;

procedure Contar(const Padrao:string; Quantidade:Integer);
var R:TSearchRec; N:Integer;
begin
  N:=0;
  if FindFirst(Padrao,faAnyFile,R)=0 then
    try
      repeat
        Exigir((R.Attr and faDirectory)=0,'Pasta inesperada em '+Padrao);
        Inc(N);
      until FindNext(R)<>0;
    finally FindClose(R) end;
  Exigir(N=Quantidade,'Cobertura divergente em '+Padrao);
end;

function Ler(const Nome:string; Linhas:Integer; Fluxos:Boolean):RawByteString;
var F:TFileStream; I,Inicio,N,Separadores:Integer;
begin
  F:=TFileStream.Create(Nome,fmOpenRead or fmShareDenyWrite);
  try
    Exigir((F.Size>0) and (F.Size<=Linhas*128),'Erro de tamanho em '+Nome);
    SetLength(Result,F.Size);
    F.ReadBuffer(Result[1],Length(Result));
  finally F.Free end;
  Inicio:=1; N:=0; Separadores:=0;
  for I:=1 to Length(Result) do
    case Result[I] of
      #10:begin
        Exigir((I>Inicio) and (I-Inicio<128),'Erro de linha em '+Nome);
        if Fluxos then Exigir(Separadores=4,'Campos do fluxo em '+Nome);
        Inicio:=I+1; Inc(N); Separadores:=0;
      end;
      #9:begin
        Exigir((I>Inicio) and (I<Length(Result)),'Campo vazio em '+Nome);
        Exigir(not (Result[I+1] in [#9,#10]),'Campo em falta em '+Nome);
        Inc(Separadores);
      end;
      ' '..'~':if Fluxos then
        Exigir(Result[I] in ['0'..'9','-'],'Erro no formato decimal em '+Nome);
      else raise EConvertError.Create('Erro de formato em '+Nome);
    end;
  Exigir((Inicio=Length(Result)+1) and (N=Linhas),'Falta LF ou cobertura em '+Nome);
end;

procedure VerificarRecusas;
const
  Tipos:array[0..4] of string=('incompleto','pergunta','selo','sentido','excesso');
  Contagens:array[0..4] of Integer=(447,1,0,0,448);
var L:TStringList; I,N:Integer; Prefixo,S:string;
begin
  L:=TStringList.Create;
  try
    L.Text:=Ler('campanha/recusas.tsv',RECUSAS,False);
    for I:=0 to RECUSAS-1 do begin
      Prefixo:=Tipos[I]+#9+'3'+#9;
      S:=Copy(L[I],Length(Prefixo)+1,Length(L[I]));
      { Conferir os totais realmente observados no artefacto da V6. }
      N:=StrToInt(S);
      Exigir((N=Contagens[I]) and (L[I]=Prefixo+IntToStr(N)),
        'Recusa divergente em '+Tipos[I]);
    end;
  finally L.Free end;
  Exigir(Ler('campanha/validar.tsv',1,False)='AGENDA_PASS'+#9+'5002'+#9+'30211'+#9+'5'+#10,
    'A validação da agenda não foi confirmada na V6.');
  Exigir(Ler('campanha/resultado.txt',1,False)='DESCOBERTA_SEM_AGENDA_PASS'+#10,
    'Resultado da V6 divergente.');
end;

function Reconstituir:RawByteString;
var L:TStringList; J,I,Inicio,Fim:Integer; Nome:string; Atual:RawByteString;
begin
  Contar('campanha/percurso-*.tsv',EXTENSOES);
  L:=TStringList.Create;
  try
    L.Text:=Ler('campanha/prefixos.sha256',EXTENSOES,False);
    Result:=''; Inicio:=0;
    for J:=0 to EXTENSOES-1 do begin
      Fim:=Inicio+LARGURA;
      if Fim>TOTAL then Fim:=TOTAL;
      Exigir((Inicio=J*LARGURA) and (Fim>Inicio),'Extensão inválida.');
      Nome:='percurso-'+IntToStr(Inicio)+'.tsv';
      Exigir(Copy(L[J],65,Length(L[J]))='  evidence/'+Nome,'Ordem do manifesto V6.');
      for I:=1 to 64 do
        Exigir(L[J][I] in ['0'..'9','a'..'f'],'Resumo malformado em '+Nome);
      Atual:=Ler('campanha/'+Nome,Fim,True);
      Exigir((Length(Atual)>Length(Result)) and (Copy(Atual,1,Length(Result))=Result),
        'Prefixo anterior alterado em '+Nome);
      Result:=Atual;
      Inicio:=Fim;
    end;
    Exigir(Inicio=TOTAL,'Último prefixo incompleto.');
  finally L.Free end;
end;

procedure ConfrontarBlocos(const Dados:RawByteString);
var Inicio,N,P:Integer; Bloco:RawByteString;
begin
  Contar('referencia/perguntas/*.tsv',40);
  Inicio:=0; P:=1;
  while Inicio<TOTAL do begin
    N:=128;
    if Inicio+N>TOTAL then N:=TOTAL-Inicio;
    Bloco:=Ler('referencia/perguntas/'+IntToStr(Inicio)+'.tsv',N,True);
    Exigir(Copy(Dados,P,Length(Bloco))=Bloco,'Bloco V5 divergente em '+IntToStr(Inicio));
    Inc(P,Length(Bloco)); Inc(Inicio,N);
  end;
  Exigir(P=Length(Dados)+1,'Dados excedentes no prefixo final.');
end;

procedure Exportar(const Dados:RawByteString);
var F:TFileStream;
begin
  if not DirectoryExists('producao') then
    Exigir(CreateDir('producao'),'Não foi possível criar a pasta de produção.');
  Exigir(not FileExists(DESTINO) and not FileExists(PROVISORIO),
    'Já existe uma saída neste diretório.');
  F:=TFileStream.Create(PROVISORIO,fmCreate);
  try
    F.WriteBuffer(Dados[1],Length(Dados));
  finally F.Free end;
  Exigir(Ler(PROVISORIO,TOTAL,True)=Dados,'Relitura da exportação divergente.');
  Exigir(RenameFile(PROVISORIO,DESTINO),'Não foi possível confirmar a exportação.');
end;

var Dados:RawByteString;
begin
  if ParamCount<>0 then Halt(2);
  VerificarRecusas;
  Dados:=Reconstituir;
  ConfrontarBlocos(Dados);
  Exportar(Dados);
  WriteLn('PREFIXOS_PASS',#9,EXTENSOES,#9,TOTAL,#9,RECUSAS);
end.

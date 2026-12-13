program sonda_cadeia;
{$mode objfpc}{$H+}{$codepage UTF8}
uses SysUtils, Classes, BigInt, Stage33YearSelection, Stage33YearLimitPatch,
  Stage55PortoesEmTrechos, Etapa55Lotes, Etapa55FamiliaIndependente;

function Campos(const P:TCandidatoAno):string;
begin
  Result:=#9+IntToStr(P.IndiceAbertura)+#9+IntToStr(P.IndiceFecho)+#9+
    BigToDecimal(P.Abertura)+#9+BigToDecimal(P.Fecho);
end;

function LinhaAno(Passo:Integer; const A:TSelecaoAno):string;
var I:Integer;
begin
  Result:='A'+#9+IntToStr(Passo)+#9+BigToDecimal(A.Ano.Numero)+#9+
    BigToDecimal(A.Pergunta)+#9+IntToStr(A.Selo)+#9+BigToDecimal(A.Contagem)+#9+
    BigToDecimal(A.Rank)+Campos(A.Ano.Par);
  for I:=0 to High(A.Candidatos) do Result:=Result+Campos(A.Candidatos[I]);
end;

function LerAno(const Linha:string; Passo:Integer):TSelecaoAno;
var T:TStringList; I,N:Integer;
  function Par(K:Integer):TCandidatoAno;
  begin
    Result.IndiceAbertura:=StrToInt64(T[K]);
    Result.IndiceFecho:=StrToInt64(T[K+1]);
    Result.Abertura:=BigFromDecimal(T[K+2]);
    Result.Fecho:=BigFromDecimal(T[K+3]);
  end;
begin
  Exigir(Length(Linha)<=32768,'Linha anual demasiado extensa.');
  T:=TStringList.Create;
  try
    T.StrictDelimiter:=True; T.Delimiter:=#9; T.DelimitedText:=Linha;
    Exigir(T.Count>=15,'Faltam campos da seleção.');
    N:=StrToInt(T[5]);
    Exigir((N>=1) and (N<=512) and (T.Count=11+4*N),'Família incompleta.');
    Result.Ano.Numero:=BigFromDecimal(T[2]);
    Result.Pergunta:=BigFromDecimal(T[3]);
    Result.Selo:=StrToInt(T[4]);
    Result.Contagem:=BigFromInt64(N);
    Result.Rank:=BigFromDecimal(T[6]);
    Result.Ano.Par:=Par(7);
    SetLength(Result.Candidatos,N);
    for I:=0 to N-1 do Result.Candidatos[I]:=Par(11+4*I);
    Exigir(LinhaAno(Passo,Result)=Linha,'Recibo anual fora de ordem ou formato.');
  finally T.Free end;
end;

{$ifdef QA_CADEIA_V4}
{$I cadeia_integral.inc}
{$else}
procedure Coordenar;
var S:TPrefixos; Cursor:TCursorEmTrechos; A,B:TSelecaoAno;
    I,Total,Recusas:Integer; Fecho:Int64; Erro:Boolean; Antes:string;
  procedure Recusar(const Alterada:TSelecaoAno; Limite:Int64; Molho:Boolean);
  var Falhou:Boolean;
  begin
    Falhou:=False;
    try VerificarFamilia(Alterada,I,Limite,@S.Portao,Molho);
    except on E:EConvertError do Falhou:=True end;
    Exigir(Falhou,'Seleção alterada aceite.');
    Inc(Recusas);
  end;
begin
  S:=TPrefixos.Create;
  try
    S.Reconstituir(True);
    Cursor:=TCursorEmTrechos.Create(S,BigFromInt64(FOUNDATION));
    try
      Fecho:=0; Total:=0; Recusas:=0;
      WriteLn('H',#9,Identidade,#9,TETO,#9,RECUOS);
      for I:=0 to RECUOS do begin
        if I>0 then Cursor.Andar(-1,1);
        A:=Cursor.Ler;
        Exigir(Cursor.Passos=I,'Contador de passos divergente.');
        VerificarFamilia(A,I,Fecho,@S.Portao,False);
        if I=0 then begin
          Exigir((Length(A.Candidatos)=43) and (A.Ano.Par.IndiceAbertura=-4)
            and (A.Ano.Par.IndiceFecho=4),'Âncora divergente.');
          Antes:=LinhaAno(I,A);
          Erro:=False;
          try Cursor.Andar(-1,1025); except on E:ERangeError do Erro:=True end;
          Exigir(Erro and (Cursor.Passos=0) and (LinhaAno(I,Cursor.Ler)=Antes),
            'Um trecho acima do limite foi aceite.');
          B:=Cursor.Ler; B.Pergunta:=BigAddInt64(B.Pergunta,1); Recusar(B,Fecho,False);
          B:=Cursor.Ler; Inc(B.Selo); Recusar(B,Fecho,False);
          B:=Cursor.Ler; B.Ano.Numero:=BigFromInt64(4999); Recusar(B,Fecho,False);
          B:=Cursor.Ler; B.Candidatos[High(B.Candidatos)]:=B.Candidatos[0]; Recusar(B,Fecho,False);
          B:=Cursor.Ler; SetLength(B.Candidatos,Length(B.Candidatos)-1); Recusar(B,Fecho,False);
          B:=Cursor.Ler; B.Rank:=BigOne;
          if BigCompare(B.Rank,A.Rank)=0 then B.Rank:=BigFromInt64(2);
          B.Ano.Par:=B.Candidatos[BigToInt64Exact(B.Rank)-1];
          Recusar(B,Fecho,True);
          Exigir(LinhaAno(I,Cursor.Ler)=Antes,'Mutação escapou da cópia da escolha.');
        end;
        if I=1 then Recusar(A,Fecho-1,False);
        if I=480 then begin
          Exigir((A.Ano.Par.IndiceAbertura=-4088) and
            (BigCompare(A.Ano.Par.Abertura,BigFromInt64(-17092257))=0),
            'Previsão do limite histórico divergente.');
          S.JanelaAntiga(True); Antes:=LinhaAno(I,A); Erro:=False;
          try
            try Cursor.Andar(-1,1);
            except on E:EFaltaPortao do Erro:=E.Message='-4097' end;
            Exigir(Erro and (Cursor.Passos=I) and (LinhaAno(I,Cursor.Ler)=Antes),
              'Falta de sentinela alterou a escolha.');
          finally S.JanelaAntiga(False) end;
        end;
        if I=482 then Exigir(A.Ano.Par.IndiceAbertura < -4096,'Faltou cruzar a janela.');
        WriteLn(LinhaAno(I,A));
        Inc(Total,Length(A.Candidatos));
        Fecho:=A.Ano.Par.IndiceAbertura;
      end;
      Exigir((Recusas=7) and (Cursor.Passos=RECUOS),'Controlos incompletos.');
      WriteLn('CADEIA_PASS',#9,LOTES_NEGATIVOS+1,#9,TETO+LARGURA,#9,
        LOTES_NEGATIVOS-1,#9,11,#9,Recusas,#9,2,#9,RECUOS,#9,Total);
    finally Cursor.Free end;
  finally S.Free end;
end;

procedure Auditar(Inicio:Integer);
var S:TPrefixos; L:TStringList; I,Fim,Total:Integer; A:TSelecaoAno; Fecho:Int64;
begin
  Exigir((Inicio>=0) and (Inicio<=RECUOS) and (Inicio mod FATIA=0),
    'Fatia fora da matriz.');
  Fim:=Inicio+FATIA-1;
  if Fim>RECUOS then Fim:=RECUOS;
  S:=TPrefixos.Create;
  try
    S.Reconstituir(False);
    L:=LerLimitado('evidence/anos.tsv',8388608);
    try
      Exigir((L.Count=RECUOS+3) and
        (L[0]='H'+#9+Identidade+#9+IntToStr(TETO)+#9+IntToStr(RECUOS)),
        'Cabeçalho ou cobertura anual inválida.');
      Fecho:=0; Total:=0;
      { Cada auditor lê a prova desde 5000. Os dados lidos nunca entram
        no cursor de produção. A união das fatias cobre todas as posições. }
      for I:=0 to RECUOS do begin
        A:=LerAno(L[I+1],I);
        VerificarFamilia(A,I,Fecho,@S.Portao,(I>=Inicio) and (I<=Fim));
        Fecho:=A.Ano.Par.IndiceAbertura;
        Inc(Total,Length(A.Candidatos));
      end;
      Exigir(L[RECUOS+2]='CADEIA_PASS'+#9+'149'+#9+'9389'+#9+'147'+#9+'11'+#9+
        '7'+#9+'2'+#9+IntToStr(RECUOS)+#9+IntToStr(Total),'Fecho do recibo inválido.');
      WriteLn('FATIA_PASS',#9,Inicio,#9,Fim,#9,Fim-Inicio+1,#9,Total);
    finally L.Free end;
  finally S.Free end;
end;

{$endif}
begin
  if (ParamCount=3) and ((ParamStr(1)='produzir') or (ParamStr(1)='referencia')) then
    Produzir(StrToInt(ParamStr(2)),StrToInt(ParamStr(3)),ParamStr(1)='referencia')
  {$ifdef QA_CADEIA_V4}
  else if (ParamCount=2) and (ParamStr(1)='trecho') then Trecho(StrToInt(ParamStr(2)))
  else if (ParamCount=3) and (ParamStr(1)='fatia') then FatiaIntegral(StrToInt(ParamStr(2)),StrToInt(ParamStr(3)))
  else if (ParamCount=1) and (ParamStr(1)='concluir') then Concluir
  {$else}
  else if (ParamCount=1) and (ParamStr(1)='coordenar') then Coordenar
  else if (ParamCount=2) and (ParamStr(1)='auditar') then Auditar(StrToInt(ParamStr(2)))
  {$endif}
  else Halt(2);
end.

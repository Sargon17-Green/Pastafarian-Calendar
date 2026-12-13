program inverter_distante;
{$mode objfpc}{$H+}{$codepage UTF8}
{$ifndef QA_ETAPA55_TRECHOS}
  {$fatal A inversao distante exige QA_ETAPA55_TRECHOS}
{$endif}
uses cthreads, Classes, SysUtils, BigInt, NormativeOracle, NormativeCalendarOracle,
  Etapa55Estrutura, Etapa55Inversao, Etapa55Anel;

const
  SHA_V4='c2606bae5fed719e0276ecbac3ad798d843f01e0';
  EXECUCAO_V4='49106282877';
  FONTE_V4='3a24e82d194bbfa4b3a99104207f9ac92bbad74e';
  TESTE_V4='bb088bb404feb89edce6eb7a671abab887f406b2';
  IDENTIDADE='PC-BRANCH-OBJECT-PASCAL-PORTUGUESE|v4|'+FONTE_V4+'|'+TESTE_V4+
    '|F=-15055671|C=-15055671|'+SHA_V4+'|'+EXECUCAO_V4+'|1';

procedure Exigir(Ok:Boolean; const Motivo:string);
begin
  if not Ok then raise EConvertError.Create('Erro ao inverter o ano distante. '+Motivo);
end;

procedure Ler(L:TStringList; const Nome:string; Maximo:Int64);
var F:TFileStream; S:RawByteString;
begin
  F:=TFileStream.Create('entrada/'+Nome,fmOpenRead or fmShareDenyWrite);
  try
    Exigir((F.Size>0) and (F.Size<=Maximo),'Tamanho de '+Nome);
    SetLength(S,F.Size);
    F.ReadBuffer(S[1],Length(S));
    Exigir((S[Length(S)]=#10) and (Pos(#0,S)=0) and (Pos(#13,S)=0),'Formato de '+Nome);
    L.Text:=S;
    Exigir(L.Text=S,'Linhas de '+Nome);
  finally F.Free end;
end;

{ O fluxo certifica o ZIP antes da inversão. A cache usa exclusivamente os
  intervalos de referência, sem consultar o seletor ou os fluxos da produção. }
procedure Preparar(Portoes:TGateCache);
var L:TStringList; P,N:TIntArray; J,I,Inicio,D,K,V,Repetidos:Integer;
begin
  L:=TStringList.Create;
  try
    Ler(L,'recibo.txt',4096);
    Exigir((L.Count=9) and (L[0]=SHA_V4) and (L[3]=FONTE_V4) and (L[4]=TESTE_V4)
      and (L[6]=EXECUCAO_V4) and (L[7]='1') and
      (L[8]='qa/pascal-etapa55-cadeia-v4-20261213'),'Origem V4.');
    Ler(L,'resultado.txt',256);
    Exigir((L.Count=1) and (L[0]='CADEIA_V4_PASS'),'Percurso incompleto.');
    SetLength(P,64); SetLength(N,45361); Repetidos:=0;
    for J:=0 to 720 do begin
      if J=0 then begin D:=1; Inicio:=1 end
      else begin D:=-1; Inicio:=1+63*(J-1) end;
      Ler(L,'lotes/'+IntToStr(J)+'.r.tsv',16384);
      Exigir((L.Count=65) and (L[0]='H|'+IDENTIDADE+'|'+IntToStr(D)+'|'+
        IntToStr(Inicio)+'|64'),'Cabeçalho de lote.');
      for I:=1 to 64 do begin
        K:=Inicio+I-1;
        V:=StrToInt(Copy(L[I],LastDelimiter('|',L[I])+1,Length(L[I])));
        Exigir((V>=GATE_GAP_MIN) and (V<=GATE_GAP_MAX) and
          (L[I]='I|'+IntToStr(D*K)+'|'+IntToStr(V)),'Intervalo de referência.');
        if D=1 then P[K-1]:=V
        else if (J>1) and (I=1) then begin
          Exigir(N[K-1]=V,'Sobreposição de intervalos.');
          Inc(Repetidos);
        end else N[K-1]:=V;
      end;
    end;
    Exigir(Repetidos=719,'Cobertura dos lotes.');
    Portoes.FixarReferenciaV4(P,N);
  finally L.Free end;
end;

function Par(const Y:TYear):string;
begin
  Result:=IntToStr(Y.OpenGateIndex)+#9+IntToStr(Y.CloseGateIndex)+#9+
    BigToDecimal(Y.OpenGateDay)+#9+BigToDecimal(Y.CloseGateDay);
end;

{ A prova do molho em todas as posições pertence às 40 fatias da V4.
  Reler a cadeia inteira. A âncora e os três anos finais têm ainda uma
  segunda seleção pelas rotinas do calendário normativo. }
function Confirmar(Oraculo:TNormativeCalendar; Id:Integer):TYear;
var L,A,Fat,Resumo:TStringList; J,D,F,I,H,N,R,U,Total,Inicio,Fim,IFatia:Integer;
    Y,Anterior,Teste:TYear; C:TBigInt; Ultima,Esperada,Pedaco:string;
    Indice:Int64; P:TGateCache; Dias:Int64;
  function Bloco(K:Integer):string;
  begin
    Result:=A[K]+#9+A[K+1]+#9+A[K+2]+#9+A[K+3];
  end;
begin
  C:=FoundationDay; P:=Oraculo.Gates;
  L:=TStringList.Create; A:=TStringList.Create;
  Fat:=TStringList.Create; Resumo:=TStringList.Create;
  try
    Ler(Fat,'fatias.tsv',16384); Ler(Resumo,'final.tsv',131072);
    Exigir((Fat.Count=40) and (Resumo.Count=7),'Cobertura do diferencial.');
    A.StrictDelimiter:=True; A.Delimiter:=#9;
    Total:=0; IFatia:=0; Ultima:=''; U:=0;
    Y:=Oraculo.Year5000(C);
    for J:=0 to 5 do begin
      D:=J*896; F:=D+895; if F>5001 then F:=5001;
      Ler(L,'trechos/'+IntToStr(J)+'.tsv',8388608);
      Exigir((L.Count=F-D+4) and (L[0]='H'+#9+IDENTIDADE+#9+IntToStr(J)+
        #9+IntToStr(D)+#9+IntToStr(F)+#9+'45361'),'Trecho sem proveniência.');
      if J=0 then Esperada:='ORIGEM' else Esperada:='S'+#9+Ultima;
      Exigir(L[1]=Esperada,'Costura anual.');
      for I:=D to F do begin
        Ultima:=L[I-D+2];
        Exigir((Length(Ultima)<=32768) and (Pos('"',Ultima)=0),'Linha anual.');
        A.DelimitedText:=Ultima;
        Exigir((A.Count>=15) and (A[0]='A') and (A[1]=IntToStr(I)) and
          (A[2]=IntToStr(5000-I)),'Numeração anual.');
        N:=StrToInt(A[5]); R:=StrToInt(A[6]);
        Exigir((N>=1) and (N<=512) and (R>=1) and (R<=N) and
          (A.Count=11+4*N) and (A[5]=IntToStr(N)) and (A[6]=IntToStr(R)) and
          (Bloco(7)=Bloco(11+4*(R-1))),'Posição anual.');
        if I=0 then begin
          Exigir((A[3]=BigToDecimal(C)) and (A[4]='10') and (N=43) and
            (Par(Y)=Bloco(7)),'Âncora normativa.');
        end else begin
          Anterior:=Y;
          Y.Number:=BigSubtractInt64(Anterior.Number,1);
          Y.CloseGateIndex:=Anterior.OpenGateIndex;
          Y.CloseGateDay:=P.Gate(Y.CloseGateIndex);
          Exigir((A[3]=BigToDecimal(Y.CloseGateDay)) and (A[4]='12') and
            (BigCompare(Y.CloseGateDay,Anterior.OpenGateDay)=0),'Fronteira anual.');
          { Com fecho fixo, cada abertura anterior acrescenta duração.
            Verificar também o primeiro portão que excede o teto real. }
          H:=0; Indice:=Y.CloseGateIndex;
          repeat
            Dec(Indice);
            Dias:=BigToInt64Exact(BigSubtract(Y.CloseGateDay,P.Gate(Indice)));
            if Dias>YEAR_MAX_DAYS then Break;
            if (Y.CloseGateIndex-Indice<MIN_CUTLETS) or (Dias<YEAR_MIN_DAYS) then Continue;
            Inc(H);
            Exigir(H<=N,'Família anual truncada.');
            Pedaco:=IntToStr(Indice)+#9+IntToStr(Y.CloseGateIndex)+#9+
              BigToDecimal(P.Gate(Indice))+#9+BigToDecimal(Y.CloseGateDay);
            Exigir(Pedaco=Bloco(11+4*(H-1)),'Candidato divergente.');
            if H=R then begin
              Y.OpenGateIndex:=Indice;
              Y.OpenGateDay:=P.Gate(Indice);
            end;
          until False;
          Exigir((H=N) and (Par(Y)=Bloco(7)),'Extremos do ano.');
          {$ifdef QA_ETAPA55_EXTREMOS}
          if (I>=4999) or (I=5000-Id) then begin
          {$else}
          if I>=4999 then begin
          {$endif}
            Teste:=Oraculo.PreviousYear(C,Anterior);
            Exigir((Par(Teste)=Par(Y)) and (BigCompare(Teste.Number,Y.Number)=0),
              'Escolha do calendário normativo.');
            if I=5000-Id then Result:=Teste;
          end;
        end;
        if (I=0) or (I=480) or (I=1025) or (I>=4999) then begin
          Exigir(Resumo[U]=Ultima,'Linha do resumo da campanha.');
          Inc(U);
        end;
        Inc(Total,N);
      end;
      Exigir(L[L.Count-1]='T'+#9+IntToStr(F)+#9+IntToStr(Total),'Fecho de trecho.');
      Inicio:=D;
      while Inicio<=F do begin
        Fim:=Inicio+127; if Fim>F then Fim:=F;
        Exigir(Fat[IFatia]='FATIA_PASS'+#9+IntToStr(J)+#9+IntToStr(Inicio)+#9+
          IntToStr(Fim)+#9+IntToStr(Fim-Inicio+1)+#9+IntToStr(Total),'Fatia do oráculo.');
        Inc(IFatia); Inicio:=Fim+1;
      end;
    end;
    Exigir((IFatia=40) and (U=6) and (Resumo[6]='PERCURSO_INTEGRAL_PASS'+#9+
      '5001'+#9+IntToStr(Total)+#9+'45361'+#9+'5') and
      (BigCompare(Result.Number,BigFromInt64(Id))=0),'Fim da prova anual.');
  finally Resumo.Free; Fat.Free; A.Free; L.Free end;
end;

function Vetor(const Texto:string):TIntArray;
var L:TStringList; I:Integer;
begin
  Result:=nil;
  L:=TStringList.Create;
  try
    L.StrictDelimiter:=True; L.Delimiter:=','; L.DelimitedText:=Texto;
    Exigir((L.Count>0) and (L.Count<=5778) and (Texto[Length(Texto)]<>','),'Vetor.');
    SetLength(Result,L.Count);
    for I:=0 to L.Count-1 do begin
      Result[I]:=StrToInt(L[I]);
      Exigir((Result[I]>0) and (Result[I]<=5778) and
        (IntToStr(Result[I])=L[I]),'Elemento não canónico.');
    end;
  finally L.Free end;
end;

type TContagensMensais = array[1..47] of Integer;
var
  Id,I,J,K,Dias,Anterior,Descontinuos:Integer;
  Oraculo:TNormativeCalendar;
  Y:TYear;
  Fluxo:TAnswerStream;
  Total,Indice:TBigInt;
  A:TStringList;
  Texto,Esperado:string;
  Particao,Fins,Costeletas,Comprimentos,Meses,Tecido:TIntArray;
  Frequencia,Ultima:TContagensMensais;
  {$ifdef QA_ETAPA55_EXTREMOS}
  Minimo,Maximo,N4,N123:Integer;
  {$endif}
begin
  {$ifdef QA_ETAPA55_EXTREMOS}
  if (ParamCount<>1) or ((ParamStr(1)<>'472') and (ParamStr(1)<>'1179') and
    (ParamStr(1)<>'1116')) then Halt(2);
  {$else}
  if (ParamCount<>1) or ((ParamStr(1)<>'1') and (ParamStr(1)<>'0') and
    (ParamStr(1)<>'-1')) then Halt(2);
  {$endif}
  Id:=StrToInt(ParamStr(1));
  Oraculo:=TNormativeCalendar.Create; A:=TStringList.Create;
  try
    Preparar(Oraculo.Gates);
    Y:=Confirmar(Oraculo,Id);
    AuditarAnel;
    Exigir(not Eof,'Assinatura ausente.');
    ReadLn(Texto);
    Exigir((Length(Texto)<=65536) and (Pos('"',Texto)=0) and
      (Pos(#0,Texto)=0),'Assinatura inválida.');
    A.StrictDelimiter:=True; A.Delimiter:='|'; A.DelimitedText:=Texto;
    Exigir((A.Count=12) and (A[0]=BigToDecimal(FoundationDay)) and
      (A[1]=BigToDecimal(Y.Number)) and (A[2]=IntToStr(Y.OpenGateIndex)) and
      (A[3]=IntToStr(Y.CloseGateIndex)) and (A[4]=BigToDecimal(Y.OpenGateDay)) and
      (A[5]=BigToDecimal(Y.CloseGateDay)),'Cabeçalho anual.');
    Particao:=Vetor(A[6]); Fins:=Vetor(A[7]); Costeletas:=Vetor(A[8]);
    Comprimentos:=Vetor(A[9]); Meses:=Vetor(A[10]); Tecido:=Vetor(A[11]);
    ConferirEstrutura(FoundationDay,Y,Oraculo.Gates,Particao,Fins,Costeletas,
      Comprimentos,Meses,Fluxo);
    InverterTecedura(Comprimentos,Tecido,Fluxo,Total,Indice);
    Dias:=Length(Tecido);
    Exigir(Dias=BigToInt64Exact(BigSubtract(Y.CloseGateDay,Y.OpenGateDay)),'Duração.');
    Frequencia:=Default(TContagensMensais);
    Ultima:=Default(TContagensMensais);
    J:=0; Anterior:=0; Descontinuos:=0;
    for I:=1 to Dias do begin
      if I>Fins[J] then begin Anterior:=Fins[J]; Inc(J) end;
      K:=Tecido[I-1];
      if (Frequencia[K]>0) and (Ultima[K]<I-1) then Inc(Descontinuos);
      Ultima[K]:=I; Inc(Frequencia[K]);
      Esperado:=IntToStr(I)+#9+IntToStr(Costeletas[J])+#9+IntToStr(I-Anterior)+#9+
        IntToStr(Meses[K-1])+#9+IntToStr(Frequencia[K])+#9+IntToStr(I);
      Exigir(not Eof,'Falta um dia.');
      ReadLn(Texto);
      Exigir(Esperado=Texto,'Dia '+IntToStr(I));
    end;
    for I:=1 to Length(Comprimentos) do
      Exigir(Frequencia[I]=Comprimentos[I-1],'Soma das frequências.');
    Exigir(not Eof,'Falta o fecho.');
    ReadLn(Texto);
    Exigir((Texto='FIM'+#9+IntToStr(Id)+#9+'4') and Eof,'Fecho da extração.');
    Exigir((Descontinuos>0) and (J=High(Fins)),'Intercalação ou fecho incorreto.');
    WriteLn('PERFIL',#9,Id,#9,BigToDecimal(FoundationDay),#9,BigToDecimal(Y.CloseGateDay),
      #9,BigToDecimal(Y.Number),#9,Dias,#9,Length(Costeletas),#9,Length(Meses),
      #9,Descontinuos,#9,4);
    WriteLn('TOTAL',#9,BigToDecimal(Total));
    WriteLn('POSICAO',#9,BigToDecimal(Indice));
    WriteLn('ANEL',#9,52,#9,45,#9,7,#9,14);
    {$ifdef QA_ETAPA55_EXTREMOS}
    Minimo:=124; Maximo:=0; N4:=0; N123:=0;
    for I:=0 to High(Comprimentos) do begin
      if Comprimentos[I]<Minimo then Minimo:=Comprimentos[I];
      if Comprimentos[I]>Maximo then Maximo:=Comprimentos[I];
      if Comprimentos[I]=4 then Inc(N4);
      if Comprimentos[I]=123 then Inc(N123);
    end;
    Exigir((Minimo>=4) and (Maximo<=123),'Comprimento mensal.');
    case Id of
      472:Exigir((Dias=5778) and (Length(Meses)=47) and (Minimo>=120),
        'Teto real do ano.');
      1179:Exigir((Dias=5357) and (Y.CloseGateIndex-Y.OpenGateIndex=18),
        'Dimensões do ano 1179.');
      1116:Exigir((Dias=5330) and (Y.CloseGateIndex-Y.OpenGateIndex=17),
        'Dimensões do ano 1116.');
    end;
    WriteLn('EXTREMOS',#9,Id,#9,Minimo,#9,Maximo,#9,N4,#9,N123);
    {$endif}
    WriteLn('INVERSAO_DISTANTE_PASS');
  finally A.Free; Oraculo.Free end;
end.

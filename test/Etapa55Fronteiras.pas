unit Etapa55Fronteiras;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}

interface

procedure VerificarFronteiras;

implementation

uses SysUtils, BigInt, SourceLanguageCatalog, NormativeOracle,
  NormativeCalendarOracle, PastafariCalendar, Stage33YearLimitPatch,
  Stage33YearSelection, Stage53OpeningPatch;

procedure Exigir(Ok:Boolean; const Descricao:string);
begin
  if not Ok then raise Exception.Create('Fronteiras da etapa 55: '+Descricao);
end;

procedure Igual(const A,B:TBigInt; const Descricao:string);
begin
  if BigCompare(A,B)<>0 then
    raise Exception.Create(Descricao+' recebido '+BigToDecimal(A)+
      ', esperado '+BigToDecimal(B));
end;

procedure Aritmetica;
var M,Antes,Depois,Dobro:TBigInt;
begin
  M:=NormativeM;
  Antes:=BigFromDecimal('170141183460469231731687303715884105726');
  Depois:=BigFromDecimal('170141183460469231731687303715884105728');
  Dobro:=BigFromDecimal('340282366920938463463374607431768211454');
  Igual(BigSave(BigOne),BigOne,'SAVE(1)');
  Igual(BigSave(Antes),Antes,'SAVE(M-1)');
  Igual(BigSave(M),M,'SAVE(M)');
  Igual(BigSave(Depois),BigOne,'SAVE(M+1)');
  Igual(BigSave(Dobro),M,'SAVE(2M)');
  Igual(BigSubtract(M,BigOne),Antes,'M-1');
  Igual(BigSubtract(Depois,M),BigOne,'(M+1)-M');
  Igual(BigSubtract(M,M),BigZero,'M-M');
  Igual(BigSubtract(BigOne,M),BigNegate(Antes),'1-M');
  Igual(BigSubtract(BigFromDecimal('1000000000000000000'),BigOne),
    BigFromDecimal('999999999999999999'),'Empréstimo entre três membros');
  Igual(BigSave(BigSubtract(BigOne,Depois)),M,'SAVE(-M)');
  Igual(BigSave(BigSubtract(BigOne,M)),BigOne,'SAVE(1-M)');
  Igual(BigRegularModPositive(M,M),BigZero,'Resto ordinário de M');
end;

procedure Permutacoes;
var
  Molho:TPastafariSauceState;
  Outra:TPastafariBowlOrder;
  Fluxo:TPastafariAnswerStream;
  I,J,N,Indice,Menores,Selo,Ultima,Positivos,Negativos:Integer;
  X,Direcao:Int64;
begin
  for I:=1 to 6 do Molho.Bowls[I]:=BigFromInt64(11*I);
  Positivos:=0; Negativos:=0;
  for N:=1 to 720 do begin
    Molho.OrderAtDrop46:=BowlOrderForOrdinal(N);
    Outra:=BowlOrderForDropValue(BigFromInt64(N+720));
    { Reconstituir o índice pelo número de inversões à direita. }
    Indice:=0;
    for I:=1 to 6 do begin
      Exigir((Molho.OrderAtDrop46[I] in [1..6]) and
        (Outra[I]=Molho.OrderAtDrop46[I]),'ordem ou volta da gota');
      Menores:=0;
      for J:=I+1 to 6 do begin
        Exigir(Outra[J]<>Outra[I],'taça repetida');
        if Outra[J]<Outra[I] then Inc(Menores);
      end;
      Indice:=Indice*(7-I)+Menores;
    end;
    Exigir(Indice+1=N,'índice inverso da permutação');
    Ultima:=Outra[6];
    Exigir(NextBowlInSauceState(Molho,Ultima)=Outra[1],'vizinha da última taça');
    for Selo:=31 to 32 do begin
      { Valores pequenos, calculáveis em Int64 sem qualquer redução. }
      X:=11*Ultima+Selo+181;
      X:=X*X+179*11*Outra[1]+Selo;
      Direcao:=X+Selo+194;
      Direcao:=Direcao*Direcao+193*X+197*66;
      Fluxo:=AskBowlInSauceState(Molho,Ultima,Selo);
      Igual(Fluxo.First,BigFromInt64(X),'Pergunta circular');
      if Odd(Direcao) then begin
        Exigir(Fluxo.DirectionStep=1,'sentido ímpar'); Inc(Positivos);
      end else begin
        Exigir(Fluxo.DirectionStep=-1,'sentido par'); Inc(Negativos);
      end;
    end;
  end;
  Exigir((Positivos=720) and (Negativos=720),'cobertura dos dois sentidos');
end;

procedure Seletores;
var M,A,Mais,MaisA,Metade,MetadeCubo,Dez,Anterior,Retorno:TBigInt;
    Sentido,Curtos,Largos:Integer;
  procedure Conferir(const N,Primeiro,Esperado:TBigInt; Passo:Integer);
  var F:TPastafariAnswerStream; Obtido:TBigInt;
  begin
    F.First:=BigClone(Primeiro);
    F.DirectionStep:=Passo;
    if BigCompare(N,M)<=0 then begin
      Obtido:=PastafariCalendar.ChooseRankShort(F,N); Inc(Curtos);
    end else begin
      Obtido:=PastafariCalendar.ChooseRankWide(F,N); Inc(Largos);
    end;
    Igual(Obtido,Esperado,'Posição da família de tamanho '+BigToDecimal(N));
  end;
begin
  M:=NormativeM; A:=BigSquare(M);
  Mais:=BigAddInt64(M,1); MaisA:=BigAddInt64(A,1);
  Metade:=BigFloorDivPositive(Mais,BigFromInt64(2));
  MetadeCubo:=BigFloorDivPositive(BigAddInt64(BigMultiply(A,M),1),BigFromInt64(2));
  Dez:=BigFromInt64(10);
  Curtos:=0; Largos:=0;
  for Sentido:=-1 to 1 do begin
    if Sentido=0 then Continue;
    Conferir(BigOne,M,BigOne,Sentido);
    Conferir(M,BigOne,BigOne,Sentido);
    Conferir(M,M,M,Sentido);
    { M termina em 727. Para N=10 a fronteira inclusiva é M-7. }
    Conferir(Dez,BigSubtractInt64(M,8),BigFromInt64(9),Sentido);
    Conferir(Dez,BigSubtractInt64(M,7),Dez,Sentido);
    if Sentido=1 then Retorno:=BigOne else Retorno:=Dez;
    Conferir(Dez,BigSubtractInt64(M,6),Retorno,Sentido);
    Conferir(Dez,M,Retorno,Sentido);
    if Sentido=1 then Retorno:=BigOne else Retorno:=Metade;
    Conferir(Metade,M,Retorno,Sentido);
  end;
  { Fórmulas fechadas. Para dois dígitos, M equivale a -1 módulo M+1.
    Para três, M ao quadrado equivale a -1 módulo M ao quadrado mais 1.
    As caudas rejeitadas não são percorridas uma posição de cada vez. }
  Conferir(Mais,BigOne,Mais,1);
  Conferir(Mais,M,M,1);
  Conferir(Mais,BigOne,BigFromInt64(3),-1);
  Conferir(Mais,M,BigFromInt64(2),-1);
  Conferir(A,BigOne,Mais,1);
  Conferir(A,M,M,1);
  Anterior:=BigSubtract(A,M);
  Conferir(A,BigOne,BigAddInt64(Anterior,1),-1);
  Conferir(A,M,Anterior,-1);
  Retorno:=BigSubtractInt64(M,1);
  Conferir(MaisA,BigOne,Retorno,1);
  Conferir(MaisA,M,Retorno,1);
  Retorno:=BigAddInt64(BigSubtract(A,BigMultiplyInt64(M,2)),3);
  Conferir(MaisA,BigOne,Retorno,-1);
  Conferir(MaisA,M,Retorno,-1);
  Conferir(MaisA,BigSubtractInt64(M,2),BigOne,1);
  Retorno:=BigAddInt64(BigSubtract(A,BigMultiplyInt64(M,4)),3);
  Conferir(MaisA,BigSubtractInt64(M,2),Retorno,-1);
  Conferir(MetadeCubo,BigSubtractInt64(M,2),BigOne,1);
  Conferir(MetadeCubo,BigOne,MetadeCubo,-1);
  Exigir((Curtos=16) and (Largos=16),'matriz dos seletores');
end;

procedure Catalogo;
const
  Costeletas:array[1..17] of UnicodeString=(
    'bronze','raposa','rim','Lagash','pensamento','quatro partes de nove',
    'Palgurash','junça','aglomerado','escorpião','cinza','trigo','rio','riso',
    'Acade','chifre','o boião vazio');
  Meses:array[1..47] of UnicodeString=(
    'barro','romã','cotovelo','inveja','Eridu','pasta de dentes','três partes de cinco',
    'Karshumav','leopardo','estanho','nevoeiro','olíbano','fuso','costela','alfarroba',
    'Uruk','vergonha','camelo','cobre','poço','gema','estrela','mel','baço','calcário',
    'alegria','figo','Nínive','rã','piche','lâmpada','a porta fechada','gergelim','nuca',
    'prata','Susa','tempestade','burro','farinha','pesar','Babilónia','língua','linho',
    'sal','pera','arco','areia');
var I:Integer;
begin
  Exigir(SourceLanguageCatalogIsFrozen and SourceLanguageCatalogSelfCheck and
    (CUTLET_NAME_COUNT=17) and (MONTH_NAME_COUNT=47),'catálogo não canónico');
  for I:=1 to 17 do Exigir(CutletNameByCanonicalIndex(I)=Costeletas[I],
    'índice de costeleta '+IntToStr(I));
  for I:=1 to 47 do Exigir(MonthNameByCanonicalIndex(I)=Meses[I],
    'índice de mês '+IntToStr(I));
end;

procedure Extremos;
const Duracoes:array[1..5] of Integer=(252,5778,5779,5780,5781);
var I:Integer; A:TAnoSelecionado; Recusou:Boolean;
begin
  A.Numero:=BigFromInt64(5000);
  A.Par.IndiceAbertura:=-3; A.Par.IndiceFecho:=3;
  A.Par.Abertura:=BigFromDecimal('-100000000000000000000000000000000000019');
  for I:=1 to 5 do begin
    A.Par.Fecho:=BigAddInt64(A.Par.Abertura,Duracoes[I]);
    Exigir(CandidatoAnoLegacy(A.Par),'candidato histórico não reproduzido');
    Exigir(CandidatoAnoPatch16(A.Par)=(I<=2),'teto real de duração');
    if I<=2 then begin
      Exigir(not AnoInclui(A,A.Par.Abertura),'abertura incluída');
      Exigir(AnoInclui(A,BigAddInt64(A.Par.Abertura,1)),'primeiro dia excluído');
      Exigir(AnoInclui(A,A.Par.Fecho),'fecho excluído');
      Exigir(not AnoInclui(A,BigAddInt64(A.Par.Fecho,1)),'dia exterior incluído');
    end else begin
      Recusou:=False;
      try
        if AnoInclui(A,A.Par.Fecho) then raise Exception.Create('Ano excessivo aceite.');
      except on E:ERangeError do Recusou:=True end;
      Exigir(Recusou,'duração excessiva não recusada');
    end;
  end;
end;

procedure ConferirAno(const A:TSelecaoAno; const R:TYear; Quantidade,Posicao,Selo:Integer;
  const Pergunta:TBigInt; Portoes:TGateCache);
var I,Anterior,Atual:Integer; P:TCandidatoAno;
begin
  Igual(A.Ano.Numero,R.Number,'Número do ano');
  Igual(A.Ano.Par.Abertura,R.OpenGateDay,'Dia de abertura');
  Igual(A.Ano.Par.Fecho,R.CloseGateDay,'Dia de fecho');
  Exigir((A.Ano.Par.IndiceAbertura=R.OpenGateIndex) and
    (A.Ano.Par.IndiceFecho=R.CloseGateIndex),'índices dos portões selecionados');
  Igual(A.Contagem,BigFromInt64(Quantidade),'Contagem de candidatos');
  Igual(A.Rank,BigFromInt64(Posicao),'Índice do candidato');
  Igual(A.Pergunta,Pergunta,'Dia da seleção');
  Exigir((A.Selo=Selo) and (Length(A.Candidatos)=Quantidade),'família ou selo');
  Anterior:=0;
  for I:=0 to High(A.Candidatos) do begin
    P:=A.Candidatos[I];
    Igual(P.Abertura,Portoes.Gate(P.IndiceAbertura),'Abertura do candidato');
    Igual(P.Fecho,Portoes.Gate(P.IndiceFecho),'Fecho do candidato');
    Atual:=Integer(BigToInt64Exact(BigSubtract(P.Fecho,P.Abertura)));
    Exigir((P.IndiceFecho-P.IndiceAbertura>=6) and (Atual>=252) and
      (Atual<=5778) and (Atual>=Anterior),'ordem ou validade da família');
    if Atual=Anterior then
      Exigir(BigCompare(A.Candidatos[I-1].Abertura,P.Abertura)<0,'desempate por abertura');
    case Selo of
      10:Exigir((BigCompare(P.Abertura,Pergunta)<0) and
        (BigCompare(P.Fecho,Pergunta)>=0),'candidatura fora da âncora');
      11:Igual(P.Abertura,Pergunta,'Abertura seguinte');
      12:Igual(P.Fecho,Pergunta,'Fecho anterior');
    end;
    Anterior:=Atual;
  end;
  P:=A.Candidatos[Posicao-1];
  Exigir((P.IndiceAbertura=R.OpenGateIndex) and
    (P.IndiceFecho=R.CloseGateIndex),'seleção fora da posição');
end;

procedure PortoesEAnos;
const Dias:array[-2..2] of Integer=(-15056615,-15056174,-15055671,-15055326,-15054508);
var
  S:TSelecaoAnosPatch16; O:TNormativeCalendar; F,G:TBigInt;
  Base,Mais,Menos:TSelecaoAno; I,Passos:Integer; Recusou:Boolean;
begin
  F:=FoundationDay;
  S:=TSelecaoAnosPatch16.Create;
  try
    O:=TNormativeCalendar.Create;
    try
      for I:=-2 to 2 do begin
        G:=S.Portao(I);
        Igual(G,O.Gates.Gate(I),'Portão simétrico em índice');
        Igual(G,BigFromInt64(Dias[I]),'Dia de portão');
      end;
      for I:=1 to 2 do
        Exigir(BigCompare(BigAdd(S.Portao(-I),S.Portao(I)),BigAdd(F,F))<>0,
          'portões indevidamente espelhados');
      Base:=S.Year5000(F);
      ConferirAno(Base,O.LocateYear(F,F),43,15,10,F,O.Gates);
      Mais:=S.NextYear(F,Base.Ano);
      ConferirAno(Mais,O.LocateYear(F,BigAddInt64(Base.Ano.Par.Fecho,1)),
        5,5,11,Base.Ano.Par.Fecho,O.Gates);
      Menos:=S.PreviousYear(F,Base.Ano);
      ConferirAno(Menos,O.LocateYear(F,Base.Ano.Par.Abertura),
        5,3,12,Base.Ano.Par.Abertura,O.Gates);
      Exigir((Base.Ano.Par.IndiceAbertura=-4) and (Base.Ano.Par.IndiceFecho=4)
        and (MAX_GATE_INDEX=4096),'janela da âncora');
      for I:=-1 to 1 do begin
        if I=0 then Continue;
        Recusou:=False;
        try G:=S.Portao(I*4097);
        except on E:ERangeError do Recusou:=True end;
        Exigir(Recusou,'portão exterior não recusado');
      end;
      { Cada retrocesso exige seis intervalos ou mais. Isto mede a
        impossibilidade na janela atual sem simular uma data distante. }
      Exigir((MAX_GATE_INDEX+Base.Ano.Par.IndiceAbertura) div 6=682,
        'limite de retrocessos para a fundação');
      for I:=-1 to 1 do begin
        Passos:=5000-I;
        Exigir((Passos>1024+1) and (6*Passos>2*MAX_GATE_INDEX),
          'limite matemático dos anos distantes');
      end;
    finally O.Free end;
  finally S.Free end;
end;

procedure VerificarFronteiras;
begin
  Aritmetica;
  Permutacoes;
  Seletores;
  Catalogo;
  Extremos;
  PortoesEAnos;
end;

end.

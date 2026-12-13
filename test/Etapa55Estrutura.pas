unit Etapa55Estrutura;

{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}

interface

uses BigInt, NormativeOracle, NormativeCalendarOracle;

procedure ConferirEstrutura(const C:TBigInt; const Y:TYear; Portoes:TGateCache;
  const Particao,Fins,NomesCosteletas,Comprimentos,NomesMeses:TIntArray;
  out Fluxo:TAnswerStream);

implementation

uses SysUtils, NormativeFamilies, Etapa55Anel;

const
  Amplitude = MAX_MONTH_DAYS - MIN_MONTH_DAYS;

procedure Exigir(Ok:Boolean; const Mensagem:string);
begin
  if not Ok then raise Exception.Create('Estrutura anual divergente em '+Mensagem);
end;

procedure Comparar(const Obtido,Esperado:TIntArray; const Nome:string);
var I:Integer;
begin
  Exigir(Length(Obtido)=Length(Esperado), 'tamanho de '+Nome);
  for I:=0 to High(Esperado) do
    if Obtido[I]<>Esperado[I] then
      raise Exception.CreateFmt('%s na posição %d, recebido %d, esperado %d',
        [Nome,I+1,Obtido[I],Esperado[I]]);
end;

function Escolher(const Molho:TSauceResult; Taca,Selo:Integer;
  const Total:TBigInt):TBigInt;
var Resposta:TAnswerStream; Rejeicoes:TBigInt;
begin
  Resposta:=AskBowl(Molho,Taca,Selo);
  Result:=PosicaoDeReferencia(Resposta,Total,Rejeicoes);
  Exigir((Rejeicoes.Sign>=0) and (Result.Sign>0) and
    (BigCompare(Result,Total)<=0),'posição do selo '+IntToStr(Selo));
end;

function DivisorComum(A,B:Integer):Integer;
var R:Integer;
begin
  while B<>0 do begin
    R:=A mod B;
    A:=B;
    B:=R;
  end;
  Result:=A;
end;

function Binomial(N,K:Integer):TBigInt;
var Fatores:array[1..MAX_MONTHS] of Integer;
    I,J,D,G:Integer;
begin
  if (K<0) or (K>N) then Exit(BigZero);
  if N-K<K then K:=N-K;
  Exigir(K<=MAX_MONTHS,'ordem do binómio');
  { Cancelar K! antes de formar o produto. Cada fator individual cabe
    num inteiro e nenhuma divisão de um número grande é necessária. }
  for I:=1 to K do Fatores[I]:=N-K+I;
  for I:=2 to K do begin
    D:=I;
    for J:=1 to K do begin
      G:=DivisorComum(Fatores[J],D);
      Fatores[J]:=Fatores[J] div G;
      D:=D div G;
      if D=1 then Break;
    end;
    Exigir(D=1,'cancelamento do fatorial');
  end;
  Result:=BigOne;
  for I:=1 to K do
    if Fatores[I]<>1 then Result:=BigMultiplyUInt32(Result,UInt32(Fatores[I]));
end;

function Acumulada(S,K:Integer):TBigInt;
var J:Integer; Termo:TBigInt;
begin
  { Quantidade de vetores em 0..119 com K parcelas e soma até S.
    A folga é uma parcela adicional sem limite superior. Cada subconjunto
    de J violações retira 120 unidades por violação antes da contagem. }
  if S<0 then Exit(BigZero);
  if K=0 then Exit(BigOne);
  Result:=BigZero;
  for J:=0 to K do begin
    if J*(Amplitude+1)>S then Break;
    Termo:=BigMultiply(Binomial(K,J),Binomial(S-J*(Amplitude+1)+K,K));
    if Odd(J) then Result:=BigSubtract(Result,Termo)
    else Result:=BigAdd(Result,Termo);
  end;
  Exigir(Result.Sign>0,'contagem acumulada');
end;

procedure ConferirMeses(const Molho:TSauceResult; Dias,KM:Integer;
  const Comprimentos:TIntArray);
var
  I,S,X,Restantes:Integer;
  Espelho:Boolean;
  Total,Posicao,Inversa,Menores:TBigInt;
begin
  Exigir(Length(Comprimentos)=KM,'número de comprimentos');
  S:=Dias-KM*MIN_MONTH_DAYS;
  Exigir((S>=0) and (S<=KM*Amplitude),'soma mensal');
  { O complemento de todas as parcelas inverte a ordem lexicográfica.
    Usar o lado menor reduz o número de parcelas da inclusão-exclusão. }
  Espelho:=S>KM*Amplitude-S;
  if Espelho then S:=KM*Amplitude-S;
  Total:=BigSubtract(Acumulada(S,KM),Acumulada(S-1,KM));
  Posicao:=Escolher(Molho,3,SEAL_MONTH_LENGTHS,Total);
  if Espelho then Posicao:=BigAddInt64(BigSubtract(Total,Posicao),1);
  Inversa:=BigOne;
  for I:=0 to KM-1 do begin
    Exigir((Comprimentos[I]>=MIN_MONTH_DAYS) and
      (Comprimentos[I]<=MAX_MONTH_DAYS),'limite do mês '+IntToStr(I+1));
    X:=Comprimentos[I]-MIN_MONTH_DAYS;
    if Espelho then X:=Amplitude-X;
    Restantes:=KM-I-1;
    Exigir((S>=X) and (S-X<=Restantes*Amplitude),'sufixo mensal');
    { Para uma parcela anterior a X, a soma do sufixo varia de
      S-X+1 a S. A diferença de duas acumuladas cobre o bloco inteiro. }
    if X>0 then begin
      Menores:=BigSubtract(Acumulada(S,Restantes),Acumulada(S-X,Restantes));
      Exigir(Menores.Sign>=0,'bloco mensal');
      Inversa:=BigAdd(Inversa,Menores);
    end;
    Dec(S,X);
  end;
  Exigir((S=0) and (BigCompare(Inversa,Posicao)=0),'posição inversa dos comprimentos');
end;

procedure ConferirEstrutura(const C:TBigInt; const Y:TYear; Portoes:TGateCache;
  const Particao,Fins,NomesCosteletas,Comprimentos,NomesMeses:TIntArray;
  out Fluxo:TAnswerStream);
var
  Molho:TSauceResult;
  Familia:TCutletPartitionFamily;
  Prevista:TIntArray;
  Dias,Lacunas,KC,KM,Minimo,Maximo,Obrigatorio,I:Integer;
  Indice:Int64;
  Posicao,Dia:TBigInt;
begin
  Exigir(Portoes<>nil,'cache de portões');
  {$ifdef QA_ETAPA55_TRECHOS}
  if Portoes.ReferenciaV4 then
    Exigir((Y.OpenGateIndex>=Portoes.MinKnownIndex) and
      (Y.CloseGateIndex<=Portoes.MaxKnownIndex) and
      (Y.OpenGateIndex<Y.CloseGateIndex),'índices da referência V4')
  else
  {$endif}
  Exigir((Y.OpenGateIndex>=-4096) and (Y.CloseGateIndex<=4096) and
    (Y.OpenGateIndex<Y.CloseGateIndex),'índices anuais');
  Exigir((BigCompare(Portoes.Gate(Y.OpenGateIndex),Y.OpenGateDay)=0) and
    (BigCompare(Portoes.Gate(Y.CloseGateIndex),Y.CloseGateDay)=0),'limites anuais');
  Dias:=Integer(BigToInt64Exact(BigSubtract(Y.CloseGateDay,Y.OpenGateDay)));
  Lacunas:=Integer(Y.CloseGateIndex-Y.OpenGateIndex);
  Exigir((Dias>=YEAR_MIN_DAYS) and (Dias<=YEAR_MAX_DAYS) and
    (Lacunas>=MIN_CUTLETS) and (Lacunas<=Dias div GATE_GAP_MIN),'duração anual');
  Molho:=Sauce(C,BigAddInt64(Y.OpenGateDay,1));
  Maximo:=Lacunas;
  if Maximo>MAX_CUTLETS then Maximo:=MAX_CUTLETS;
  Posicao:=Escolher(Molho,2,SEAL_CUTLET_COUNT,BigFromInt64(Maximo-MIN_CUTLETS+1));
  KC:=MIN_CUTLETS-1+Integer(BigToInt64Exact(Posicao));
  Exigir((Length(Particao)=KC) and (Length(Fins)=KC),'número de costeletas');

  Obrigatorio:=-1;
  for I:=1 to Lacunas-1 do
    if BigCompare(C,Portoes.Gate(Y.OpenGateIndex+I))=0 then Obrigatorio:=I;
  Familia:=TCutletPartitionFamily.Create(Lacunas,KC,Obrigatorio);
  try
    Posicao:=Escolher(Molho,2,SEAL_CUTLET_PARTITION,Familia.CountAll);
    Prevista:=Familia.Unrank1(Posicao);
    Comparar(Particao,Prevista,'partição das costeletas');
  finally
    Familia.Free;
  end;
  Indice:=Y.OpenGateIndex;
  for I:=0 to KC-1 do begin
    Inc(Indice,Prevista[I]);
    Dia:=BigSubtract(Portoes.Gate(Indice),Y.OpenGateDay);
    Exigir(BigCompare(Dia,BigFromInt64(Fins[I]))=0,'fim da costeleta '+IntToStr(I+1));
  end;
  Exigir((Indice=Y.CloseGateIndex) and (Fins[KC-1]=Dias),'cobertura das costeletas');
  Posicao:=Escolher(Molho,5,SEAL_CUTLET_NAMES,FallingFactorial(MAX_CUTLETS,KC));
  Comparar(NomesCosteletas,UnrankDistinctIndices(MAX_CUTLETS,KC,Posicao),
    'nomes das costeletas');

  Minimo:=(Dias+MAX_MONTH_DAYS-1) div MAX_MONTH_DAYS;
  Maximo:=Dias div MIN_MONTH_DAYS;
  if Maximo>MAX_MONTHS then Maximo:=MAX_MONTHS;
  Exigir((Minimo>=MIN_MONTHS) and (Minimo<=Maximo),'intervalo de meses');
  Posicao:=Escolher(Molho,3,SEAL_MONTH_COUNT,BigFromInt64(Maximo-Minimo+1));
  KM:=Minimo-1+Integer(BigToInt64Exact(Posicao));
  ConferirMeses(Molho,Dias,KM,Comprimentos);
  Posicao:=Escolher(Molho,5,SEAL_MONTH_NAMES,FallingFactorial(MAX_MONTHS,KM));
  Comparar(NomesMeses,UnrankDistinctIndices(MAX_MONTHS,KM,Posicao),'nomes dos meses');
  Fluxo:=AskBowl(Molho,4,SEAL_MONTH_WEAVING);
end;

end.

unit Etapa55Rondas;

{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$IFNDEF QA_ETAPA54}
  {$FATAL A auditoria de rondas exige QA_ETAPA54.}
{$ENDIF}

interface

procedure VerificarRondas;

implementation

uses SysUtils, BigInt, Stage02WorkCounts, PastafariCalendar, Stage54LegacySauce,
  Stage54Sauce, NormativeOracle;

type
  TPermutacoes = array[1..720] of TPastafariBowlOrder;

procedure Exigir(Condicao: Boolean; const Campo: string; I, J: Integer);
begin
  if not Condicao then
    raise Exception.CreateFmt('Divergência em %s [%d,%d].', [Campo, I, J]);
end;

procedure Igual(const A, B: TBigInt; const Campo: string; I, J: Integer);
begin
  Exigir(BigCompare(A,B) = 0, Campo, I, J);
end;

procedure EstadoIgual(const A: TPastafariSauceState; const B: TSauceResult;
  const Campo: string; Ronda: Integer);
var I: Integer;
begin
  for I := 1 to 6 do begin
    Igual(A.Bowls[I], B.Bowls[I], Campo, Ronda, I);
    Exigir(A.OrderAtDrop46[I] = B.OrderAtDrop46[I], Campo + ' ordem', Ronda, I);
  end;
end;

{ Enumerar por sucessor lexicográfico, sem fatoriais nem seleção por blocos. }
procedure Enumerar(out Tabela: TPermutacoes);
var A, B: TPastafariBowlOrder;
  N: TBowlOrder;
  I, J, K: Integer;
  procedure Trocar(P, Q: Integer);
  var Aux: Integer;
  begin
    Aux := A[P]; A[P] := A[Q]; A[Q] := Aux;
  end;
begin
  for I := 1 to 6 do A[I] := I;
  for K := 1 to 720 do begin
    Tabela[K] := A;
    N := NormativeOracle.BowlOrderFromNumber(K);
    B := BowlOrderForOrdinal(K);
    for I := 1 to 6 do
      Exigir((A[I] = N[I]) and (A[I] = B[I]), 'permutação', K, I);
    I := 5;
    while I > 0 do begin
      if A[I] < A[I+1] then Break;
      Dec(I);
    end;
    Exigir((I = 0) = (K = 720), 'fim das permutações', K, I);
    if I = 0 then Break;
    J := 6;
    while A[J] < A[I] do Dec(J);
    Trocar(I,J);
    Inc(I); J := 6;
    while I < J do begin
      Trocar(I,J);
      Inc(I); Dec(J);
    end;
  end;
end;

procedure ConferirOcultas(const C, T: TBigInt; const W: NormativeOracle.TWorkCounts;
  const S: TStoneTable; const Ocultas: THiddenDropHistory);
var Rasto: THiddenDropTrace;
  Historico: THiddenDropHistory;
  Referencia: THiddenDrops;
  K, J: Integer;
  X: TBigInt;
begin
  Referencia := BuildHiddenDrops(W,S);
  Historico := HiddenDropHistory(C,T,Rasto);
  for K := 1 to 7 do begin
    X := BigAdd(W.Action, BigMultiplyInt64(W.Target, 2*K+1));
    X := BigAdd(X, BigMultiplyInt64(W.Distance, 3*K+1));
    X := BigAdd(X, BigMultiplyInt64(W.Connection, 4*K+2));
    X := BigAdd(X, BigMultiplyInt64(W.Direction, 4*K+4));
    for J := 5 downto 1 do X := BigAdd(X, S[K][J]);
    X := NormativeSave(X);
    Igual(X,Rasto[K,0],'início oculto',K,0);
    for J := 1 to 7 do begin
      { x(x+3) em vez de duas parcelas separadas. }
      X := BigMultiply(X,BigAddInt64(X,3));
      X := NormativeSave(BigAddInt64(BigAdd(X,S[K][1+(J-1) mod 5]),J));
      Igual(X,Rasto[K,J],'moagem oculta',K,J);
    end;
    Igual(Historico[1-K],Referencia[K],'histórico oculto',K,1-K);
    Igual(Ocultas[1-K],Referencia[K],'depósito oculto',K,1-K);
  end;
end;

procedure ConferirVisiveis(const W: Stage02WorkCounts.TWorkCounts;
  const Pedras: TStoneSnapshotTable; const Ocultas: THiddenDropHistory;
  const Esperadas: TVisibleDrops; out V: TCompletedVisibleHistory);
const Recuos: array[1..3] of Integer = (1,3,7);
var I, J: Integer;
  P: array[1..3] of TBigInt;
  X, Y: TBigInt;
begin
  for I := 1 to 46 do begin
    for J := 1 to 3 do begin
      P[J] := AnteriorComRemendo(Ocultas,V,I,Recuos[J]);
      Igual(P[J],PriorHistoryRead(Ocultas,V,I,Recuos[J]),'leitura anterior',I,Recuos[J]);
    end;
    X := BigAddInt64(P[1],I);
    X := BigAdd(X, BigMultiplyInt64(P[2],3));
    X := BigAdd(X, BigMultiplyInt64(P[3],5));
    X := BigAdd(X, BigMultiplyInt64(Pedras[I][5],W.Direction));
    X := BigAdd(X, BigMultiply(Pedras[I][4],W.Connection));
    X := BigAdd(X, BigMultiply(Pedras[I][3],W.Distance));
    X := BigAdd(X, BigMultiply(Pedras[I][2],W.Target));
    X := BigAdd(X, BigMultiply(Pedras[I][1],W.Action));
    Y := NormativeSave(X);
    X := GuardarComRemendo(X);
    Igual(X,Y,'início visível',I,0);
    for J := 1 to 11 do begin
      Y := VisibleGrindStep(Y,P[1],P[2],P[3],Pedras[I],J);
      X := MoagemComRemendo(X,P[1],P[2],P[3],Pedras[I],J);
      Igual(X,Y,'moagem visível',I,J);
    end;
    V[I] := X;
    Igual(V[I],Esperadas[I],'gota visível',I,0);
  end;
end;

{ O traço público pertence a PastafariCalendar. A máquina da etapa 54
  devolve apenas o estado final, confrontado separadamente abaixo. }
procedure ConferirTacas(const Tabela: TPermutacoes; const W: NormativeOracle.TWorkCounts;
  const S: TStoneTable; const Pedras: TStoneSnapshotTable; const V: TCompletedVisibleHistory;
  const Esperado: TSauceResult);
var Producao: TPastafariSauceState;
  Gotas: TPastafariBowlStateTrace;
  Mexidas: TPastafariPostStirTrace;
  Antes, Depois: TBowls;
  Ordem, Posicao, OrdemDaAPI: TPastafariBowlOrder;
  OrdemNormativa: TBowlOrder;
  R, M, I, P, N: Integer;
  Chave, Esquerda, Direita, Parcela, Soma, Produto: TBigInt;
begin
  Antes := InitialBowls(W);
  for I := 1 to 6 do Producao.Bowls[I] := BigClone(Antes[I]);
  PastafariCalendar.ApplyVisibleDropsToBowls(Producao.Bowls,V,Pedras,
    Producao.OrderAtDrop46,Gotas);
  for I := 1 to 6 do begin
    Igual(Producao.Bowls[I],Gotas[46][I],'fim das gotas',46,I);
    Exigir(Producao.OrderAtDrop46[I] = Esperado.OrderAtDrop46[I],'ordem retida',46,I);
  end;
  ApplyPostStir12(Producao,Mexidas);
  for R := 1 to 58 do begin
    M := R-46;
    if M <= 0 then Chave := V[R]
    else begin
      Chave := BigFromInt64(149*M);
      for I := 6 downto 1 do Chave := BigAdd(Chave,Antes[I]);
      Chave := NormativeSave(Chave);
    end;
    N := Integer(BigToInt64Exact(BigRegularModPositive(Chave,BigFromInt64(720))));
    if N = 0 then N := 720;
    Ordem := Tabela[N];
    OrdemDaAPI := BowlOrderForDropValue(Chave);
    OrdemNormativa := BowlOrderFromDrop(Chave);
    for P := 1 to 6 do begin
      Exigir((Ordem[P] = OrdemDaAPI[P]) and (Ordem[P] = OrdemNormativa[P]),
        'ordem da ronda',R,P);
      Posicao[Ordem[P]] := P;
    end;
    { Percorrer os identificadores físicos ao contrário. Procurar a
      posição pela inversa da permutação e ler só a geração anterior. }
    for I := 6 downto 1 do begin
      P := Posicao[I];
      if P = 1 then Esquerda := Antes[Ordem[6]] else Esquerda := Antes[Ordem[P-1]];
      if P = 6 then Direita := Antes[Ordem[1]] else Direita := Antes[Ordem[P+1]];
      Soma := BigAdd(Chave,Antes[I]);
      Produto := BigMultiply(Esquerda,Direita);
      if M <= 0 then begin
        if P <= 3 then begin
          Parcela := BigAddInt64(BigSquare(Chave), R*(2*P+1));
          Parcela := NormativeSave(BigAdd(Parcela,BigMultiply(Antes[I],S[R][P])));
          Soma := BigAdd(Soma,Parcela);
        end;
        Soma := BigAdd(Soma,S[R][1+(P-1) mod 5]);
        Soma := BigAdd(Soma,BigMultiplyInt64(Direita,3));
        Soma := BigAdd(Soma,BigMultiplyInt64(Esquerda,2));
        Produto := BigAddInt64(BigMultiplyInt64(Produto,5),P*R);
      end else begin
        Soma := BigAddInt64(Soma,M+P*P);
        Soma := BigAdd(Soma,BigMultiplyInt64(Direita,5));
        Soma := BigAdd(Soma,BigMultiplyInt64(Esquerda,3));
        Produto := BigMultiplyInt64(Produto,7);
      end;
      Depois[I] := NormativeSave(BigAdd(Produto,BigMultiply(Soma,Soma)));
      if M <= 0 then Igual(Depois[I],Gotas[R][I],'taça após gota',R,I)
      else Igual(Depois[I],Mexidas[M][I],'taça após mexida',M,I);
    end;
    Antes := Depois;
  end;
  EstadoIgual(Producao,Esperado,'traço final',58);
end;

procedure ConferirFluxos(const Molho: TPastafariSauceState; const Esperado: TSauceResult);
const Selos: array[1..11] of Integer = (1,10,11,12,20,21,22,30,31,32,33);
var I, J, Selo: Integer;
  Referencia: TAnswerStream;
  Fluxo: TPastafariAnswerStream;
  Curta, Larga: TBigInt;
begin
  Curta := BigFromInt64(922);
  Larga := BigSquare(NormativeM);
  for I := 1 to 6 do begin
    Exigir(NextBowlInSauceState(Molho,I) = NormativeOracle.NextBowlInDrop46Order(Esperado,I),
      'vizinho',I,0);
    for J := 1 to 11 do begin
      Selo := Selos[J];
      Fluxo := AskBowlInSauceState(Molho,I,Selo);
      Referencia := AskBowl(Esperado,I,Selo);
      Igual(Fluxo.First,Referencia.First,'primeira resposta',I,Selo);
      Exigir(Fluxo.DirectionStep = Referencia.DirectionStep,'sentido do fluxo',I,Selo);
      { O oráculo iterativo tem no máximo 221 rejeições para 922
        e nenhuma para M ao quadrado. }
      Igual(PastafariCalendar.ChooseRankShort(Fluxo,Curta),
        NormativeOracle.ChooseRankShort(Referencia,Curta),'posição curta',I,Selo);
      Igual(PastafariCalendar.ChooseRankWide(Fluxo,Larga),
        NormativeOracle.ChooseRankWide(Referencia,Larga),'posição larga',I,Selo);
    end;
  end;
end;

procedure ConferirRecuperacoes(const F: TBigInt; const Esperado: TSauceResult);
var R, Contador: Integer;
  Retorno: TPastafariSauceState;
  Esgotou: Boolean;
begin
  for R := 1 to 58 do begin
    Retorno := SauceWithScarsQA(F,F,R,1,Contador);
    Exigir(Contador = 1,'recuperação única',R,Contador);
    EstadoIgual(Retorno,Esperado,'resultado recuperado',R);
    Esgotou := False;
    Contador := -1;
    try
      Retorno := SauceWithScarsQA(F,F,R,2,Contador);
    except
      on E: EInvalidOp do begin
        if (Contador <> 2) or (Pos('Segunda tentativa',E.Message) <> 1) or
           (Pos('ronda '+IntToStr(R)+'.',E.Message) = 0) then raise;
        Esgotou := True;
      end;
    end;
    Exigir(Esgotou,'esgotamento sem exceção',R,Contador);
    Retorno := SauceWithScarsQA(F,F,R,0,Contador);
    Exigir(Contador = 0,'resíduo de recuperação',R,Contador);
    EstadoIgual(Retorno,Esperado,'estado limpo após erro',R);
  end;
end;

procedure ConferirPar(const C, T: TBigInt; const Tabela: TPermutacoes;
  TestarFalhas: Boolean);
var W: NormativeOracle.TWorkCounts;
  Contas: Stage02WorkCounts.TWorkCounts;
  S: TStoneTable;
  Pedras, Outra: TStoneSnapshotTable;
  Ocultas: THiddenDropHistory;
  V: TCompletedVisibleHistory;
  Esperadas: TVisibleDrops;
  Esperado: TSauceResult;
  Molho: TPastafariSauceState;
  I, J: Integer;
begin
  W := NormativeOracle.WorkCounts(C,T);
  Contas := ContasComRemendos(C,T);
  Igual(Contas.Action,W.Action,'ação',1,0);
  Igual(Contas.Target,W.Target,'alvo',2,0);
  Igual(Contas.Distance,W.Distance,'distância',3,0);
  Igual(Contas.Connection,W.Connection,'ligação',4,0);
  Igual(BigFromInt64(Contas.Direction),W.Direction,'sentido',5,0);
  S := BuildStones;
  Pedras := PedrasComRemendo;
  Outra := StoneSnapshot;
  for I := 1 to 46 do
    for J := 1 to 5 do begin
      Igual(Pedras[I][J],S[I][J],'pedra remendada',I,J);
      Igual(Outra[I][J],S[I][J],'pedra anterior',I,J);
    end;
  Ocultas := OcultasComRemendo(Contas,Pedras);
  ConferirOcultas(C,T,W,S,Ocultas);
  Esperadas := BuildVisibleDrops(W,S,BuildHiddenDrops(W,S));
  ConferirVisiveis(Contas,Pedras,Ocultas,Esperadas,V);
  Esperado := NormativeOracle.Sauce(C,T);
  ConferirTacas(Tabela,W,S,Pedras,V,Esperado);
  Molho := SauceWithScars(C,T);
  EstadoIgual(Molho,Esperado,'molho da máquina',58);
  ConferirFluxos(Molho,Esperado);
  if TestarFalhas then ConferirRecuperacoes(C,Esperado);
end;

procedure VerificarRondas;
var Tabela: TPermutacoes;
  F, Anterior, Seguinte: TBigInt;
begin
  Enumerar(Tabela);
  F := BigFromInt64(-15055671);
  Anterior := BigSubtractInt64(F,1);
  Seguinte := BigAddInt64(F,1);
  ConferirPar(F,F,Tabela,True);
  ConferirPar(Seguinte,Anterior,Tabela,False);
  ConferirPar(Anterior,Seguinte,Tabela,False);
end;

end.

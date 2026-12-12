unit Stage54LegacySauce;

{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}

interface

uses BigInt, Stage02WorkCounts, PastafariCalendar;

function GuardarComRemendo(const X: TBigInt): TBigInt;
function ContasComRemendos(const C, T: TBigInt): TWorkCounts;
function PedrasComRemendo: TStoneSnapshotTable;
function OcultasComRemendo(const Contas: TWorkCounts;
  const Pedras: TStoneSnapshotTable): THiddenDropHistory;
function AnteriorComRemendo(const Ocultas: THiddenDropHistory;
  const Visiveis: TCompletedVisibleHistory; I, Back: Integer): TBigInt;
function MoagemComRemendo(const X, P1, P3, P7: TBigInt;
  const Pedras: TStoneSnapshot; Passo: Integer): TBigInt;

implementation

uses SysUtils;

const
  FundacaoAntiga = -15055671;
  ModuloAntigo = '170141183460469231731687303715884105727';
  CoeficientesInvertidos: array[1..7, 1..4] of Integer = (
    (15,22,30,32), (13,19,26,28), (11,16,22,24), (9,13,18,20),
    (7,10,14,16), (5,7,10,12), (3,4,6,8));
  PedraOculta: array[0..7] of Integer = (0,1,2,3,4,5,1,2);
  MoagemComSentinela: array[0..11, 1..5] of Integer = (
    (0,0,0,0,0),
    (3,5,7,11,1), (5,7,11,13,2), (7,11,13,17,3),
    (11,13,17,19,4), (13,17,19,23,5), (17,19,23,29,1),
    (19,23,29,31,2), (23,29,31,37,3), (29,31,37,41,4),
    (31,37,41,43,5), (37,41,43,47,1));

function RestoAntigo(const X, M: TBigInt): TBigInt;
begin
  Result := BigRegularModPositive(X, M);
end;

function GuardarComRemendo(const X: TBigInt): TBigInt;
var M: TBigInt;
begin
  M := BigFromDecimal(ModuloAntigo);
  Result := RestoAntigo(X, M);
  if BigIsZero(Result) then Result := M;
end;

function EtiquetaAntiga(const Dia: TBigInt): TBigInt;
begin
  Result := BigMultiplyInt64(BigAbs(BigSubtractInt64(Dia, FundacaoAntiga)), 2);
end;

function EtiquetaComRemendo(const Dia: TBigInt): TBigInt;
var Posicao: Integer;
begin
  Result := EtiquetaAntiga(Dia);
  Posicao := BigCompare(Dia, BigFromInt64(FundacaoAntiga));
  if Posicao >= 0 then Result := BigAddInt64(Result, 1);
  if (Posicao = 0) and (BigCompare(Result, BigOne) <> 0) then Result := BigOne;
end;

function DistanciaAntiga(const C, T: TBigInt): TBigInt;
begin
  Result := BigAbs(BigSubtract(EtiquetaComRemendo(C), EtiquetaComRemendo(T)));
end;

function ContasComRemendos(const C, T: TBigInt): TWorkCounts;
var D, Cronologica: TBigInt;
  Sentido: Integer;
begin
  Result.Action := EtiquetaComRemendo(C);
  Result.Target := EtiquetaComRemendo(T);
  D := DistanciaAntiga(C, T);
  Cronologica := BigAbs(BigSubtract(T, C));
  if BigCompare(D, Cronologica) <> 0 then D := Cronologica;
  Result.Distance := BigAddInt64(D, 1);
  Result.Connection := BigAdd(Result.Action, Result.Target);
  Result.Direction := 2;
  Sentido := BigCompare(T, C);
  if Sentido < 0 then Result.Direction := 1;
  if Sentido > 0 then Result.Direction := 3;
end;

function ClonarPedras(const Fonte: TStoneSnapshot): TStoneSnapshot;
var J: Integer;
begin
  for J := 1 to 5 do Result[J] := BigClone(Fonte[J]);
end;

function CalcularPedra(const Propria, Vizinha, Extra: TBigInt;
  Peso: Integer): TBigInt;
begin
  Result := GuardarComRemendo(BigAdd(BigAdd(BigSquare(Propria),
    BigMultiplyInt64(Vizinha, Peso)), Extra));
end;

procedure MutacaoAntiga(I: Integer; var S: TStoneSnapshot);
begin
  { Cada escrita fica visível às instruções seguintes, inclusive a última,
    que usa simultaneamente o novo trigo e a nova pedra amarga. }
  S[1] := CalcularPedra(S[1], S[2], BigFromInt64(I), 3);
  S[2] := CalcularPedra(S[2], S[3], S[1], 5);
  S[3] := CalcularPedra(S[3], S[4], S[2], 7);
  S[4] := CalcularPedra(S[4], S[5], S[3], 11);
  S[5] := CalcularPedra(S[5], S[1], S[4], 13);
end;

function CorrigirPedras(I: Integer; const S: TStoneSnapshot): TStoneSnapshot;
var Imagem, Trabalho: TStoneSnapshot;
begin
  Imagem := ClonarPedras(S);
  Trabalho := ClonarPedras(S);
  MutacaoAntiga(I, Trabalho);
  { As cinco substituições leem exclusivamente a imagem anterior. }
  Trabalho[1] := CalcularPedra(Imagem[1], Imagem[2], BigFromInt64(I), 3);
  Trabalho[2] := CalcularPedra(Imagem[2], Imagem[3], Imagem[1], 5);
  Trabalho[3] := CalcularPedra(Imagem[3], Imagem[4], Imagem[2], 7);
  Trabalho[4] := CalcularPedra(Imagem[4], Imagem[5], Imagem[3], 11);
  Trabalho[5] := CalcularPedra(Imagem[5], Imagem[1], Imagem[4], 13);
  Result := Trabalho;
end;

function PedrasComRemendo: TStoneSnapshotTable;
const Sementes: array[1..5] of Integer = (17,29,43,71,101);
var I: Integer;
  S: TStoneSnapshot;
begin
  for I := 1 to 5 do S[I] := BigFromInt64(Sementes[I]);
  Result[1] := ClonarPedras(S);
  for I := 2 to 46 do begin
    S := CorrigirPedras(I, S);
    Result[I] := ClonarPedras(S);
  end;
end;

function OcultaPorProximidade(K: Integer; const Contas: TWorkCounts;
  const Pedras: TStoneSnapshotTable): TBigInt;
var Linha, J: Integer;
  X, Antes: TBigInt;
begin
  Linha := 8-K;
  X := BigClone(Contas.Action);
  X := BigAdd(X, BigMultiplyInt64(Contas.Target, CoeficientesInvertidos[Linha,1]));
  X := BigAdd(X, BigMultiplyInt64(Contas.Distance, CoeficientesInvertidos[Linha,2]));
  X := BigAdd(X, BigMultiplyInt64(Contas.Connection, CoeficientesInvertidos[Linha,3]));
  X := BigAddInt64(X, Contas.Direction * CoeficientesInvertidos[Linha,4]);
  for J := 1 to 5 do X := BigAdd(X, Pedras[K][J]);
  X := GuardarComRemendo(X);
  for J := 1 to 7 do begin
    Antes := BigClone(X);
    X := BigAdd(BigSquare(Antes), BigMultiplyInt64(Antes, 3));
    X := BigAdd(X, Pedras[K][PedraOculta[J]]);
    X := GuardarComRemendo(BigAddInt64(X, J));
  end;
  Result := X;
end;

function OcultasComRemendo(const Contas: TWorkCounts;
  const Pedras: TStoneSnapshotTable): THiddenDropHistory;
var Deposito: array[1..7] of TBigInt;
  K, Fisico: Integer;
begin
  for K := 1 to 7 do Deposito[8-K] := OcultaPorProximidade(K, Contas, Pedras);
  { A ordem física é a antiga, da mais distante à mais próxima.
    A interface existente tem limite inferior -6 em vez de 1. }
  for Fisico := 1 to 7 do Result[Fisico-7] := Deposito[Fisico];
end;

function LerOculta(const Deposito: THiddenDropHistory; K: Integer): TBigInt;
var Fisico: Integer;
begin
  Fisico := 8-K;
  Result := BigClone(Deposito[Fisico-7]);
end;

function AnteriorAntigo(const Deposito: TCompletedVisibleHistory;
  I, Back: Integer): TBigInt;
begin
  Result := BigClone(Deposito[I-Back]);
end;

function AnteriorComRemendo(const Ocultas: THiddenDropHistory;
  const Visiveis: TCompletedVisibleHistory; I, Back: Integer): TBigInt;
var Posicao: Integer;
begin
  if (I < 1) or (I > 46) or not (Back in [1,3,7]) then
    raise ERangeError.Create('Coordenada de histórico inválida.');
  Posicao := I-Back;
  if Posicao >= 1 then Exit(AnteriorAntigo(Visiveis, I, Back));
  Result := LerOculta(Ocultas, 1-Posicao);
end;

function MoagemComRemendo(const X, P1, P3, P7: TBigInt;
  const Pedras: TStoneSnapshot; Passo: Integer): TBigInt;
var Antes, Bruto: TBigInt;
begin
  if (Passo < 1) or (Passo > 11) then
    raise ERangeError.Create('Passo de moagem fora de 1..11.');
  Antes := BigClone(X);
  Bruto := BigAdd(BigSquare(Antes), BigMultiplyInt64(Antes, MoagemComSentinela[Passo,1]));
  Bruto := BigAdd(Bruto, BigMultiplyInt64(P1, MoagemComSentinela[Passo,2]));
  Bruto := BigAdd(Bruto, BigMultiplyInt64(P3, MoagemComSentinela[Passo,3]));
  Bruto := BigAdd(Bruto, BigMultiplyInt64(P7, MoagemComSentinela[Passo,4]));
  Result := GuardarComRemendo(BigAdd(Bruto, Pedras[MoagemComSentinela[Passo,5]]));
end;

end.

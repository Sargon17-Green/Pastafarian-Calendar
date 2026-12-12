unit Stage54Sauce;

{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}{$GOTO ON}

interface

uses BigInt, PastafariCalendar;

function SauceWithScars(const CalculationDay, TargetDay: TBigInt): TPastafariSauceState;
{$IFDEF QA_ETAPA54}
function SauceWithScarsQA(const CalculationDay, TargetDay: TBigInt;
  FalhaNaRonda, Falhas: Integer; out Recuperacoes: Integer): TPastafariSauceState;
{$ENDIF}

implementation

uses SysUtils, Stage02WorkCounts, Stage54LegacySauce;

type
  TFase = (fPreparar, fSemear, fGota, fMoer, fMexida, fGuardar,
    fOrdenar, fVerter, fMisturar, fValidar, fRestaurar, fConfirmar, fFim);
  PParcela = ^TBigInt;
  TParcelasPorPosicao = array[1..6] of PParcela;

const
  Primos: array[1..6] of Integer = (17, 19, 23, 29, 31, 37);
  Blocos: array[1..6] of Integer = (120, 24, 6, 2, 1, 1);
  MaximoTentativas = 2;

{ A atribuição simples de TBigInt partilha os algarismos. A imagem de
  recuperação deve ser independente da memória de trabalho. }
procedure CopiarEstado(const Origem: TPastafariSauceState;
  out Destino: TPastafariSauceState);
var I: Integer;
begin
  Destino.OrderAtDrop46 := Origem.OrderAtDrop46;
  for I := 1 to 6 do Destino.Bowls[I] := BigClone(Origem.Bowls[I]);
end;

function MesmoEstado(const A, B: TPastafariSauceState): Boolean;
var I: Integer;
begin
  for I := 1 to 6 do
    if (A.OrderAtDrop46[I] <> B.OrderAtDrop46[I]) or
       (BigCompare(A.Bowls[I], B.Bowls[I]) <> 0) then Exit(False);
  Result := True;
end;

{ O ordinal aqui é de base zero. A lista de disponíveis encolhe após
  cada divisão, mantendo a ordem relativa dos identificadores. }
function Permutar(Ordinal: Integer): TPastafariBowlOrder;
label Selecionar, Deslocar, Avancar;
var Livres: TPastafariBowlOrder;
  P, Escolha, N: Integer;
begin
  if (Ordinal < 0) or (Ordinal >= 720) then
    raise ERangeError.Create('Ordinal das taças fora de 0..719.');
  for P := 1 to 6 do Livres[P] := P;
  P := 1;
  N := 6;
Selecionar:
  Escolha := 1 + Ordinal div Blocos[P];
  Ordinal := Ordinal mod Blocos[P];
  Result[P] := Livres[Escolha];
Deslocar:
  if Escolha >= N then goto Avancar;
  Livres[Escolha] := Livres[Escolha+1];
  Inc(Escolha);
  goto Deslocar;
Avancar:
  Dec(N);
  Inc(P);
  if P <= 6 then goto Selecionar;
end;

{ Reconstituir o ordinal pelo número de inversões à direita de cada
  posição. Nenhum identificador é usado como índice antes desta guarda. }
function OrdemValida(const Ordem: TPastafariBowlOrder; Ordinal: Integer): Boolean;
var I, J, Soma: Integer;
begin
  Soma := 0;
  for I := 1 to 6 do begin
    if not (Ordem[I] in [1..6]) then Exit(False);
    for J := I+1 to 6 do begin
      if Ordem[J] = Ordem[I] then Exit(False);
      if Ordem[J] < Ordem[I] then Inc(Soma, Blocos[I]);
    end;
  end;
  Result := Soma = Ordinal;
end;

function Executar(const CalculationDay, TargetDay: TBigInt;
  out Recuperacoes: Integer
  {$IFDEF QA_ETAPA54}; FalhaNaRonda, Falhas: Integer{$ENDIF}): TPastafariSauceState;
label Despachar, SemearTaca, ProximaGota, PassoMoagem, ProximaMexida,
  SomarTaca, Distribuir, Atualizar, Conferir;
var
  Fase: TFase;
  Contas: TWorkCounts;
  Pedras: TStoneSnapshotTable;
  Ocultas: THiddenDropHistory;
  Visiveis: TCompletedVisibleHistory;
  Atual, Imagem, Sombra: TPastafariSauceState;
  Ordem: TPastafariBowlOrder;
  Parcelas: TPastafariBowls;
  PorPosicao: TParcelasPorPosicao;
  Escritas: set of 1..6;
  Limite, P1, P3, P7, GotaMoida, Valor, X, Soma, Cruzado: TBigInt;
  Gota, Passo, Mexida, P, Id, Anterior, Seguinte, Indice: Integer;
  Ordinal, Tentativa, PosicaoUm: Integer;
  Valido: Boolean;
begin
  Recuperacoes := 0;
  Fase := fPreparar;
Despachar:
  case Fase of
    fPreparar:
      begin
        Contas := ContasComRemendos(CalculationDay, TargetDay);
        Pedras := PedrasComRemendo;
        Ocultas := OcultasComRemendo(Contas,Pedras);
        Limite := BigFromDecimal('170141183460469231731687303715884105727');
        P := 1;
        Fase := fSemear;
      end;
    fSemear:
      begin
SemearTaca:
        X := BigAdd(Contas.Action, BigMultiplyInt64(Contas.Target, P));
        X := BigAdd(BigAdd(X, Contas.Distance), Contas.Connection);
        X := BigAddInt64(X, Contas.Direction + Primos[P]*Primos[P]);
        Atual.Bowls[P] := GuardarComRemendo(BigAddInt64(BigSquare(X), P));
        Atual.OrderAtDrop46[P] := 0;
        Inc(P);
        if P <= 6 then goto SemearTaca;
        Gota := 0;
        Mexida := 0;
        Fase := fGota;
      end;
    fGota: goto ProximaGota;
    fMoer: goto PassoMoagem;
    fMexida: goto ProximaMexida;
    fGuardar:
      begin
        CopiarEstado(Atual, Imagem);
        Tentativa := 0;
        Fase := fOrdenar;
      end;
    fOrdenar:
      begin
        Inc(Tentativa);
        CopiarEstado(Imagem, Sombra);
        Escritas := [];
        if Mexida = 0 then Valor := GotaMoida
        else begin
          Soma := BigZero;
          P := 1;
SomarTaca:
          Soma := BigAdd(Soma, Imagem.Bowls[P]);
          Inc(P);
          if P <= 6 then goto SomarTaca;
          Valor := GuardarComRemendo(BigAddInt64(Soma, 149*Mexida));
        end;
        PosicaoUm := 1 + Integer(BigToInt64Exact(BigRegularModPositive(
          BigSubtractInt64(Valor, 1), BigFromInt64(720))));
        Ordinal := PosicaoUm-1;
        Ordem := Permutar(Ordinal);
        P := 1;
        if not OrdemValida(Ordem, Ordinal) then Fase := fRestaurar
        else if Mexida = 0 then Fase := fVerter
        else Fase := fMisturar;
      end;
    fVerter:
      begin
Distribuir:
        { Os nomes por posição apontam para as parcelas físicas por taça.
          Os três zeros também são escritos em cada nova distribuição. }
        PorPosicao[P] := @Parcelas[Ordem[P]];
        if P <= 3 then begin
          X := BigMultiply(Pedras[Gota][P], Imagem.Bowls[Ordem[P]]);
          X := BigAdd(BigSquare(Valor), X);
          PorPosicao[P]^ := GuardarComRemendo(BigAddInt64(X, (2*P+1)*Gota));
        end else PorPosicao[P]^ := BigZero;
        Inc(P);
        if P <= 6 then goto Distribuir;
        P := 1;
        Fase := fMisturar;
      end;
    fMisturar:
      begin
Atualizar:
        Id := Ordem[P];
        Anterior := Ordem[1 + (P+4) mod 6];
        Seguinte := Ordem[1 + P mod 6];
        Cruzado := BigMultiply(Imagem.Bowls[Anterior], Imagem.Bowls[Seguinte]);
        Soma := BigAdd(Imagem.Bowls[Id], Valor);
        if Mexida = 0 then begin
          Soma := BigAdd(Soma, BigMultiplyInt64(Imagem.Bowls[Anterior], 2));
          Soma := BigAdd(Soma, BigMultiplyInt64(Imagem.Bowls[Seguinte], 3));
          Soma := BigAdd(Soma, PorPosicao[P]^);
          Soma := BigAdd(Soma, Pedras[Gota][1 + (P-1) mod 5]);
          X := BigAdd(BigSquare(Soma), BigMultiplyInt64(Cruzado, 5));
          X := BigAddInt64(X, Gota*P);
        end else begin
          Soma := BigAdd(Soma, BigMultiplyInt64(Imagem.Bowls[Anterior], 3));
          Soma := BigAdd(Soma, BigMultiplyInt64(Imagem.Bowls[Seguinte], 5));
          Soma := BigAddInt64(Soma, Mexida + P*P);
          X := BigAdd(BigSquare(Soma), BigMultiplyInt64(Cruzado, 7));
        end;
        Sombra.Bowls[Id] := GuardarComRemendo(X);
        Include(Escritas, Id);
        Inc(P);
        if P <= 6 then goto Atualizar;
        if (Gota = 46) and (Mexida = 0) then Sombra.OrderAtDrop46 := Ordem;
        Fase := fValidar;
      end;
    fValidar:
      begin
        {$IFDEF QA_ETAPA54}
        { A sonda pode invalidar uma sombra sem tocar na imagem guardada. }
        if (Gota + Mexida = FalhaNaRonda) and (Tentativa <= Falhas) then
          Sombra.Bowls[Ordem[6]] := BigZero;
        {$ENDIF}
        Valido := (Escritas = [1..6]) and MesmoEstado(Atual, Imagem);
        P := 1;
Conferir:
        if (BigCompare(Sombra.Bowls[P], BigOne) < 0) or
           (BigCompare(Sombra.Bowls[P], Limite) > 0) then Valido := False;
        if (Gota = 46) and (Mexida = 0) then Indice := Ordem[P]
        else Indice := Imagem.OrderAtDrop46[P];
        if Sombra.OrderAtDrop46[P] <> Indice then Valido := False;
        Inc(P);
        if P <= 6 then goto Conferir;
        if Valido then Fase := fConfirmar else Fase := fRestaurar;
      end;
    fRestaurar:
      begin
        CopiarEstado(Imagem, Atual);
        Inc(Recuperacoes);
        if not MesmoEstado(Atual, Imagem) then
          raise EInvalidOp.Create('Reposição incompleta da imagem das taças.');
        if Tentativa >= MaximoTentativas then
          raise EInvalidOp.Create('Segunda tentativa inválida na ronda ' +
            IntToStr(Gota + Mexida) + '.');
        Fase := fOrdenar;
      end;
    fConfirmar:
      begin
        { Única publicação da ronda. Não avançar o histórico nem os
          contadores da ronda enquanto a sombra não estiver validada. }
        Atual := Sombra;
        if Mexida = 0 then Visiveis[Gota] := Valor;
        if Gota < 46 then Fase := fGota
        else if Mexida < 12 then Fase := fMexida
        else Fase := fFim;
      end;
    fFim:
      begin
        Result := Atual;
        Exit;
      end;
  end;
  goto Despachar;

ProximaGota:
  Inc(Gota);
  P1 := AnteriorComRemendo(Ocultas, Visiveis, Gota, 1);
  P3 := AnteriorComRemendo(Ocultas, Visiveis, Gota, 3);
  P7 := AnteriorComRemendo(Ocultas, Visiveis, Gota, 7);
  X := BigMultiply(Pedras[Gota][1], Contas.Action);
  X := BigAdd(X, BigMultiply(Pedras[Gota][2], Contas.Target));
  X := BigAdd(X, BigMultiply(Pedras[Gota][3], Contas.Distance));
  X := BigAdd(X, BigMultiply(Pedras[Gota][4], Contas.Connection));
  X := BigAdd(X, BigMultiplyInt64(Pedras[Gota][5], Contas.Direction));
  X := BigAdd(X, P1);
  X := BigAdd(X, BigMultiplyInt64(P3, 3));
  X := BigAdd(X, BigMultiplyInt64(P7, 5));
  X := GuardarComRemendo(BigAddInt64(X, Gota));
  Passo := 1;
  Fase := fMoer;
  goto Despachar;

PassoMoagem:
  X := MoagemComRemendo(X, P1, P3, P7, Pedras[Gota], Passo);
  Inc(Passo);
  if Passo <= 11 then goto PassoMoagem;
  GotaMoida := X;
  Fase := fGuardar;
  goto Despachar;

ProximaMexida:
  Inc(Mexida);
  Fase := fGuardar;
  goto Despachar;
end;

function SauceWithScars(const CalculationDay, TargetDay: TBigInt): TPastafariSauceState;
var Recuperacoes: Integer;
begin
  Result := Executar(CalculationDay, TargetDay, Recuperacoes
    {$IFDEF QA_ETAPA54}, 0, 0{$ENDIF});
end;

{$IFDEF QA_ETAPA54}
function SauceWithScarsQA(const CalculationDay, TargetDay: TBigInt;
  FalhaNaRonda, Falhas: Integer; out Recuperacoes: Integer): TPastafariSauceState;
begin
  if (FalhaNaRonda < 1) or (FalhaNaRonda > 58) or (Falhas < 0) or (Falhas > 2) then
    raise ERangeError.Create('Controlo de recuperação fora dos limites.');
  Result := Executar(CalculationDay, TargetDay, Recuperacoes, FalhaNaRonda, Falhas);
end;
{$ENDIF}

end.

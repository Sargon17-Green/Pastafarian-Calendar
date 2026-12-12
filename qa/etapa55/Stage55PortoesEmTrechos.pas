unit Stage55PortoesEmTrechos;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
interface
uses SysUtils, BigInt, Stage33YearSelection, Stage33YearLimitPatch;

const
  MAX_TRECHO_PORTOES=64;
  MAX_TRECHO_ANOS=1024;
  MAX_INDICE_SONDA=4096;

type
  TPortoesExtra = array of TBigInt;
  TLoteIntervalos = record
    Direcao:Integer;
    Primeiro:Int64;
    Valores:array of Integer;
  end;

  { Remendo em torno do seletor antigo: as rotinas Year5000, NextYear e
    PreviousYear continuam as mesmas, por despacho virtual de Portao. }
  TSeletorEmTrechos = class(TSelecaoAnosPatch16)
  private
    FPosExtra,FNegExtra:TPortoesExtra;
    FTamanho,FLimite:Integer;
    FLotes:Integer;
    procedure AnexarLote(const L:TLoteIntervalos);
  public
    constructor Create(Tamanho,Limite:Integer); reintroduce;
    function Portao(K:Int64):TBigInt; override;
    property Lotes:Integer read FLotes;
  end;

  { Cursor de invocação, sem aceitação de estados vindos de ficheiros.
    O percurso original conserva cada escolha completa. }
  TCursorEmTrechos = class
  private
    FSeletor:TSelecaoAnosPatch16;
    FCalculo:TBigInt;
    FAtual:TSelecaoAno;
    FPassos:Int64;
  public
    constructor Create(Seletor:TSelecaoAnosPatch16; const C:TBigInt);
    procedure Andar(Direcao,Quantidade:Integer);
    function Ler:TSelecaoAno;
    property Passos:Int64 read FPassos;
  end;

function CalcularLote(Direcao:Integer; Primeiro:Int64; Quantidade:Integer):TLoteIntervalos;

implementation
uses PastafariCalendar;

function CalcularLote(Direcao:Integer; Primeiro:Int64; Quantidade:Integer):TLoteIntervalos;
var I:Integer; N:Int64; F,Q:TBigInt; Molho:TPastafariSauceState;
    Fluxo:TPastafariAnswerStream; Valor:Int64;
begin
  if (Direcao<>1) and (Direcao<>-1) then
    raise ERangeError.Create('Sentido de lote inválido.');
  if (Quantidade<1) or (Quantidade>MAX_TRECHO_PORTOES) or (Primeiro<1) then
    raise ERangeError.Create('Dimensão de lote inválida.');
  if Primeiro>High(Int64)-(Quantidade-1) then
    raise ERangeError.Create('Índice de lote excede Int64.');
  Result.Direcao:=Direcao; Result.Primeiro:=Primeiro;
  SetLength(Result.Valores,Quantidade);
  F:=BigFromInt64(FOUNDATION);
  for I:=0 to Quantidade-1 do begin
    N:=Primeiro+I;
    { Reutilizar o molho de produção e a pergunta antiga com o sinal
      normativo. O ponto inicial de um lote não é uma nova fundação. }
    if Direcao=1 then Q:=BigAddInt64(F,N)
    else Q:=BigSubtractInt64(F,N);
    Molho:=MolhoProducaoPatch16(F,Q);
    Fluxo:=AskBowlInSauceState(Molho,1,1);
    Valor:=41+BigToInt64Exact(ChooseRankShort(Fluxo,BigFromInt64(922)));
    if (Valor<42) or (Valor>963) then
      raise ERangeError.Create('Intervalo de portões inválido.');
    Result.Valores[I]:=Integer(Valor);
  end;
end;

constructor TSeletorEmTrechos.Create(Tamanho,Limite:Integer);
begin
  inherited Create;
  if (Tamanho<1) or (Tamanho>MAX_TRECHO_PORTOES) or
     (Limite<1) or (Limite>MAX_INDICE_SONDA) then
    raise ERangeError.Create('Orçamento da sonda inválido.');
  FTamanho:=Tamanho; FLimite:=Limite; FLotes:=0;
  SetLength(FPosExtra,1); SetLength(FNegExtra,1);
  FPosExtra[0]:=BigFromInt64(FOUNDATION);
  FNegExtra[0]:=BigClone(FPosExtra[0]);
end;

procedure TSeletorEmTrechos.AnexarLote(const L:TLoteIntervalos);
var I,N,Total:Integer; Novo:TPortoesExtra;
begin
  if L.Direcao=1 then N:=Length(FPosExtra)
  else if L.Direcao=-1 then N:=Length(FNegExtra)
  else raise ERangeError.Create('Sentido de anexo inválido.');
  Total:=Length(L.Valores);
  if (L.Primeiro<>N) or (Total<1) or (Total>FTamanho) or
     (Int64(N)+Total-1>FLimite) then
    raise ERangeError.Create('Lote não contíguo ou fora do orçamento.');
  { Preparar uma sombra local; não confirmar metade de um lote. }
  SetLength(Novo,N+Total);
  for I:=0 to N-1 do
    if L.Direcao=1 then Novo[I]:=FPosExtra[I]
    else Novo[I]:=FNegExtra[I];
  for I:=0 to Total-1 do begin
    if (L.Valores[I]<42) or (L.Valores[I]>963) then
      raise ERangeError.Create('Intervalo de anexo inválido.');
    if L.Direcao=1 then Novo[N+I]:=BigAddInt64(Novo[N+I-1],L.Valores[I])
    else Novo[N+I]:=BigSubtractInt64(Novo[N+I-1],L.Valores[I]);
  end;
  if L.Direcao=1 then FPosExtra:=Novo else FNegExtra:=Novo;
  Inc(FLotes);
end;

function TSeletorEmTrechos.Portao(K:Int64):TBigInt;
var N,Q,Sentido:Integer; L:TLoteIntervalos;
begin
  { Limite explícito de cada sonda, não alegação de domínio global. }
  if (K < -Int64(FLimite)) or (K > FLimite) then
    raise ERangeError.Create('Portão fora do orçamento desta sonda.');
  Sentido:=1;
  if K<0 then Sentido:=-1;
  repeat
    if Sentido=1 then N:=Length(FPosExtra) else N:=Length(FNegExtra);
    if N>Abs(K) then Break;
    Q:=FTamanho;
    if N+Q-1>FLimite then Q:=FLimite-N+1;
    L:=CalcularLote(Sentido,N,Q);
    AnexarLote(L);
  until False;
  if K>=0 then Result:=BigClone(FPosExtra[K])
  else Result:=BigClone(FNegExtra[-K]);
end;

function CopiarPar(const P:TCandidatoAno):TCandidatoAno;
begin
  Result:=P;
  Result.Abertura:=BigClone(P.Abertura);
  Result.Fecho:=BigClone(P.Fecho);
end;

constructor TCursorEmTrechos.Create(Seletor:TSelecaoAnosPatch16; const C:TBigInt);
begin
  inherited Create;
  if Seletor=nil then raise EArgumentException.Create('Seletor ausente.');
  FSeletor:=Seletor;
  FCalculo:=BigClone(C);
  FAtual:=FSeletor.Year5000(FCalculo);
  FPassos:=0;
end;

procedure TCursorEmTrechos.Andar(Direcao,Quantidade:Integer);
var I:Integer; A:TSelecaoAno;
begin
  if ((Direcao<>1) and (Direcao<>-1)) or
     (Quantidade<1) or (Quantidade>MAX_TRECHO_ANOS) then
    raise ERangeError.Create('Orçamento de transições inválido.');
  for I:=1 to Quantidade do begin
    if Direcao=1 then begin
      A:=FSeletor.NextYear(FCalculo,FAtual.Ano);
      if (A.Ano.Par.IndiceAbertura<>FAtual.Ano.Par.IndiceFecho) or
         (BigCompare(A.Ano.Par.Abertura,FAtual.Ano.Par.Fecho)<>0) then
        raise Exception.Create('Descontinuidade à frente.');
    end else begin
      A:=FSeletor.PreviousYear(FCalculo,FAtual.Ano);
      if (A.Ano.Par.IndiceFecho<>FAtual.Ano.Par.IndiceAbertura) or
         (BigCompare(A.Ano.Par.Fecho,FAtual.Ano.Par.Abertura)<>0) then
        raise Exception.Create('Descontinuidade atrás.');
    end;
    if (BigCompare(A.Ano.Numero,BigAddInt64(FAtual.Ano.Numero,Direcao))<>0) or
       not CandidatoAnoPatch16(A.Ano.Par) then
      raise Exception.Create('Transição de ano inválida.');
    FAtual:=A; Inc(FPassos);
  end;
end;

function TCursorEmTrechos.Ler:TSelecaoAno;
var I:Integer;
begin
  Result.Contagem:=BigClone(FAtual.Contagem);
  Result.Rank:=BigClone(FAtual.Rank);
  Result.Pergunta:=BigClone(FAtual.Pergunta);
  Result.Selo:=FAtual.Selo;
  Result.Ano.Numero:=BigClone(FAtual.Ano.Numero);
  Result.Ano.Par:=CopiarPar(FAtual.Ano.Par);
  SetLength(Result.Candidatos,Length(FAtual.Candidatos));
  for I:=0 to High(Result.Candidatos) do
    Result.Candidatos[I]:=CopiarPar(FAtual.Candidatos[I]);
end;

end.

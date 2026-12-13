unit Stage54Calendar;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}{$GOTO ON}
interface

uses SysUtils, BigInt;

type
  TDataPastafariana = record
    Ano: TBigInt;
    NomeCosteleta: UnicodeString;
    DiaCosteleta: Integer;
    NomeMes: UnicodeString;
    DiaMes: Integer;
  end;
  TDiagnosticoCalendario = record
    IndiceCosteleta, IndiceMes, Palpite, Recuperacoes: Integer;
    DaCache, MolhoAntigoExecutado, CorrigiuAno: Boolean;
    Percurso, Resumo, EstimativaIgnorada: string;
  end;
  ERecuperacaoCalendario = class(Exception);

function CalendarDateSpaghetti(const CalculationDay,TargetDay:TBigInt):TDataPastafariana;
function ResolverComDiagnostico(const C,T:TBigInt; out D:TDiagnosticoCalendario):TDataPastafariana;
{$IFDEF QA_ETAPA54}
function ResolverComFalhas(const C,T:TBigInt; Fase,Falhas:Integer; Registar:Boolean;
  MetricasIniciais:Integer; out D:TDiagnosticoCalendario):TDataPastafariana;
{$ENDIF}

implementation
uses MonsterBootstrap, PastafariCalendar, SourceLanguageCatalog, Stage33YearSelection,
{$ifdef QA_ETAPA55_TRECHOS}
  Etapa55Memoria, Stage52OpeningDiscovery,
{$endif}
  Stage39YearStructureCache, Stage41StructureSaucePatch, Stage53OpeningPatch,
  Stage54Sauce, Stage54YearBuilder;

type
  TModo = (moPortaoExclusivo,moOrdemRetida,moCacheProtegida,moMolhoAntigo,
    moFamiliaVirtual,moTeceduraAntiga,moDiaPorOcorrencias);
  TModos = set of TModo;
  TContextoPrincipal = class(TMonsterContext)
    Modos:TModos;
    Etapa:Integer;
    Selecao:TSelecaoAno;
    AnoHistorico:TAnoSelecionado;
    Molho:TPastafariSauceState;
    Pendente, Estrutura:ICalendarioAno;
    Candidato:TDataPastafariana;
    Diagnostico:TDiagnosticoCalendario;
    Registar:Boolean;
    procedure Evento(const Nome:string);
  end;
{$ifdef QA_ETAPA55_TRECHOS}
  TSeletorComHistorico = class(TSeletorTrechosVerificados)
  private
    FMemoria:TMemoriaTrechos;
    FConfirmado:TAnoSelecionado;
    FTemAno:Boolean;
  protected
    function PosicaoAnual(const C,Q:TBigInt; Selo:Integer; const N:TBigInt):TBigInt; override;
  public
    destructor Destroy; override;
    procedure AbrirTrechos(const C,T:TBigInt);
    function Localizar(const C,T:TBigInt; out Antigo:TAnoSelecionado):TSelecaoAno;
    procedure ConfirmarAno(const C:TBigInt; const Ano:TAnoSelecionado); override;
  public
{$else}
  TSeletorComHistorico = class(TSelecaoAnosPatch16)
{$endif}
    PerguntaAntiga, PerguntaCorrigida:TBigInt;
    function Portao(K:Int64):TBigInt; override;
  end;
  TGestorPrincipal = class
    Arranque:TMonsterManager;
    Validacao:TValidationManager;
    Metricas:TMetricsManager;
    Seletor:TSeletorComHistorico;
    constructor Create;
    destructor Destroy; override;
    procedure Preparar(X:TContextoPrincipal);
    procedure ValidarAno(X:TContextoPrincipal);
    procedure AceitarMolho(X:TContextoPrincipal);
    procedure ValidarLeitura(X:TContextoPrincipal);
    procedure Recuperar(X:TContextoPrincipal; const Anterior:ICalendarioAno);
  end;

const ModosFixos:TModos=[moPortaoExclusivo..moDiaPorOcorrencias];

function PerguntaPositivaAntiga(N:Int64):TBigInt;
begin
  Result:=BigAddInt64(BigFromInt64(FOUNDATION),N);
end;

function TSeletorComHistorico.Portao(K:Int64):TBigInt;
begin
{$ifdef QA_ETAPA55_TRECHOS}
  if FMemoria<>nil then begin
    if (K < -LIMITE_NEGATIVO) or (K>LIMITE_POSITIVO) then
      raise ERangeError.Create('Portão fora do prefixo recebido.');
  end else if (K < -MAX_GATE_INDEX) or (K > MAX_GATE_INDEX) then
    raise ERangeError.Create('Portão fora da janela autorizada.');
{$else}
  if (K < -MAX_GATE_INDEX) or (K > MAX_GATE_INDEX) then
    raise ERangeError.Create('Portão fora da janela autorizada.');
{$endif}
  PerguntaAntiga:=PerguntaPositivaAntiga(Abs(K));
  if K<0 then PerguntaCorrigida:=BigSubtractInt64(BigFromInt64(FOUNDATION),Abs(K))
  else PerguntaCorrigida:=PerguntaAntiga;
  { A cache da etapa 33 usa a pergunta com sinal para cada intervalo
    materializado. Manter o argumento antigo apenas para o diagnóstico. }
{$ifdef QA_ETAPA55_TRECHOS}
  if FMemoria<>nil then Exit(FMemoria.Dia(K));
{$endif}
  Result:=inherited Portao(K);
end;
{$ifdef QA_ETAPA55_TRECHOS}

destructor TSeletorComHistorico.Destroy;
begin
  FMemoria.Free;
  inherited Destroy;
end;

procedure TSeletorComHistorico.AbrirTrechos(const C,T:TBigInt);
begin
  if (BigCompare(C,BigFromInt64(FOUNDATION))=0) and (BigCompare(T,C)<=0) then
    FMemoria:=TMemoriaTrechos.Create;
end;

function TSeletorComHistorico.PosicaoAnual(const C,Q:TBigInt; Selo:Integer;
  const N:TBigInt):TBigInt;
begin
  if FMemoria=nil then Exit(inherited PosicaoAnual(C,Q,Selo,N));
  Result:=FMemoria.Escolher(C,Q,Selo,N);
end;

procedure TSeletorComHistorico.ConfirmarAno(const C:TBigInt; const Ano:TAnoSelecionado);
begin
  if (FMemoria=nil) or not FTemAno or (BigCompare(C,BigFromInt64(FOUNDATION))<>0) or
     (BigCompare(Ano.Numero,FConfirmado.Numero)<>0) or
     (Ano.Par.IndiceAbertura<>FConfirmado.Par.IndiceAbertura) or
     (Ano.Par.IndiceFecho<>FConfirmado.Par.IndiceFecho) or
     (BigCompare(Ano.Par.Abertura,FConfirmado.Par.Abertura)<>0) or
     (BigCompare(Ano.Par.Fecho,FConfirmado.Par.Fecho)<>0) or
     (BigCompare(Portao(Ano.Par.IndiceAbertura),Ano.Par.Abertura)<>0) or
     (BigCompare(Portao(Ano.Par.IndiceFecho),Ano.Par.Fecho)<>0) then
    raise ERangeError.Create('Ano sem confirmação no percurso.');
end;

function TSeletorComHistorico.Localizar(const C,T:TBigInt;
  out Antigo:TAnoSelecionado):TSelecaoAno;
var Passos,Parcela:Integer;
  procedure Recuar;
  var Outra:TSelecaoAno;
  begin
    if Passos>=MAXIMO_RECUOS then raise ERangeError.Create('Fim dos trechos confirmados.');
    Outra:=PreviousYear(C,Result.Ano);
    if (Outra.Ano.Par.IndiceFecho<>Result.Ano.Par.IndiceAbertura) or
       (BigCompare(Outra.Ano.Par.Fecho,Result.Ano.Par.Abertura)<>0) or
       (BigCompare(BigAddInt64(Outra.Ano.Numero,1),Result.Ano.Numero)<>0) then
      raise ERangeError.Create('Falha de adjacência no percurso anual.');
    Result:=Outra; Inc(Passos);
  end;
begin
  FTemAno:=False;
  if FMemoria=nil then begin
    Result.Ano:=ProcurarAnoCorrigido(Self,C,T,Antigo);
    Exit;
  end;
  Result:=Year5000(C); Passos:=0;
  { A procura antiga inclui ambas as pontas. Retomar a mesma sequência
    de passos em trechos de até 1024, mantendo a família de cada passo. }
  while not AnoAntigoInclui(Result.Ano,T) do begin
    Parcela:=0;
    repeat
      Recuar; Inc(Parcela);
    until (Parcela=1024) or AnoAntigoInclui(Result.Ano,T);
  end;
  Antigo:=Result.Ano;
  if BigCompare(T,Antigo.Par.Abertura)=0 then Recuar;
  if not AnoInclui(Result.Ano,T) or
     (BigCompare(Result.Ano.Numero,BigFromInt64(5000-Passos))<>0) then
    raise ERangeError.Create('Falha na confirmação da pertença.');
  FConfirmado:=Result.Ano; FTemAno:=True;
  ConfirmarAno(C,Result.Ano);
end;
{$endif}

function EstimativaPorSaltoAntigo(const Ancora:TAnoSelecionado; const Alvo:TBigInt):TBigInt;
var Delta,Q,R:TBigInt;
begin
  Delta:=BigSubtract(Alvo,BigAddInt64(Ancora.Par.Abertura,1));
  BigDivModPositive(BigAbs(Delta),BigFromInt64(365),Q,R);
  if Delta.Sign<0 then begin
    Q:=BigNegate(Q);
    if not BigIsZero(R) then Q:=BigSubtractInt64(Q,1);
  end;
  Result:=BigAdd(Ancora.Numero,Q);
end;

procedure TContextoPrincipal.Evento(const Nome:string);
begin
  if not Registar then Exit;
  SetLength(Logs,Length(Logs)+1);
  Logs[High(Logs)]:=UTF8Decode(Nome);
  Diagnostico.Percurso:=Diagnostico.Percurso+'/'+IntToStr(Etapa);
end;

constructor TGestorPrincipal.Create;
begin
  inherited Create;
  Arranque:=TMonsterManager.Create;
  Validacao:=TValidationManager.Create;
  Metricas:=TMetricsManager.Create;
  Seletor:=TSeletorComHistorico.Create;
end;

destructor TGestorPrincipal.Destroy;
begin
  Seletor.Free;
  Metricas.Free;
  Validacao.Free;
  Arranque.Free;
  inherited Destroy;
end;

procedure VerificarInteiro(const Dia:TBigInt);
var I:Integer;
begin
  if (Dia.Sign < -1) or (Dia.Sign > 1) or
     ((Length(Dia.Digits)=0)<>(Dia.Sign=0)) then
    raise EArgumentException.Create('Dia inteiro inválido.');
  if (Length(Dia.Digits)>0) and (Dia.Digits[High(Dia.Digits)]=0) then
    raise EArgumentException.Create('Representação não normalizada.');
  for I:=0 to High(Dia.Digits) do
    if Dia.Digits[I]>=BIG_BASE then raise EArgumentException.Create('Membro inválido.');
end;

procedure TGestorPrincipal.Preparar(X:TContextoPrincipal);
begin
  Validacao.RequireContextOwned(X);
  VerificarInteiro(X.CalculationDay);
  VerificarInteiro(X.TargetDay);
  if (X.Modos<>ModosFixos) or not SourceLanguageCatalogIsFrozen then
    raise Exception.Create('Configuração de calendário incoerente.');
  Arranque.ExecuteBootstrap(X);
  X.Phase:=mpDispatch;
  X.Status:=msRunning;
  Metricas.Increment(X,'calendario.chamadas');
end;

procedure TGestorPrincipal.ValidarAno(X:TContextoPrincipal);
begin
  if not AnoInclui(X.Selecao.Ano,X.TargetDay) then
    raise Exception.Create('O alvo não pertence ao ano selecionado.');
  if BigCompare(X.Selecao.Ano.Par.Abertura,Seletor.Portao(X.Selecao.Ano.Par.IndiceAbertura))<>0 then
    raise Exception.Create('Portão de abertura inconsistente.');
  if BigCompare(X.Selecao.Ano.Par.Fecho,Seletor.Portao(X.Selecao.Ano.Par.IndiceFecho))<>0 then
    raise Exception.Create('Portão de fecho inconsistente.');
  X.Diagnostico.CorrigiuAno:=BigCompare(X.AnoHistorico.Numero,X.Selecao.Ano.Numero)<>0;
end;

procedure TGestorPrincipal.AceitarMolho(X:TContextoPrincipal);
var R:TRespostaMolhoEstrutural; Novo:TPastafariSauceState; I:Integer;
begin
  { Manter o cálculo relativo ao alvo como diagnóstico. A via autoritativa
    usa o primeiro dia do ano e é verificada contra o remendo 20. }
  R:=RemendoMolhoEstrutural(X.CalculationDay,X.TargetDay,X.Selecao.Ano,@CopiarMolhoEstrutural);
  if not (R.FantasmaExecutado and R.FantasmaIgnorado) then
    raise Exception.Create('Caminho histórico do molho incompleto.');
  Novo:=SauceWithScars(X.CalculationDay,BigAddInt64(X.Selecao.Ano.Par.Abertura,1));
  for I:=1 to 6 do begin
    if (Novo.OrderAtDrop46[I]<>R.Selecionado.OrderAtDrop46[I]) or
       (BigCompare(Novo.Bowls[I],R.Selecionado.Bowls[I])<>0) then
      raise Exception.Create('Divergência na validação do molho estrutural.');
  end;
  X.Molho:=CopiarMolhoEstrutural(Novo);
  X.Diagnostico.MolhoAntigoExecutado:=True;
end;

procedure TGestorPrincipal.ValidarLeitura(X:TContextoPrincipal);
var IC,DC,IM,DM,P:Integer; Inicial:string;
begin
  Inicial:=X.Estrutura.Assinatura;
  X.Estrutura.Ler(X.TargetDay,IC,DC,IM,DM,P);
  if (Inicial='') or (Inicial<>X.Estrutura.Assinatura) or
     (IC<>X.Diagnostico.IndiceCosteleta) or (IM<>X.Diagnostico.IndiceMes) or
     (DC<>X.Candidato.DiaCosteleta) or (DM<>X.Candidato.DiaMes) or
     (P<>X.Diagnostico.Palpite) then
    raise Exception.Create('Cópia de validação inconsistente.');
  if (DC<1) or (DM<1) or (DM>123) or (X.Candidato.NomeCosteleta='') or
     (X.Candidato.NomeMes='') or (BigCompare(X.Candidato.Ano,X.Selecao.Ano.Numero)<>0) then
    raise Exception.Create('Resultado de cinco campos inválido.');
end;

procedure TGestorPrincipal.Recuperar(X:TContextoPrincipal; const Anterior:ICalendarioAno);
begin
  { O único erro transitório aceite ocorre antes da publicação do candidato.
    O ano e o molho já confirmados permanecem intactos. }
  X.Pendente:=nil;
  X.Estrutura:=Anterior;
  if X.RetryBudget<=0 then raise ERecuperacaoCalendario.Create('Tentativas esgotadas.');
  Dec(X.RetryBudget);
  Inc(X.Diagnostico.Recuperacoes);
  Metricas.Increment(X,'calendario.recuperacoes');
  X.Evento('recuperar');
end;

function Executar(const C,T:TBigInt; FaseFalha,Falhas:Integer;
  Registar:Boolean; Iniciais:Integer; out D:TDiagnosticoCalendario):TDataPastafariana;
label Despachar;
var
  X:TContextoPrincipal;
  Gestor:TGestorPrincipal;
  Guardado:IYearStructureCacheValue;
  Anterior:ICalendarioAno;
  Marca:string; Ancora:TSelecaoAno;
  I:Integer;
  procedure PontoDeControlo;
  begin
    if (X.Etapa=FaseFalha) and (Falhas>0) then begin
      Dec(Falhas);
      raise ERecuperacaoCalendario.Create('Interrupção transitória antes da confirmação.');
    end;
  end;
begin
  D:=Default(TDiagnosticoCalendario);
  X:=TContextoPrincipal.Create(C,T);
  Gestor:=nil;
  try
    Gestor:=TGestorPrincipal.Create;
    X.Modos:=ModosFixos;
    X.RetryBudget:=3;
    X.Registar:=Registar;
    for I:=1 to Iniciais do Gestor.Metricas.Increment(X,'calendario.chamadas');
    X.Etapa:=0;
Despachar:
    Anterior:=X.Estrutura;
    X.Evento('despacho');
    try
      case X.Etapa of
        0:begin
          Gestor.Preparar(X);
          X.Etapa:=10;
        end;
        10:begin
{$ifdef QA_ETAPA55_TRECHOS}
          Gestor.Seletor.AbrirTrechos(C,T);
{$endif}
          Ancora:=Gestor.Seletor.Year5000(C);
          X.Diagnostico.EstimativaIgnorada:=BigToDecimal(EstimativaPorSaltoAntigo(Ancora.Ano,T));
{$ifdef QA_ETAPA55_TRECHOS}
          X.Selecao:=Gestor.Seletor.Localizar(C,T,X.AnoHistorico);
{$else}
          X.Selecao.Ano:=ProcurarAnoCorrigido(Gestor.Seletor,C,T,X.AnoHistorico);
{$endif}
          Gestor.ValidarAno(X);
          X.Etapa:=20;
        end;
        20:begin
          Guardado:=CacheGetWithActionGuard(X.Selecao,C);
          if Guardado<>nil then begin
            if not Supports(Guardado,ICalendarioAno,X.Estrutura) then
              raise Exception.Create('Valor incompatível na cache do ano.');
            X.Diagnostico.DaCache:=True;
            Gestor.Metricas.Increment(X,'cache.acertos');
            X.Etapa:=80;
          end else begin
            Gestor.Metricas.Increment(X,'cache.ausencias');
            X.Etapa:=30;
          end;
        end;
        30:begin
          Gestor.AceitarMolho(X);
          X.Etapa:=40;
        end;
        40:begin
          { O construtor percorre as seleções 40, 50 e 60 sem expor
            uma partição ou tecedura parcial à cache partilhada. }
          X.Pendente:=ConstruirAno(C,X.Selecao.Ano,Gestor.Seletor,X.Molho);
          PontoDeControlo;
          X.Etapa:=70;
        end;
        70:begin
          if X.Pendente=nil then raise Exception.Create('Falta a estrutura pendente.');
          Marca:=X.Pendente.Assinatura;
          if (Marca='') or (Marca<>X.Pendente.Assinatura) or (X.Pendente.Resumo='') then
            raise Exception.Create('Estrutura anual incompleta.');
          X.Estrutura:=X.Pendente;
          X.Pendente:=nil;
          CachePutWithGuard(X.Selecao,C,X.Estrutura);
          X.Etapa:=80;
        end;
        80:begin
          PontoDeControlo;
          X.Estrutura.Ler(T,X.Diagnostico.IndiceCosteleta,X.Candidato.DiaCosteleta,
            X.Diagnostico.IndiceMes,X.Candidato.DiaMes,X.Diagnostico.Palpite);
          X.Candidato.Ano:=BigClone(X.Selecao.Ano.Numero);
          X.Candidato.NomeCosteleta:=CutletNameByCanonicalIndex(X.Diagnostico.IndiceCosteleta);
          X.Candidato.NomeMes:=MonthNameByCanonicalIndex(X.Diagnostico.IndiceMes);
          X.Diagnostico.Resumo:=X.Estrutura.Resumo;
          Gestor.ValidarLeitura(X);
          X.Etapa:=90;
        end;
        90:begin
          Gestor.Metricas.Increment(X,'calendario.sucessos');
          X.Status:=msCompleted; X.Phase:=mpCompleted;
          X.Evento('concluído');
          D:=X.Diagnostico;
          Result:=X.Candidato;
          Result.Ano:=BigClone(X.Candidato.Ano);
          Exit;
        end;
        else raise Exception.Create('Estado de despacho desconhecido.');
      end;
    except
      on E:ERecuperacaoCalendario do Gestor.Recuperar(X,Anterior);
      on E:Exception do begin
        X.Status:=msFailed; X.Phase:=mpFailed;
        X.LastErrorCode:='Falha na etapa '+IntToStr(X.Etapa);
        X.Pendente:=nil;
        raise;
      end;
    end;
    goto Despachar;
  finally
    Gestor.Free;
    X.Free;
  end;
end;

function CalendarDateSpaghetti(const CalculationDay,TargetDay:TBigInt):TDataPastafariana;
var D:TDiagnosticoCalendario;
begin
  Result:=ResolverComDiagnostico(CalculationDay,TargetDay,D);
end;

function ResolverComDiagnostico(const C,T:TBigInt; out D:TDiagnosticoCalendario):TDataPastafariana;
begin
  Result:=Executar(C,T,-1,0,True,0,D);
end;

{$IFDEF QA_ETAPA54}
function ResolverComFalhas(const C,T:TBigInt; Fase,Falhas:Integer; Registar:Boolean;
  MetricasIniciais:Integer; out D:TDiagnosticoCalendario):TDataPastafariana;
begin
  if not (Fase in [40,80]) or (Falhas<0) or (Falhas>4) or
     (MetricasIniciais<0) or (MetricasIniciais>100) then
    raise EArgumentException.Create('Parâmetros de ensaio fora do domínio.');
  Result:=Executar(C,T,Fase,Falhas,Registar,MetricasIniciais,D);
end;
{$ENDIF}
end.

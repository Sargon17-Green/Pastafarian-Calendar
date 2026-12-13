unit Stage54YearBuilder;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}

interface

uses BigInt, PastafariCalendar, Stage33YearSelection, Stage39YearStructureCache;

type
  {$ifdef QA_ETAPA55_TRECHOS}
  { O gestor deve conferir o cálculo e o ano na cadeia já verificada.
    Uma consulta sem essa correspondência deve levantar uma exceção. }
  TSeletorTrechosVerificados = class(TSelecaoAnosPatch16)
  public
    procedure ConfirmarAno(const C:TBigInt; const Ano:TAnoSelecionado); virtual; abstract;
  end;
  {$endif}
  ICalendarioAno = interface(IYearStructureCacheValue)
    ['{914E5E1C-B9DA-4411-A2B2-D3F404CCDFB8}']
    procedure Ler(const Alvo:TBigInt;
      out IndiceCosteleta,DiaCosteleta,IndiceMes,DiaMes,Palpite:Integer);
    function Assinatura:string;
    function Resumo:string;
  end;

function ConstruirAno(const C:TBigInt; const Ano:TAnoSelecionado;
  Seletor:TSelecaoAnosPatch16; const Molho:TPastafariSauceState):ICalendarioAno;

implementation

uses SysUtils, SourceLanguageCatalog, Stage33YearLimitPatch,
  Stage42CutletPartitionDiscovery, Stage43CutletPartitionPatch,
  Stage45CutletNamesPatch, Stage46MonthLengthsDiscovery,
  Stage47VirtualLegacyList, Stage49LegalWeaving, Stage51MonthDayPatch;

type
  TCalendarioAno = class(TInterfacedObject, IYearStructureCacheValue, ICalendarioAno)
  private
    FAbertura,FPrimeiro:TBigInt;
    FFins,FTecedura:TComprimentosLegados;
    FNomesCosteletas,FNomesMeses:TIndicesNomesPatch22;
    FCabecalho:string;
    FVizinhosAntigos:array[20..33] of Integer;
    FFluxos:array[20..33] of TPastafariAnswerStream;
    FParticao:TComposicaoLegada;
    FComprimentos:TComprimentosLegados;
    FEstado:Integer;
    procedure Avancar(Anterior,Novo:Integer);
    procedure RegistarFluxo(const Molho:TPastafariSauceState; Taca,Selo:Integer);
  public
    constructor Create(const C:TBigInt; const Ano:TAnoSelecionado;
      Seletor:TSelecaoAnosPatch16; const Molho:TPastafariSauceState);
    procedure Ler(const Alvo:TBigInt;
      out IndiceCosteleta,DiaCosteleta,IndiceMes,DiaMes,Palpite:Integer);
    function Assinatura:string;
    function Resumo:string;
  end;

procedure TCalendarioAno.Avancar(Anterior,Novo:Integer);
begin
  if FEstado<>Anterior then
    raise Exception.Create('Transição de construção anual fora de ordem.');
  FEstado:=Novo;
end;

function VizinhoFixoAntigo(Id:Integer):Integer;
begin
  if Id=6 then Result:=1 else Result:=Id+1;
end;

procedure TCalendarioAno.RegistarFluxo(const Molho:TPastafariSauceState; Taca,Selo:Integer);
begin
  if FFluxos[Selo].DirectionStep<>0 then
    raise Exception.Create('Selo estrutural já consultado.');
  FVizinhosAntigos[Selo]:=VizinhoFixoAntigo(Taca);
  FFluxos[Selo]:=AskBowlInSauceState(Molho,Taca,Selo);
end;

function Escolha(const F:TPastafariAnswerStream; const Total:TBigInt):TBigInt;
begin
  if BigCompare(Total,BigFromDecimal('170141183460469231731687303715884105727'))>0
  then Result:=ChooseRankWide(F,Total)
  else Result:=ChooseRankShort(F,Total);
end;

function NomesMensais(const Fluxo:TPastafariAnswerStream; K:Integer):TIndicesNomesPatch22;
var
  Repetitivo,Distinto,Digitos:TIndicesNomesPatch22;
  Livres:array[1..MONTH_NAME_COUNT] of Boolean;
  Total,Posicao,Q,Dividendo,Resto,Base:TBigInt;
  I,J,Pular:Integer;
  UsouLegado:Boolean;
begin
  if (K<MESES_MIN_ETAPA46) or (K>MONTH_NAME_COUNT) then
    raise ERangeError.Create('Quantidade de nomes mensais inválida.');
  Total:=BigOne;
  for I:=0 to K-1 do Total:=BigMultiplyUInt32(Total,MONTH_NAME_COUNT-I);
  Posicao:=Escolha(Fluxo,Total);

  { A hipótese com repetição usa primeiro o dígito de menor peso. }
  SetLength(Repetitivo,K);
  Base:=BigFromInt64(MONTH_NAME_COUNT);
  Dividendo:=BigSubtractInt64(Posicao,1);
  for I:=0 to K-1 do begin
    BigDivModPositive(Dividendo,Base,Q,Resto);
    Repetitivo[I]:=1+Integer(BigToInt64Exact(Resto));
    Dividendo:=Q;
  end;

  { Na família distinta, o último dígito tem base 47-K+1 e o
    primeiro tem base 47. Cada dígito conta índices livres menores. }
  SetLength(Digitos,K);
  Dividendo:=BigSubtractInt64(Posicao,1);
  for I:=K-1 downto 0 do begin
    BigDivModPositive(Dividendo,BigFromInt64(MONTH_NAME_COUNT-I),Q,Resto);
    Digitos[I]:=Integer(BigToInt64Exact(Resto));
    Dividendo:=Q;
  end;
  if not BigIsZero(Dividendo) then
    raise Exception.Create('Posição mensal não esgotada.');
  SetLength(Distinto,K);
  for J:=1 to MONTH_NAME_COUNT do Livres[J]:=True;
  for I:=0 to K-1 do begin
    Pular:=Digitos[I];
    for J:=1 to MONTH_NAME_COUNT do
      if Livres[J] then begin
        if Pular=0 then begin
          Distinto[I]:=J;
          Livres[J]:=False;
          Break;
        end;
        Dec(Pular);
      end;
    if Distinto[I]=0 then raise Exception.Create('Nome mensal não resolvido.');
  end;
  Result:=SelecionarSequenciaNomes(Repetitivo,Distinto,UsouLegado);
end;

function ListaDecimal(const V:array of Integer):string;
var I,J,P:Integer; S:string;
begin
  { Os vetores contêm apenas valores positivos de até quatro algarismos. }
  SetLength(Result,5*Length(V));
  P:=0;
  for I:=0 to High(V) do begin
    if (V[I]<1) or (V[I]>REAL_YEAR_MAX_PATCH) then
      raise Exception.Create('Elemento estrutural fora dos limites.');
    if I>0 then begin Inc(P); Result[P]:=',' end;
    S:=IntToStr(V[I]);
    for J:=1 to Length(S) do begin Inc(P); Result[P]:=S[J] end;
  end;
  SetLength(Result,P);
end;

procedure ConferirNomes(const V:array of Integer; N,Maximo:Integer);
var I:Integer; Vistos:set of 1..47;
begin
  Vistos:=[];
  if Length(V)<>N then raise Exception.Create('Quantidade de nomes inesperada.');
  for I:=0 to High(V) do begin
    if (V[I]<1) or (V[I]>Maximo) or (V[I] in Vistos) then
      raise Exception.Create('Índice de nome inválido ou repetido.');
    Include(Vistos,V[I]);
  end;
end;

procedure ConferirFios(const V,Tamanhos:array of Integer);
var I,J,K:Integer; Contagem,Finais:array[1..47] of Integer;
begin
  FillChar(Contagem,SizeOf(Contagem),0);
  K:=0;
  for I:=0 to High(V) do begin
    J:=V[I];
    if (J<1) or (J>Length(Tamanhos)) then raise Exception.Create('Mês inexistente.');
    if Contagem[J]=0 then begin
      Inc(K);
      if J<>K then raise Exception.Create('Primeira ocorrência fora de ordem.');
    end;
    Inc(Contagem[J]); Finais[J]:=I;
  end;
  if K<>Length(Tamanhos) then raise Exception.Create('Fio mensal ausente.');
  for J:=1 to K do begin
    if Contagem[J]<>Tamanhos[J-1] then raise Exception.Create('Fio incompleto.');
    if (J>1) and (Finais[J]<=Finais[J-1]) then
      raise Exception.Create('Última ocorrência fora de ordem.');
  end;
end;

{$ifdef QA_ETAPA55_TRECHOS}
type
  TVistaParticao = class(TSelecaoAnosPatch16)
  private
    FDias:array of TBigInt;
  public
    function Portao(K:Int64):TBigInt; override;
  end;

function TVistaParticao.Portao(K:Int64):TBigInt;
begin
  if (K<0) or (K>=Length(FDias)) then
    raise ERangeError.Create('Portão fora da vista da partição.');
  Result:=BigClone(FDias[K]);
end;

function PrepararParticao(const C:TBigInt; const Ano:TAnoSelecionado;
  Seletor:TSelecaoAnosPatch16; out Obrigatorio:Integer):TAnoSelecionado;
var
  A,B:Int64;
  Delta,Salto:TBigInt;
  G,I:Integer;
  Vista:TVistaParticao;
begin
  A:=Ano.Par.IndiceAbertura;
  B:=Ano.Par.IndiceFecho;
  Result:=Ano;
  if (A>=-MAX_GATE_INDEX) and (A<=MAX_GATE_INDEX) and
     (B>=-MAX_GATE_INDEX) and (B<=MAX_GATE_INDEX) then begin
    Obrigatorio:=DeslocamentoObrigatorio(C,Ano,Seletor);
    Exit;
  end;

  if not (Seletor is TSeletorTrechosVerificados) then
    raise ERangeError.Create('Falta uma fonte de trechos verificados.');
  Delta:=BigSubtract(BigFromInt64(B),BigFromInt64(A));
  if (BigCompare(Delta,BigFromInt64(6))<0) or (BigCompare(Delta,BigFromInt64(137))>0) then
    raise ERangeError.Create('Dimensão da partição fora dos limites.');
  G:=Integer(BigToInt64Exact(Delta));
  TSeletorTrechosVerificados(Seletor).ConfirmarAno(C,Ano);

  { Verificar toda a janela em índices absolutos. A+I está entre A e B.
    A tradução preserva os dias, o número do ano e todos os deslocamentos. }
  Vista:=TVistaParticao.Create;
  try
    SetLength(Vista.FDias,G+1);
    for I:=0 to G do begin
      Vista.FDias[I]:=BigClone(Seletor.Portao(A+I));
      if I=0 then Continue;
      Salto:=BigSubtract(Vista.FDias[I],Vista.FDias[I-1]);
      if (BigCompare(Salto,BigFromInt64(42))<0) or (BigCompare(Salto,BigFromInt64(963))>0) then
        raise ERangeError.Create('Intervalo entre portões inválido.');
    end;
    { A etapa 43 confronta os dois extremos com os dias originais e
      determina o corte em 0..G. Só a composição recebe estes índices. }
    Result.Par.IndiceAbertura:=0;
    Result.Par.IndiceFecho:=G;
    Obrigatorio:=DeslocamentoObrigatorio(C,Result,Vista);
  finally
    Vista.Free;
  end;
end;
{$endif}
constructor TCalendarioAno.Create(const C:TBigInt; const Ano:TAnoSelecionado;
  Seletor:TSelecaoAnosPatch16; const Molho:TPastafariSauceState);
var
  {$ifdef QA_ETAPA55_TRECHOS}
  AnoParticao:TAnoSelecionado;
  {$endif}
  Obrigatorio,Lacunas,Maximo,KC,Minimo,KM,Dias,I,FimAnterior:Integer; Cumpriu:Boolean;
  Portao:Int64;
  Posicao:TBigInt;
  Repeticao:TComprimentosLegados;
  Familia:TVirtualLegacyList;
  Teceduras:TListaTeceduras;
  UsouLegado:Boolean;
begin
  inherited Create;
  if not CandidatoAnoPatch16(Ano.Par) then
    raise ERangeError.Create('Ano fora do domínio real.');
  { O seletor valida os índices e os dois portões antes da conversão. }
  {$ifdef QA_ETAPA55_TRECHOS}
  AnoParticao:=PrepararParticao(C,Ano,Seletor,Obrigatorio);
  {$else}
  Obrigatorio:=DeslocamentoObrigatorio(C,Ano,Seletor);
  {$endif}
  Lacunas:=Integer(Ano.Par.IndiceFecho-Ano.Par.IndiceAbertura);
  FAbertura:=BigClone(Ano.Par.Abertura);
  FPrimeiro:=BigAddInt64(FAbertura,1);
  Dias:=Integer(BigToInt64Exact(BigSubtract(Ano.Par.Fecho,FAbertura)));

  Avancar(0,40);
  RegistarFluxo(Molho,2,20);
  RegistarFluxo(Molho,2,21);
  RegistarFluxo(Molho,5,22);
  Maximo:=Lacunas;
  if Maximo>CUTLET_NAME_COUNT then Maximo:=CUTLET_NAME_COUNT;
  KC:=5+Integer(BigToInt64Exact(Escolha(FFluxos[20],BigFromInt64(Maximo-5))));
  Posicao:=Escolha(FFluxos[21],ContarComposicoesFiltradas(Lacunas,KC,Obrigatorio));
  {$ifdef QA_ETAPA55_TRECHOS}
  FParticao:=EscolherComposicaoFiltrada(AnoParticao,KC,Obrigatorio,Posicao);
  {$else}
  FParticao:=EscolherComposicaoFiltrada(Ano,KC,Obrigatorio,Posicao);
  {$endif}
  Posicao:=Escolha(FFluxos[22],ContarPosicoesNomesPatch22(KC));
  FNomesCosteletas:=EscolherIndicesNomesPatch22(KC,Posicao,UsouLegado);
  SetLength(FFins,KC);
  ConferirNomes(FNomesCosteletas,KC,CUTLET_NAME_COUNT);
  Cumpriu:=Obrigatorio=0;
  Portao:=Ano.Par.IndiceAbertura;
  FimAnterior:=0;
  for I:=0 to KC-1 do begin
    Inc(Portao,FParticao[I]);
    if Portao-Ano.Par.IndiceAbertura=Obrigatorio then Cumpriu:=True;
    FFins[I]:=Integer(BigToInt64Exact(BigSubtract(Seletor.Portao(Portao),FAbertura)));
    if (FFins[I]<=FimAnterior) or (FFins[I]>Dias) then
      raise ERangeError.Create('Fronteira de costeleta inválida.');
    FimAnterior:=FFins[I];
  end;
  if not Cumpriu or (Portao<>Ano.Par.IndiceFecho) or (FimAnterior<>Dias) then
    raise Exception.Create('Partição não cobre o ano.');

  Avancar(40,50);
  RegistarFluxo(Molho,3,30);
  RegistarFluxo(Molho,3,31);
  Minimo:=(Dias+MES_MAX_ETAPA46-1) div MES_MAX_ETAPA46;
  if Minimo<MESES_MIN_ETAPA46 then Minimo:=MESES_MIN_ETAPA46;
  Maximo:=Dias div MES_MIN_ETAPA46;
  if Maximo>MESES_MAX_ETAPA46 then Maximo:=MESES_MAX_ETAPA46;
  Posicao:=Escolha(FFluxos[30],BigFromInt64(Maximo-Minimo+1));
  KM:=Minimo-1+Integer(BigToInt64Exact(Posicao));
  Familia:=TVirtualLegacyList.Create(Dias,KM);
  try
    Posicao:=Escolha(FFluxos[31],Familia.Count);
    FComprimentos:=Familia.ItemAt1(Posicao);
    Repeticao:=Familia.ItemAt1(Posicao);
    if (Length(FComprimentos)<>KM) or (Length(Repeticao)<>KM) then
      raise Exception.Create('Tamanho inesperado na lista virtual.');
    for I:=0 to KM-1 do
      if FComprimentos[I]<>Repeticao[I] then
        raise Exception.Create('Lista virtual não determinística.');
  finally
    Familia.Free;
  end;
  { As duas tabelas grandes nunca coexistem. A cache só recebe o resultado. }
  Avancar(50,60);
  RegistarFluxo(Molho,4,32);
  Teceduras:=TListaTeceduras.Create(FComprimentos);
  try
    FTecedura:=Teceduras.PorFluxo(FFluxos[32],Posicao,UsouLegado);
  finally
    Teceduras.Free;
  end;
  RegistarFluxo(Molho,5,33);
  FNomesMeses:=NomesMensais(FFluxos[33],KM);
  ConferirNomes(FNomesMeses,KM,MONTH_NAME_COUNT);
  ConferirFios(FTecedura,FComprimentos);
  if Length(FTecedura)<>Dias then raise Exception.Create('Duração divergente.');

  FCabecalho:=BigToDecimal(C)+'|'+BigToDecimal(Ano.Numero)+'|'+
    IntToStr(Ano.Par.IndiceAbertura)+'|'+IntToStr(Ano.Par.IndiceFecho)+'|'+
    BigToDecimal(FAbertura)+'|'+BigToDecimal(Ano.Par.Fecho);
end;

procedure TCalendarioAno.Ler(const Alvo:TBigInt;
  out IndiceCosteleta,DiaCosteleta,IndiceMes,DiaMes,Palpite:Integer);
var Leitura:TLeituraDiaMensal; I,Posicao,Anterior:Integer;
begin
  Leitura:=ResolverDiaMensal(FPrimeiro,Alvo,FTecedura);
  Posicao:=Integer(BigToInt64Exact(BigSubtract(Alvo,FAbertura)));
  Anterior:=0;
  for I:=0 to High(FFins) do begin
    if Posicao<=FFins[I] then begin
      IndiceCosteleta:=FNomesCosteletas[I];
      DiaCosteleta:=Posicao-Anterior;
      IndiceMes:=FNomesMeses[Leitura.Mes-1];
      DiaMes:=Leitura.Dia;
      Palpite:=Leitura.PalpiteAntigo;
      Exit;
    end;
    Anterior:=FFins[I];
  end;
  raise Exception.Create('Dia sem costeleta.');
end;

function TCalendarioAno.Assinatura:string;
begin
  { Reler os vetores permite comparar o estado antes e depois de cada consulta. }
  Result:=FCabecalho+'|'+
    ListaDecimal(FParticao)+'|'+ListaDecimal(FFins)+'|'+ListaDecimal(FNomesCosteletas)+'|'+
    ListaDecimal(FComprimentos)+'|'+ListaDecimal(FNomesMeses)+'|'+ListaDecimal(FTecedura);
end;

function TCalendarioAno.Resumo:string;
begin
  Result:=IntToStr(Length(FFins))+','+IntToStr(Length(FNomesMeses))+','+
    IntToStr(Length(FTecedura));
end;

function ConstruirAno(const C:TBigInt; const Ano:TAnoSelecionado;
  Seletor:TSelecaoAnosPatch16; const Molho:TPastafariSauceState):ICalendarioAno;
begin
  Result:=TCalendarioAno.Create(C,Ano,Seletor,Molho);
end;

end.

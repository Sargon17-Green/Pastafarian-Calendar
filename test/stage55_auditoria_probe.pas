program stage55_auditoria_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
{$IFNDEF QA_ETAPA54}{$ERROR Ativar o modo de ensaio da etapa 54}{$ENDIF}

uses cthreads, Classes, SysUtils, BigInt, Stage33YearSelection, Stage39YearStructureCache,
  Stage54Calendar, Stage54YearBuilder, SourceLanguageCatalog, Etapa55Fronteiras,
  Etapa55Rondas;

const
  CA = -15055688;
  TA = -15061829;
  CB = FOUNDATION;
  CD = FOUNDATION+3;
  TD = FOUNDATION;
  PrimeiroD = -15057702;

type
  TLeitor = class(TThread)
    Calculo, Alvo: Integer;
    Saida: TDataPastafariana;
    Falhou: Boolean;
    procedure Execute; override;
  end;

var
  N: Integer;
  Referencia: array[1..14] of TDataPastafariana;

procedure Exigir(Condicao: Boolean; const Texto: string);
begin
  if not Condicao then raise Exception.Create(Texto);
end;

function Igualmente(const A,B:TDataPastafariana):Boolean;
begin
  Result:=(BigCompare(A.Ano,B.Ano)=0) and (A.NomeCosteleta=B.NomeCosteleta) and
    (A.DiaCosteleta=B.DiaCosteleta) and (A.NomeMes=B.NomeMes) and (A.DiaMes=B.DiaMes);
end;

procedure TLeitor.Execute;
var I:Integer; D:TDiagnosticoCalendario; R:TDataPastafariana;
begin
  Falhou:=True;
  Saida:=CalendarDateSpaghetti(BigFromInt64(Calculo),BigFromInt64(Alvo));
  for I:=1 to 2 do begin
    R:=ResolverComDiagnostico(BigFromInt64(Calculo),BigFromInt64(Alvo),D);
    Exigir(D.DaCache and Igualmente(Saida,R),'Instabilidade em leitura concorrente.');
  end;
  Falhou:=False;
end;

procedure CompararLeitores;
var A,B:TLeitor;
begin
  A:=TLeitor.Create(True);
  B:=TLeitor.Create(True);
  try
    A.Calculo:=CA; A.Alvo:=TA;
    B.Calculo:=CD; B.Alvo:=TD;
    A.Start; B.Start;
    A.WaitFor; B.WaitFor;
    Exigir((not A.Falhou) and (not B.Falhou) and (A.FatalException=nil) and
      (B.FatalException=nil),'Falha na leitura concorrente.');
    Exigir(Igualmente(A.Saida,Referencia[1]) and Igualmente(B.Saida,Referencia[9]),
      'Resposta das duas instâncias divergente.');
  finally
    A.Free; B.Free;
  end;
end;

procedure Consultar(C,T,Fase,Falhas,Metricas:Integer; Registar,Acerto:Boolean; Mesmo:Integer);
var D:TDiagnosticoCalendario; R:TDataPastafariana;
begin
  Inc(N);
  R:=ResolverComFalhas(BigFromInt64(C),BigFromInt64(T),Fase,Falhas,Registar,Metricas,D);
  Exigir((D.Percurso<>'')=Registar,'Registo do percurso incoerente.');
  Exigir((D.DaCache=Acerto) and (D.MolhoAntigoExecutado<>Acerto) and
    (D.Recuperacoes=Falhas) and (D.Resumo<>''),'Estado incoerente de recuperação ou cache.');
  Exigir((R.NomeCosteleta=CutletNameByCanonicalIndex(D.IndiceCosteleta)) and
    (R.NomeMes=MonthNameByCanonicalIndex(D.IndiceMes)),'Nome sem correspondência canónica.');
  if Mesmo<>0 then Exigir(Igualmente(R,Referencia[Mesmo]),'Histórico alterou a resposta.');
  Referencia[N]:=R;
  WriteLn('DATA',#9,N,#9,C,#9,T,#9,BigToDecimal(R.Ano),#9,D.IndiceCosteleta,#9,
    R.DiaCosteleta,#9,D.IndiceMes,#9,R.DiaMes,#9,Ord(D.DaCache),#9,D.Palpite,#9,
    D.Recuperacoes,#9,Ord(Registar));
end;

procedure Esgotar(Fase,Esperado:Integer);
var D:TDiagnosticoCalendario; R:TDataPastafariana; Erro:Boolean;
begin
  Erro:=False;
  try
    R:=ResolverComFalhas(BigFromInt64(CA),BigFromInt64(TA),Fase,4,True,5,D);
    raise Exception.Create('Resposta após esgotamento no ano '+BigToDecimal(R.Ano));
  except
    on E:ERecuperacaoCalendario do Erro:=True;
  end;
  Exigir(Erro and (D.Resumo='') and (D.Percurso='') and
    (GlobalYearStructureCache.Count=Esperado),'Fuga de estado após esgotamento.');
end;

procedure RejeitarInvalido;
var C,T:TBigInt; R:TDataPastafariana; Erro:Boolean;
begin
  C:=BigFromInt64(CA); T:=BigFromInt64(TA);
  T.Digits[High(T.Digits)]:=0;
  Erro:=False;
  try
    R:=CalendarDateSpaghetti(C,T);
    raise Exception.Create('Dia inválido aceite no ano '+BigToDecimal(R.Ano));
  except
    on E:EArgumentException do Erro:=True;
  end;
  Exigir(Erro and (GlobalYearStructureCache.Count=0),'A entrada inválida deixou dados.');
end;

procedure VerificarCache;
var Seletor:TSelecaoAnosPatch16; YA,YD,Alterado:TSelecaoAno;
    A,D,Guardado:IYearStructureCacheValue; IA,ID:ICalendarioAno;
    S1,S2:string; C1,C2:TBigInt; I:Integer;
begin
  C1:=BigFromInt64(CA); C2:=BigFromInt64(CD);
  Seletor:=TSelecaoAnosPatch16.Create;
  try
    YA:=Seletor.LocateYear(C1,BigFromInt64(TA));
    YD:=Seletor.Year5000(C2);
  finally
    Seletor.Free;
  end;
  A:=CacheGetWithActionGuard(YA,C1); D:=CacheGetWithActionGuard(YD,C2);
  Exigir(Supports(A,ICalendarioAno,IA) and Supports(D,ICalendarioAno,ID),
    'Estruturas anuais ausentes.');
  S1:=IA.Assinatura; S2:=ID.Assinatura;
  Exigir((S1<>'') and (S2<>'') and (S1<>S2),'Assinaturas duplicadas.');
  Alterado:=YA;
  Alterado.Ano.Par.Fecho:=BigAddInt64(YA.Ano.Par.Fecho,1);
  Exigir(CacheGetWithActionGuard(Alterado,C1)=nil,'Falhou a guarda de fecho.');
  Alterado:=YA;
  Alterado.Ano.Par.Abertura:=BigSubtractInt64(YA.Ano.Par.Abertura,1);
  Exigir(CacheGetWithActionGuard(Alterado,C1)=nil,'Falhou a guarda de abertura.');
  Exigir(CacheGetWithActionGuard(YA,C2)=nil,'Falhou a guarda de cálculo.');
  for I:=0 to 1 do begin
    GlobalYearStructureCache.Clear;
    if I=0 then begin
      CachePutWithGuard(YA,C1,A); CachePutWithGuard(YD,C2,D);
    end else begin
      CachePutWithGuard(YD,C2,D); CachePutWithGuard(YA,C1,A);
    end;
    Guardado:=CacheGetWithActionGuard(YA,C1);
    Exigir((Guardado=A) and (CacheGetWithActionGuard(YD,C2)=D) and
      (GlobalYearStructureCache.Count=2),'Dependência da ordem de inserção.');
    Exigir(Igualmente(CalendarDateSpaghetti(C1,BigFromInt64(TA)),Referencia[1]) and
      Igualmente(CalendarDateSpaghetti(C2,BigFromInt64(TD)),Referencia[9]),
      'A permutação da cache alterou uma resposta.');
    if I=1 then CompararLeitores;
    Exigir((IA.Assinatura=S1) and (ID.Assinatura=S2),'Leitura alterou um vetor anual.');
  end;
end;

begin
  N:=0;
  GlobalYearStructureCache.Clear;
  VerificarFronteiras;
  VerificarRondas;
  RejeitarInvalido;
  Esgotar(40,0);
  Consultar(CA,TA,40,1,0,True,False,0);
  Consultar(CA,TA,80,0,100,False,True,1);
  Consultar(CA,TA,80,1,7,False,True,1);
  Consultar(CA,TA,80,2,0,True,True,1);
  Consultar(CA,TA,80,3,100,False,True,1);
  Esgotar(80,1);
  Consultar(CA,TA,80,0,0,True,True,1);
  Consultar(CA,TA+1,80,0,0,True,True,0);
  Consultar(CB,TD,80,0,40,False,False,0);
  Consultar(CD,TD,80,0,0,True,False,0);
  Consultar(CB,TD,80,0,0,True,False,8);
  Consultar(CA,TA,80,0,3,False,True,1);
  Consultar(CD,TD,80,0,8,False,False,9);
  Consultar(CD,TD+1,80,0,0,True,True,0);
  Consultar(CD,PrimeiroD,80,0,0,True,True,0);
  Exigir((N=14) and (GlobalYearStructureCache.Count=2),'Total de consultas incorreto.');
  VerificarCache;
  GlobalYearStructureCache.Clear;
  WriteLn('RESUMO',#9,N,#9,2,#9,58,#9,58,#9,720,#9,64);
end.

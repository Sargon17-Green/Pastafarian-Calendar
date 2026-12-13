unit Etapa55Memoria;
{$mode objfpc}{$H+}{$codepage UTF8}
interface
uses SysUtils,Classes,BigInt,PastafariCalendar,Stage33YearSelection;
const
  LIMITE_NEGATIVO=45361;
  LIMITE_POSITIVO=64;
  MAXIMO_RECUOS=5001;
type
  TMemoriaTrechos=class
  private
    FDias:array of TBigInt;
    FPerguntas:array of TBigInt;
    FRespostas:array of TPastafariAnswerStream;
    procedure CarregarIntervalos;
    procedure CarregarFluxos;
  public
    constructor Create;
    constructor ApenasIntervalos;
    function Dia(K:Int64):TBigInt;
    function Escolher(const C,Q:TBigInt; Selo:Integer; const Total:TBigInt):TBigInt;
  end;

implementation

procedure Conferir(Ok:Boolean; const Texto:string);
begin
  if not Ok then raise EConvertError.Create(Texto);
end;

procedure Carregar(L:TStringList; const Nome:string; Limite:Int64);
var F:TFileStream;
begin
  F:=TFileStream.Create(Nome,fmOpenRead or fmShareDenyWrite);
  try
    Conferir((F.Size>0) and (F.Size<=Limite),'Dimensão de ficheiro inválida.');
    L.LoadFromStream(F);
  finally F.Free end;
end;

procedure TMemoriaTrechos.CarregarIntervalos;
const
  Origem='H|PC-BRANCH-OBJECT-PASCAL-PORTUGUESE|v4|3a24e82d194bbfa4b3a99104207f9ac92bbad74e|bb088bb404feb89edce6eb7a671abab887f406b2|F=-15055671|C=-15055671|c2606bae5fed719e0276ecbac3ad798d843f01e0|49106282877|1|';
var J,I,N,K,V,D:Integer; L:TStringList; Novo:TBigInt;
begin
  SetLength(FDias,LIMITE_NEGATIVO+LIMITE_POSITIVO+1);
  FDias[LIMITE_POSITIVO]:=BigFromInt64(FOUNDATION);
  L:=TStringList.Create;
  try
    for J:=0 to 720 do begin
      if J=0 then begin D:=1; N:=1 end else begin D:=-1; N:=1+(J-1)*63 end;
      Carregar(L,'producao/lotes/'+IntToStr(J)+'.p.tsv',16384);
      Conferir((L.Count=65) and (L[0]=Origem+IntToStr(D)+'|'+IntToStr(N)+'|64'),
        'Origem do lote de intervalos divergente.');
      for I:=1 to 64 do begin
        K:=(N+I-1)*D;
        V:=StrToInt(Copy(L[I],LastDelimiter('|',L[I])+1,Length(L[I])));
        Conferir((V>=42) and (V<=963) and (L[I]='I|'+IntToStr(K)+'|'+IntToStr(V)),
          'Cobertura dos intervalos divergente.');
        Novo:=BigAddInt64(FDias[LIMITE_POSITIVO-K+D],D*V);
        if (J>1) and (I=1) then
          Conferir(BigCompare(Novo,FDias[LIMITE_POSITIVO-K])=0,'Sobreposição divergente.')
        else FDias[LIMITE_POSITIVO-K]:=Novo;
      end;
    end;
  finally L.Free end;
end;

procedure TMemoriaTrechos.CarregarFluxos;
var L,T:TStringList; I:Integer; M:TBigInt;
begin
  L:=TStringList.Create; T:=TStringList.Create;
  try
    Carregar(L,'producao/fluxos.tsv',1048576);
    Conferir(L.Count=MAXIMO_RECUOS+1,'Faltam perguntas na memória.');
    SetLength(FPerguntas,L.Count); SetLength(FRespostas,L.Count);
    T.StrictDelimiter:=True; T.Delimiter:=#9;
    M:=BigFromDecimal('170141183460469231731687303715884105727');
    for I:=0 to L.Count-1 do begin
      T.DelimitedText:=L[I];
      Conferir((T.Count=5) and (T[0]=IntToStr(FOUNDATION)) and
        (((I=0) and (T[2]='10')) or ((I>0) and (T[2]='12'))),'Identidade do fluxo inválida.');
      FPerguntas[I]:=BigFromDecimal(T[1]);
      if I=0 then Conferir(BigCompare(FPerguntas[I],BigFromInt64(FOUNDATION))=0,'Falta a fundação.')
      else Conferir(BigCompare(FPerguntas[I-1],FPerguntas[I])>0,'Pergunta fora de ordem.');
      FRespostas[I].First:=BigFromDecimal(T[3]);
      FRespostas[I].DirectionStep:=StrToInt(T[4]);
      Conferir((BigCompare(FRespostas[I].First,BigOne)>=0) and
        (BigCompare(FRespostas[I].First,M)<=0) and
        ((T[4]='1') or (T[4]='-1')),'Fluxo fora dos limites.');
    end;
  finally T.Free; L.Free end;
end;

{ Fonte de intervalos para descobrir as perguntas do percurso, sem agenda. }
constructor TMemoriaTrechos.ApenasIntervalos;
begin
  inherited Create;
  CarregarIntervalos;
end;

constructor TMemoriaTrechos.Create;
begin
  inherited Create;
  CarregarIntervalos;
  CarregarFluxos;
end;

function TMemoriaTrechos.Dia(K:Int64):TBigInt;
begin
  if (K < -LIMITE_NEGATIVO) or (K>LIMITE_POSITIVO) then
    raise ERangeError.Create('Portão sem prova.');
  Result:=BigClone(FDias[LIMITE_POSITIVO-K]);
end;

function TMemoriaTrechos.Escolher(const C,Q:TBigInt; Selo:Integer;
  const Total:TBigInt):TBigInt;
var I,J,K,R:Integer;
begin
  Conferir(BigCompare(C,BigFromInt64(FOUNDATION))=0,'Cálculo não coberto pela prova.');
  I:=0; J:=High(FPerguntas);
  while I<=J do begin
    K:=I+(J-I) div 2;
    R:=BigCompare(FPerguntas[K],Q);
    if R=0 then begin
      Conferir(((K=0) and (Selo=10)) or ((K>0) and (Selo=12)),'Selo divergente.');
      Exit(ChooseRankShort(FRespostas[K],Total));
    end;
    if R>0 then I:=K+1 else J:=K-1;
  end;
  raise ERangeError.Create('Pergunta sem fluxo verificado.');
end;
end.

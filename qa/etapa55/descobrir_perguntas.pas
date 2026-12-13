program descobrir_perguntas;
{$mode objfpc}{$H+}{$codepage UTF8}
{$ifndef QA_ETAPA55_TRECHOS}
  {$fatal A descoberta isolada exige QA_ETAPA55_TRECHOS}
{$endif}
uses SysUtils,Classes,BigInt,PastafariCalendar,Stage33YearSelection,
  Stage33YearLimitPatch,Etapa55Memoria;
const
  LARGURA=448;
type
  TDescoberta=class(TSelecaoAnosPatch16)
  private
    FPortoes:TMemoriaTrechos;
    FAnterior,FIndice:Integer;
    FCelulas:TStringList;
    FMaximo:TBigInt;
  protected
    function PosicaoAnual(const C,Q:TBigInt; Selo:Integer; const N:TBigInt):TBigInt; override;
  public
    constructor Create(Anterior:Integer); reintroduce;
    destructor Destroy; override;
    function Portao(K:Int64):TBigInt; override;
    procedure Descobrir;
  end;

procedure Exigir(Ok:Boolean);
begin
  if not Ok then raise EConvertError.Create('Dados do percurso divergentes.');
end;

constructor TDescoberta.Create(Anterior:Integer);
begin
  inherited Create;
  Exigir((Anterior>=0) and (Anterior<=MAXIMO_RECUOS) and (Anterior mod LARGURA=0));
  FAnterior:=Anterior;
  FMaximo:=BigFromDecimal('170141183460469231731687303715884105727');
  FPortoes:=TMemoriaTrechos.ApenasIntervalos;
  FCelulas:=TStringList.Create;
  FCelulas.StrictDelimiter:=True; FCelulas.Delimiter:=#9;
end;

destructor TDescoberta.Destroy;
begin
  FCelulas.Free;
  FPortoes.Free;
  inherited Destroy;
end;

function TDescoberta.Portao(K:Int64):TBigInt;
begin
  Result:=FPortoes.Dia(K);
end;

{ Os passos anteriores fornecem apenas fluxos desta mesma tarefa.
  A pergunta vem sempre do seletor, mesmo na parte já calculada.
  Não há importação de um ano, uma posição ou um extremo. }
function TDescoberta.PosicaoAnual(const C,Q:TBigInt; Selo:Integer;
  const N:TBigInt):TBigInt;
var Molho:TPastafariSauceState; F:TPastafariAnswerStream; Linha,Saida:string;
begin
  Exigir((BigCompare(C,BigFromInt64(FOUNDATION))=0) and
    (((FIndice=0) and (Selo=10) and (BigCompare(Q,C)=0)) or
     ((FIndice>0) and (Selo=12) and (BigCompare(Q,C)<0))));
  if FIndice<FAnterior then begin
    Exigir(not Eof);
    ReadLn(Linha);
    Exigir((Length(Linha)<=120) and (Pos('"',Linha)=0));
    FCelulas.DelimitedText:=Linha;
    Exigir(FCelulas.Count=5);
    F.First:=BigFromDecimal(FCelulas[3]);
    Exigir((FCelulas[4]='1') or (FCelulas[4]='-1'));
    F.DirectionStep:=StrToInt(FCelulas[4]);
  end else begin
    Exigir(Eof);
    Molho:=MolhoProducaoPatch16(C,Q);
    F:=AskBowlInSauceState(Molho,1,Selo);
  end;
  Exigir((BigCompare(F.First,BigOne)>=0) and (BigCompare(F.First,FMaximo)<=0) and
    ((F.DirectionStep=1) or (F.DirectionStep=-1)));
  Saida:=BigToDecimal(C)+#9+BigToDecimal(Q)+#9+IntToStr(Selo)+#9+
    BigToDecimal(F.First)+#9+IntToStr(F.DirectionStep);
  if FIndice<FAnterior then Exigir(Saida=Linha);
  Result:=ChooseRankShort(F,N);
  {$ifndef QA_TESTAR_PREFIXOS}
  WriteLn(Saida);
  {$endif}
  Inc(FIndice);
end;

procedure TDescoberta.Descobrir;
var I,Fim,Ate:Integer; C:TBigInt; Y,X:TSelecaoAno;
begin
  C:=BigFromInt64(FOUNDATION);
  Fim:=FAnterior+LARGURA-1;
  if Fim>MAXIMO_RECUOS then Fim:=MAXIMO_RECUOS;
  Y:=Year5000(C);
  Exigir((BigCompare(Y.Ano.Numero,BigFromInt64(5000))=0) and
    CandidatoAnoPatch16(Y.Ano.Par) and (FIndice=1));
  I:=0;
  while I<Fim do begin
    Ate:=I+1024;
    if Ate>Fim then Ate:=Fim;
    repeat
      X:=PreviousYear(C,Y.Ano);
      Inc(I);
      Exigir((X.Ano.Par.IndiceFecho=Y.Ano.Par.IndiceAbertura) and
        (BigCompare(X.Ano.Par.Fecho,Y.Ano.Par.Abertura)=0) and
        (BigCompare(X.Pergunta,Y.Ano.Par.Abertura)=0) and
        (BigCompare(X.Ano.Numero,BigFromInt64(5000-I))=0) and
        (BigCompare(X.Contagem,BigFromInt64(Length(X.Candidatos)))=0) and
        CandidatoAnoPatch16(X.Ano.Par) and (FIndice=I+1));
      Y:=X;
    until I=Ate;
  end;
  Exigir(Eof and (FIndice=Fim+1));
end;

{$ifdef QA_TESTAR_PREFIXOS}
{ O mesmo consumidor lê as variantes preparadas em Pascal. O fluxo
  normal mantém as suas saídas e a recusa explícita com código 3. }
procedure Testar;
const
  Nome='campanha/percurso-0.tsv';
  Temporario='prefixo-em-ensaio.tsv';
var
  Guardado,Alterado,Depois:TStringList;
  I,Passos:Integer;
  S:TDescoberta;
  Recusou:Boolean;
begin
  Guardado:=TStringList.Create; Alterado:=TStringList.Create;
  Depois:=TStringList.Create;
  try
    Guardado.LoadFromFile(Nome);
    Exigir((Guardado.Count=LARGURA) and not FileExists(Temporario));
    for I:=1 to 7 do begin
      Alterado.Assign(Guardado);
      case I of
        1:begin Alterado.Delete(LARGURA-1); Passos:=LARGURA-1 end;
        2:begin Alterado[1]:=StringReplace(Alterado[1],#9+'-15057703'+#9,
            #9+'-15057702'+#9,[]); Passos:=1 end;
        3:begin Alterado[0]:=StringReplace(Alterado[0],#9+'10'+#9,
            #9+'12'+#9,[]); Passos:=0 end;
        4:begin Alterado[0]:=Copy(Alterado[0],1,Length(Alterado[0])-1)+'0'; Passos:=0 end;
        5:begin Alterado.AddStrings(Guardado); Passos:=LARGURA end;
        6:begin Alterado.Exchange(120,121); Passos:=120 end;
        7:begin Alterado[241]:=Alterado[240]; Passos:=241 end;
      end;
      Exigir(Alterado.Text<>Guardado.Text);
      Alterado.SaveToFile(Temporario);
      Assign(Input,Temporario); Reset(Input);
      Recusou:=False;
      try
        S:=TDescoberta.Create(LARGURA);
        try
          try S.Descobrir except on E:EConvertError do Recusou:=True end;
          Exigir(Recusou and (S.FIndice=Passos));
        finally S.Free end;
      finally Close(Input) end;
      Exigir(DeleteFile(Temporario));
      Depois.LoadFromFile(Nome);
      Exigir(Depois.Text=Guardado.Text);
      WriteLn('RECUSA',#9,I,#9,Passos);
    end;
    WriteLn('RECUSAS_NATIVAS_PASS',#9,7);
  finally Depois.Free; Alterado.Free; Guardado.Free end;
end;
begin
  if ParamCount<>0 then Halt(2);
  Testar;
{$else}
var S:TDescoberta;
begin
  if ParamCount<>1 then Halt(2);
  try
    S:=TDescoberta.Create(StrToInt(ParamStr(1)));
    try S.Descobrir finally S.Free end;
  except
    on E:EConvertError do begin
      WriteLn(StdErr,'Prefixo recusado.');
      Halt(3);
    end;
  end;
{$endif}
end.

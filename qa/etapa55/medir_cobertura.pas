program medir_cobertura;
{$mode objfpc}{$H+}{$codepage UTF8}
{$ifndef QA_ETAPA55_TRECHOS}
  {$fatal A medicao exige QA_ETAPA55_TRECHOS}
{$endif}
uses SysUtils, Classes, BigInt, Stage33YearLimitPatch, Stage33YearSelection, Etapa55Memoria;

type
  TLeitor=class(TSelecaoAnosPatch16)
  protected
    function PosicaoAnual(const C,Q:TBigInt; Selo:Integer; const N:TBigInt):TBigInt; override;
  public
    Fonte:TMemoriaTrechos;
    function Portao(K:Int64):TBigInt; override;
  end;
  TContagem=record
    Total,Menor,Maior,Minimo,Maximo,Com17,MaisIntervalos:Integer;
  end;

function TLeitor.Portao(K:Int64):TBigInt;
begin
  Result:=Fonte.Dia(K);
end;

function TLeitor.PosicaoAnual(const C,Q:TBigInt; Selo:Integer; const N:TBigInt):TBigInt;
begin
  Result:=Fonte.Escolher(C,Q,Selo,N);
end;

procedure Exigir(Ok:Boolean);
begin
  if not Ok then raise EConvertError.Create('Divergência na auditoria de cobertura.');
end;

function Par(const V:TCandidatoAno):string;
begin
  Result:=IntToStr(V.IndiceAbertura)+#9+IntToStr(V.IndiceFecho)+#9+
    BigToDecimal(V.Abertura)+#9+BigToDecimal(V.Fecho);
end;

procedure Contar(var R:TContagem; const V:TCandidatoAno; Ano:Integer; Escolhido:Boolean);
var L,G:Integer;
begin
  L:=Integer(BigToInt64Exact(BigSubtract(V.Fecho,V.Abertura)));
  G:=Integer(V.IndiceFecho-V.IndiceAbertura);
  Exigir((L>=252) and (L<=5778) and (G>=6) and (G<=137) and CandidatoAnoPatch16(V));
  if (R.Total=0) or (R.Menor>L) then R.Menor:=L;
  if R.Maior<L then R.Maior:=L;
  if R.MaisIntervalos<G then R.MaisIntervalos:=G;
  Inc(R.Total);
  if L=252 then Inc(R.Minimo);
  if L=5778 then Inc(R.Maximo);
  if G>=17 then Inc(R.Com17);
  if (L=252) or (L=5778) or (Escolhido and (G>=17)) then
    WriteLn('TESTEMUNHO',#9,Ord(Escolhido),#9,Ano,#9,L,#9,G,#9,Par(V));
end;

procedure Resumo(const Nome:string; const R:TContagem);
begin
  WriteLn(Nome,#9,R.Total,#9,R.Menor,#9,R.Maior,#9,R.Minimo,#9,R.Maximo,#9,
    R.Com17,#9,R.MaisIntervalos);
end;

procedure Estrutura(const Y:TSelecaoAno);
var L,A,V:TStringList; Nome:string;
    Id,G,D,J,KC,KM,Minimo,Maximo,Soma,Menor,Maior,Q4,Q123,X:Integer;
begin
  Id:=Integer(BigToInt64Exact(Y.Ano.Numero));
  if Id=5000 then Nome:='referencia/habitual.tsv'
  else Nome:='campanha/extrair-'+IntToStr(Id)+'.tsv';
  L:=TStringList.Create; A:=TStringList.Create; V:=TStringList.Create;
  try
    L.LoadFromFile(Nome);
    A.StrictDelimiter:=True; A.Delimiter:='|'; A.DelimitedText:=L[0];
    Exigir((A.Count=12) and (A[0]=IntToStr(FOUNDATION)) and (A[1]=IntToStr(Id))
      and (A[2]+#9+A[3]+#9+A[4]+#9+A[5]=Par(Y.Ano.Par)));
    G:=StrToInt(A[3])-StrToInt(A[2]); D:=StrToInt(A[5])-StrToInt(A[4]);
    Exigir((L.Count=D+2) and (D>=252) and (D<=5778));
    V.StrictDelimiter:=True; V.Delimiter:=','; V.DelimitedText:=A[6];
    KC:=V.Count;
    Exigir((KC>=6) and (KC<=17) and (KC<=G));
    Soma:=0;
    for J:=0 to KC-1 do begin
      X:=StrToInt(V[J]); Exigir(X>=1); Inc(Soma,X);
    end;
    Exigir(Soma=G);
    V.DelimitedText:=A[9]; KM:=V.Count;
    Minimo:=(D+122) div 123; Maximo:=D div 4;
    if Maximo>47 then Maximo:=47;
    Exigir((KM>=Minimo) and (KM<=Maximo));
    Menor:=124; Maior:=0; Soma:=0; Q4:=0; Q123:=0;
    for J:=0 to KM-1 do begin
      X:=StrToInt(V[J]); Exigir((X>=4) and (X<=123));
      if X=4 then Inc(Q4);
      if X=123 then Inc(Q123);
      if X<Menor then Menor:=X;
      if X>Maior then Maior:=X;
      Inc(Soma,X);
    end;
    Exigir(Soma=D);
    WriteLn('ESTRUTURA',#9,Id,#9,D,#9,G,#9,KC,#9,KM,#9,Minimo,#9,Maximo,#9,
      Menor,#9,Maior,#9,Q4,#9,Q123);
  finally V.Free; A.Free; L.Free end;
end;

var
  S:TLeitor; Y,X:TSelecaoAno; C:TBigInt; Linhas:TStringList;
  Todas,Escolhas:TContagem; Trecho,Inicio,Fim,I,J,R,Passos,Perfis:Integer;
  Texto,Anterior:string;
begin
  if ParamCount<>0 then Halt(2);
  S:=TLeitor.Create; Linhas:=TStringList.Create;
  try
    S.Fonte:=TMemoriaTrechos.Create;
    C:=BigFromInt64(FOUNDATION);
    Todas:=Default(TContagem); Escolhas:=Default(TContagem);
    Passos:=0; Perfis:=0; Anterior:='';
    for Trecho:=0 to 5 do begin
      Inicio:=Trecho*896; Fim:=Inicio+895;
      if Fim>5001 then Fim:=5001;
      Linhas.LoadFromFile('entrada/trechos/'+IntToStr(Trecho)+'.tsv');
      Exigir((Linhas.Count=Fim-Inicio+4) and (Inicio=Passos));
      if Trecho=0 then Exigir(Linhas[1]='ORIGEM')
      else Exigir(Linhas[1]='S'+#9+Anterior);
      for I:=Inicio to Fim do begin
        if I=0 then Y:=S.Year5000(C)
        else begin
          X:=S.PreviousYear(C,Y.Ano);
          Exigir((X.Ano.Par.IndiceFecho=Y.Ano.Par.IndiceAbertura) and
            (BigCompare(X.Ano.Par.Fecho,Y.Ano.Par.Abertura)=0));
          Y:=X;
        end;
        R:=Integer(BigToInt64Exact(Y.Rank));
        Exigir((BigCompare(Y.Ano.Numero,BigFromInt64(5000-I))=0) and
          (Length(Y.Candidatos)=BigToInt64Exact(Y.Contagem)) and
          (R>=1) and (R<=Length(Y.Candidatos)) and (Par(Y.Candidatos[R-1])=Par(Y.Ano.Par)));
        Texto:='A'+#9+IntToStr(I)+#9+BigToDecimal(Y.Ano.Numero)+#9+
          BigToDecimal(Y.Pergunta)+#9+IntToStr(Y.Selo)+#9+BigToDecimal(Y.Contagem)+#9+
          BigToDecimal(Y.Rank)+#9+Par(Y.Ano.Par);
        for J:=0 to High(Y.Candidatos) do begin
          Texto:=Texto+#9+Par(Y.Candidatos[J]);
          Contar(Todas,Y.Candidatos[J],5000-I,False);
        end;
        Exigir(Texto=Linhas[I-Inicio+2]);
        Anterior:=Texto;
        Contar(Escolhas,Y.Ano.Par,5000-I,True);
        if (I=0) or (I>=4999) then begin Estrutura(Y); Inc(Perfis) end;
        Inc(Passos);
      end;
      Exigir(Linhas[Linhas.Count-1]='T'+#9+IntToStr(Fim)+#9+IntToStr(Todas.Total));
    end;
    Exigir((Passos=5002) and (Todas.Total=30211) and (Escolhas.Total=5002) and (Perfis=4));
    Resumo('CANDIDATOS',Todas); Resumo('ESCOLHAS',Escolhas);
    WriteLn('COBERTURA_PASS',#9,Passos,#9,Todas.Total,#9,Perfis);
  finally S.Fonte.Free; S.Free; Linhas.Free end;
end.

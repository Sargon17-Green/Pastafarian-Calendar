{ A prova anterior é reconstituída desde a âncora em cada processo.
  A tarefa só liberta o trecho seguinte após o diferencial integral do anterior. }
const
  LARGURA_ANUAL = 896;
  ULTIMO_TRECHO = RECUOS div LARGURA_ANUAL;

function InicioTrecho(J:Integer):Integer;
begin
  Exigir((J>=0) and (J<=ULTIMO_TRECHO),'Trecho anual inválido.');
  Result:=J*LARGURA_ANUAL;
end;

function FimTrecho(J:Integer):Integer;
begin
  Result:=InicioTrecho(J)+LARGURA_ANUAL-1;
  if Result>RECUOS then Result:=RECUOS;
end;

function CabecalhoAnual(J:Integer):string;
begin
  Result:='H'+#9+Identidade+#9+IntToStr(J)+#9+IntToStr(InicioTrecho(J))+#9+
    IntToStr(FimTrecho(J))+#9+IntToStr(TETO);
end;

function Extremo(const S:TPrefixos; Esquerda,Direita:Int64; Numero:Integer):TAnoSelecionado;
begin
  Result.Numero:=BigFromInt64(Numero);
  Result.Par.IndiceAbertura:=Esquerda; Result.Par.IndiceFecho:=Direita;
  Result.Par.Abertura:=S.Portao(Esquerda); Result.Par.Fecho:=S.Portao(Direita);
  Exigir(CandidatoAnoPatch16(Result.Par),'Ano reconstituído fora dos limites.');
end;

{ O dado de ligação é a posição já calculada pela produção e conferida
  pelo oráculo na mesma tarefa. Não copiar ano, dias ou índices do ficheiro.
  Com fecho fixo os tamanhos crescem estritamente, pelo que se reaplicam
  as posições desde o primeiro par admissível, sem saltar um ano. }
function Reaplicar(const S:TPrefixos; const Anterior:TAnoSelecionado;
  const A:TSelecaoAno; Passo:Integer):TAnoSelecionado;
var I:Integer; E,D:Int64; P:TAnoSelecionado;
begin
  D:=Anterior.Par.IndiceAbertura;
  I:=Integer(BigToInt64Exact(A.Rank));
  Exigir((I>0) and (I<=Length(A.Candidatos)),'Posição fora da prova.');
  E:=D;
  repeat
    Dec(E);
    if D-E>=6 then begin
      P:=Extremo(S,E,D,5000-Passo);
      Dec(I);
    end;
  until I=0;
  Exigir((BigCompare(P.Numero,A.Ano.Numero)=0) and (Campos(P.Par)=Campos(A.Ano.Par))
    and (BigCompare(Anterior.Par.Abertura,P.Par.Fecho)=0),
    'Divergência ao reaplicar uma escolha.');
  Result:=P;
end;

procedure Reconstruir(S:TPrefixos; Ate,DeMolho,AteMolho:Integer;
  out Atual,Penultimo:TAnoSelecionado; out Ultima:string; out Total:Integer;
  Relatar:Boolean);
var J,I,D,F:Integer; L:TStringList; A,Ancora:TSelecaoAno; Limite:Int64;
    C:TBigInt; Esperada:string;
begin
  C:=BigFromInt64(FOUNDATION);
  Ancora:=S.Year5000(C);
  Atual:=Ancora.Ano; Penultimo:=Atual; Ultima:=''; Total:=0;
  for J:=0 to Ate do begin
    D:=InicioTrecho(J); F:=FimTrecho(J);
    L:=LerLimitado('evidence/trechos/'+IntToStr(J)+'.tsv',8388608);
    try
      Exigir((L.Count=F-D+4) and (L[0]=CabecalhoAnual(J)),'Origem ou cobertura anual divergente.');
      if J=0 then Esperada:='ORIGEM' else Esperada:='S'+#9+Ultima;
      Exigir(L[1]=Esperada,'Sobreposição anual ausente ou alterada.');
      for I:=D to F do begin
        Ultima:=L[I-D+2];
        A:=LerAno(Ultima,I);
        if I=0 then Limite:=0 else Limite:=Atual.Par.IndiceAbertura;
        VerificarFamilia(A,I,Limite,@S.Portao,(I>=DeMolho) and (I<=AteMolho));
        if I=0 then
          Exigir(LinhaAno(0,Ancora)=Ultima,'Âncora de produção divergente.')
        else begin
          Penultimo:=Atual;
          Atual:=Reaplicar(S,Penultimo,A,I);
        end;
        Inc(Total,Length(A.Candidatos));
        if Relatar and ((I=0) or (I=480) or (I=1025) or (I>=4999)) then
          WriteLn(Ultima);
      end;
      Exigir(L[L.Count-1]='T'+#9+IntToStr(F)+#9+IntToStr(Total),'Fecho anual divergente.');
    finally L.Free end;
  end;
end;

procedure Trecho(J:Integer);
var D,F,I,Total:Integer; S:TPrefixos; A:TSelecaoAno; C:TBigInt;
    Atual,Penultimo:TAnoSelecionado; Ultima:string; Limite:Int64;
begin
  D:=InicioTrecho(J); F:=FimTrecho(J);
  Exigir(F-D+1<=1024,'Orçamento anual excedido.');
  S:=TPrefixos.Create;
  try
    S.Reconstituir(J=0);
    C:=BigFromInt64(FOUNDATION);
    WriteLn(CabecalhoAnual(J));
    if J=0 then begin
      Total:=0; WriteLn('ORIGEM');
    end else begin
      Reconstruir(S,J-1,-1,-1,Atual,Penultimo,Ultima,Total,False);
      A:=S.PreviousYear(C,Penultimo);
      Exigir(LinhaAno(D-1,A)=Ultima,'A escolha completa na costura não coincide.');
      WriteLn('S',#9,LinhaAno(D-1,A));
    end;
    for I:=D to F do begin
      if I=0 then begin
        A:=S.Year5000(C); Limite:=0;
      end else begin
        Limite:=Atual.Par.IndiceAbertura;
        A:=S.PreviousYear(C,Atual);
        Exigir((A.Ano.Par.IndiceFecho=Limite) and
          (BigCompare(A.Ano.Par.Fecho,Atual.Par.Abertura)=0) and
          (BigCompare(BigAddInt64(A.Ano.Numero,1),Atual.Numero)=0),
          'Ano descontínuo.');
      end;
      VerificarFamilia(A,I,Limite,@S.Portao,False);
      WriteLn(LinhaAno(I,A));
      Inc(Total,Length(A.Candidatos));
      Atual:=A.Ano;
    end;
    WriteLn('T',#9,F,#9,Total);
  finally S.Free end;
end;

procedure FatiaIntegral(J,Primeiro:Integer);
var S:TPrefixos; F,Total:Integer; Atual,Penultimo:TAnoSelecionado; Ultima:string;
begin
  Exigir((Primeiro>=InicioTrecho(J)) and (Primeiro<=FimTrecho(J)) and
    (Primeiro mod FATIA=0),'Fatia anual inválida.');
  F:=Primeiro+FATIA-1;
  if F>FimTrecho(J) then F:=FimTrecho(J);
  S:=TPrefixos.Create;
  try
    S.Reconstituir(False);
    Reconstruir(S,J,Primeiro,F,Atual,Penultimo,Ultima,Total,False);
    WriteLn('FATIA_PASS',#9,J,#9,Primeiro,#9,F,#9,F-Primeiro+1,#9,Total);
  finally S.Free end;
end;

procedure Concluir;
var S:TPrefixos; Atual,Penultimo:TAnoSelecionado; Ultima:string; Total:Integer;
begin
  S:=TPrefixos.Create;
  try
    S.Reconstituir(False);
    Reconstruir(S,ULTIMO_TRECHO,-1,-1,Atual,Penultimo,Ultima,Total,True);
    Exigir((BigCompare(Atual.Numero,BigFromInt64(-1))=0) and
      BigIsZero(Penultimo.Numero),'Não se alcançaram os anos previstos.');
    WriteLn('PERCURSO_INTEGRAL_PASS',#9,RECUOS,#9,Total,#9,TETO,#9,ULTIMO_TRECHO);
  finally S.Free end;
end;

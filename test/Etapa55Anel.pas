unit Etapa55Anel;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}

interface

uses BigInt, NormativeOracle;

function PosicaoDeReferencia(const Fluxo:NormativeOracle.TAnswerStream;
  const Total:TBigInt; out Rejeicoes:TBigInt):TBigInt;
procedure AuditarAnel;

implementation

uses SysUtils, PastafariCalendar;

procedure Exigir(Ok:Boolean; const Texto:string);
begin
  if not Ok then raise Exception.Create('Anel da etapa 55: '+Texto);
end;

function PosicaoDeReferencia(const Fluxo:NormativeOracle.TAnswerStream;
  const Total:TBigInt; out Rejeicoes:TBigInt):TBigInt;
var
  M,Espaco,Excesso,Limite,Inicio,Final0,Anterior,Digito:TBigInt;
  Casas,I:Integer;
begin
  M:=NormativeOracle.NormativeM;
  if (Total.Sign<=0) or (BigCompare(Fluxo.First,BigOne)<0) or
     (BigCompare(Fluxo.First,M)>0) or
     ((Fluxo.DirectionStep<>1) and (Fluxo.DirectionStep<>-1)) then
    raise ERangeError.Create('Entrada inválida para a referência do anel.');
  Casas:=1;
  Espaco:=BigClone(M);
  while BigCompare(Espaco,Total)<0 do begin
    if Casas=High(Integer) then raise ERangeError.Create('Demasiadas casas no anel.');
    Espaco:=BigMultiply(Espaco,M);
    Inc(Casas);
  end;
  { Construir uma única vez, da casa mais significativa para a menor.
    A partir daqui os deslocamentos são no anel inteiro de tamanho M^casas. }
  Inicio:=BigZero;
  for I:=Casas-1 downto 0 do begin
    Digito:=BigSubtractInt64(NormativeOracle.AnswerAt(Fluxo,BigFromInt64(I)),1);
    Inicio:=BigAdd(BigMultiply(Inicio,M),Digito);
  end;
  Exigir((Inicio.Sign>=0) and (BigCompare(Inicio,Espaco)<0),'valor inicial inválido');
  Excesso:=BigRegularModPositive(Espaco,Total);
  Limite:=BigSubtract(Espaco,Excesso);
  { Índices de base zero. Rejeitam-se exatamente [Limite,Espaco).
    A distância dirigida até à saída deste intervalo conta as rejeições. }
  Rejeicoes:=BigZero;
  if BigCompare(Inicio,Limite)>=0 then begin
    if Fluxo.DirectionStep=1 then Rejeicoes:=BigSubtract(Espaco,Inicio)
    else Rejeicoes:=BigAddInt64(BigSubtract(Inicio,Limite),1);
    Exigir((Rejeicoes.Sign>0) and (BigCompare(Rejeicoes,Excesso)<=0),
      'distância fora da cauda');
  end;
  Final0:=BigRegularModPositive(
    BigAdd(Inicio,BigMultiplyInt64(Rejeicoes,Fluxo.DirectionStep)),Espaco);
  Exigir(BigCompare(Final0,Limite)<0,'valor final ainda rejeitado');
  if Rejeicoes.Sign>0 then begin
    Anterior:=BigRegularModPositive(BigSubtractInt64(Final0,Fluxo.DirectionStep),Espaco);
    Exigir(BigCompare(Anterior,Limite)>=0,'anterior à saída já admitido');
    if Fluxo.DirectionStep=1 then Exigir(BigIsZero(Final0),'volta crescente incorreta')
    else Exigir(BigCompare(BigAddInt64(Final0,1),Limite)=0,'saída decrescente incorreta');
  end;
  Result:=BigAddInt64(BigRegularModPositive(Final0,Total),1);
  Exigir((Result.Sign>0) and (BigCompare(Result,Total)<=0),'posição fora da família');
end;

procedure AuditarAnel;
var
  M,A,B,Mais,MaisA,Metade,N,Limite,Excesso,Q:TBigInt;
  D,I,Pequenos,Grandes,ComRecusa:Integer;
  Inicios:array[1..4] of TBigInt;

  procedure Comparar(const Total,Primeiro:TBigInt; Passo:Integer;
    Repetir:Boolean; const Distancia:TBigInt);
  var
    F:NormativeOracle.TAnswerStream;
    P:TPastafariAnswerStream;
    Referencia,Recebido,Recusas,Espaco,Valor,Parcela,Teto:TBigInt;
    J,Contador:Integer;
  begin
    F.First:=BigClone(Primeiro); F.DirectionStep:=Passo;
    P.First:=BigClone(Primeiro); P.DirectionStep:=Passo;
    Referencia:=PosicaoDeReferencia(F,Total,Recusas);
    if BigCompare(Total,M)<=0 then Recebido:=PastafariCalendar.ChooseRankShort(P,Total)
    else Recebido:=PastafariCalendar.ChooseRankWide(P,Total);
    Exigir(BigCompare(Referencia,Recebido)=0,'posição de produção divergente');
    if Recusas.Sign>0 then Inc(ComRecusa);
    if Repetir then begin
      { Testemunha em base um. Obter os dígitos por avanço modular direto,
        depois deslocar o número composto inteiro uma unidade de cada vez. }
      Espaco:=BigOne;
      Valor:=BigOne;
      J:=0;
      repeat
        Parcela:=BigRegularModPositive(BigAddInt64(Primeiro,J*Passo-1),M);
        Valor:=BigAdd(Valor,BigMultiply(Parcela,Espaco));
        Espaco:=BigMultiply(Espaco,M);
        Inc(J);
      until BigCompare(Espaco,Total)>=0;
      Teto:=BigMultiply(BigFloorDivPositive(Espaco,Total),Total);
      Contador:=0;
      while BigCompare(Valor,Teto)>0 do begin
        Exigir(Contador<1024,'repetição excedeu o limite do ensaio');
        Valor:=BigAddInt64(Valor,Passo);
        if BigCompare(Valor,Espaco)>0 then Valor:=BigOne;
        if BigIsZero(Valor) then Valor:=BigClone(Espaco);
        Inc(Contador);
      end;
      Exigir(BigCompare(Recusas,BigFromInt64(Contador))=0,'distância da repetição');
      Parcela:=BigRegularModPositive(Valor,Total);
      if BigIsZero(Parcela) then Parcela:=BigClone(Total);
      Exigir(BigCompare(Parcela,Referencia)=0,'posição após repetição');
      Inc(Pequenos);
    end else begin
      Exigir((BigCompare(Distancia,BigFromInt64(1024))>0) and
        (BigCompare(Recusas,Distancia)=0),'distância algébrica incorreta');
      Inc(Grandes);
    end;
  end;

begin
  M:=NormativeOracle.NormativeM;
  A:=BigSquare(M);
  B:=BigMultiply(A,M);
  Mais:=BigAddInt64(M,1);
  MaisA:=BigAddInt64(A,1);
  Pequenos:=0; Grandes:=0; ComRecusa:=0;
  Inicios[1]:=BigOne; Inicios[2]:=BigFromInt64(2);
  Inicios[3]:=BigSubtractInt64(M,1); Inicios[4]:=BigClone(M);
  N:=BigFromInt64(922);
  BigDivModPositive(M,N,Q,Excesso);
  Limite:=BigMultiply(Q,N);
  { Decisão 12. Com uma casa e sentido fixo cada posição recebe Q
    origens no trecho admitido. As restantes M mod 922 origens seguem
    todas para 1 no sentido crescente ou para 922 no decrescente.
    O anel é determinístico e este mapeamento tem viés. }
  Exigir((Excesso.Sign>0) and (BigCompare(Excesso,N)<0),'cauda de 922 vazia');
  for D:=-1 to 1 do begin
    if D=0 then Continue;
    for I:=1 to 4 do begin
      Comparar(M,Inicios[I],D,True,BigZero);
      Comparar(Mais,Inicios[I],D,True,BigZero);
      Comparar(A,Inicios[I],D,True,BigZero);
      Comparar(MaisA,Inicios[I],D,True,BigZero);
    end;
    Comparar(N,BigOne,D,True,BigZero);
    Comparar(N,BigSubtractInt64(Limite,1),D,True,BigZero);
    Comparar(N,Limite,D,True,BigZero);
    Comparar(N,BigAddInt64(Limite,1),D,True,BigZero);
    Comparar(N,M,D,True,BigZero);
  end;
  { Duas rejeições em cada caso largo, incluindo a volta em M². }
  Comparar(BigSubtractInt64(A,3),BigSubtractInt64(M,1),1,True,BigZero);
  Comparar(BigSubtractInt64(BigSubtract(A,M),1),BigOne,-1,True,BigZero);
  Comparar(BigSubtract(B,A),BigFromInt64(2),-1,True,BigZero);

  { Casos longos. As distâncias provêm das identidades dos dígitos:
    para início M-2 crescente, o índice de base zero é M^t-M-3
    com t=2 ou 3. Para 1 decrescente em duas casas é M²-M.
    Para 2 decrescente em três casas os dígitos são 1,0,M-1. }
  Metade:=BigFloorDivPositive(Mais,BigFromInt64(2));
  Comparar(Metade,BigAddInt64(Metade,1),1,False,BigSubtractInt64(Metade,1));
  Comparar(Metade,M,-1,False,BigSubtractInt64(Metade,1));
  Metade:=BigFloorDivPositive(MaisA,BigFromInt64(2));
  Comparar(Metade,BigSubtractInt64(M,2),1,False,BigAddInt64(M,3));
  Comparar(Metade,BigOne,-1,False,BigSubtract(Metade,M));
  Comparar(MaisA,BigSubtractInt64(M,2),1,False,BigAddInt64(M,3));
  Metade:=BigFloorDivPositive(BigAddInt64(B,1),BigFromInt64(2));
  Comparar(Metade,BigSubtractInt64(M,2),1,False,BigAddInt64(M,3));
  Comparar(Metade,BigFromInt64(2),-1,False,BigAddInt64(BigSubtract(Metade,A),1));
  Exigir((Pequenos=45) and (Grandes=7) and (ComRecusa=14),'matriz incompleta');
end;

end.

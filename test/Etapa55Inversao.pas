unit Etapa55Inversao;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}

interface

uses BigInt, NormativeOracle;

procedure InverterTecedura(const Comprimentos,Palavra:TIntArray; const Fluxo:TAnswerStream;
  out Total,Indice:TBigInt);

implementation

uses SysUtils, Etapa55Anel;

type
  TVetor = array of TBigInt;

procedure Verificar(Ok:Boolean; const Texto:string);
begin
  if not Ok then raise Exception.Create('Inversão da tecedura. '+Texto);
end;

{ Simplificar os fatores e dividir antes de multiplicar. }
function Fracao(const V:TBigInt; P,Q:Integer):TBigInt;
var A,B,D,I:Integer; Sobra,X:UInt64; T:TBigInt;
begin
  Verificar((P>0) and (Q>0) and (V.Sign=1),'Fração não positiva.');
  if P=Q then Exit(V);
  A:=P; B:=Q;
  repeat D:=A mod B; A:=B; B:=D until B=0;
  P:=P div A; Q:=Q div A;
  if Q=1 then Exit(BigMultiplyUInt32(V,P));
  T:=BigClone(V);
  Sobra:=0;
  for I:=High(V.Digits) downto 0 do begin
    X:=Sobra*BIG_BASE+V.Digits[I];
    Sobra:=X mod UInt64(Q);
    T.Digits[I]:=UInt32(X div UInt64(Q));
  end;
  Verificar(Sobra=0,'Divisão não exata.');
  if T.Digits[High(T.Digits)]=0 then SetLength(T.Digits,Length(T.Digits)-1);
  if P=1 then Result:=T else Result:=BigMultiplyUInt32(T,P);
end;

{ Uma linha guarda o volume de intercalações para cada tamanho possível da
  projeção ainda aberta. O índice da primeira aparição determina a nova linha. }
procedure IntroduzirMes(var Sufixos:TVetor; Duracao:Integer);
var Nova:TVetor; I:Integer; Coef,Soma:TBigInt;
begin
  SetLength(Nova,Length(Sufixos)-Duracao+1);
  Coef:=BigOne;
  Soma:=BigZero;
  for I:=0 to High(Nova) do begin
    Soma:=BigAdd(Soma,BigMultiply(Coef,Sufixos[I+Duracao-1]));
    Nova[I]:=Soma;
    Coef:=Fracao(Coef,I+Duracao-1,I+1);
  end;
  Sufixos:=Nova;
end;

procedure InverterTecedura(const Comprimentos,Palavra:TIntArray; const Fluxo:TAnswerStream;
  out Total,Indice:TBigInt);
var
  Sufixos:TVetor;
  Restos:TIntArray;
  I,J,P,K,Menores,Rotulo,Projecao,Prefixo,Dias,Fechos:Integer;
  Volume,Bloco,Rejeicoes,Esperado:TBigInt;
begin
  K:=Length(Comprimentos);
  Verificar((K>=3) and (K<=47),'Número de meses.');
  Dias:=0;
  for I:=0 to K-1 do begin
    Verificar((Comprimentos[I]>=4) and (Comprimentos[I]<=123),'Duração mensal.');
    Inc(Dias,Comprimentos[I]);
  end;
  Verificar((Length(Palavra)=Dias) and (Dias>=252) and (Dias<=5778),'Duração anual.');
  SetLength(Restos,K);
  SetLength(Sufixos,Dias-K+1);
  for I:=0 to High(Sufixos) do Sufixos[I]:=BigOne;
  J:=K;
  Fechos:=K;
  Projecao:=0;
  Volume:=BigOne;
  Indice:=BigOne;
  for P:=High(Palavra) downto 0 do begin
    Rotulo:=Palavra[P]-1;
    Verificar((Rotulo>=0) and (Rotulo<J),'Ordem de abertura.');
    Menores:=0;
    for I:=0 to Rotulo-1 do Inc(Menores,Restos[I]);
    if Restos[Rotulo]=0 then begin
      Dec(Fechos);
      Verificar(Fechos=Rotulo,'Ordem de fecho.');
    end;
    if Restos[Rotulo]=Comprimentos[Rotulo]-1 then begin
      { Ao desfazer a primeira ocorrência, retirar as inserções que
        mantinham a última cópia desse mês no fim da projeção. }
      Verificar(Rotulo=J-1,'Primeira ocorrência fora de ordem.');
      Dec(J);
      Dec(Projecao,Restos[J]);
      Verificar(Projecao=Menores,'Soma residual incorreta.');
      for I:=Comprimentos[J]-2 downto 1 do
        Volume:=Fracao(Volume,I,Menores+I);
      Restos[J]:=0;
      IntroduzirMes(Sufixos,Comprimentos[J]);
      if Menores>0 then
        Indice:=BigAdd(Indice,BigMultiply(Volume,Sufixos[Menores-1]));
    end else begin
      { A razão entre a massa de símbolos anteriores e a do símbolo
        observado é Menores/Restos[Rotulo]. Os maiores cancelam-se. }
      if Menores>0 then begin
        Verificar(Restos[Rotulo]>0,'Fecho antecipado.');
        Bloco:=Fracao(Volume,Menores,Restos[Rotulo]);
        Indice:=BigAdd(Indice,BigMultiply(Bloco,Sufixos[Projecao]));
        Volume:=BigAdd(Volume,Bloco);
      end;
      Prefixo:=Menores+Restos[Rotulo];
      for I:=Rotulo+1 to J-1 do begin
        Verificar(Restos[I]>0,'Projeção descontínua.');
        Volume:=Fracao(Volume,Prefixo+Restos[I],Prefixo+1);
        Inc(Prefixo,Restos[I]);
      end;
      Inc(Restos[Rotulo]); Inc(Projecao);
    end;
  end;
  Verificar((J=0) and (Fechos=0) and (Projecao=0) and
    (Length(Sufixos)=1) and (BigCompare(Volume,BigOne)=0),'Estado inicial não recuperado.');
  Total:=Sufixos[0];
  Esperado:=PosicaoDeReferencia(Fluxo,Total,Rejeicoes);
  Verificar(BigCompare(Indice,Esperado)=0,'Posição inversa diferente da posição pedida.');
end;
end.

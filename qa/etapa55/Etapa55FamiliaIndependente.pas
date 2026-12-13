unit Etapa55FamiliaIndependente;
{$mode objfpc}{$H+}{$codepage UTF8}
interface
uses SysUtils, BigInt, Stage33YearSelection;

type TLerPortao = function(K:Int64):TBigInt of object;

procedure VerificarFamilia(const A:TSelecaoAno; Passo:Integer;
  FechoEsperado:Int64; Ler:TLerPortao; ConferirMolho:Boolean);

implementation
uses NormativeOracle, Stage33YearLimitPatch;

const
  MIN_DIAS=252;
  MAX_DIAS=5778;
  FIM_HISTORICO=5781;
  MAX_LEITURAS=138; { 138 intervalos mínimos já cobrem 5796 dias. }

type
  TLado=array[0..MAX_LEITURAS] of record
    Dia:TBigInt;
    Distancia:Integer;
  end;

procedure VerificarFamilia(const A:TSelecaoAno; Passo:Integer;
  FechoEsperado:Int64; Ler:TLerPortao; ConferirMolho:Boolean);
var
  Antes,Depois:TLado;
  IndicePorDistancia:array[0..MAX_DIAS] of Integer;
  Centro:Int64;
  C,Pergunta,Total:TBigInt;
  Selo,NAntes,NDepois,I,J,Dias,Restante,Contagem:Integer;
  Molho:TSauceResult;
  Fluxo:TAnswerStream;

  procedure Exigir(Ok:Boolean; const Motivo:string);
  begin
    if not Ok then
      raise EConvertError.Create('Falha na lista anual no passo '+IntToStr(Passo)+': '+Motivo);
  end;

  procedure Expandir(var Lado:TLado; Sentido:Integer; out N:Integer);
  var Salto:TBigInt;
  begin
    N:=0;
    Lado[0].Dia:=Pergunta;
    Lado[0].Distancia:=0;
    repeat
      Exigir(N<MAX_LEITURAS,'falta o portão exterior');
      Inc(N);
      Lado[N].Dia:=Ler(Centro+Sentido*N);
      if Sentido=1 then Salto:=BigSubtract(Lado[N].Dia,Lado[N-1].Dia)
      else Salto:=BigSubtract(Lado[N-1].Dia,Lado[N].Dia);
      Exigir((BigCompare(Salto,BigFromInt64(42))>=0) and
             (BigCompare(Salto,BigFromInt64(963))<=0),'intervalo de portões inválido');
      Lado[N].Distancia:=Lado[N-1].Distancia+Integer(BigToInt64Exact(Salto));
      { A âncora inclui a fronteira da janela histórica. O recuo precisa
        do primeiro portão estritamente exterior, mesmo na igualdade. }
    until (Lado[N].Distancia>FIM_HISTORICO) or
          ((Passo=0) and (Lado[N].Distancia=FIM_HISTORICO));
  end;

  procedure ConferirPar(const P:TCandidatoAno; Esquerda,Direita:Integer);
  begin
    Exigir((P.IndiceAbertura=Centro-Esquerda) and
           (P.IndiceFecho=Centro+Direita) and
           (BigCompare(P.Abertura,Antes[Esquerda].Dia)=0) and
           (BigCompare(P.Fecho,Depois[Direita].Dia)=0),
           'par ou ordem divergente no item '+IntToStr(Contagem));
  end;

  procedure Emitir(Esquerda,Direita:Integer);
  begin
    Inc(Contagem);
    Exigir(Contagem<=Length(A.Candidatos),'lista truncada');
    ConferirPar(A.Candidatos[Contagem-1],Esquerda,Direita);
    if BigCompare(A.Rank,BigFromInt64(Contagem))=0 then
      ConferirPar(A.Ano.Par,Esquerda,Direita);
  end;

begin
  Exigir(Assigned(Ler),'fonte de portões ausente');
  Exigir((Passo>=0) and (Passo<=5001),'passo fora do percurso');
  Exigir(BigCompare(A.Ano.Numero,BigFromInt64(5000-Passo))=0,'número divergente');
  C:=NormativeOracle.FoundationDay;
  if Passo=0 then begin
    Centro:=0;
    Pergunta:=C;
    Selo:=10;
    Exigir(BigCompare(Ler(0),C)=0,'fundação divergente');
  end else begin
    { A primeira abertura antecede o índice zero. Cada ano seguinte
      recua pelo menos seis intervalos e no máximo 5778 div 42. }
    Exigir((FechoEsperado>=-137*Passo) and (FechoEsperado<=-1-6*(Passo-1)),
           'índice de fecho incompatível com o percurso');
    Centro:=FechoEsperado;
    Pergunta:=Ler(Centro);
    Selo:=12;
  end;
  Exigir((A.Selo=Selo) and (BigCompare(A.Pergunta,Pergunta)=0),'pergunta ou selo divergente');
  Contagem:=0;
  Expandir(Antes,-1,NAntes);
  if Passo=0 then begin
    Expandir(Depois,1,NDepois);
    { Reconstruir diretamente por duração e abertura. Para uma abertura
      fixa só existe um possível fecho à distância residual indicada. }
    FillChar(IndicePorDistancia,SizeOf(IndicePorDistancia),$FF);
    for J:=0 to NDepois do
      if Depois[J].Distancia<=MAX_DIAS then
        IndicePorDistancia[Depois[J].Distancia]:=J;
    for Dias:=MIN_DIAS to MAX_DIAS do
      for I:=NAntes downto 1 do begin
        Restante:=Dias-Antes[I].Distancia;
        if Restante<0 then Continue;
        J:=IndicePorDistancia[Restante];
        if (J>=0) and (I+J>=6) then Emitir(I,J);
      end;
  end else begin
    { Fecho fixo. As durações crescem estritamente com o recuo. }
    Depois[0].Dia:=Pergunta;
    for I:=6 to NAntes do
      if (Antes[I].Distancia>=MIN_DIAS) and (Antes[I].Distancia<=MAX_DIAS) then
        Emitir(I,0);
  end;
  Total:=BigFromInt64(Contagem);
  Exigir((Contagem>0) and (Length(A.Candidatos)=Contagem) and
         (BigCompare(A.Contagem,Total)=0),'cardinalidade divergente');
  Exigir((BigCompare(A.Rank,BigOne)>=0) and (BigCompare(A.Rank,Total)<=0),
         'posição inválida');
  if ConferirMolho then begin
    Molho:=NormativeOracle.Sauce(C,Pergunta);
    Fluxo:=NormativeOracle.AskBowl(Molho,1,Selo);
    Exigir(BigCompare(A.Rank,NormativeOracle.ChooseRank(Fluxo,Total))=0,
           'posição divergente do oráculo');
  end;
end;

end.

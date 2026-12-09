program stage45_cutlet_names_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, SourceLanguageCatalog, Stage44CutletNamesDiscovery, Stage45CutletNamesPatch;
var
  K,I,Linhas,RetornosLegados,RetornosDistintos,LegadosComRepeticao,
  LegadosDistintosDivergentes:Integer;
  N,R:TBigInt;

procedure Emitir(const Posicao:TBigInt);
var
  Legado:TIndicesNomesLegados;
  Distinta,Selecionada:TIndicesNomesPatch22;
  Nomes:TNomesPatch22;
  J,L:Integer;
  UsouLegado,UsouLegadoNomes,Repetiu:Boolean;
  Antes:string;
begin
  Antes:=BigToDecimal(Posicao);
  Legado:=EscolherIndicesNomesLegados(K,Posicao);
  Distinta:=EscolherIndicesNomesDistintos(K,Posicao);
  Selecionada:=EscolherIndicesNomesPatch22(K,Posicao,UsouLegado);
  Nomes:=EscolherNomesPatch22(K,Posicao,UsouLegadoNomes);
  if (Length(Legado)<>K) or (Length(Distinta)<>K) or
     (Length(Selecionada)<>K) or (Length(Nomes)<>K) then
    raise Exception.Create('Comprimento de saída incorreto.');
  if BigToDecimal(Posicao)<>Antes then
    raise Exception.Create('A posição de entrada foi alterada.');
  if not SequenciasNomesIguais(Selecionada,Distinta) then
    raise Exception.Create('A sequência selecionada não é a permutação distinta.');
  if UsouLegado<>SequenciasNomesIguais(Legado,Distinta) then
    raise Exception.Create('Decisão de retorno legado incorreta.');
  if UsouLegadoNomes<>UsouLegado then
    raise Exception.Create('As APIs de índices e nomes divergiram.');

  Repetiu:=False;
  for J:=0 to K-1 do begin
    if (Distinta[J]<1) or (Distinta[J]>CUTLET_NAME_COUNT) then
      raise Exception.Create('Índice distinto fora do catálogo.');
    if Nomes[J]<>CutletNameByCanonicalIndex(Selecionada[J]) then
      raise Exception.Create('Nome divergente do índice canónico.');
    for L:=0 to J-1 do begin
      if Distinta[J]=Distinta[L] then
        raise Exception.Create('A saída distinta contém repetição.');
      if Legado[J]=Legado[L] then Repetiu:=True;
    end;
  end;

  if UsouLegado then Inc(RetornosLegados)
  else Inc(RetornosDistintos);
  if Repetiu then Inc(LegadosComRepeticao)
  else if not UsouLegado then Inc(LegadosDistintosDivergentes);
  Inc(Linhas);

  Write(K,#9,BigToDecimal(N),#9,Antes,#9,Ord(UsouLegado));
  for J:=0 to K-1 do Write(#9,Legado[J]);
  for J:=0 to K-1 do Write(#9,Selecionada[J]);
  for J:=0 to K-1 do Write(#9,UTF8Encode(Nomes[J]));
  Writeln;
end;

procedure TestarDecisoesDoDesvio;
var
  A,B,C:TIndicesNomesPatch22;
  I:Integer;
  Usou:Boolean;
begin
  SetLength(A,6);
  for I:=0 to 5 do A[I]:=I+1;
  B:=A;
  C:=SelecionarSequenciaNomes(A,B,Usou);
  if (not Usou) or (not SequenciasNomesIguais(C,A)) then
    raise Exception.Create('O ramo de igualdade integral não foi aplicado.');

  { A única diferença está no último índice: comparar apenas um prefixo
    ou o conjunto não pode autorizar o retorno legado. }
  SetLength(B,6);
  for I:=0 to 4 do B[I]:=A[I];
  B[5]:=7;
  C:=SelecionarSequenciaNomes(A,B,Usou);
  if Usou or (not SequenciasNomesIguais(C,B)) then
    raise Exception.Create('O ramo distinto não rejeitou a divergência final.');

  SetLength(B,5);
  C:=SelecionarSequenciaNomes(A,B,Usou);
  if Usou or (Length(C)<>5) then
    raise Exception.Create('Comprimentos diferentes foram tratados como iguais.');
  Writeln(ErrOutput,'DESVIO',#9,3);
end;

procedure TestarRejeicoes;
var
  J:Integer;
  A:TIndicesNomesPatch22;
  S:TNomesPatch22;
  X:TBigInt;
  Flag:Boolean;
begin
  for J:=1 to 10 do begin
    try
      case J of
        1:X:=ContarPosicoesNomesPatch22(5);
        2:X:=ContarPosicoesNomesPatch22(18);
        3:A:=EscolherIndicesNomesDistintos(6,BigZero);
        4:A:=EscolherIndicesNomesDistintos(6,BigFromInt64(-1));
        5:A:=EscolherIndicesNomesDistintos(6,BigAdd(ContarPosicoesNomes(6),BigOne));
        6:A:=EscolherIndicesNomesPatch22(5,BigOne,Flag);
        7:A:=EscolherIndicesNomesPatch22(6,BigAdd(ContarPosicoesNomes(6),BigOne),Flag);
        8:S:=EscolherNomesPatch22(17,BigFromDecimal('999999999999999999999999999999'),Flag);
        9:A:=EscolherIndicesNomesDistintos(0,BigOne);
        10:A:=EscolherIndicesNomesDistintos(18,BigOne);
      end;
    except
      on E:ERangeError do begin
        Writeln(ErrOutput,'REJEICAO',#9,J);
        Continue;
      end;
    end;
    raise Exception.Create('Entrada inválida aceite: '+IntToStr(J));
  end;
end;

begin
  Linhas:=0; RetornosLegados:=0; RetornosDistintos:=0;
  LegadosComRepeticao:=0; LegadosDistintosDivergentes:=0;
  if not SourceLanguageCatalogSelfCheck then Halt(2);
  TestarDecisoesDoDesvio;
  for K:=6 to 17 do begin
    N:=ContarPosicoesNomesPatch22(K);
    if BigCompare(N,ContarPosicoesNomes(K))<>0 then Halt(3);
    for I:=1 to 512 do Emitir(BigFromInt64(I));
    R:=BigFloorDivPositive(N,BigFromInt64(2)); Emitir(R);
    Emitir(BigSubtract(N,BigOne));
    Emitir(N);
    if K=6 then Emitir(BigFromInt64(1+5+4*17+3*289+2*4913+83521));
  end;
  TestarRejeicoes;
  Writeln(ErrOutput,'RESUMO',#9,Linhas,#9,RetornosLegados,#9,RetornosDistintos,
    #9,LegadosComRepeticao,#9,LegadosDistintosDivergentes);
  if Linhas<>6181 then Halt(4);
end.

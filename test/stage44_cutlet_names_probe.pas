program stage44_cutlet_names_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, SourceLanguageCatalog, NormativeOracle, Stage44CutletNamesDiscovery;
var K,I,Linhas,Repetidos,DistintosErrados,Coincidentes:Integer; N,R:TBigInt;
procedure Emitir(const Posicao:TBigInt);
var A:TIndicesNomesLegados; B:TIntArray; S:TNomesLegados;
  J,L:Integer; Repetiu,Igual:Boolean; Antes:string;
begin
  Antes:=BigToDecimal(Posicao);
  A:=EscolherIndicesNomesLegados(K,Posicao);
  S:=EscolherNomesLegados(K,Posicao);
  B:=UnrankDistinctIndices(CUTLET_NAME_COUNT,K,Posicao);
  if (Length(A)<>K) or (Length(B)<>K) or (Length(S)<>K) or
    (BigToDecimal(Posicao)<>Antes) then raise Exception.Create('Comprimento ou posição alterados.');
  Repetiu:=False; Igual:=True;
  for J:=0 to K-1 do begin
    if S[J]<>CutletNameByCanonicalIndex(A[J]) then raise Exception.Create('Catálogo divergente.');
    if A[J]<>B[J] then Igual:=False;
    for L:=0 to J-1 do if A[J]=A[L] then Repetiu:=True;
  end;
  if Igual then Inc(Coincidentes)
  else if Repetiu then Inc(Repetidos) else Inc(DistintosErrados);
  Inc(Linhas);
  Write(K,#9,BigToDecimal(N),#9,Antes,#9,Ord(Repetiu),#9,Ord(Igual));
  for J:=0 to K-1 do Write(#9,A[J]);
  for J:=0 to K-1 do Write(#9,B[J]);
  for J:=0 to K-1 do Write(#9,UTF8Encode(S[J]));
  Writeln;
end;
procedure TestarRejeicoes;
var J:Integer; A:TIndicesNomesLegados; S:TNomesLegados; X:TBigInt;
begin
  for J:=1 to 7 do begin
    try
      case J of
        1:X:=ContarPosicoesNomes(5);
        2:X:=ContarPosicoesNomes(18);
        3:A:=EscolherIndicesNomesLegados(6,BigZero);
        4:A:=EscolherIndicesNomesLegados(6,BigFromInt64(-1));
        5:A:=EscolherIndicesNomesLegados(6,BigAdd(ContarPosicoesNomes(6),BigOne));
        6:S:=EscolherNomesLegados(17,BigFromDecimal('999999999999999999999999999999'));
        7:S:=EscolherNomesLegados(0,BigOne);
      end;
    except
      on E:ERangeError do begin Writeln(ErrOutput,'REJEICAO',#9,J); Continue; end;
    end;
    raise Exception.Create('Entrada inválida aceite: '+IntToStr(J));
  end;
end;
begin
  Linhas:=0; Repetidos:=0; DistintosErrados:=0; Coincidentes:=0;
  if not SourceLanguageCatalogSelfCheck then Halt(2);
  for K:=6 to 17 do begin
    N:=ContarPosicoesNomes(K);
    if BigCompare(N,FallingFactorial(CUTLET_NAME_COUNT,K))<>0 then Halt(3);
    for I:=1 to 512 do Emitir(BigFromInt64(I));
    R:=BigFloorDivPositive(N,BigFromInt64(2)); Emitir(R);
    Emitir(BigSubtract(N,BigOne)); Emitir(N);
    if K=6 then Emitir(BigFromInt64(1+5+4*17+3*289+2*4913+83521));
  end;
  TestarRejeicoes;
  Writeln(ErrOutput,'RESUMO',#9,Linhas,#9,Repetidos,#9,DistintosErrados,#9,Coincidentes);
  if (Linhas<>6181) or (Repetidos<>6174) or (DistintosErrados<>7) or (Coincidentes<>0) then Halt(4);
end.

program stage49_tecedura_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, PastafariCalendar, Stage46MonthLengthsDiscovery,
  Stage48DailyWeavingDiscovery, Stage49LegalWeaving;

var Modulo:TBigInt;
    Invalidos,Controlos:Integer;

procedure Exigir(Ok:Boolean; const Msg:string);
begin
  if not Ok then raise Exception.Create(Msg);
end;

function Perfil(Id:Integer):TComprimentosLegados;
var I,K:Integer;
begin
  Result:=nil;
  case Id of
    1:K:=3;
    2:K:=4;
    3..5:K:=47;
    else raise Exception.Create('Perfil desconhecido.');
  end;
  SetLength(Result,K);
  for I:=0 to K-1 do
    case Id of
      1:if I=0 then Result[I]:=6 else Result[I]:=123;
      2:if I<2 then Result[I]:=4 else Result[I]:=122;
      3:Result[I]:=6;
      4:if I<39 then Result[I]:=64 else Result[I]:=63;
      5:if I<46 then Result[I]:=123 else Result[I]:=120;
    end;
end;

function Iguais(const A,B:TComprimentosLegados):Boolean;
var I:Integer;
begin
  if Length(A)<>Length(B) then Exit(False);
  for I:=0 to High(A) do if A[I]<>B[I] then Exit(False);
  Result:=True;
end;

procedure Vetor(const A:TComprimentosLegados);
var I:Integer;
begin
  for I:=0 to High(A) do begin
    if I>0 then Write(',');
    Write(A[I]);
  end;
  WriteLn;
end;

procedure RecusarRank(Lista:TListaTeceduras; const Rank:TBigInt);
var A:TComprimentosLegados; Recusou:Boolean;
begin
  A:=nil; Recusou:=False;
  try A:=Lista.ItemAt1(Rank);
  except on E:ERangeError do Recusou:=True end;
  Exigir(Recusou and (Length(A)=0),'Rank inválido não recusado.');
end;

procedure RecusarPerfil(const A:TComprimentosLegados);
var Lista:TListaTeceduras; Recusou:Boolean;
begin
  Lista:=nil; Recusou:=False;
  try
    try Lista:=TListaTeceduras.Create(A);
    except on E:ERangeError do Recusou:=True end;
    Exigir(Recusou and (Lista=nil),'Perfil inválido não recusado.');
  finally Lista.Free end;
  Inc(Invalidos);
end;

procedure RecusarFluxo(Lista:TListaTeceduras; const Primeiro:TBigInt; Passo:Integer);
var F:TPastafariAnswerStream; A:TComprimentosLegados;
    R:TBigInt; Usou,Recusou:Boolean;
begin
  F.First:=BigClone(Primeiro); F.DirectionStep:=Passo;
  A:=nil; Recusou:=False;
  try A:=Lista.PorFluxo(F,R,Usou);
  except on E:ERangeError do Recusou:=True end;
  Exigir(Recusou and (Length(A)=0),'Fluxo inválido não recusado.');
  Inc(Invalidos);
end;

procedure EntradasInvalidas(Lista:TListaTeceduras);
var A:TComprimentosLegados; I:Integer;
begin
  RecusarPerfil(nil);
  A:=nil; SetLength(A,2); A[0]:=123; A[1]:=123; RecusarPerfil(A);
  SetLength(A,48); for I:=0 to High(A) do A[I]:=6; RecusarPerfil(A);
  A:=Perfil(1); A[0]:=5; RecusarPerfil(A);
  A:=Perfil(5); A[46]:=123; RecusarPerfil(A);
  A:=Perfil(1); A[0]:=3; RecusarPerfil(A);
  A:=Perfil(1); A[1]:=124; RecusarPerfil(A);
  RecusarFluxo(Lista,BigOne,0);
  RecusarFluxo(Lista,BigOne,2);
  RecusarFluxo(Lista,BigZero,1);
  RecusarFluxo(Lista,BigAddInt64(Modulo,1),-1);
  RecusarFluxo(Lista,BigFromInt64(-1),1);
  A:=Perfil(1); A[0]:=High(Integer); RecusarPerfil(A);
end;

procedure TestarDesvio(Lista:TListaTeceduras);
var A,G,V,H,Esperado:TComprimentosLegados; F:TPastafariAnswerStream;
    R,Proximo:TBigInt; Usou:Boolean; I:Integer;
begin
  A:=Perfil(1);
  F.First:=BigOne; F.DirectionStep:=1;
  G:=LegacyChooseEachDaySeparately(A,F.First,F.DirectionStep);
  R:=BigFromDecimal('5661114287924544887346203194021245700174854970272754375134239604559016654008484826');
  Esperado:=Lista.ItemAt1(R);
  V:=Lista.PorPosicao(F,R,Usou);
  Exigir(Usou and Iguais(G,Esperado) and Iguais(V,G),'Igualdade integral ignorada.');
  Inc(Controlos);
  Proximo:=BigAddInt64(R,1);
  H:=Lista.ItemAt1(Proximo);
  V:=Lista.PorPosicao(F,Proximo,Usou);
  Exigir((not Usou) and Iguais(V,H) and (Length(H)=252),'Desvio tardio ignorado.');
  for I:=0 to 191 do Exigir(H[I]=G[I],'Prefixo inesperado na testemunha.');
  Exigir(H[192]<>G[192],'Falta a diferença no dia 193.');
  Inc(Controlos);
  F.First:=BigFromInt64(2);
  G:=LegacyChooseEachDaySeparately(A,F.First,F.DirectionStep);
  V:=Lista.PorPosicao(F,R,Usou);
  Exigir((G[0]=2) and (not Usou) and Iguais(V,Esperado),'Legado ilegal selecionado.');
  Inc(Controlos);
end;

procedure TestarMolho(Lista:TListaTeceduras);
var Molho:TPastafariSauceState; F:TPastafariAnswerStream;
    R,Esperado:TBigInt; I:Integer; V,G:TComprimentosLegados; Usou:Boolean;
begin
  for I:=1 to 6 do begin
    Molho.Bowls[I]:=BigFromInt64(I*I+17);
    Molho.OrderAtDrop46[I]:=I;
  end;
  F:=AskBowlInSauceState(Molho,4,32);
  Esperado:=ChooseRankWide(F,Lista.Count);
  G:=LegacyChooseEachDaySeparately(Perfil(1),F.First,F.DirectionStep);
  V:=Lista.PorMolho(Molho,R,Usou);
  Exigir((BigCompare(R,Esperado)=0) and Iguais(V,Lista.ItemAt1(Esperado)) and
    (Usou=Iguais(V,G)),'Consulta do molho divergente.');
  for I:=1 to 6 do
    Exigir((Molho.OrderAtDrop46[I]=I) and (BigToInt64Exact(Molho.Bowls[I])=I*I+17),
      'Molho de entrada alterado.');
end;

procedure Executar(Id:Integer);
var Lista:TListaTeceduras; A,V,H:TComprimentosLegados; N,R,Antes:TBigInt;
    F:TPastafariAnswerStream; J:Integer; Usou:Boolean; Texto:string;
begin
  A:=Perfil(Id);
  Lista:=TListaTeceduras.Create(A);
  try
    Exigir(Iguais(A,Perfil(Id)),'Construtor alterou os comprimentos.');
    A[0]:=0;
    N:=Lista.Count;
    Texto:=BigToDecimal(N);
    WriteLn('PERFIL',#9,Id,#9,Texto,#9,Lista.CelulasDP);
    for J:=1 to 4 do begin
      case J of
        1:R:=BigOne;
        2:R:=BigFloorDivPositive(BigAddInt64(N,1),BigFromInt64(2));
        3:R:=BigClone(N);
        4:R:=BigFromDecimal('18446744073709551617');
      end;
      Antes:=BigClone(R);
      V:=Lista.ItemAt1(R);
      Exigir(BigCompare(R,Antes)=0,'Rank alterado.');
      Write('ITEM',#9,Id,#9,BigToDecimal(R),#9); Vetor(V);
      if (Id=1) and (J=2) then begin
        H:=Lista.ItemAt1(R);
        Exigir(Iguais(V,H),'Resultado não repetível.');
        V[0]:=0;
        Exigir((H[0]=1) and Iguais(H,Lista.ItemAt1(R)),'Saída partilhada.');
      end;
    end;
    if Odd(Id) then begin F.First:=BigOne; F.DirectionStep:=1 end
    else begin F.First:=BigClone(Modulo); F.DirectionStep:=-1 end;
    Antes:=BigClone(F.First);
    V:=Lista.PorFluxo(F,R,Usou);
    Exigir(BigCompare(Antes,F.First)=0,'Primeira resposta alterada.');
    Write('FLUXO',#9,Id,#9,BigToDecimal(F.First),#9,F.DirectionStep,#9,
      BigToDecimal(R),#9,Ord(Usou),#9); Vetor(V);
    RecusarRank(Lista,BigFromInt64(-1));
    RecusarRank(Lista,BigZero);
    RecusarRank(Lista,BigAddInt64(N,1));
    WriteLn('RECUSAS',#9,Id,#9,3);
    if Id=1 then begin
      EntradasInvalidas(Lista);
      TestarDesvio(Lista);
      TestarMolho(Lista);
    end;
    Exigir((BigToDecimal(Lista.Count)=Texto) and (A[0]=0),'Estado alterado.');
  finally Lista.Free end;
end;

var Id:Integer;
begin
  Modulo:=BigFromDecimal('170141183460469231731687303715884105727');
  Controlos:=0; Invalidos:=0;
  for Id:=1 to 5 do Executar(Id);
  Exigir((Controlos=3) and (Invalidos=13),'Matriz de verificações incompleta.');
  WriteLn('CONTROLOS',#9,Controlos);
  WriteLn('INVALIDOS',#9,Invalidos);
end.

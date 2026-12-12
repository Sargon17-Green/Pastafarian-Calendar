program stage55_inverter;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses cthreads, Classes, SysUtils, BigInt, NormativeOracle, NormativeCalendarOracle,
  Etapa55Perfis, Etapa55Estrutura, Etapa55Inversao, Etapa55Anel;

procedure Exigir(Ok:Boolean; const Texto:string);
begin
  if not Ok then raise Exception.Create('Perfil anual divergente. '+Texto);
end;

function Vetor(const Texto:string):TIntArray;
var L:TStringList; I:Integer;
begin
  Result:=nil;
  L:=TStringList.Create;
  try
    L.StrictDelimiter:=True;
    L.Delimiter:=',';
    L.DelimitedText:=Texto;
    Exigir((L.Count>0) and (L.Count<=5778),'Tamanho do vetor.');
    SetLength(Result,L.Count);
    for I:=0 to L.Count-1 do begin
      Result[I]:=StrToInt(L[I]);
      Exigir(IntToStr(Result[I])=L[I],'Elemento não canónico.');
    end;
  finally L.Free end;
end;

var
  Id,C,T,I,J,K,Dias,Anterior,Consultas,Descontinuos:Integer;
  Oraculo:TNormativeCalendar;
  Y:TYear;
  Fluxo:TAnswerStream;
  Total,Indice:TBigInt;
  A:TStringList;
  Texto,Esperado:string;
  Particao,Fins,Costeletas,Comprimentos,Meses,Tecido:TIntArray;
  Frequencia,Ultima:array[1..47] of Integer;
begin
  ObterPerfil(Id,C,T);
  if Id=1 then AuditarAnel;
  Oraculo:=TNormativeCalendar.Create;
  A:=TStringList.Create;
  try
    Y:=Oraculo.LocateYear(BigFromInt64(C),BigFromInt64(T));
    ReadLn(Texto);
    A.StrictDelimiter:=True;
    A.Delimiter:='|';
    A.DelimitedText:=Texto;
    Exigir((A.Count=12) and (A[0]=IntToStr(C)) and
      (A[1]=BigToDecimal(Y.Number)) and (A[2]=IntToStr(Y.OpenGateIndex)) and
      (A[3]=IntToStr(Y.CloseGateIndex)) and (A[4]=BigToDecimal(Y.OpenGateDay)) and
      (A[5]=BigToDecimal(Y.CloseGateDay)),'Cabeçalho.');
    Particao:=Vetor(A[6]); Fins:=Vetor(A[7]); Costeletas:=Vetor(A[8]);
    Comprimentos:=Vetor(A[9]); Meses:=Vetor(A[10]); Tecido:=Vetor(A[11]);
    ConferirEstrutura(BigFromInt64(C),Y,Oraculo.Gates,Particao,Fins,Costeletas,
      Comprimentos,Meses,Fluxo);
    InverterTecedura(Comprimentos,Tecido,Fluxo,Total,Indice);
    Dias:=Length(Tecido);
    Consultas:=1;
    J:=0; Anterior:=0; Descontinuos:=0;
    for I:=1 to Dias do begin
      if I>Fins[J] then begin
        Anterior:=Fins[J]; Inc(J);
      end;
      K:=Tecido[I-1];
      if (Frequencia[K]>0) and (Ultima[K]<I-1) then Inc(Descontinuos);
      Ultima[K]:=I;
      Inc(Frequencia[K]);
      Esperado:=IntToStr(I)+#9+IntToStr(Costeletas[J])+#9+IntToStr(I-Anterior)+#9+
        IntToStr(Meses[K-1])+#9+IntToStr(Frequencia[K])+#9+IntToStr(I);
      Exigir(not Eof,'Falta um dia.');
      ReadLn(Texto);
      Exigir(Esperado=Texto,'Dia '+IntToStr(I));
      if (I=1) or (I=Dias) or (BigToInt64Exact(Y.OpenGateDay)+I=T) then Inc(Consultas);
    end;
    for I:=1 to Length(Comprimentos) do
      Exigir(Frequencia[I]=Comprimentos[I-1],'Soma de frequências.');
    ReadLn(Texto);
    Exigir((Texto='FIM'+#9+IntToStr(Id)+#9+IntToStr(Consultas)) and Eof,'Fim.');
    Exigir((Descontinuos>0) and (J=High(Fins)),'Ausência de intercalação ou fim incorreto.');
    WriteLn('PERFIL',#9,Id,#9,C,#9,T,#9,BigToDecimal(Y.Number),#9,Dias,#9,
      Length(Costeletas),#9,Length(Meses),#9,Descontinuos,#9,Consultas);
    WriteLn('TOTAL',#9,BigToDecimal(Total));
    WriteLn('POSICAO',#9,BigToDecimal(Indice));
    if Id=1 then WriteLn('ANEL',#9,52,#9,45,#9,7,#9,14);
    WriteLn('ETAPA55_INVERSAO_PASCAL_PARCIAL_PASS');
  finally
    A.Free; Oraculo.Free;
  end;
end.

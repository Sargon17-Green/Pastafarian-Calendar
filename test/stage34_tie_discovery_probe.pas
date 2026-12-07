program stage34_tie_discovery_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, Stage33YearSelection, Stage33YearLimitPatch,
  NormativeOracle;
type TFixtureGates=class(TSelecaoAnosPatch16)
  Fixture:Integer;
  function Portao(K:Int64):TBigInt; override;
end;
function Gap(F:Integer; K:Int64):Int64;
begin
  case F of
    1:Result:=420;
    2:if K mod 2=0 then Result:=42 else Result:=963;
    3:if K mod 2=0 then Result:=300 else Result:=420;
    4:Result:=963;
    else raise ERangeError.Create('fixture');
  end;
end;
function TFixtureGates.Portao(K:Int64):TBigInt;
var J,D:Int64;
begin
  if (K< -150) or (K>150) then raise ERangeError.Create('fixture bound');
  D:=FOUNDATION;
  if K>0 then for J:=1 to K do D:=D+Gap(Fixture,J)
  else if K<0 then for J:=0 downto K+1 do D:=D-Gap(Fixture,J);
  Result:=BigFromInt64(D);
end;
var G:TFixtureGates; F,Off,I:Integer; S:TSelecaoAno; C,Rank:TBigInt;
  B:TSauceResult; Stream:TAnswerStream; P:TCandidatoAno;
begin
  G:=TFixtureGates.Create;
  try
    for F:=1 to 4 do begin
      G.Fixture:=F;
      for Off:=-1 to 1 do begin
        C:=BigFromInt64(FOUNDATION+Off);
        S:=G.Year5000(C);
        B:=NormativeOracle.Sauce(C,C);
        Stream:=NormativeOracle.AskBowl(B,1,10);
        Rank:=NormativeOracle.ChooseRank(Stream,S.Contagem);
        if BigCompare(S.Rank,Rank)<>0 then raise Exception.Create('rank differential');
        if (S.Selo<>10) or (BigCompare(S.Pergunta,C)<>0)
           or (BigCompare(S.Ano.Numero,BigFromInt64(5000))<>0)
           or (BigToInt64Exact(S.Contagem)<>Length(S.Candidatos)) then
          raise Exception.Create('selector metadata');
        WriteLn('S',#9,F,#9,Off,#9,Length(S.Candidatos),#9,BigToInt64Exact(S.Rank),
          #9,S.Ano.Par.IndiceAbertura,#9,S.Ano.Par.IndiceFecho);
        for I:=0 to High(S.Candidatos) do begin
          P:=S.Candidatos[I];
          WriteLn('P',#9,F,#9,Off,#9,I+1,#9,P.IndiceAbertura,#9,P.IndiceFecho,
            #9,BigToInt64Exact(P.Abertura),#9,BigToInt64Exact(P.Fecho));
        end;
      end;
    end;
  finally G.Free; end;
end.

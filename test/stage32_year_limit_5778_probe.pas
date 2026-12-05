program Stage32YearLimit5778Probe;

{$IFDEF FPC}
{$MODE OBJFPC}{$H+}
{$ENDIF}

uses
  SysUtils, BigInt, NormativeOracle, NormativeCalendarOracle;

var
  Calendar: TNormativeCalendar;
  Day: TBigInt;
  Value: TCalendarResult;

begin
  Writeln('YEAR_LIMIT|', YEAR_MIN_DAYS, '|', YEAR_MAX_DAYS);
  Day := FoundationDay;
  Calendar := TNormativeCalendar.Create;
  try
    Value := Calendar.CalendarDate(Day, Day);
    Writeln('LEGACY_DATE|', BigToDecimal(Value.YearNumber), '|',
      Value.CutletCanonicalIndex, '|', Value.DayInCutlet, '|',
      Value.MonthCanonicalIndex, '|', Value.DayInMonth);
  finally
    Calendar.Free;
  end;
end.

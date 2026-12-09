with Ada.Numerics.Big_Numbers.Big_Integers;
package Normative_Oracle is
   package BI renames Ada.Numerics.Big_Numbers.Big_Integers;
   type Calendar_Result is record
      Year_Number : BI.Big_Integer;
      Cutlet_Canonical : Integer;
      Day_In_Cutlet : BI.Big_Integer;
      Month_Canonical : Integer;
      Day_In_Month : BI.Big_Integer;
   end record;
   function Calendar_Date (C, T : BI.Big_Integer) return Calendar_Result;
end Normative_Oracle;

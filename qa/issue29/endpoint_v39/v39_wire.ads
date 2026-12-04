with Ada.Numerics.Big_Numbers.Big_Integers;
package V39_Wire is
   package BI renames Ada.Numerics.Big_Numbers.Big_Integers;
   function Parse (S : String) return BI.Big_Integer;
   procedure Emit (C, T, Y, Cutlet, Cutlet_Day, Month, Month_Day : BI.Big_Integer);
end V39_Wire;

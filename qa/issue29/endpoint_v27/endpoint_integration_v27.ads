with Ada.Numerics.Big_Numbers.Big_Integers;
with Endpoint_Weave_V16;
with GNATCOLL.GMP.Integers;

-- QA-only coupling. The caller builds F; the original production picker is used.
package Endpoint_Integration_V27 is
   package Std renames Ada.Numerics.Big_Numbers.Big_Integers;
   package D renames Endpoint_Weave_V16;
   package G renames GNATCOLL.GMP.Integers;
   function Finish
     (F : D.Family; First : Std.Big_Integer; Step : Integer;
      Number_Of_Weaves, Global_Rank : out G.Big_Integer)
      return D.Natural_Array;
end Endpoint_Integration_V27;

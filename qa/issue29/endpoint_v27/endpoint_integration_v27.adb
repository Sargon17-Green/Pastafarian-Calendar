with Canonical_Wide_Rank_GMP_V164;

package body Endpoint_Integration_V27 is
   function Finish
     (F : D.Family; First : Std.Big_Integer; Step : Integer;
      Number_Of_Weaves, Global_Rank : out G.Big_Integer)
      return D.Natural_Array
   is
   begin
      D.Count (F, Number_Of_Weaves);
      Canonical_Wide_Rank_GMP_V164.Choose_Rank
        (First, Step, Number_Of_Weaves, Global_Rank);
      return D.Unrank (F, Global_Rank);
   end Finish;
end Endpoint_Integration_V27;

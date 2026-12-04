with Ada.Finalization;
with GNATCOLL.GMP.Integers;

-- Isolated QA candidate, not connected to Calendar_Date or the H kernel.
package Endpoint_Weave_V16 is
   package G renames GNATCOLL.GMP.Integers;
   type Natural_Array is array (Positive range <>) of Natural;
   type Family is limited private;
   -- Fault_After_Row is QA-only: raise after allocating the specified D row.
   procedure Build (F : in out Family; Lengths : Natural_Array;
                    Fault_After_Row : Natural := 0);
   procedure Count (F : Family; Result : out G.Big_Integer);
   procedure Rank (F : Family; Word : Natural_Array; Result : out G.Big_Integer);
   function Unrank (F : Family; Value : G.Big_Integer) return Natural_Array;
   procedure Check_Arithmetic_Guard;
private
   subtype Month_Index is Positive range 1 .. 47;
   type Big_Row is array (Positive range <>) of G.Big_Integer;
   type Row_Access is access Big_Row;
   type Row_Table is array (Month_Index) of Row_Access;
   type Family is new Ada.Finalization.Limited_Controlled with record
      Rows : Row_Table := (others => null);
      L : Natural_Array (Month_Index) := (others => 0);
      M, N : Natural := 0;
      Ready : Boolean := False;
   end record;
   overriding procedure Finalize (F : in out Family);
end Endpoint_Weave_V16;

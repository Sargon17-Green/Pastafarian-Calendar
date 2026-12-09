with Ada.Text_IO;
with Ada.Numerics.Big_Numbers.Big_Integers;
with GNATCOLL.GMP;
with Endpoint_Weave_V16;
with Month_Weaving;

procedure Endpoint_Weave_Component_Probe is
   package BI renames Ada.Numerics.Big_Numbers.Big_Integers;
   package G renames Endpoint_Weave_V16.G;
   use type BI.Big_Integer;
   use type G.Big_Integer;

   type Word is array (Positive range 1 .. 9) of Natural;

   function Word_Of (A : Month_Weaving.Natural_Array) return Word is
      W : Word := (others => 0);
   begin
      if A'Length /= W'Length then
         raise Program_Error with "Month_Weaving word length";
      end if;
      for I in W'Range loop
         W (I) := A (A'First + I - 1);
      end loop;
      return W;
   end Word_Of;

   function Word_Of (A : Endpoint_Weave_V16.Natural_Array) return Word is
      W : Word := (others => 0);
   begin
      if A'Length /= W'Length then
         raise Program_Error with "Endpoint_Weave word length";
      end if;
      for I in W'Range loop
         W (I) := A (A'First + I - 1);
      end loop;
      return W;
   end Word_Of;

   procedure Put_Word (W : Word) is
   begin
      for I in W'Range loop
         if I > W'First then Ada.Text_IO.Put (","); end if;
         Ada.Text_IO.Put (Natural'Image (W (I)));
      end loop;
      Ada.Text_IO.New_Line;
   end Put_Word;

   Lengths_M : constant Month_Weaving.Natural_Array (1 .. 3) := (3, 3, 3);
   Lengths_E : constant Endpoint_Weave_V16.Natural_Array (1 .. 3) := (3, 3, 3);
   Picks : constant Month_Weaving.Natural_Array (1 .. 3) := (1, 1, 1);
   Old_Word : constant Word :=
     Word_Of (Month_Weaving.From_Choices (Lengths_M, Picks));
   F : Endpoint_Weave_V16.Family;
   Endpoint_Count, Expected_G, Rank, Rank_Back : G.Big_Integer;
   Endpoint_Word : Word;
begin
   Endpoint_Weave_V16.Check_Arithmetic_Guard;

   if Month_Weaving.Canonical_Weave_Count (Lengths_M) /= BI.To_Big_Integer (6) then
      raise Program_Error with "original canonical family count is not six";
   end if;
   Endpoint_Weave_V16.Build (F, Lengths_E);
   Endpoint_Weave_V16.Count (F, Endpoint_Count);
   G.Set_UL (Expected_G, GNATCOLL.GMP.Unsigned_Long (71));
   if Endpoint_Count /= Expected_G then
      raise Program_Error with "endpoint count did not match source-derived value 71";
   end if;

   -- First=10, Step=+1 gives old tickets [1,1,1], but the endpoint family
   -- has 71 members, so the active global-rank picker selects rank 10.
   G.Set_UL (Rank, GNATCOLL.GMP.Unsigned_Long (10));
   declare
      E : constant Endpoint_Weave_V16.Natural_Array :=
        Endpoint_Weave_V16.Unrank (F, Rank);
   begin
      Endpoint_Word := Word_Of (E);
      Endpoint_Weave_V16.Rank (F, E, Rank_Back);
      if Rank_Back /= Rank then
         raise Program_Error with "Endpoint Rank/Unrank inverse failed at rank 10";
      end if;
   end;

   Ada.Text_IO.Put_Line ("MONTH_WEAVING_CANONICAL_COUNT=6");
   Ada.Text_IO.Put_Line ("ENDPOINT_WEAVE_COUNT=71");
   Ada.Text_IO.Put_Line ("FAMILY_COUNT_DIFFERENCE=DEMONSTRATED");
   Ada.Text_IO.Put_Line ("ORIGINAL_TICKETS_FOR_SYNTHETIC_STREAM_FIRST10_STEP+1=1,1,1");
   Ada.Text_IO.Put_Line ("ORIGINAL_FROM_CHOICES:");
   Put_Word (Old_Word);
   Ada.Text_IO.Put_Line ("ENDPOINT_GLOBAL_RANK=10");
   Ada.Text_IO.Put_Line ("ENDPOINT_UNRANK_RANK10:");
   Put_Word (Endpoint_Word);
   if Endpoint_Word /= Old_Word then
      Ada.Text_IO.Put_Line ("STREAM_MAPPING_DIFFERENCE=DEMONSTRATED");
   else
      Ada.Text_IO.Put_Line ("STREAM_MAPPING_DIFFERENCE=NOT_DEMONSTRATED");
   end if;
   Ada.Text_IO.Put_Line ("COMPONENT_PROBE_COMPLETED=YES");
   Ada.Text_IO.Put_Line ("ACTUAL_CALENDAR_F_CALLS=0");
end Endpoint_Weave_Component_Probe;

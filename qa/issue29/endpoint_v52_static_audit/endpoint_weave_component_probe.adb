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
   type Word_Table is array (Positive range 1 .. 6) of Word;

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

   function Match_Count (T : Word_Table; W : Word) return Natural is
      N : Natural := 0;
   begin
      for X of T loop
         if X = W then N := N + 1; end if;
      end loop;
      return N;
   end Match_Count;

   Lengths_M : constant Month_Weaving.Natural_Array (1 .. 3) := (3, 3, 3);
   Lengths_E : constant Endpoint_Weave_V16.Natural_Array (1 .. 3) := (3, 3, 3);
   Picks : Month_Weaving.Natural_Array (1 .. 3);
   Old_Set, New_Set : Word_Table;
   F : Endpoint_Weave_V16.Family;
   Endpoint_Count, Expected_G, Rank, Rank_Back : G.Big_Integer;
   Order_Matches : Natural := 0;
begin
   Endpoint_Weave_V16.Check_Arithmetic_Guard;

   if Month_Weaving.Canonical_Weave_Count (Lengths_M) /= BI.To_Big_Integer (6) then
      raise Program_Error with "canonical two-rail count is not six";
   end if;

   Endpoint_Weave_V16.Build (F, Lengths_E);
   Endpoint_Weave_V16.Count (F, Endpoint_Count);
   G.Set_UL (Expected_G, GNATCOLL.GMP.Unsigned_Long (6));
   if Endpoint_Count /= Expected_G then
      raise Program_Error with "endpoint family count differs from six";
   end if;

   -- Enumerate every original ticket tuple: 3 * 2 * 1 = 6.
   declare
      Index : Positive := 1;
   begin
      for T1 in 1 .. 3 loop
         for T2 in 1 .. 2 loop
            Picks := (T1, T2, 1);
            Old_Set (Index) := Word_Of
              (Month_Weaving.From_Choices (Lengths_M, Picks));
            Index := Index + 1;
         end loop;
      end loop;
   end;

   -- Enumerate all six endpoint ranks and verify Rank(Unrank(r)) = r.
   for I in 1 .. 6 loop
      G.Set_UL (Rank, GNATCOLL.GMP.Unsigned_Long (I));
      declare
         E : constant Endpoint_Weave_V16.Natural_Array :=
           Endpoint_Weave_V16.Unrank (F, Rank);
         M : constant Month_Weaving.Natural_Array :=
           Month_Weaving.Unrank_Canonical_Weave
             (Lengths_M, BI.To_Big_Integer (I));
      begin
         New_Set (I) := Word_Of (E);
         if Word_Of (M) = New_Set (I) then
            Order_Matches := Order_Matches + 1;
         end if;
         Endpoint_Weave_V16.Rank (F, E, Rank_Back);
         if Rank_Back /= Rank then
            raise Program_Error with "Endpoint Rank/Unrank inverse failed";
         end if;
      end;
   end loop;

   -- Both implementations should enumerate the same six canonical weaves.
   for I in 1 .. 6 loop
      if Match_Count (New_Set, Old_Set (I)) /= 1 then
         raise Program_Error with "endpoint set differs from original ticket family";
      end if;
      if Match_Count (Old_Set, New_Set (I)) /= 1 then
         raise Program_Error with "original ticket set differs from endpoint family";
      end if;
   end loop;

   Ada.Text_IO.Put_Line ("CANONICAL_COUNT=6");
   Ada.Text_IO.Put_Line ("ENDPOINT_COUNT=6");
   Ada.Text_IO.Put_Line ("SET_EQUIVALENCE=PASS");
   Ada.Text_IO.Put_Line
     ("ENDPOINT_RANK_ORDER_MATCHES_MONTH_WEAVING_UNRANK=" &
      Natural'Image (Order_Matches) & "/6");

   Ada.Text_IO.Put_Line ("ORIGINAL_TICKETS_FOR_SYNTHETIC_STREAM_FIRST10_STEP+1=1,1,1");
   Ada.Text_IO.Put_Line ("ORIGINAL_FROM_CHOICES:");
   Put_Word (Old_Set (1));
   G.Set_UL (Rank, GNATCOLL.GMP.Unsigned_Long (4));
   declare
      E4 : constant Endpoint_Weave_V16.Natural_Array :=
        Endpoint_Weave_V16.Unrank (F, Rank);
   begin
      Ada.Text_IO.Put_Line ("ENDPOINT_GLOBAL_RANK=4");
      Ada.Text_IO.Put_Line ("ENDPOINT_UNRANK_RANK4:");
      Put_Word (Word_Of (E4));
      if Word_Of (E4) = Old_Set (1) then
         Ada.Text_IO.Put_Line ("STREAM_MAPPING_DIFFERENCE=NOT_DEMONSTRATED");
      else
         Ada.Text_IO.Put_Line ("STREAM_MAPPING_DIFFERENCE=DEMONSTRATED");
      end if;
   end;
   Ada.Text_IO.Put_Line ("ACTUAL_CALENDAR_F_CALLS=0");
end Endpoint_Weave_Component_Probe;

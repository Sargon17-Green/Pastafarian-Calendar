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
   type Small_Array is array (Positive range 1 .. 3) of Natural;
   type Code_Array is array (Positive range 1 .. 71) of Natural;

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

   function Endpoint_Of
     (A : Month_Weaving.Natural_Array)
      return Endpoint_Weave_V16.Natural_Array
   is
      E : Endpoint_Weave_V16.Natural_Array (1 .. 9);
   begin
      if A'Length /= E'Length then
         raise Program_Error with "canonical word length";
      end if;
      for I in E'Range loop
         E (I) := A (A'First + I - 1);
      end loop;
      return E;
   end Endpoint_Of;

   function Encode (W : Word) return Natural is
      Result : Natural := 0;
   begin
      for I in W'Range loop
         Result := Result * 4 + W (I);
      end loop;
      return Result;
   end Encode;

   procedure Validate_Endpoint_Word (W : Word) is
      Counts : Small_Array := (others => 0);
      Firsts : Small_Array := (others => 0);
      Lasts  : Small_Array := (others => 0);
   begin
      for I in W'Range loop
         if W (I) not in 1 .. 3 then
            raise Program_Error with "endpoint word has an unknown month";
         end if;
         Counts (W (I)) := Counts (W (I)) + 1;
         if Firsts (W (I)) = 0 then
            Firsts (W (I)) := I;
         end if;
         Lasts (W (I)) := I;
      end loop;
      for J in 1 .. 3 loop
         if Counts (J) /= 3 then
            raise Program_Error with "endpoint word multiplicity mismatch";
         end if;
      end loop;
      if not (Firsts (1) < Firsts (2) and then Firsts (2) < Firsts (3)) then
         raise Program_Error with "endpoint opening order mismatch";
      end if;
      if not (Lasts (1) < Lasts (2) and then Lasts (2) < Lasts (3)) then
         raise Program_Error with "endpoint closing order mismatch";
      end if;
   end Validate_Endpoint_Word;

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
   Seen : Code_Array := (others => 0);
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

   -- Exhaust every endpoint rank; prove uniqueness, legality and inverse ranking.
   for K in 1 .. 71 loop
      G.Set_UL (Rank, GNATCOLL.GMP.Unsigned_Long (K));
      declare
         E : constant Endpoint_Weave_V16.Natural_Array :=
           Endpoint_Weave_V16.Unrank (F, Rank);
         W : constant Word := Word_Of (E);
         Code : constant Natural := Encode (W);
      begin
         Validate_Endpoint_Word (W);
         for Previous in 1 .. K - 1 loop
            if Seen (Previous) = Code then
               raise Program_Error with "duplicate endpoint word";
            end if;
         end loop;
         Seen (K) := Code;
         Endpoint_Weave_V16.Rank (F, E, Rank_Back);
         if Rank_Back /= Rank then
            raise Program_Error with "endpoint Rank/Unrank inverse failed";
         end if;
         Ada.Text_IO.Put ("ENDPOINT_WORD=");
         Put_Word (W);
      end;
   end loop;

   -- Enumerate all six legacy canonical words and prove they are in D's family.
   for K in 1 .. 6 loop
      declare
         Canonical_Rank : constant BI.Big_Integer := BI.To_Big_Integer (K);
         Canonical : constant Month_Weaving.Natural_Array :=
           Month_Weaving.Unrank_Canonical_Weave (Lengths_M, Canonical_Rank);
         Canonical_Word : constant Word := Word_Of (Canonical);
         E : constant Endpoint_Weave_V16.Natural_Array := Endpoint_Of (Canonical);
         Endpoint_Rank : G.Big_Integer;
         Round_Trip : Endpoint_Weave_V16.Natural_Array (1 .. 9);
      begin
         Endpoint_Weave_V16.Rank (F, E, Endpoint_Rank);
         Round_Trip := Endpoint_Weave_V16.Unrank (F, Endpoint_Rank);
         if Word_Of (Round_Trip) /= Canonical_Word then
            raise Program_Error with "canonical word absent from endpoint family";
         end if;
         Ada.Text_IO.Put ("CANONICAL_WORD=");
         Put_Word (Canonical_Word);
      end;
   end loop;

   -- First=10, Step=+1 gives old tickets [1,1,1] and endpoint global rank 10.
   G.Set_UL (Rank, GNATCOLL.GMP.Unsigned_Long (10));
   declare
      E : constant Endpoint_Weave_V16.Natural_Array :=
        Endpoint_Weave_V16.Unrank (F, Rank);
   begin
      Endpoint_Word := Word_Of (E);
      Endpoint_Weave_V16.Rank (F, E, Rank_Back);
      if Rank_Back /= Rank then
         raise Program_Error with "rank-10 endpoint inverse failed";
      end if;
   end;

   Ada.Text_IO.Put_Line ("MONTH_WEAVING_CANONICAL_COUNT=6");
   Ada.Text_IO.Put_Line ("ENDPOINT_WEAVE_COUNT=71");
   Ada.Text_IO.Put_Line ("ENDPOINT_UNIQUE_WORDS=71");
   Ada.Text_IO.Put_Line ("ENDPOINT_RANK_UNRANK_ALL=71");
   Ada.Text_IO.Put_Line ("ENDPOINT_MULTIPLICITY_AND_ORDER_ALL=71");
   Ada.Text_IO.Put_Line ("CANONICAL_WORDS_ACCEPTED_BY_ENDPOINT=6");
   Ada.Text_IO.Put_Line ("ORIGINAL_TICKETS_FOR_SYNTHETIC_STREAM_FIRST10_STEP+1=1,1,1");
   Ada.Text_IO.Put ("ORIGINAL_FROM_CHOICES=");
   Put_Word (Old_Word);
   Ada.Text_IO.Put_Line ("ENDPOINT_GLOBAL_RANK=10");
   Ada.Text_IO.Put ("ENDPOINT_UNRANK_RANK10=");
   Put_Word (Endpoint_Word);
   if Endpoint_Word /= Old_Word then
      Ada.Text_IO.Put_Line ("STREAM_MAPPING_DIFFERENCE=DEMONSTRATED");
   else
      Ada.Text_IO.Put_Line ("STREAM_MAPPING_DIFFERENCE=NOT_DEMONSTRATED");
   end if;
   Ada.Text_IO.Put_Line ("COMPONENT_PROBE_COMPLETED=YES");
   Ada.Text_IO.Put_Line ("ACTUAL_CALENDAR_F_CALLS=0");
end Endpoint_Weave_Component_Probe;

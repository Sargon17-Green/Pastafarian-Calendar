with Ada.Text_IO;
with Ada.Numerics.Big_Numbers.Big_Integers;
with GNATCOLL.GMP;
with Canonical_Full_Weave_GMP_V164;
with Endpoint_Weave_V16;
with Month_Weaving;

procedure Endpoint_Weave_Component_Probe is
   package BI renames Ada.Numerics.Big_Numbers.Big_Integers;
   package H renames Canonical_Full_Weave_GMP_V164;
   package D renames Endpoint_Weave_V16;
   package G renames D.G;
   use type BI.Big_Integer;
   use type G.Big_Integer;

   type Word is array (Positive range 1 .. 9) of Natural;
   type Small_Array is array (Positive range 1 .. 3) of Natural;
   type Code_Array is array (Positive range 1 .. 71) of Natural;

   function Word_Of (A : H.Natural_Array) return Word is
      W : Word := (others => 0);
   begin
      if A'Length /= W'Length then
         raise Program_Error with "canonical H word length";
      end if;
      for I in W'Range loop
         W (I) := A (A'First + I - 1);
      end loop;
      return W;
   end Word_Of;

   function Word_Of (A : D.Natural_Array) return Word is
      W : Word := (others => 0);
   begin
      if A'Length /= W'Length then
         raise Program_Error with "endpoint D word length";
      end if;
      for I in W'Range loop
         W (I) := A (A'First + I - 1);
      end loop;
      return W;
   end Word_Of;

   function Word_Of (A : Month_Weaving.Natural_Array) return Word is
      W : Word := (others => 0);
   begin
      if A'Length /= W'Length then
         raise Program_Error with "two-rail helper word length";
      end if;
      for I in W'Range loop
         W (I) := A (A'First + I - 1);
      end loop;
      return W;
   end Word_Of;

   function Endpoint_Of
     (A : Month_Weaving.Natural_Array) return D.Natural_Array
   is
      E : D.Natural_Array (1 .. 9);
   begin
      if A'Length /= E'Length then
         raise Program_Error with "two-rail helper word length";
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
            raise Program_Error with "word has an unknown month";
         end if;
         Counts (W (I)) := Counts (W (I)) + 1;
         if Firsts (W (I)) = 0 then
            Firsts (W (I)) := I;
         end if;
         Lasts (W (I)) := I;
      end loop;
      for J in 1 .. 3 loop
         if Counts (J) /= 3 then
            raise Program_Error with "word multiplicity mismatch";
         end if;
      end loop;
      if not (Firsts (1) < Firsts (2) and then Firsts (2) < Firsts (3)) then
         raise Program_Error with "opening order mismatch";
      end if;
      if not (Lasts (1) < Lasts (2) and then Lasts (2) < Lasts (3)) then
         raise Program_Error with "closing order mismatch";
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

   Lengths_H : constant H.Natural_Array (1 .. 3) := (3, 3, 3);
   Lengths_D : constant D.Natural_Array (1 .. 3) := (3, 3, 3);
   Lengths_M : constant Month_Weaving.Natural_Array (1 .. 3) := (3, 3, 3);
   Picks : constant Month_Weaving.Natural_Array (1 .. 3) := (1, 1, 1);
   Old_Word : constant Word :=
     Word_Of (Month_Weaving.From_Choices (Lengths_M, Picks));
   H_F : H.Family (3);
   D_F : D.Family;
   H_Count, D_Count, Expected_G, Rank, Rank_Back : G.Big_Integer;
   H_Codes, D_Codes : Code_Array := (others => 0);
begin
   D.Check_Arithmetic_Guard;
   H.Build (H_F, Lengths_H);
   D.Build (D_F, Lengths_D);
   H.Count (H_F, H_Count);
   D.Count (D_F, D_Count);
   G.Set_UL (Expected_G, GNATCOLL.GMP.Unsigned_Long (71));
   if H_Count /= Expected_G then
      raise Program_Error with "canonical H count did not equal 71";
   end if;
   if D_Count /= Expected_G then
      raise Program_Error with "endpoint D count did not equal 71";
   end if;

   -- Compare every one-based lexicographic rank, not only family cardinality.
   for K in 1 .. 71 loop
      G.Set_UL (Rank, GNATCOLL.GMP.Unsigned_Long (K));
      declare
         H_Array : constant H.Natural_Array := H.Unrank (H_F, Rank);
         D_Array : constant D.Natural_Array := D.Unrank (D_F, Rank);
         H_Word : constant Word := Word_Of (H_Array);
         D_Word : constant Word := Word_Of (D_Array);
         H_Code : constant Natural := Encode (H_Word);
         D_Code : constant Natural := Encode (D_Word);
      begin
         Validate_Endpoint_Word (H_Word);
         Validate_Endpoint_Word (D_Word);
         if H_Word /= D_Word then
            raise Program_Error with "H/D lexicographic rank mismatch";
         end if;
         for Previous in 1 .. K - 1 loop
            if H_Codes (Previous) = H_Code or else D_Codes (Previous) = D_Code then
               raise Program_Error with "duplicate H or D word";
            end if;
         end loop;
         H_Codes (K) := H_Code;
         D_Codes (K) := D_Code;
         D.Rank (D_F, D_Array, Rank_Back);
         if Rank_Back /= Rank then
            raise Program_Error with "D Rank/Unrank inverse failed";
         end if;
         Ada.Text_IO.Put ("H_WORD=");
         Put_Word (H_Word);
         Ada.Text_IO.Put ("D_WORD=");
         Put_Word (D_Word);
      end;
   end loop;

   -- The old two-rail helper is a strict subset, not the normative H family.
   for K in 1 .. 6 loop
      declare
         Two_Rail_Rank : constant BI.Big_Integer := BI.To_Big_Integer (K);
         Two_Rail_Array : constant Month_Weaving.Natural_Array :=
           Month_Weaving.Unrank_Canonical_Weave (Lengths_M, Two_Rail_Rank);
         Two_Rail_Word : constant Word := Word_Of (Two_Rail_Array);
         Code : constant Natural := Encode (Two_Rail_Word);
         In_H : Boolean := False;
         In_D : Boolean := False;
         D_Array : constant D.Natural_Array := Endpoint_Of (Two_Rail_Array);
      begin
         for J in 1 .. 71 loop
            In_H := In_H or else H_Codes (J) = Code;
            In_D := In_D or else D_Codes (J) = Code;
         end loop;
         if not In_H or else not In_D then
            raise Program_Error with "two-rail word not contained in H and D";
         end if;
         D.Rank (D_F, D_Array, Rank_Back);
         Ada.Text_IO.Put ("TWO_RAIL_WORD=");
         Put_Word (Two_Rail_Word);
      end;
   end loop;

   G.Set_UL (Rank, GNATCOLL.GMP.Unsigned_Long (10));
   declare
      H_Rank10 : constant Word := Word_Of (H.Unrank (H_F, Rank));
      D_Rank10 : constant Word := Word_Of (D.Unrank (D_F, Rank));
   begin
      if H_Rank10 /= D_Rank10 then
         raise Program_Error with "rank-10 H/D mismatch";
      end if;
      Ada.Text_IO.Put ("H_RANK10=");
      Put_Word (H_Rank10);
      Ada.Text_IO.Put ("D_RANK10=");
      Put_Word (D_Rank10);
   end;

   Ada.Text_IO.Put_Line ("FULL_CANONICAL_H_COUNT=71");
   Ada.Text_IO.Put_Line ("ENDPOINT_D_COUNT=71");
   Ada.Text_IO.Put_Line ("H_UNIQUE_WORDS=71");
   Ada.Text_IO.Put_Line ("D_UNIQUE_WORDS=71");
   Ada.Text_IO.Put_Line ("H_D_EXACT_RANKWISE_EQUALITY=71/71");
   Ada.Text_IO.Put_Line ("D_RANK_UNRANK_ALL=71");
   Ada.Text_IO.Put_Line ("H_D_MULTIPLICITY_AND_ORDER_ALL=71");
   Ada.Text_IO.Put_Line ("TWO_RAIL_HELPER_COUNT=6");
   Ada.Text_IO.Put_Line ("TWO_RAIL_HELPER_SUBSET_OF_H_AND_D=6/6");
   Ada.Text_IO.Put ("OLD_FROM_CHOICES=");
   Put_Word (Old_Word);
   Ada.Text_IO.Put_Line ("COMPONENT_PROBE_COMPLETED=YES");
   Ada.Text_IO.Put_Line ("ACTUAL_CALENDAR_F_CALLS=0");
end Endpoint_Weave_Component_Probe;

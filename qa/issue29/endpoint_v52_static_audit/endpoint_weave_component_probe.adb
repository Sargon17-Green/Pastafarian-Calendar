with Ada.Text_IO;
with Ada.Numerics.Big_Numbers.Big_Integers;
with GNATCOLL.GMP;
with Canonical_Wide_Rank_GMP_V164;
with Canonical_Full_Weave_GMP_V164;
with Endpoint_Integration_V27;
with Endpoint_Weave_V16;
with Month_Weaving;

procedure Endpoint_Weave_Component_Probe is
   package BI renames Ada.Numerics.Big_Numbers.Big_Integers;
   package H renames Canonical_Full_Weave_GMP_V164;
   package D renames Endpoint_Weave_V16;
   package G renames D.G;
   use type G.Big_Integer;
   use type BI.Big_Integer;

   M_127 : constant BI.Big_Integer :=
     (BI.To_Big_Integer (2) ** 127) - BI.To_Big_Integer (1);

   type Word is array (Positive range <>) of Natural;
   type Small_Array is array (Positive range 1 .. 3) of Natural;
   type Code_Array is array (Positive range <>) of Natural;
   type Count_Cube is array (2 .. 4, 2 .. 4, 2 .. 4) of Natural;
   type Two_Month_Count_Matrix is array (2 .. 4, 2 .. 4) of Natural;
   type Wide_Month_Array is array (Positive range 1 .. 47) of Natural;

   Expected_Full_Counts : constant Count_Cube :=
     (2 => (2 => (5, 9, 14), 3 => (11, 26, 50), 4 => (19, 55, 125)),
      3 => (2 => (9, 19, 34), 3 => (26, 71, 155), 4 => (55, 181, 461)),
      4 => (2 => (14, 34, 69), 3 => (50, 155, 379), 4 => (125, 461, 1301)));

   function Word_Of (A : H.Natural_Array) return Word is
      W : Word (1 .. A'Length);
   begin
      for I in W'Range loop
         W (I) := A (A'First + I - 1);
      end loop;
      return W;
   end Word_Of;

   function Word_Of (A : D.Natural_Array) return Word is
      W : Word (1 .. A'Length);
   begin
      for I in W'Range loop
         W (I) := A (A'First + I - 1);
      end loop;
      return W;
   end Word_Of;

   function Word_Of (A : Month_Weaving.Natural_Array) return Word is
      W : Word (1 .. A'Length);
   begin
      for I in W'Range loop
         W (I) := A (A'First + I - 1);
      end loop;
      return W;
   end Word_Of;

   function Endpoint_Of
     (A : Month_Weaving.Natural_Array) return D.Natural_Array
   is
      E : D.Natural_Array (1 .. A'Length);
   begin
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

   procedure Validate_Word (W : Word; A, B, C : Natural) is
      Lengths : constant Small_Array := (A, B, C);
      Counts  : Small_Array := (others => 0);
      Firsts  : Small_Array := (others => 0);
      Lasts   : Small_Array := (others => 0);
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
         if Counts (J) /= Lengths (J) then
            raise Program_Error with "word multiplicity mismatch";
         end if;
      end loop;
      if not (Firsts (1) < Firsts (2) and then Firsts (2) < Firsts (3)) then
         raise Program_Error with "opening order mismatch";
      end if;
      if not (Lasts (1) < Lasts (2) and then Lasts (2) < Lasts (3)) then
         raise Program_Error with "closing order mismatch";
      end if;
   end Validate_Word;

   function Factorial (N : Natural) return Natural is
      Result : Natural := 1;
   begin
      for J in 2 .. N loop
         Result := Result * J;
      end loop;
      return Result;
   end Factorial;

   function Two_Rail_Count (A, B, C : Natural) return Natural is
      Interior : constant Natural := A + B + C - 6;
      Denominator : constant Natural :=
        Factorial (A - 2) * Factorial (B - 2) * Factorial (C - 2);
      Numerator : constant Natural := Factorial (Interior);
   begin
      if Numerator mod Denominator /= 0 then
         raise Program_Error with "two-rail multinomial division is not exact";
      end if;
      return Numerator / Denominator;
   end Two_Rail_Count;

   procedure Put_Word (W : Word) is
   begin
      for I in W'Range loop
         if I > W'First then Ada.Text_IO.Put (","); end if;
         Ada.Text_IO.Put (Natural'Image (W (I)));
      end loop;
      Ada.Text_IO.New_Line;
   end Put_Word;

   Integration_Cases : Natural := 0;
   Wide_Integration_Cases : Natural := 0;
   Varying_Integration_Cases : Natural := 0;
   Single_Month_Cases : Natural := 0;
   Two_Month_Word_Cases : Natural := 0;
   Fault_Injection_Cases : Natural := 0;
   Fault_Rebuild_Cases : Natural := 0;
   Fault_Rank_Cases : Natural := 0;

   procedure Check_Integration
     (H_F : H.Family; D_F : D.Family; H_Count : G.Big_Integer;
      First : BI.Big_Integer; Step : Integer; Label : String)
   is
      Number_Of_Weaves, Global_Rank, Expected_Rank : G.Big_Integer;
      D_Result : constant D.Natural_Array :=
        Endpoint_Integration_V27.Finish
          (D_F, First, Step, Number_Of_Weaves, Global_Rank);
   begin
      if Number_Of_Weaves /= H_Count then
         raise Program_Error with "D integration count differs from canonical H";
      end if;
      Canonical_Wide_Rank_GMP_V164.Choose_Rank
        (First, Step, H_Count, Expected_Rank);
      if Global_Rank /= Expected_Rank then
         raise Program_Error with "D integration global rank differs from canonical picker";
      end if;
      declare
         H_Result : constant H.Natural_Array := H.Unrank (H_F, Expected_Rank);
      begin
         if Word_Of (D_Result) /= Word_Of (H_Result) then
            raise Program_Error with "D integration result differs from canonical H";
         end if;
      end;
      Integration_Cases := Integration_Cases + 1;
      Ada.Text_IO.Put ("INTEGRATION_WORD=");
      Ada.Text_IO.Put (Label);
      Ada.Text_IO.Put (",");
      Ada.Text_IO.Put (Integer'Image (Step));
      Ada.Text_IO.Put ("=");
      Put_Word (Word_Of (D_Result));
   end Check_Integration;

   procedure Validate_Two_Month_Word
     (W : Word; First_Length, Second_Length : Natural)
   is
      Counts : Small_Array := (others => 0);
      Firsts : Small_Array := (others => 0);
      Lasts  : Small_Array := (others => 0);
   begin
      if W'Length /= First_Length + Second_Length then
         raise Program_Error with "two-month word length mismatch";
      end if;
      for I in W'Range loop
         if W (I) not in 1 .. 2 then
            raise Program_Error with "two-month word has an unknown month";
         end if;
         Counts (W (I)) := Counts (W (I)) + 1;
         if Firsts (W (I)) = 0 then
            Firsts (W (I)) := I;
         end if;
         Lasts (W (I)) := I;
      end loop;
      if Counts (1) /= First_Length or else Counts (2) /= Second_Length then
         raise Program_Error with "two-month multiplicity mismatch";
      end if;
      if Firsts (1) >= Firsts (2) or else Lasts (1) >= Lasts (2) then
         raise Program_Error with "two-month opening or closing order mismatch";
      end if;
   end Validate_Two_Month_Word;

   procedure Validate_Wide_Word (W : Word) is
      Counts : Wide_Month_Array := (others => 0);
      Firsts : Wide_Month_Array := (others => 0);
      Lasts  : Wide_Month_Array := (others => 0);
   begin
      if W'Length /= 141 then
         raise Program_Error with "47-month word length mismatch";
      end if;
      for I in W'Range loop
         if W (I) not in 1 .. 47 then
            raise Program_Error with "47-month word has an unknown month";
         end if;
         Counts (W (I)) := Counts (W (I)) + 1;
         if Firsts (W (I)) = 0 then
            Firsts (W (I)) := I;
         end if;
         Lasts (W (I)) := I;
      end loop;
      for J in 1 .. 47 loop
         if Counts (J) /= 3 then
            raise Program_Error with "47-month multiplicity mismatch";
         end if;
         if J > 1 and then
           (Firsts (J - 1) >= Firsts (J) or else Lasts (J - 1) >= Lasts (J))
         then
            raise Program_Error with "47-month opening or closing order mismatch";
         end if;
      end loop;
   end Validate_Wide_Word;

   procedure Validate_Varying_Word
     (W : Word; Lengths : D.Natural_Array)
   is
      Counts : Wide_Month_Array := (others => 0);
      Firsts : Wide_Month_Array := (others => 0);
      Lasts  : Wide_Month_Array := (others => 0);
      Expected_Total : Natural := 0;
   begin
      if Lengths'Length /= 47 then
         raise Program_Error with "varying profile month count mismatch";
      end if;
      for J in 1 .. 47 loop
         Expected_Total := Expected_Total + Lengths (Lengths'First + J - 1);
      end loop;
      if W'Length /= Expected_Total then
         raise Program_Error with "varying profile word length mismatch";
      end if;
      for I in W'Range loop
         if W (I) not in 1 .. 47 then
            raise Program_Error with "varying profile has an unknown month";
         end if;
         Counts (W (I)) := Counts (W (I)) + 1;
         if Firsts (W (I)) = 0 then
            Firsts (W (I)) := I;
         end if;
         Lasts (W (I)) := I;
      end loop;
      for J in 1 .. 47 loop
         if Counts (J) /= Lengths (Lengths'First + J - 1) then
            raise Program_Error with "varying profile multiplicity mismatch";
         end if;
         if J > 1 and then
           (Firsts (J - 1) >= Firsts (J) or else Lasts (J - 1) >= Lasts (J))
         then
            raise Program_Error with "varying profile opening or closing order mismatch";
         end if;
      end loop;
   end Validate_Varying_Word;

   procedure Check_Wide_Integration
     (H_F : H.Family; D_F : D.Family; H_Count : G.Big_Integer;
      First : BI.Big_Integer; Step : Integer; Label : String;
      Expected_Rank_Text : String)
   is
      Expected_Rank : constant G.Big_Integer := G.Make (Expected_Rank_Text);
      Number_Of_Weaves, Global_Rank, Rank_Back : G.Big_Integer;
      D_Result : constant D.Natural_Array :=
        Endpoint_Integration_V27.Finish
          (D_F, First, Step, Number_Of_Weaves, Global_Rank);
   begin
      if Number_Of_Weaves /= H_Count then
         raise Program_Error with "wide D integration count differs from H";
      end if;
      if Global_Rank /= Expected_Rank then
         raise Program_Error with "wide D integration rank differs from independent oracle";
      end if;
      declare
         H_Result : constant H.Natural_Array := H.Unrank (H_F, Expected_Rank);
      begin
         if Word_Of (D_Result) /= Word_Of (H_Result) then
            raise Program_Error with "wide D integration result differs from H";
         end if;
      end;
      D.Rank (D_F, D_Result, Rank_Back);
      if Rank_Back /= Expected_Rank then
         raise Program_Error with "wide D Rank/Unrank inverse failed";
      end if;
      Validate_Wide_Word (Word_Of (D_Result));
      Wide_Integration_Cases := Wide_Integration_Cases + 1;
      Ada.Text_IO.Put ("WIDE_RANK_CASE=");
      Ada.Text_IO.Put (Label);
      Ada.Text_IO.Put (",");
      Ada.Text_IO.Put (Integer'Image (Step));
      Ada.Text_IO.Put ("=");
      Ada.Text_IO.Put_Line (Expected_Rank_Text);
      Ada.Text_IO.Put ("WIDE_INTEGRATION_WORD=");
      Ada.Text_IO.Put (Label);
      Ada.Text_IO.Put (",");
      Ada.Text_IO.Put (Integer'Image (Step));
      Ada.Text_IO.Put ("=");
      Put_Word (Word_Of (D_Result));
   end Check_Wide_Integration;

   procedure Check_Varying_Integration
     (H_F : H.Family; D_F : D.Family; H_Count : G.Big_Integer;
      Lengths : D.Natural_Array; First : BI.Big_Integer; Step : Integer;
      Profile, Label, Expected_Rank_Text : String)
   is
      Expected_Rank : constant G.Big_Integer := G.Make (Expected_Rank_Text);
      Number_Of_Weaves, Global_Rank, Rank_Back : G.Big_Integer;
      D_Result : constant D.Natural_Array :=
        Endpoint_Integration_V27.Finish
          (D_F, First, Step, Number_Of_Weaves, Global_Rank);
   begin
      if Number_Of_Weaves /= H_Count then
         raise Program_Error with "varying D integration count differs from H";
      end if;
      if Global_Rank /= Expected_Rank then
         raise Program_Error with "varying D integration rank differs from independent oracle";
      end if;
      declare
         H_Result : constant H.Natural_Array := H.Unrank (H_F, Expected_Rank);
      begin
         if Word_Of (D_Result) /= Word_Of (H_Result) then
            raise Program_Error with "varying D integration result differs from H";
         end if;
      end;
      D.Rank (D_F, D_Result, Rank_Back);
      if Rank_Back /= Expected_Rank then
         raise Program_Error with "varying D Rank/Unrank inverse failed";
      end if;
      Validate_Varying_Word (Word_Of (D_Result), Lengths);
      Varying_Integration_Cases := Varying_Integration_Cases + 1;
      Ada.Text_IO.Put ("VARYING_RANK_CASE=");
      Ada.Text_IO.Put (Profile);
      Ada.Text_IO.Put (",");
      Ada.Text_IO.Put (Label);
      Ada.Text_IO.Put (",");
      Ada.Text_IO.Put (Integer'Image (Step));
      Ada.Text_IO.Put ("=");
      Ada.Text_IO.Put_Line (Expected_Rank_Text);
      Ada.Text_IO.Put ("VARYING_INTEGRATION_WORD=");
      Ada.Text_IO.Put (Profile);
      Ada.Text_IO.Put (",");
      Ada.Text_IO.Put (Label);
      Ada.Text_IO.Put (",");
      Ada.Text_IO.Put (Integer'Image (Step));
      Ada.Text_IO.Put ("=");
      Put_Word (Word_Of (D_Result));
   end Check_Varying_Integration;

   Total_Full_Words : Natural := 0;
   Total_Two_Rail_Words : Natural := 0;
begin
   D.Check_Arithmetic_Guard;

   -- All 27 ordered three-month geometries with each length in 2..4.
   for A in 2 .. 4 loop
      for B in 2 .. 4 loop
         for C in 2 .. 4 loop
            declare
               H_Lengths : constant H.Natural_Array (1 .. 3) := (A, B, C);
               D_Lengths : constant D.Natural_Array (1 .. 3) := (A, B, C);
               M_Lengths : constant Month_Weaving.Natural_Array (1 .. 3) := (A, B, C);
               Expected : constant Natural := Expected_Full_Counts (A, B, C);
               Two_Rail_Total : constant Natural := Two_Rail_Count (A, B, C);
               H_F : H.Family (3);
               D_F : D.Family;
               H_Codes : Code_Array (1 .. Expected) := (others => 0);
               D_Codes : Code_Array (1 .. Expected) := (others => 0);
               H_Count, D_Count, Expected_G, Rank, Rank_Back : G.Big_Integer;
            begin
               Ada.Text_IO.Put ("GEOMETRY=");
               Ada.Text_IO.Put (Natural'Image (A));
               Ada.Text_IO.Put (",");
               Ada.Text_IO.Put (Natural'Image (B));
               Ada.Text_IO.Put (",");
               Ada.Text_IO.Put (Natural'Image (C));
               Ada.Text_IO.New_Line;

               H.Build (H_F, H_Lengths);
               D.Build (D_F, D_Lengths);
               H.Count (H_F, H_Count);
               D.Count (D_F, D_Count);
               G.Set_UL (Expected_G, GNATCOLL.GMP.Unsigned_Long (Expected));
               if H_Count /= Expected_G then
                  raise Program_Error with "canonical H count differs from independent count table";
               end if;
               if D_Count /= Expected_G then
                  raise Program_Error with "endpoint D count differs from independent count table";
               end if;

               -- Compare every H/D rank and prove D Rank/Unrank inversion.
               for K in 1 .. Expected loop
                  G.Set_UL (Rank, GNATCOLL.GMP.Unsigned_Long (K));
                  declare
                     H_Array : constant H.Natural_Array := H.Unrank (H_F, Rank);
                     D_Array : constant D.Natural_Array := D.Unrank (D_F, Rank);
                     H_Word : constant Word := Word_Of (H_Array);
                     D_Word : constant Word := Word_Of (D_Array);
                     H_Code : constant Natural := Encode (H_Word);
                     D_Code : constant Natural := Encode (D_Word);
                  begin
                     Validate_Word (H_Word, A, B, C);
                     Validate_Word (D_Word, A, B, C);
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

               -- Confirm the fixed two-rail family is contained in both full families.
               for K in 1 .. Two_Rail_Total loop
                  declare
                     Two_Rail_Rank : constant BI.Big_Integer := BI.To_Big_Integer (K);
                     M_Array : constant Month_Weaving.Natural_Array :=
                       Month_Weaving.Unrank_Canonical_Weave (M_Lengths, Two_Rail_Rank);
                     M_Word : constant Word := Word_Of (M_Array);
                     Code : constant Natural := Encode (M_Word);
                     In_H : Boolean := False;
                     In_D : Boolean := False;
                     D_Array : constant D.Natural_Array := Endpoint_Of (M_Array);
                  begin
                     for J in 1 .. Expected loop
                        In_H := In_H or else H_Codes (J) = Code;
                        In_D := In_D or else D_Codes (J) = Code;
                     end loop;
                     if not In_H or else not In_D then
                        raise Program_Error with "two-rail word absent from H or D";
                     end if;
                     D.Rank (D_F, D_Array, Rank_Back);
                     Ada.Text_IO.Put ("TWO_RAIL_WORD=");
                     Put_Word (M_Word);
                  end;
               end loop;

               Check_Integration
                 (H_F, D_F, H_Count, BI.To_Big_Integer (1), 1, "ONE");
               Check_Integration
                 (H_F, D_F, H_Count, BI.To_Big_Integer (1), -1, "ONE");
               Check_Integration
                 (H_F, D_F, H_Count, BI.To_Big_Integer (2), 1, "TWO");
               Check_Integration
                 (H_F, D_F, H_Count, BI.To_Big_Integer (2), -1, "TWO");
               Check_Integration
                 (H_F, D_F, H_Count, BI.To_Big_Integer (10), 1, "TEN");
               Check_Integration
                 (H_F, D_F, H_Count, BI.To_Big_Integer (10), -1, "TEN");
               Check_Integration
                 (H_F, D_F, H_Count, M_127 - BI.To_Big_Integer (1), 1, "M_MINUS_ONE");
               Check_Integration
                 (H_F, D_F, H_Count, M_127 - BI.To_Big_Integer (1), -1, "M_MINUS_ONE");
               Check_Integration
                 (H_F, D_F, H_Count, M_127, 1, "M");
               Check_Integration
                 (H_F, D_F, H_Count, M_127, -1, "M");

               if A = 3 and then B = 3 and then C = 3 then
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
               end if;

               Total_Full_Words := Total_Full_Words + Expected;
               Total_Two_Rail_Words := Total_Two_Rail_Words + Two_Rail_Total;
               Ada.Text_IO.Put ("GEOMETRY_RESULT=");
               Ada.Text_IO.Put (Natural'Image (A));
               Ada.Text_IO.Put (",");
               Ada.Text_IO.Put (Natural'Image (B));
               Ada.Text_IO.Put (",");
               Ada.Text_IO.Put (Natural'Image (C));
               Ada.Text_IO.Put (";FULL_COUNT=");
               Ada.Text_IO.Put (Natural'Image (Expected));
               Ada.Text_IO.Put (";TWO_RAIL_COUNT=");
               Ada.Text_IO.Put (Natural'Image (Two_Rail_Total));
               Ada.Text_IO.Put_Line (";RANKWISE=PASS");
            end;
         end loop;
      end loop;
   end loop;

   -- Lower-bound month-count coverage: one month and all nine two-month geometries.
   declare
      Expected_Two_Month_Counts : constant Two_Month_Count_Matrix :=
        (2 => (2 => 2, 3 => 3, 4 => 4),
         3 => (2 => 3, 3 => 6, 4 => 10),
         4 => (2 => 4, 3 => 10, 4 => 20));
   begin
      for Profile_Index in 1 .. 2 loop
         declare
            Month_Length : constant Natural :=
              (if Profile_Index = 1 then 2 else 123);
            H_Lengths : constant H.Natural_Array (1 .. 1) := (1 => Month_Length);
            D_Lengths : constant D.Natural_Array (1 .. 1) := (1 => Month_Length);
            H_F : H.Family (1);
            D_F : D.Family;
            H_Count, D_Count, Rank_Back : G.Big_Integer;
            Rank_One : constant G.Big_Integer := G.Make ("1");
         begin
            H.Build (H_F, H_Lengths);
            D.Build (D_F, D_Lengths);
            H.Count (H_F, H_Count);
            D.Count (D_F, D_Count);
            if H_Count /= Rank_One or else D_Count /= Rank_One then
               raise Program_Error with "single-month family count is not one";
            end if;
            declare
               H_Word : constant Word := Word_Of (H.Unrank (H_F, Rank_One));
               D_Array : constant D.Natural_Array := D.Unrank (D_F, Rank_One);
               D_Word : constant Word := Word_Of (D_Array);
            begin
               if H_Word /= D_Word then
                  raise Program_Error with "single-month H/D word mismatch";
               end if;
               for I in H_Word'Range loop
                  if H_Word (I) /= 1 then
                     raise Program_Error with "single-month word contains a foreign month";
                  end if;
               end loop;
               D.Rank (D_F, D_Array, Rank_Back);
               if Rank_Back /= Rank_One then
                  raise Program_Error with "single-month D Rank/Unrank inverse failed";
               end if;
               Ada.Text_IO.Put ("SINGLE_MONTH_WORD=");
               Ada.Text_IO.Put (Natural'Image (Month_Length));
               Ada.Text_IO.Put ("=");
               Put_Word (D_Word);
            end;
            Single_Month_Cases := Single_Month_Cases + 1;
         end;
      end loop;

      for A in 2 .. 4 loop
         for B in 2 .. 4 loop
            declare
               H_Lengths : constant H.Natural_Array (1 .. 2) := (A, B);
               D_Lengths : constant D.Natural_Array (1 .. 2) := (A, B);
               H_F : H.Family (2);
               D_F : D.Family;
               H_Count, D_Count, Expected_G, Rank, Rank_Back : G.Big_Integer;
               Expected : constant Natural := Expected_Two_Month_Counts (A, B);
            begin
               H.Build (H_F, H_Lengths);
               D.Build (D_F, D_Lengths);
               H.Count (H_F, H_Count);
               D.Count (D_F, D_Count);
               G.Set_UL (Expected_G, GNATCOLL.GMP.Unsigned_Long (Expected));
               if H_Count /= Expected_G or else D_Count /= Expected_G then
                  raise Program_Error with "two-month family count mismatch";
               end if;
               for K in 1 .. Expected loop
                  G.Set_UL (Rank, GNATCOLL.GMP.Unsigned_Long (K));
                  declare
                     H_Word : constant Word := Word_Of (H.Unrank (H_F, Rank));
                     D_Array : constant D.Natural_Array := D.Unrank (D_F, Rank);
                     D_Word : constant Word := Word_Of (D_Array);
                  begin
                     Validate_Two_Month_Word (H_Word, A, B);
                     Validate_Two_Month_Word (D_Word, A, B);
                     if H_Word /= D_Word then
                        raise Program_Error with "two-month H/D rankwise mismatch";
                     end if;
                     D.Rank (D_F, D_Array, Rank_Back);
                     if Rank_Back /= Rank then
                        raise Program_Error with "two-month D Rank/Unrank inverse failed";
                     end if;
                     Ada.Text_IO.Put ("TWO_MONTH_H_WORD=");
                     Ada.Text_IO.Put (Natural'Image (A));
                     Ada.Text_IO.Put (",");
                     Ada.Text_IO.Put (Natural'Image (B));
                     Ada.Text_IO.Put (",");
                     Ada.Text_IO.Put (Natural'Image (K));
                     Ada.Text_IO.Put ("=");
                     Put_Word (H_Word);
                     Ada.Text_IO.Put ("TWO_MONTH_D_WORD=");
                     Ada.Text_IO.Put (Natural'Image (A));
                     Ada.Text_IO.Put (",");
                     Ada.Text_IO.Put (Natural'Image (B));
                     Ada.Text_IO.Put (",");
                     Ada.Text_IO.Put (Natural'Image (K));
                     Ada.Text_IO.Put ("=");
                     Put_Word (D_Word);
                     Two_Month_Word_Cases := Two_Month_Word_Cases + 1;
                  end;
               end loop;
            end;
         end loop;
      end loop;
      if Single_Month_Cases /= 2 or else Two_Month_Word_Cases /= 62 then
         raise Program_Error with "lower-bound month geometry totals mismatch";
      end if;
      Ada.Text_IO.Put_Line ("SINGLE_MONTH_CASES=2/2");
      Ada.Text_IO.Put_Line ("TWO_MONTH_GEOMETRIES=9");
      Ada.Text_IO.Put_Line ("TWO_MONTH_H_D_WORDS=62/62");
      Ada.Text_IO.Put_Line ("TWO_MONTH_RANK_UNRANK=62/62");
   end;

   -- Maximum month count with a family larger than the 127-bit source range.
   declare
      H_Lengths : constant H.Natural_Array (1 .. 47) := (others => 3);
      D_Lengths : constant D.Natural_Array (1 .. 47) := (others => 3);
      H_F : H.Family (47);
      D_F : D.Family;
      H_Count, D_Count : G.Big_Integer;
      Expected_Count : constant G.Big_Integer :=
        G.Make ("3281172945128611463395035567033371386292728326282784797931202548038397975605817967699359173486");
      M_GMP : constant G.Big_Integer :=
        G.Make ("170141183460469231731687303715884105727");
   begin
      H.Build (H_F, H_Lengths);
      D.Build (D_F, D_Lengths);
      H.Count (H_F, H_Count);
      D.Count (D_F, D_Count);
      if H_Count /= Expected_Count or else D_Count /= Expected_Count then
         raise Program_Error with "47-month full-family count mismatch";
      end if;
      if H_Count <= M_GMP then
         raise Program_Error with "47-month family did not exercise wide-rank branch";
      end if;
      Ada.Text_IO.Put_Line ("WIDE_FAMILY_MONTHS=47");
      Ada.Text_IO.Put_Line ("WIDE_FAMILY_DAYS=141");
      Ada.Text_IO.Put_Line ("WIDE_FAMILY_COUNT=3281172945128611463395035567033371386292728326282784797931202548038397975605817967699359173486");

      Check_Wide_Integration
        (H_F, D_F, H_Count, BI.To_Big_Integer (1), 1, "ONE",
         "57896044618658097711785492504343953926124568782438874324533730092808912502786");
      Check_Wide_Integration
        (H_F, D_F, H_Count, BI.To_Big_Integer (1), -1, "ONE",
         "3281172945128611463395035567033371386292728326282784797931202548038397975605817967699359173486");
      Check_Wide_Integration
        (H_F, D_F, H_Count, BI.To_Big_Integer (10), 1, "TEN",
         "318428245402619537414820208773891746594450763628985920327728108377170497241099");
      Check_Wide_Integration
        (H_F, D_F, H_Count, BI.To_Big_Integer (10), -1, "TEN",
         "202636156165303341991249223765203838742201626064108171678660648191552672235529");
      Check_Wide_Integration
        (H_F, D_F, H_Count, M_127 - BI.To_Big_Integer (1), 1, "M_MINUS_ONE",
         "28948022309329048855892746252171976962977213799489202546401021394546514198528");
      Check_Wide_Integration
        (H_F, D_F, H_Count, M_127 - BI.To_Big_Integer (1), -1, "M_MINUS_ONE",
         "3281172945128611463395035567033371386292728326282784797931202548038397975605817967699359173486");
      Check_Wide_Integration
        (H_F, D_F, H_Count, M_127, 1, "M",
         "28948022309329048855892746252171976963147354982949671778132708698262398304256");
      Check_Wide_Integration
        (H_F, D_F, H_Count, M_127, -1, "M",
         "3281172945128611463395035567033371386292728326282784797931202548038397975605817967699359173486");
      if Wide_Integration_Cases /= 8 then
         raise Program_Error with "wide integration case count mismatch";
      end if;
   end;

   -- Nonuniform 47-month profiles exercise wide ranking with asymmetric month lengths.
   declare
      M_GMP : constant G.Big_Integer :=
        G.Make ("170141183460469231731687303715884105727");
   begin
      for Profile_Index in 1 .. 2 loop
         declare
            H_Lengths : H.Natural_Array (1 .. 47);
            D_Lengths : D.Natural_Array (1 .. 47);
            H_F : H.Family (47);
            D_F : D.Family;
            H_Count, D_Count : G.Big_Integer;
            Profile : constant String :=
              (if Profile_Index = 1 then "CYCLE234" else "REVERSE432");
            Expected_Count_Text : constant String :=
              (if Profile_Index = 1 then
                 "8893256884795694012483312430328310445460545818245753164888335254956482065832901560533155"
               else
                 "933144669115065689770041607803512915834922770764792059591613708891213949845430678067862200");
         begin
            for I in 1 .. 47 loop
               declare
                  N : constant Natural :=
                    (if Profile_Index = 1 then
                       (case I mod 3 is when 1 => 2, when 2 => 3, when others => 4)
                     else
                       (case I mod 3 is when 1 => 4, when 2 => 3, when others => 2));
               begin
                  H_Lengths (I) := N;
                  D_Lengths (I) := N;
               end;
            end loop;
            H.Build (H_F, H_Lengths);
            D.Build (D_F, D_Lengths);
            H.Count (H_F, H_Count);
            D.Count (D_F, D_Count);
            if H_Count /= G.Make (Expected_Count_Text)
              or else D_Count /= G.Make (Expected_Count_Text)
            then
               raise Program_Error with "nonuniform 47-month H/D count mismatch";
            end if;
            if H_Count <= M_GMP then
               raise Program_Error with "nonuniform 47-month profile did not exercise wide ranks";
            end if;
            Ada.Text_IO.Put ("VARYING_FAMILY_COUNT=");
            Ada.Text_IO.Put (Profile);
            Ada.Text_IO.Put ("=");
            Ada.Text_IO.Put_Line (Expected_Count_Text);

            Check_Varying_Integration
              (H_F, D_F, H_Count, D_Lengths, BI.To_Big_Integer (1), 1,
               Profile, "ONE",
               "57896044618658097711785492504343953926124568782438874324533730092808912502786");
            Check_Varying_Integration
              (H_F, D_F, H_Count, D_Lengths, BI.To_Big_Integer (10), -1,
               Profile, "TEN",
               "202636156165303341991249223765203838742201626064108171678660648191552672235529");
            Check_Varying_Integration
              (H_F, D_F, H_Count, D_Lengths, M_127, -1,
               Profile, "M", Expected_Count_Text);
         end;
      end loop;
      if Varying_Integration_Cases /= 6 then
         raise Program_Error with "varying wide integration case total mismatch";
      end if;
      Ada.Text_IO.Put_Line ("SINGLE_MONTH_CASES=2/2");
   Ada.Text_IO.Put_Line ("TWO_MONTH_GEOMETRIES=9");
   Ada.Text_IO.Put_Line ("TWO_MONTH_H_D_WORDS=62/62");
   Ada.Text_IO.Put_Line ("TWO_MONTH_RANK_UNRANK=62/62");
   Ada.Text_IO.Put_Line ("VARYING_GEOMETRIES=2");
      Ada.Text_IO.Put_Line ("VARYING_WIDE_INTEGRATION_CASES=6/6");
   end;

   -- Inject failure after every possible D row allocation, then rebuild and recheck.
   declare
      D_Lengths : constant D.Natural_Array (1 .. 47) := (others => 3);
      Expected_Count : constant G.Big_Integer :=
        G.Make ("3281172945128611463395035567033371386292728326282784797931202548038397975605817967699359173486");
   begin
      for Fault in 1 .. 47 loop
         declare
            D_F : D.Family;
            D_Count, Rank_Back : G.Big_Integer;
            Rank_One : constant G.Big_Integer := G.Make ("1");
            Injected, Not_Ready : Boolean := False;
         begin
            begin
               D.Build (D_F, D_Lengths, Fault);
            exception
               when Program_Error => Injected := True;
            end;
            if not Injected then
               raise Program_Error with "D row-allocation fault was not injected";
            end if;
            begin
               D.Count (D_F, D_Count);
            exception
               when Program_Error => Not_Ready := True;
            end;
            if not Not_Ready then
               raise Program_Error with "D remained ready after injected build failure";
            end if;

            D.Build (D_F, D_Lengths);
            D.Count (D_F, D_Count);
            if D_Count /= Expected_Count then
               raise Program_Error with "D rebuild count differs after injected failure";
            end if;
            declare
               D_Word : constant D.Natural_Array := D.Unrank (D_F, Rank_One);
            begin
               D.Rank (D_F, D_Word, Rank_Back);
               if Rank_Back /= Rank_One then
                  raise Program_Error with "D rebuild Rank/Unrank failed after injected failure";
               end if;
            end;
            Fault_Injection_Cases := Fault_Injection_Cases + 1;
            Fault_Rebuild_Cases := Fault_Rebuild_Cases + 1;
            Fault_Rank_Cases := Fault_Rank_Cases + 1;
         end;
      end loop;
      if Fault_Injection_Cases /= 47 or else Fault_Rebuild_Cases /= 47
        or else Fault_Rank_Cases /= 47
      then
         raise Program_Error with "D fault/rebuild case totals mismatch";
      end if;
      Ada.Text_IO.Put_Line ("VARYING_GEOMETRIES=2");
   Ada.Text_IO.Put_Line ("VARYING_WIDE_INTEGRATION_CASES=6/6");
   Ada.Text_IO.Put_Line ("D_FAULT_INJECTION_ROWS=47/47");
      Ada.Text_IO.Put_Line ("D_REBUILD_AFTER_FAULT=47/47");
      Ada.Text_IO.Put_Line ("D_REBUILT_RANK_UNRANK=47/47");
   end;

   -- Exercise the exact supported 5,778-day boundary without invoking Unrank.
   declare
      H_Lengths : H.Natural_Array (1 .. 47) := (others => 123);
      D_Lengths : D.Natural_Array (1 .. 47) := (others => 123);
      H_F : H.Family (47);
      D_F : D.Family;
      H_Count, D_Count, R1, R2 : G.Big_Integer;
      M_GMP : constant G.Big_Integer :=
        G.Make ("170141183460469231731687303715884105727");
   begin
      H_Lengths (47) := 120;
      D_Lengths (47) := 120;
      H.Build (H_F, H_Lengths);
      D.Build (D_F, D_Lengths);
      H.Count (H_F, H_Count);
      D.Count (D_F, D_Count);
      if H_Count /= D_Count or else H_Count <= M_GMP then
         raise Program_Error with "maximum-total H/D count mismatch";
      end if;
      G.Get_Mod (R1, H_Count, G.Make ("1000000007"));
      G.Get_Mod (R2, H_Count, G.Make ("1000000009"));
      if R1 /= G.Make ("368726924") or else R2 /= G.Make ("576587970") then
         raise Program_Error with "maximum-total independent count residues mismatch";
      end if;
      Ada.Text_IO.Put_Line ("MAX_TOTAL_MONTHS=47");
      Ada.Text_IO.Put_Line ("MAX_TOTAL_DAYS=5778");
      Ada.Text_IO.Put_Line ("MAX_TOTAL_H_D_COUNT_EQUAL=YES");
      Ada.Text_IO.Put_Line ("MAX_TOTAL_COUNT_GT_M=YES");
      Ada.Text_IO.Put_Line ("MAX_TOTAL_COUNT_MODS=368726924,576587970");
   end;

   -- Both implementations must reject the first year length above 5,778.
   declare
      H_Lengths : H.Natural_Array (1 .. 47) := (others => 123);
      D_Lengths : D.Natural_Array (1 .. 47) := (others => 123);
      H_F : H.Family (47);
      D_F : D.Family;
      H_Caught, D_Caught : Boolean := False;
   begin
      H_Lengths (47) := 121;
      D_Lengths (47) := 121;
      begin
         H.Build (H_F, H_Lengths);
      exception
         when Constraint_Error => H_Caught := True;
      end;
      begin
         D.Build (D_F, D_Lengths);
      exception
         when Constraint_Error => D_Caught := True;
      end;
      if not H_Caught or else not D_Caught then
         raise Program_Error with "5,779-day input was not rejected by both engines";
      end if;
      Ada.Text_IO.Put_Line ("REJECT_5779_DAYS=H_D_PASS");
   end;

   -- Both implementations must reject a 48th month.
   declare
      H_Lengths : constant H.Natural_Array (1 .. 48) := (others => 2);
      D_Lengths : constant D.Natural_Array (1 .. 48) := (others => 2);
      H_F : H.Family (48);
      D_F : D.Family;
      H_Caught, D_Caught : Boolean := False;
   begin
      begin
         H.Build (H_F, H_Lengths);
      exception
         when Constraint_Error => H_Caught := True;
      end;
      begin
         D.Build (D_F, D_Lengths);
      exception
         when Constraint_Error => D_Caught := True;
      end;
      if not H_Caught or else not D_Caught then
         raise Program_Error with "48-month input was not rejected by both engines";
      end if;
      Ada.Text_IO.Put_Line ("REJECT_48_MONTHS=H_D_PASS");
   end;

   if Total_Full_Words /= 3913 or else Total_Two_Rail_Words /= 271
     or else Integration_Cases /= 270 or else Wide_Integration_Cases /= 8 or else Fault_Injection_Cases /= 47
     or else Fault_Rebuild_Cases /= 47 or else Fault_Rank_Cases /= 47
     or else Varying_Integration_Cases /= 6
     or else Single_Month_Cases /= 2 or else Two_Month_Word_Cases /= 62
   then
      raise Program_Error with "unexpected aggregate geometry or integration totals";
   end if;
   Ada.Text_IO.Put_Line ("FAMILY_GEOMETRIES=27");
   Ada.Text_IO.Put_Line ("H_D_RANKWISE_EQUALITY_TOTAL=3913/3913");
   Ada.Text_IO.Put_Line ("D_RANK_UNRANK_TOTAL=3913/3913");
   Ada.Text_IO.Put_Line ("TWO_RAIL_SUBSET_TOTAL=271/271");
   Ada.Text_IO.Put_Line ("INTEGRATION_CASES=270/270");
   Ada.Text_IO.Put_Line ("WIDE_INTEGRATION_CASES=8/8");
   Ada.Text_IO.Put_Line ("D_FAULT_INJECTION_ROWS=47/47");
   Ada.Text_IO.Put_Line ("D_REBUILD_AFTER_FAULT=47/47");
   Ada.Text_IO.Put_Line ("D_REBUILT_RANK_UNRANK=47/47");
   Ada.Text_IO.Put_Line ("MAX_TOTAL_COUNT_MATCH=YES");
   Ada.Text_IO.Put_Line ("BOUNDARY_REJECTIONS=2/2");
   Ada.Text_IO.Put_Line ("COMPONENT_PROBE_COMPLETED=YES");
   Ada.Text_IO.Put_Line ("ACTUAL_CALENDAR_F_CALLS=0");
end Endpoint_Weave_Component_Probe;

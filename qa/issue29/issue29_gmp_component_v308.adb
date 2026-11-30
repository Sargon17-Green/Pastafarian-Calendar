with Ada.Command_Line;
with Ada.Numerics.Big_Numbers.Big_Integers;
with Ada.Strings;
with Ada.Strings.Fixed;
with Ada.Text_IO;
with GNATCOLL.GMP.Integers;
with Canonical_Full_Weave_GMP_V164;
with Canonical_Wide_Rank_GMP_V164;

procedure Issue29_GMP_Component_V307 is
   package W renames Canonical_Full_Weave_GMP_V164;
   package G renames GNATCOLL.GMP.Integers;
   package Std renames Ada.Numerics.Big_Numbers.Big_Integers;
   use Ada.Text_IO;
   use Ada.Strings.Fixed;
   use G;
   use Std;

   function Clean (S : String) return String is
     (Trim (S, Ada.Strings.Both));

   function Number_Image (N : Natural) return String is
     (Trim (Natural'Image (N), Ada.Strings.Both));

   function Parse_Lengths (S : String) return W.Natural_Array is
      Fields : Natural := 1;
   begin
      for C of S loop
         if C = ',' then
            Fields := Fields + 1;
         end if;
      end loop;
      declare
         Result : W.Natural_Array (1 .. Fields);
         Start  : Positive := S'First;
      begin
         for J in Result'Range loop
            declare
               Comma : Natural := 0;
               Stop  : Natural;
            begin
               for I in Start .. S'Last loop
                  if S (I) = ',' then
                     Comma := I;
                     exit;
                  end if;
               end loop;
               if Comma = 0 then
                  Stop := S'Last;
               else
                  Stop := Comma - 1;
               end if;
               Result (J) := Natural'Value (Clean (S (Start .. Stop)));
               if Comma /= 0 then
                  Start := Comma + 1;
               end if;
            end;
         end loop;
         return Result;
      end;
   end Parse_Lengths;

   function Find_Tab (S : String) return Natural is
   begin
      for I in S'Range loop
         if S (I) = Character'Val (9) then
            return I;
         end if;
      end loop;
      return 0;
   end Find_Tab;

   function Parse_Standard_Big_Integer (S : String) return Std.Big_Integer is
      Result : Std.Big_Integer := Std.To_Big_Integer (0);
   begin
      if S'Length = 0 then
         raise Constraint_Error with "empty decimal big integer";
      end if;
      for C of S loop
         if C < '0' or else C > '9' then
            raise Constraint_Error with "non-decimal big integer";
         end if;
         Result := Result * Std.To_Big_Integer (10)
           + Std.To_Big_Integer (Character'Pos (C) - Character'Pos ('0'));
      end loop;
      return Result;
   end Parse_Standard_Big_Integer;

   procedure Run_Small is
      Lengths        : constant W.Natural_Array := Parse_Lengths (Ada.Command_Line.Argument (2));
      Expected_Count : constant Natural := Natural'Value (Ada.Command_Line.Argument (3));
      Family         : W.Family (Lengths'Length);
      Count_Value    : G.Big_Integer;
      Input          : File_Type;
      Line           : String (1 .. 1024);
      Last           : Natural;
      Rank_Seen      : Natural := 0;
      Position_Checks : Natural := 0;
   begin
      W.Build (Family, Lengths);
      W.Count (Family, Count_Value);
      if Count_Value /= G.Make (Ada.Command_Line.Argument (3)) then
         raise Program_Error with "small-family Count differs from exhaustive enumeration";
      end if;

      Open (Input, In_File, Ada.Command_Line.Argument (4));
      while not End_Of_File (Input) loop
         Get_Line (Input, Line, Last);
         if Last > 0 then
            declare
               Tab : constant Natural := Find_Tab (Line (1 .. Last));
            begin
               if Tab = 0 or else Tab = Last then
                  raise Program_Error with "malformed small-family fixture row";
               end if;
               declare
                  Rank_Text : constant String := Clean (Line (1 .. Tab - 1));
                  Word_Text : constant String := Line (Tab + 1 .. Last);
               begin
                  Rank_Seen := Rank_Seen + 1;
                  if Natural'Value (Rank_Text) /= Rank_Seen then
                     raise Program_Error with "small-family fixture rank gap or duplicate";
                  end if;
                  declare
                     Actual : constant W.Natural_Array :=
                       W.Unrank (Family, G.Make (Rank_Text));
                  begin
                     if Actual'Length /= Word_Text'Length then
                        raise Program_Error with "small-family unrank length mismatch";
                     end if;
                     for I in Actual'Range loop
                        if Actual (I) /= Natural'Value (Word_Text (Word_Text'First + I - 1 .. Word_Text'First + I - 1)) then
                           raise Program_Error with "small-family unrank word mismatch";
                        end if;
                        Position_Checks := Position_Checks + 1;
                     end loop;
                  end;
               end;
            end;
         end if;
      end loop;
      Close (Input);

      if Rank_Seen /= Expected_Count then
         raise Program_Error with "small-family fixture count mismatch";
      end if;

      declare
         Rejected_Zero : Boolean := False;
      begin
         begin
            declare
               Ignore : constant W.Natural_Array := W.Unrank (Family, G.Make ("0"));
            begin
               if Ignore'Length = 0 then
                  null;
               end if;
            end;
         exception
            when Constraint_Error =>
               Rejected_Zero := True;
         end;
         if not Rejected_Zero then
            raise Program_Error with "small-family accepted rank zero";
         end if;
      end;

      declare
         Rejected_Upper : Boolean := False;
         Upper_Text : constant String := Number_Image (Expected_Count + 1);
      begin
         begin
            declare
               Ignore : constant W.Natural_Array := W.Unrank (Family, G.Make (Upper_Text));
            begin
               if Ignore'Length = 0 then
                  null;
               end if;
            end;
         exception
            when Constraint_Error =>
               Rejected_Upper := True;
         end;
         if not Rejected_Upper then
            raise Program_Error with "small-family accepted rank count+1";
         end if;
      end;

      Put_Line
        ("ADA_GMP_SMALL_PASS lengths=" & Ada.Command_Line.Argument (2)
         & " ranks=" & Number_Image (Rank_Seen)
         & " positions=" & Number_Image (Position_Checks));
   end Run_Small;

   procedure Run_Full is
      Lengths         : constant W.Natural_Array := Parse_Lengths (Ada.Command_Line.Argument (2));
      Expected_Count  : constant String := Ada.Command_Line.Argument (3);
      First_Text      : constant String := Ada.Command_Line.Argument (4);
      Step_Value      : constant Integer := Integer'Value (Ada.Command_Line.Argument (5));
      Expected_Rank   : constant String := Ada.Command_Line.Argument (6);
      Family          : W.Family (Lengths'Length);
      Count_Value     : G.Big_Integer;
      Chosen_Rank     : G.Big_Integer;
      Input           : File_Type;
      Line            : String (1 .. 128);
      Last            : Natural;
      Position_Checks : Natural := 0;
   begin
      W.Build (Family, Lengths);
      W.Count (Family, Count_Value);
      if Count_Value /= G.Make (Expected_Count) then
         raise Program_Error with "full-geometry GMP count mismatch";
      end if;

      Canonical_Wide_Rank_GMP_V164.Choose_Rank
        (Parse_Standard_Big_Integer (First_Text), Step_Value,
         Count_Value, Chosen_Rank);
      if Chosen_Rank /= G.Make (Expected_Rank) then
         raise Program_Error with "full-geometry wide source rank mismatch";
      end if;

      declare
         Actual : constant W.Natural_Array := W.Unrank (Family, Chosen_Rank);
      begin
         if Actual'Length /= 4_244 then
            raise Program_Error with "full-geometry unrank length mismatch";
         end if;
         Open (Input, In_File, Ada.Command_Line.Argument (7));
         for I in Actual'Range loop
            if End_Of_File (Input) then
               raise Program_Error with "full-geometry expected word ended early";
            end if;
            Get_Line (Input, Line, Last);
            if Last = 0 or else Natural'Value (Clean (Line (1 .. Last))) /= Actual (I) then
               raise Program_Error with "full-geometry word mismatch at position" & Number_Image (I);
            end if;
            Position_Checks := Position_Checks + 1;
         end loop;
         if not End_Of_File (Input) then
            raise Program_Error with "full-geometry expected word has trailing values";
         end if;
         Close (Input);
      end;

      Put_Line
        ("ADA_GMP_FULL_PASS months=" & Number_Image (Lengths'Length)
         & " days=" & Number_Image (Position_Checks)
         & " rank_digits=" & Number_Image (Expected_Rank'Length));
   end Run_Full;

begin
   if Ada.Command_Line.Argument_Count = 0 then
      raise Constraint_Error with "expected SMALL or FULL mode";
   elsif Ada.Command_Line.Argument (1) = "SMALL" then
      if Ada.Command_Line.Argument_Count /= 4 then
         raise Constraint_Error with "SMALL mode expects lengths,count,fixture";
      end if;
      Run_Small;
   elsif Ada.Command_Line.Argument (1) = "FULL" then
      if Ada.Command_Line.Argument_Count /= 7 then
         raise Constraint_Error with "FULL mode expects lengths,count,first,step,rank,word";
      end if;
      Run_Full;
   else
      raise Constraint_Error with "unknown mode";
   end if;
end Issue29_GMP_Component_V307;

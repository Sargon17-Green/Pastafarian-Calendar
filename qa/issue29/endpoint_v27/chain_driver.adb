with Ada.Command_Line;
with Ada.Text_IO;
with Endpoint_Weave_V16;
with Endpoint_Integration_V27;
with Ada.Numerics.Big_Numbers.Big_Integers;

procedure Chain_Driver is
   use Ada.Text_IO;
   use Endpoint_Weave_V16;
   function Parse (S : String) return Natural_Array is
      N : Natural := 1;
      Start : Positive := S'First;
   begin
      if S'Length = 0 then raise Constraint_Error; end if;
      for Ch of S loop if Ch = ',' then N := N+1; end if; end loop;
      declare
         A : Natural_Array (1 .. N);
         I : Positive := 1;
      begin
         for J in S'Range loop
            if S (J) = ',' then
               A (I) := Natural'Value (S (Start .. J-1)); I := I+1; Start := J+1;
            end if;
         end loop;
         A (I) := Natural'Value (S (Start .. S'Last)); return A;
      end;
   end Parse;
   procedure Show (A : Natural_Array) is
   begin
      for I in A'Range loop
         if I /= A'First then Put (","); end if;
         declare V : constant String := Natural'Image (A (I)); begin Put (V (V'First+1 .. V'Last)); end;
      end loop;
      New_Line;
   end Show;
   procedure Need (OK : Boolean; Msg : String) is
   begin if not OK then raise Program_Error with Msg; end if; end Need;
   package Std renames Ada.Numerics.Big_Numbers.Big_Integers;
   F : Family;
   C, R : G.Big_Integer;
begin
   Need (Ada.Command_Line.Argument_Count=0, "unexpected arguments");
   declare
      Lengths : constant Natural_Array := Parse (Get_Line);
      First : constant Std.Big_Integer := Std.From_String (Get_Line);
      Step : constant Integer := Integer'Value (Get_Line);
   begin
      Need (End_Of_File, "unexpected extra input");
      Build (F, Lengths);
      declare
         Word : constant Natural_Array :=
           Endpoint_Integration_V27.Finish (F, First, Step, C, R);
      begin
         Put_Line ("C " & G.Image(C));
         Put_Line ("R " & G.Image(R));
         Put ("U "); Show (Word);
      end;
   end;
end Chain_Driver;

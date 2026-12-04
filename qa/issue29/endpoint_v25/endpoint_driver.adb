with Ada.Command_Line;
with Ada.Text_IO;
with Endpoint_Weave_V16;
with GNATCOLL.GMP;

procedure Endpoint_Driver is
   use Ada.Text_IO;
   use Endpoint_Weave_V16;
   use G;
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
   procedure Decimal (S : String; X : out G.Big_Integer) is
      Digit : G.Big_Integer;
   begin
      if S'Length = 0 then raise Constraint_Error; end if;
      G.Set_UL (X,0);
      for Ch of S loop
         if Ch not in '0' .. '9' then raise Constraint_Error; end if;
         G.Multiply (X,GNATCOLL.GMP.Long (10));
         G.Set_UL (Digit,GNATCOLL.GMP.Unsigned_Long (Character'Pos(Ch)-Character'Pos('0')));
         G.Add (X,Digit);
      end loop;
   end Decimal;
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
   Samples : File_Type;
   procedure Sample (Tag : String) is
      Status_File : File_Type;
      Found : Natural := 0;
   begin
      Open (Status_File, In_File, "/proc/self/status");
      while not End_Of_File (Status_File) loop
         declare
            L : constant String := Get_Line (Status_File);
         begin
            if L'Length >= 6 and then
              (L (L'First .. L'First+5) = "VmRSS:" or else
               L (L'First .. L'First+5) = "VmHWM:")
            then
               Put_Line (Samples, Tag & " " & L); Found := Found+1;
            end if;
         end;
      end loop;
      Close (Status_File); Flush (Samples);
      Need (Found=2, "missing proc memory receipt");
   end Sample;
   Cycles : Natural := 0;
begin
   Need (Ada.Command_Line.Argument_Count=0, "unexpected argument");
   Create (Samples, Out_File, "lifecycle_rss.txt");
   Sample ("START");
   while not End_Of_File loop
      Cycles := Cycles+1;
      declare
         L : constant Natural_Array := Parse (Get_Line);
         Fault : constant Natural := Natural'Value (Get_Line);
         W : constant Natural_Array := Parse (Get_Line);
         F : Family;
         R, C, V : G.Big_Integer;
         Caught : Boolean := False;
      begin
         Decimal (Get_Line, V);
         if Fault > 0 then
            begin
               Build (F,L,Fault_After_Row=>Fault);
            exception
               when Program_Error => Caught := True;
            end;
            Need (Caught,"allocation fault not caught");
            Caught := False;
            begin
               Endpoint_Weave_V16.Count (F,C);
            exception
               when Program_Error => Caught := True;
            end;
            Need (Caught,"failed family still usable");
            Put_Line ("FAULT" & Natural'Image(Fault));
            Sample ("AFTER_FAULT" & Natural'Image(Cycles));
         end if;
         Build (F,L);
         Endpoint_Weave_V16.Count (F,C);
         Put_Line ("C " & G.Image(C));
         Rank (F,W,R); Put_Line ("R " & G.Image(R));
         Put ("U "); Show (Unrank (F,V));
         Sample ("BUILT" & Natural'Image(Cycles));
      end;
      -- The limited controlled Family has been finalized on scope exit.
      Put_Line ("FINALIZED" & Natural'Image(Cycles));
      Sample ("RELEASED" & Natural'Image(Cycles));
   end loop;
   Close (Samples);
   Need (Cycles=6,"unexpected lifecycle cycle count");
   Put_Line ("LIFECYCLE_PASS" & Natural'Image(Cycles));
end Endpoint_Driver;

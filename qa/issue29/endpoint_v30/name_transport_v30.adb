with Ada.Text_IO;
with Ada.Streams;
with Ada.Streams.Stream_IO;
with Ada.Strings.Wide_Wide_Unbounded;
with Ada.Strings.UTF_Encoding.Wide_Wide_Strings;
with Source_Language_Catalog;
procedure Name_Transport_V30 is
   use Ada.Streams;
   use Ada.Strings.Wide_Wide_Unbounded;
   use Ada.Strings.UTF_Encoding.Wide_Wide_Strings;
   F : Ada.Streams.Stream_IO.File_Type;
   procedure Emit (Tag : String; Name : Unbounded_Wide_Wide_String) is
      W : constant Wide_Wide_String := To_Wide_Wide_String (Name);
      S : constant String := Tag & Encode (W) & ASCII.LF;
      A : Stream_Element_Array (1 .. Stream_Element_Offset (S'Length));
   begin
      Ada.Text_IO.Put_Line (Tag & Encode (W));
      for I in S'Range loop
         A (Stream_Element_Offset (I - S'First + 1)) :=
           Stream_Element (Character'Pos (S (I)));
      end loop;
      Ada.Streams.Stream_IO.Write (F, A);
   end Emit;
begin
   Ada.Streams.Stream_IO.Create (F, Ada.Streams.Stream_IO.Out_File, "names.raw");
   for I in Source_Language_Catalog.Cutlet_Canonical_Index loop
      Emit ("C" & Positive'Image (I) & "=", Source_Language_Catalog.Cutlet_Name (I));
   end loop;
   for I in Source_Language_Catalog.Month_Canonical_Index loop
      Emit ("M" & Positive'Image (I) & "=", Source_Language_Catalog.Month_Name (I));
   end loop;
   Ada.Streams.Stream_IO.Close (F);
end Name_Transport_V30;

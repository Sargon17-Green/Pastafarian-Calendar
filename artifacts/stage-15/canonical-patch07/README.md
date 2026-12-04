# Stage15 PATCH07

இந்த stage, Stage14 DISCOVERY07-இன் zero-based grind-table பிழையை sentinel adapter மூலம் சரிசெய்கிறது.

- பழைய legacy_grind_row_discovery07, legacy_grind_trace_discovery07, one_visible_drop_discovery07 functions மாற்றமின்றி பாதுகாக்கப்படுகின்றன.
- புதிய storage bounds [0:11][1:5]; index 0 sentinel; உண்மையான rows 1..11.
- புதிய trace route ஒவ்வொரு grind-க்கும் grind_row_patch07(g) அழைக்கிறது.
- புதிய visible-drop route ஏற்கப்பட்ட PATCH06 prior adapter, stone state மற்றும் SAVE-ஐப் பயன்படுத்துகிறது.
- Oracle தனி reference database-இல் Stage14 oracle_discovery07.sql மூலம் உருவாக்கப்படுகிறது; candidate code oracle-ஐ அழைக்காது.
- Stage15 acceptance: 12 row positions, 11 normative rows, 22 trace values, 4 real production cases, repeat determinism, legacy preservation, bounds, immutability/strictness மற்றும் முந்தைய function definitions.

இந்த commit Stage15 implementation candidate மட்டுமே. CI/Native acceptance இல்லாமல் Stage15 ஏற்றுக்கொள்ளப்பட்டதாகக் கருதக்கூடாது.

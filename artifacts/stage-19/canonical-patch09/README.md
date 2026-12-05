# Stage19 / PATCH09

இந்த overlay, Stage18-இல் கண்டறியப்பட்ட fixed physical bowl reads-ஐத் திருத்துகிறது. PATCH08 வழங்கும் order-இல் உள்ள ஒவ்வொரு position-க்கும் physical bowl ID-ஐ alias ஆக நிறுவி, முதல் மூன்று pours-க்கும் அந்த alias வழியாகவே பழைய bowl array-ஐ வாசிக்கிறது.

- Stage18 raw helper மாற்றமின்றி பாதுகாக்கப்படுகிறது.
- மூன்று புதிய SQL IMMUTABLE STRICT functions மட்டுமே சேர்க்கப்படுகின்றன.
- Independent oracle Stage18-ன் தனி reference DB மற்றும் அதிலிருந்து உருவான 720/184 CSV-களைப் பயன்படுத்துகிறது.
- 9 boundary values மற்றும் invalid-input probes சேர்க்கப்பட்டுள்ளன.
- Stage01–18 regressions அதே CI execution-இல் மீண்டும் இயக்கப்படுகின்றன.
- \`sql/\` production files, main, merge, release ו־PATCH10 אינם משתנים.

ה־PATCH09 overlay ייחשב GREEN רק לאחר שה־CI המדויק, ה־logs וה־artifact ייבדקו.

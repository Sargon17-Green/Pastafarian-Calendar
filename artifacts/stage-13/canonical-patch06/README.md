# Stage13 PATCH06

Stage12 DISCOVERY06 ஏற்றுக்கொள்ளப்பட்ட பின் சேர்க்கப்பட்ட canonical prior-value adapter.

`prior_value_patch06`:
- `slot = i-back >= 1` என்றால் Stage12 raw `legacy_prior_discovery06`-ஐப் பயன்படுத்தும்.
- `slot = 0..-6` என்றால் `k=1-slot` கணக்கிட்டு Stage11 `hidden_value_patch05` மூலம் தலைகீழ் hidden store-ஐ வாசிக்கும்.
- மற்ற எல்லா slot-களும் `NULL`.
- `IMMUTABLE STRICT`; storage order மாற்றமில்லை.

சோதனைகள் Stage12 independent 138-index oracle-ஐப் பயன்படுத்துகின்றன; positive 127, hidden 11, நான்கு production positive probes, பன்னிரண்டு production hidden probes, invalid domains, route scope மற்றும் prior-definition preservation ஆகியவற்றைச் சரிபார்க்கின்றன.

Stage12 raw expected-RED route தனியே அப்படியே வைக்கப்படுகிறது. Stage14 grind-table/sentinel அல்லது புதிய visible-drop builder இங்கு இல்லை.

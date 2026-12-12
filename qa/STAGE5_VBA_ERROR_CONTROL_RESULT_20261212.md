# ਗਲਤੀ 91 ਦੀ ਵੱਖਰੀ ਨਿਯੰਤਰਣ ਜਾਂਚ — ਸਫਲ

PROJECT_ID: PC-BRANCH-BASIC-PUNJABI

2026-12-12: ਮਾਲਕ ਦੀ ਵੱਖਰੀ A ਮਨਜ਼ੂਰੀ ਇੱਕ ਵਾਰੀ ਵਰਤੀ। ਪਿਛਲੀ ਚਲਾਣ 48964544568 ਦਾ ਮੂਲ FAIL ਅਣਬਦਲਿਆ। ਨਵਾਂ ਸਬੂਤ ਵੱਖਰਾ ਹੈ।

## ਸਿੱਧੇ ਸਬੂਤ

- ਜਾਂਚਿਆ HEAD ea6baefecb6db790ceec5f0524e1d0b215219220, tree 5e58b799ca6f2a3b0d494fce85478df0853e47b6, ਮਾਪੇ c0a77ca9ad78828e4437d18f1a625020cba73e98। ਸਿਰਫ਼ ਤਿੰਨ QA ਫਾਈਲਾਂ।
- [ਚਲਾਣ 48965632127](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48965632127) / [ਨੌਕਰੀ 150604697617](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48965632127/job/150604697617), attempt1, completed/success; verify150604657126 SUCCESS, ਗਿਆਰਾਂ ਪੁਰਾਣੀਆਂ ਨੌਕਰੀਆਂ SKIPPED। ਸਾਰੇ ਕਦਮ ਸਫਲ; LibreOffice 26.2.7.3 620(Build:3); VBA_ERROR_CONTROL_STATIC_PASS।
- [ਅਸਲ ZIP 16613386157](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48965632127/artifacts/16613386157), 12768 ਬਾਈਟ, SHA256 54321f1db23e4e1f89659cb5b97d6db9f3d4c1c9da2ee10dbd2f94d7436b3816 ਅਸਲ ਡਾਊਨਲੋਡ, API ਅਤੇ ਲੌਗ ਨਾਲ ਸਟੀਕ। CRC23/23; ਮੈਨੀਫੈਸਟ16/16 ਸਟੀਕ ਅਤੇ ਪੂਰਾ। exit0, stderr ਖਾਲੀ।
- ਮਨਜ਼ੂਰੀ ਰਸੀਦ SHA256 933b8ebd0f6eb0cbe0edc122fe0beacd9bce6f45cc1fc167e52ea441287b1a9a ਅਸਲ authorization.json ਨਾਲ ਸਟੀਕ; project_id, HEAD, scope, run ID ਅਤੇ attempt ਮਿਲਦੇ ਹਨ।
- ਮੂਲ BigInt 9192 ਬਾਈਟ blob b89dd817bb4f18fef6297d43ecfd04969e6cdca0। ਮੂਲ ਕਲੋਨ 9580 ਬਾਈਟ blob 1159f1e429686cd9337d7937af0b82e280a5d2f1; VBA ਕਲੋਨ 9600 ਬਾਈਟ blob 26ab541931f85b50d5dac6bc542a9b41609ff272। ਸਾਂਝਾ 388 ਬਾਈਟ ਨਿਯੰਤਰਣ ਸਹਾਇਕ ਹਟਾਉਣ ਨਾਲ ਮੂਲ ਸਟੀਕ। VBA ਕਲੋਨ ਤੋਂ ਇਕੱਲੀ 20 ਬਾਈਟ Option VBASupport 1 ਲਾਈਨ ਹਟਾਉਣ ਨਾਲ ਮੂਲ ਕਲੋਨ ਸਟੀਕ। ਦੋਵਾਂ ਦੇ injection.json ਦੀ SHA256 ਅਤੇ blob ਸੁਤੰਤਰ ਜਾਂਚੀ।
- ਸਮਰਪਿਤ ਫੰਕਸ਼ਨ ਅਣਸਥਾਪਤ Object ਦੀ Name ਵਿਸ਼ੇਸ਼ਤਾ ਪੜ੍ਹਦਾ ਹੈ; ਇਸ ਵਿੱਚ BI_RegularMod ਜਾਂ QAModBatch ਨਹੀਂ। ਦੋਵਾਂ ਦਾ ਕੱਚਾ ਨਤੀਜਾ ਸਟੀਕ 91 ਅਤੇ Object variable not set. ਹੈ। ਮੂਲ 0.017854730s; VBA 0.017880017s; watchdog=false ਦੋਵੇਂ। ਕੱਚੇ ਬਾਈਟਾਂ ਦਾ SHA256 332b1a315868daed6f2cc1ea42afe38f522c0526ca65b949a585906d8be89618 ਦੋਵਾਂ ਵਿੱਚ ਸਟੀਕ।
- VBA_ERROR_91_CONTROL_PASS_NOT_STAGE5_ACCEPTANCE। ਅੰਕਗਣਿਤ 37 ਮਾਮਲੇ, 46 ਕਤਾਰਾਂ ਅਤੇ ਬਾਕੀ ਉਮੀਦਵਾਰ NOT_RUN।

## ਸੰਯੁਕਤ ਨਿਰਣਾ ਅਤੇ ਹੱਦ

ਪਹਿਲੇ ਪ੍ਰਯੋਗ ਵਿੱਚ ਇਕੱਲੀ VBA ਲਾਈਨ ਦੇ ਅੰਤਰ ਨਾਲ ਤਿੰਨ ਸਿਫ਼ਰ ਭਾਜਕਾਂ ਦੀਆਂ ਗਲਤੀਆਂ 91 ਤੋਂ ਸਟੀਕ 9002 ਹੋਈਆਂ, ਬਾਕੀ 34 ਨਤੀਜੇ ਸਟੀਕ ਰਹੇ। ਨਵੀਂ ਵੱਖਰੀ ਜਾਂਚ ਸਿੱਧਾ ਦਿਖਾਉਂਦੀ ਹੈ ਕਿ ਅਸਲੀ ਅਣਸਥਾਪਤ Object ਗਲਤੀ 91 ਦੋਵਾਂ ਵਿੱਚ ਕਾਇਮ ਰਹਿੰਦੀ ਹੈ। ਕੋਈ 91→9002 ਨਕਲੀ ਬਦਲੀ ਨਹੀਂ। ਇਸ ਸੀਮਾਬੱਧ ਗਲਤੀ ਵਿਧੀ ਦਾ ਨਿਦਾਨ ਪੂਰਾ ਹੈ; ਪਿਛਲਾ ਇਕੱਲਾ run FAIL ਅਜੇ ਵੀ FAIL ਹੈ। ਪੂਰਾ BigInt ਅਨੁਕੂਲਤਾ ਪ੍ਰਮਾਣ ਜਾਂ Stage5 ਸਵੀਕ੍ਰਿਤੀ ਨਹੀਂ।

## ਅਗਲਾ ਕਦਮ

ਪਹਿਲਾਂ ਬਿਨਾਂ ਚਲਾਣ ਦੇ ਪੂਰੇ BigInt ਉੱਤੇ Option VBASupport 1 ਦੇ ਸੰਭਾਵੀ ਪ੍ਰਭਾਵ ਅਤੇ ਪੜਾਅ 4 ਦੇ ਸਟੀਕ ਪੂਰਵ-ਸਵੀਕ੍ਰਿਤ ਟੈਸਟ ਕਰਾਰ ਦੀ ਸਮੀਖਿਆ ਕਰੋ; ਸਰੋਤ ਦੀ ਇਕੱਲੀ ਲਾਈਨ ਵਾਲੇ ਅਸਥਾਈ ਸੁਧਾਰ ਦੇ ਵੱਖਰੇ ਪਿਛਲੀਆਂ ਜਾਂਚਾਂ ਦੇ ਪੈਕੇਜ ਦਾ ਖਾਕਾ ਤਿਆਰ ਕਰੋ। ਨਵੀਂ Native ਮੁਹਿੰਮ ਜਾਂ ਉਤਪਾਦਨ ਬਦਲਾਅ ਲਈ ਵੱਖਰੀ ਮਨਜ਼ੂਰੀ ਲਾਜ਼ਮੀ। ਹੁਣ ਕੋਈ ਦੁਹਰਾਈ, ਉਤਪਾਦਨ ਬਦਲਾਅ, main, merge, release ਜਾਂ Stage5 ਸਵੀਕ੍ਰਿਤੀ ਨਹੀਂ।

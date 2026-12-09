# Stage20/DISCOVERY10 — yerində qarışdırma qüsurunun yoxlama müqaviləsi

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
BASE_ACCEPTED_SHA=f415d177df278bda6df8bbaf746eaf271e1c4c97
NORMATIVE_ORACLE_BLOB=8881f34deadecf43a2c897088b791f4892a160db
STAGE19_CLOSURE=ACCEPTED
STAGE20_CLOSURE=NOT_CLAIMED
STAGE20_IMPLEMENTED=NO
STAGE21_IMPLEMENTED=NO

## Mənbə və əhatə

Bu Rust budağının tests/support/normative_oracle.rs faylındakı apply_visible_drops_to_bowls funksiyası və BOWL_STIR_STONE_BY_POSITION sabiti normativ düsturu dəqiq müəyyən edir. Orijinal 55 mərhələli təlimatın tam mətni tapılmayıb; tarixi qüsur (ardıcıl yerində yazma və sonrakı oxunuşların çirklənməsi) rekonstruksiya müqaviləsidir, orijinal tarixə aid icra sübutu kimi təqdim edilmir. Başqa budağın kodu və fixture-ləri götürülmür. Post-stir12, orderAt46, PATCH10, Stage21, istehsal giriş nöqtəsi əhatə xaricindədir.

## Düstur

Giriş: 1..46 damcı ordinalı i, BigInt damcı D, beş daş S, altı fiziki kasa B, Stage19-un altı mövqeli aliası A və P tökmələri. A dəqiq 1..6 permutasiyası; P[1..3] Stage19 düsturu, P[4..6]=0. Qonşular dairəvi mövqelər üzrə seçilir, fiziki identifikatorlar üzrə deyil. p=1..6, b=A[p], l=A[wrap(p-1)], r=A[wrap(p+1)], q=(1,2,3,4,5,1)[p].

U = B[b]+2B[l]+3B[r]+P[p]+D+S[q]
V = SAVE(U²+5B[l]B[r]+i*p)
SAVE(x)=1+((x-1) mod (2^127-1)), qeyri-mənfi qalıq.

Normativ yoxlayıcı bütün oxunuşlarda dəyişməz başlanğıc B-ni istifadə edir. Tarixi namizəd isə eyni iş massivini p=1..6 ardıcıllığında oxuyur və V-ni dərhal B[b]-yə yazır; növbəti mövqe dəyişmiş massivdən oxuyur. Normativ yoxlayıcı yalnız QA-dadır; PATCH10 kodu əlavə edilmir.

## Sınaqdan əvvəl müstəqil hesablanmış matrisa

720 leksikoqrafik permutasiya, D=1..720, i=46, B=(11,23,37,53,71,97), S=(2,3,5,7,11). İlk üç tökmə mövcud Stage19 müqaviləsi ilə hesablanır. Python tam ədədləri və itertools.permutations ilə iki model əvvəlcədən icra edildi; Rust namizədi hələ icra edilməyib.

Mövqe üzrə fərq: 0,720,720,720,720,720. Cəmi 4320 müqayisə: 720 bərabər, 3600 fərqli. Mövqelər 2,3,6 mütləq RED; bu fixture-də 4,5 də RED. 720 fiziki son massiv fərqlidir. Rank=1 üçün A=(1,2,3,4,5,6), P=(161,300,508,0,0,0), normativ mövqelər=(203045,213727,577769,134423,256335,79806). Tarixi mövqe 1=203045, mövqe 2=165302578201. Rank=7, A=(1,2,4,3,5,6), P=(209,348,636,0,0,0), normativ mövqelər=(253265,318851,740557,155899,224291,83142); tarixi mövqe 2=257187100217.

## Tətbiq və qəbul

Ayrıca discovery10_in_place_stir modul, dəyişməz sələf zənciri, Stage19 müşahidəsi və onun girişlərinin yenidən doğrulanması. Yeni müşahidə fiziki əvvəlki/sonrakı massivlər, mövqe nəticələri, alias və tökmələri qeyd etməlidir; səhv ordinal, permutasiya, natamam/uyğunsuz sələf, təkrar çağırış heç bir kontekst mutasiyası etməməlidir. BigInt daraldılmamalıdır. Əlavə işarəli/geniş girişlər və ordinal 1/46 sınaqları hazırlanmalıdır. Rust testində müstəqil leksikoqrafik sıra və normativ snapshot; ayrıca Python oracle faktiki xam çıxışı təkrar hesablamalıdır. İlk mövqenin bərabərliyi, 2–6 fərqləri, 4320 dəyər və 720 fiziki nəticə yoxlanmalıdır. Ayrıca ignored strict RED testinin exit101 və dəqiq marker-i tələb olunur. Stage01–19 reqressiyası, rustfmt, Native, Python və CI artefaktları keçmədən Stage20 qəbul edilməyəcək. Mərhələ metadata-sı 19/19 qalır; Stage21/PATCH10 yoxdur.

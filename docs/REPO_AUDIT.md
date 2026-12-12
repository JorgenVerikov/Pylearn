# Audit repo pylearn-prototype (commit cebe540)

## 1. Cakupan
Dibaca penuh: App.tsx, store.ts, slideTypes.ts, useLessonFlow.ts. Sebagian: pythonRunner.ts, studioLessons.ts
(semua cek diringkas), exams.ts, classicLessons.ts, materiData.ts, curriculum.ts.
Belum dibaca penuh: features/**/*.tsx (baru grep), CodeEditor.tsx, Code.tsx, fx.tsx. Wajib sebelum M5-M7.

## 2. Rute
Belum onboarding: hanya onboarding. Sesudahnya: / (Belajar), /materi, /settings (bertab);
/lesson/:id, /exam/:unitId, /materi/:id, /onboarding (layar penuh).

## 3. Konten
7 unit x 10 lesson. Level 1-4 classic (28), 5-9 studio (35), 10 ujian (7). Materi 70.

## 4. Aturan (dari grep, verifikasi ulang saat M5/M6)
Classic 5 nyawa. Ujian 3 nyawa, waktu per ujian (mis. 180/210 detik). Studio: petunjuk setelah 3 kali salah.
Lulus ujian memanggil completeLessons (buka lesson sebelumnya atau hanya id ujian).

## 5. Builtin yang disediakan runner asli
print len range int float str bool abs round sum min max enumerate list any all type

## 9. Bentuk cek deklaratif
Satu lesson studio atau satu objektif ujian berisi daftar `checks`; semua harus lolos.

| type | field | arti |
|---|---|---|
| stdout | equals: [baris] | output (di-strip) sama persis |
| global | name, equals, unordered | nilai variabel; unordered untuk list tanpa urutan |
| code_contains | any: [teks] | kode memuat salah satu teks |
| run_with | vars: {nama: nilai}, stdout: [baris] | hapus assignment variabel itu, isi nilai baru, jalankan ulang |
| call | expr, last_line | jalankan kode + print(expr), cek baris terakhir |

Tiap cek boleh punya `msg` (pesan gagal).

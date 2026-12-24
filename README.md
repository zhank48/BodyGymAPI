# Body Gym API

API data gym dengan FastAPI dan PostgreSQL. Semua kode ada di `main.py`, config database ada di `.env`.

## Ketentuan tugas

| Soal | Ketentuan | Endpoint |
|------|-----------|----------|
| 1 | CRUD salah satu tabel (`members`) | `POST /members`<br>`GET /members`<br>`GET /members/{member_id}`<br>`PUT /members/{member_id}`<br>`DELETE /members/{member_id}` |
| 2a | Tampil semua data salah satu tabel (`membership_plans`) | `GET /plans` |
| 2b | Tampil data dengan key `plan_id` | `GET /plans/{plan_id}` |
| 3a | Semua member dengan subscription | `GET /member-subscriptions` |
| 3b | Member dengan subscription per `member_id` | `GET /member-subscriptions/{member_id}` |

## Setup

Butuh Git dan Python 3.10 ke atas. Ikuti bagian sesuai sistem operasi. Ganti `<url-repo>` dengan alamat repo ini.

### Windows (PowerShell)

1. Unduh installer PostgreSQL dari https://www.postgresql.org/download/windows/ dan jalankan. Catat password user `postgres` yang dibuat, biarkan port `5432`. Stack Builder di akhir instalasi boleh dilewati.

2. Clone repo:

   ```powershell
   git clone <url-repo> body-gym
   cd body-gym
   ```

3. Buat database dan isi datanya:

   ```powershell
   $psql = (Get-ChildItem "C:\Program Files\PostgreSQL\*\bin\psql.exe" | Select-Object -Last 1).FullName
   & $psql -U postgres -c "CREATE DATABASE body_gym"
   & $psql -U postgres -d body_gym -f debug_body_gym.sql
   ```

4. Buat `.env`, lalu isi `DB_PASSWORD` dengan password dari langkah 1:

   ```powershell
   copy .env.example .env
   notepad .env
   ```

5. Pasang library dan jalankan server:

   ```powershell
   python -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   .venv\Scripts\python -m uvicorn main:app --reload
   ```

### WSL dan Linux (Ubuntu/Debian)

1. Pasang PostgreSQL dan jalankan:

   ```bash
   sudo apt update
   sudo apt install -y git postgresql python3-venv
   sudo service postgresql start
   ```

   Di WSL, ulangi `sudo service postgresql start` jika database mati setelah WSL dibuka lagi.

2. Beri password untuk user `postgres`:

   ```bash
   sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'password_anda'"
   ```

3. Clone repo:

   ```bash
   git clone <url-repo> body-gym
   cd body-gym
   ```

4. Buat database dan isi datanya. Masukkan password dari langkah 2 saat diminta:

   ```bash
   psql -h localhost -U postgres -c "CREATE DATABASE body_gym"
   psql -h localhost -U postgres -d body_gym -f debug_body_gym.sql
   ```

5. Buat `.env`, lalu isi `DB_PASSWORD` dengan password dari langkah 2:

   ```bash
   cp .env.example .env
   nano .env
   ```

6. Pasang library dan jalankan server:

   ```bash
   python3 -m venv .venv
   .venv/bin/python -m pip install -r requirements.txt
   .venv/bin/python -m uvicorn main:app --reload
   ```

PostgreSQL di WSL terpisah dari PostgreSQL di Windows. Jalankan server di tempat database-nya dibuat.

### Cek hasil setup

Buka http://localhost:8000/members. Data 4 member harus muncul.

Setelah setup selesai, cukup jalankan perintah `uvicorn` untuk menyalakan server lagi.

## Cek langsung di FastAPI

Halaman http://localhost:8000/docs menampilkan semua endpoint. Klik endpoint, klik **Try it out**, isi parameter atau body jika diminta, lalu klik **Execute**.

Halaman ini hanya untuk pengecekan awal. Bukti pengujian tetap diambil dari Postman.

## Pengujian di Postman

### Persiapan

1. Pasang Postman Desktop. Di Windows, unduh dari https://www.postman.com/downloads/. Di Linux, jalankan `sudo snap install postman`. Pengguna WSL memasangnya di Windows.
2. Jalankan server dan biarkan terminalnya terbuka.
3. Di Postman, klik **+** untuk membuka tab request baru.

Cara mengirim request:

1. Pilih method di sebelah kiri kolom URL.
2. Isi URL.
3. Khusus POST dan PUT, isi body:
   - Buka tab **Body** di bawah kolom URL.
   - Pilih **raw**.
   - Ubah **Text** menjadi **JSON** di sebelah kanan **GraphQL**.
   - Tempel JSON di kotak yang muncul.

   Untuk GET dan DELETE, pilih **none**.
4. Klik **Send**. Status dan respons muncul di bagian bawah.
5. Cocokkan dengan hasil di bawah, lalu screenshot. Method, URL, body (POST dan PUT), status, dan respons harus terlihat.

Kerjakan berurutan, karena langkah 3 sampai 6 memakai member yang dibuat di langkah 1. Hasil di bawah berlaku untuk data awal dari `debug_body_gym.sql`.

### Soal 1: CRUD `members`

**1. Tambah member**

`POST` `http://localhost:8000/members`

```json
{
  "full_name": "Eka Putri",
  "email": "eka.p@email.com",
  "phone": "085699990000",
  "join_date": "2026-04-12",
  "trainer_id": 1
}
```

Hasil: `201 Created`. Respons berisi data yang dikirim dan `member_id` baru.

Catat `member_id` itu. Contoh di bawah memakai `5`, ganti dengan angka yang didapat.

**2. Tampilkan semua member**

`GET` `http://localhost:8000/members`

Hasil: `200 OK`. Ada 5 member, termasuk Eka Putri.

**3. Tampilkan satu member**

`GET` `http://localhost:8000/members/5`

Hasil: `200 OK`. Respons berisi data Eka Putri.

**4. Ubah member**

`PUT` `http://localhost:8000/members/5`

```json
{
  "full_name": "Eka Putri Ananda",
  "email": "eka.p@email.com",
  "phone": "085699991111",
  "join_date": "2026-04-12",
  "trainer_id": 2
}
```

Hasil: `200 OK`. `full_name`, `phone`, dan `trainer_id` berubah.

**5. Hapus member**

`DELETE` `http://localhost:8000/members/5`

Hasil: `200 OK`. Respons berisi data yang dihapus. Subscription dan attendance milik member itu ikut terhapus, karena DDL memakai `ON DELETE CASCADE`.

**6. Pastikan member terhapus**

`GET` `http://localhost:8000/members/5`

Hasil: `404 Not Found`.

```json
{"detail": "Data tidak ditemukan"}
```

### Soal 2: tampil data `membership_plans`

**7. Semua data (2a)**

`GET` `http://localhost:8000/plans`

Hasil: `200 OK`. Ada 3 paket.

**8. Berdasarkan `plan_id` (2b)**

`GET` `http://localhost:8000/plans/3`

Hasil: `200 OK`. Respons berisi paket Tahunan VIP.

### Soal 3: member dengan subscription

Setiap baris berisi satu subscription. Member dengan dua subscription muncul dua kali. Member tanpa subscription tetap muncul dengan nilai `null`.

**9. Semua data (3a)**

`GET` `http://localhost:8000/member-subscriptions`

Hasil: `200 OK`. Ada 5 baris.

**10. Berdasarkan `member_id` (3b)**

`GET` `http://localhost:8000/member-subscriptions/2`

Hasil: `200 OK`. Ada 2 baris milik Budi Santoso.

```json
[
  {
    "member_id": 2,
    "full_name": "Budi Santoso",
    "plan_name": "Bulanan Reguler",
    "start_date": "2026-02-05",
    "end_date": "2026-03-05",
    "status": "Expired"
  },
  {
    "member_id": 2,
    "full_name": "Budi Santoso",
    "plan_name": "Triwulan Hemat",
    "start_date": "2026-03-06",
    "end_date": "2026-06-06",
    "status": "Active"
  }
]
```

## Jika ada error

| Pesan | Penyebab dan perbaikan |
|-------|------------------------|
| `connect ECONNREFUSED 127.0.0.1:8000` | Server tidak berjalan. Jalankan lagi perintah `uvicorn`. |
| 400 `duplicate key value` | Email sudah dipakai. Ganti `email`. |
| 400 `violates foreign key constraint` | `trainer_id` tidak ada. Pakai 1, 2, atau 3. |
| 404 `Not Found` | URL salah. Alamat `/` memang tidak punya endpoint. |
| 404 `Data tidak ditemukan` | Tidak ada data dengan ID itu. |
| 405 `Method Not Allowed` | PUT atau DELETE dikirim tanpa ID. Pakai `/members/5`, bukan `/members`. |
| 422 `Field required` | Body kosong atau ada field yang kurang. |
| 422 `Input should be a valid dictionary` | Body masih **Text**. Ubah menjadi **JSON**. |
| 500, terminal: `password authentication failed` | Password di `.env` salah. Perbaiki, lalu jalankan ulang server. |
| 500, terminal: `database "body_gym" does not exist` | Database belum dibuat. Ulangi langkah membuat database. |

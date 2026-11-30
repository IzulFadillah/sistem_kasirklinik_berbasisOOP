import random
import sqlite3


class DatabaseKlinik:
    def __init__(self, db_name="klinik_pbo.db"):
        self.__db_name = db_name
        self.init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.__db_name)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db(self):
        conn = self._get_connection()
        cursor = conn.cursor()

        # 1. Tabel Akun Pasien
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS akun_pasien (
                id_pasien TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                nama_pasien TEXT NOT NULL,
                jenis_pasien TEXT NOT NULL CHECK(jenis_pasien IN ('Pasien Umum', 'Pasien BPJS', 'Pasien Asuransi')),
                no_kartu TEXT DEFAULT NULL
            )
        """)

        # 2. Tabel Riwayat Transaksi Kasir
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transaksi (
                no_nota INTEGER PRIMARY KEY AUTOINCREMENT,
                id_pasien TEXT NOT NULL,
                biaya_tindakan REAL NOT NULL,
                biaya_obat REAL NOT NULL,
                total_bayar REAL NOT NULL,
                tgl_transaksi TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_pasien) REFERENCES akun_pasien(id_pasien) ON DELETE CASCADE
            )
        """)

        # Bersihkan akun template lama (bpjs/asuransi/umum) jika masih tersisa dari versi sebelumnya
        cursor.execute("DELETE FROM akun_pasien WHERE username IN ('bpjs', 'asuransi', 'umum')")

        # 3. Isi 4 pasien default (Nancy, Alwan, Samudra, Izul) dengan password '123'
        cursor.execute("""
            SELECT COUNT(*) FROM akun_pasien
            WHERE LOWER(nama_pasien) IN ('nancy', 'alwan', 'samudra', 'izul')
        """)
        if cursor.fetchone()[0] == 0:
            akun_default = [
                ("P-001", "nancy", "123", "Nancy", "Pasien BPJS", "000482915"),
                ("P-002", "alwan", "123", "Alwan", "Pasien Asuransi", "POL-739204"),
                ("P-003", "samudra", "123", "Samudra", "Pasien Umum", None),
                ("P-004", "izul", "123", "Izul", "Pasien BPJS", "000918274"),
            ]
            cursor.executemany("""
                INSERT OR IGNORE INTO akun_pasien (id_pasien, username, password, nama_pasien, jenis_pasien, no_kartu)
                VALUES (?, ?, ?, ?, ?, ?)
            """, akun_default)

        conn.commit()
        cursor.close()
        conn.close()

    def login_pasien(self, nama_input, password):
        """Mengecek login berdasarkan Nama Pasien yang terdaftar dan Password."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM akun_pasien
            WHERE LOWER(nama_pasien) = LOWER(?)
              AND password = ?
        """, (nama_input.strip(), password.strip()))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return dict(row) if row else None

    def _generate_id_pasien(self, cursor):
        cursor.execute("SELECT id_pasien FROM akun_pasien")
        max_num = 0
        for row in cursor.fetchall():
            val = row["id_pasien"]
            if val and val.startswith("P-"):
                try:
                    num = int(val.split("-")[1])
                    if num > max_num:
                        max_num = num
                except (IndexError, ValueError):
                    pass
        return f"P-{max_num + 1:03d}"

    def _generate_no_kartu_random(self, cursor, jenis_pasien):
        while True:
            if jenis_pasien == "Pasien BPJS":
                nomor = f"000{random.randint(100000, 999999)}"
            else:
                nomor = f"POL-{random.randint(100000, 999999)}"

            cursor.execute("SELECT 1 FROM akun_pasien WHERE no_kartu = ?", (nomor,))
            if not cursor.fetchone():
                return nomor

    def daftar_pasien_baru(self, nama_pasien, password="123"):
        """Mendaftarkan pasien baru secara default sebagai Pasien Umum."""
        nama_clean = nama_pasien.strip()
        pass_clean = password.strip() or "123"

        if not nama_clean:
            return False, "Nama pasien wajib diisi!"

        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT 1 FROM akun_pasien WHERE LOWER(nama_pasien) = LOWER(?)", (nama_clean,))
            if cursor.fetchone():
                cursor.close()
                conn.close()
                return False, f"Nama '{nama_clean}' sudah terdaftar!"

            id_baru = self._generate_id_pasien(cursor)
            username_baru = f"{nama_clean.lower().replace(' ', '_')}_{id_baru.lower()}"

            cursor.execute("""
                INSERT INTO akun_pasien (id_pasien, username, password, nama_pasien, jenis_pasien, no_kartu)
                VALUES (?, ?, ?, ?, 'Pasien Umum', NULL)
            """, (id_baru, username_baru, pass_clean, nama_clean))

            conn.commit()
            cursor.close()
            conn.close()
            return True, f"Berhasil daftar! Silakan login dengan nama '{nama_clean}'."
        except sqlite3.Error as err:
            return False, f"Gagal mendaftar: {err}"

    def upgrade_kepesertaan(self, id_pasien, jenis_baru):
        """Mengubah Pasien Umum menjadi Pasien BPJS atau Pasien Asuransi dengan nomor acak."""
        if jenis_baru not in ("Pasien BPJS", "Pasien Asuransi"):
            return None

        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            no_kartu_acak = self._generate_no_kartu_random(cursor, jenis_baru)
            cursor.execute("""
                UPDATE akun_pasien
                SET jenis_pasien = ?, no_kartu = ?
                WHERE id_pasien = ?
            """, (jenis_baru, no_kartu_acak, id_pasien))

            conn.commit()

            cursor.execute("SELECT * FROM akun_pasien WHERE id_pasien = ?", (id_pasien,))
            row = cursor.fetchone()
            cursor.close()
            conn.close()
            return dict(row) if row else None
        except sqlite3.Error as err:
            print(f"SQLite Upgrade Error: {err}")
            return None

    def simpan_transaksi(self, id_pasien, biaya_tindakan, biaya_obat, total_bayar):
        """Menyimpan transaksi tagihan pasien yang sedang login ke SQLite."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO transaksi (id_pasien, biaya_tindakan, biaya_obat, total_bayar)
                VALUES (?, ?, ?, ?)
            """, (id_pasien, biaya_tindakan, biaya_obat, total_bayar))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except sqlite3.Error as err:
            print(f"SQLite Error: {err}")
            return False
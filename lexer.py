"""
=============================================================
  LEXER - Analisis Leksikal Bahasa Indonesia
=============================================================
  Tugasnya: memecah kalimat input menjadi token-token.
  Setiap token memiliki tipe dan nilai.
=============================================================
"""

import re
from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional


class TokenType(Enum):
    # Tipe kata
    KATA_BENDA     = auto()   # noun
    KATA_KERJA     = auto()   # verb
    KATA_SIFAT     = auto()   # adjective
    KATA_KETERANGAN= auto()   # adverb
    KATA_GANTI     = auto()   # pronoun
    KATA_SAMBUNG   = auto()   # conjunction
    KATA_DEPAN     = auto()   # preposition
    KATA_TANYA     = auto()   # question word
    KATA_NEGASI    = auto()   # negation
    KATA_MODAL     = auto()   # modal verb
    ANGKA          = auto()   # number
    TANDA_BACA     = auto()   # punctuation
    TIDAK_DIKENAL  = auto()   # unknown


@dataclass
class Token:
    tipe: TokenType
    nilai: str
    posisi: int

    def __repr__(self):
        return f"Token({self.tipe.name}, '{self.nilai}', pos={self.posisi})"


# ──────────────────────────────────────────────────────────
#  Kamus klasifikasi kata Indonesia
# ──────────────────────────────────────────────────────────

KATA_GANTI_SET = {
    "saya", "aku", "kamu", "kau", "anda", "dia", "ia",
    "mereka", "kami", "kita", "kalian", "beliau",
}

KATA_TANYA_SET = {
    "apa", "siapa", "dimana", "di mana", "kemana", "ke mana",
    "mengapa", "kenapa", "bagaimana", "kapan", "berapa",
}

KATA_NEGASI_SET = {
    "tidak", "tak", "bukan", "jangan", "belum", "tiada",
}

KATA_MODAL_SET = {
    "bisa", "dapat", "boleh", "harus", "mau", "ingin",
    "mungkin", "perlu", "wajib", "mampu",
}

KATA_SAMBUNG_SET = {
    "dan", "atau", "tetapi", "tapi", "namun", "karena",
    "sebab", "supaya", "agar", "jika", "kalau", "ketika",
    "sehingga", "maka", "bahwa", "sedangkan", "walaupun",
    "meskipun", "lalu", "kemudian", "setelah", "sebelum",
}

KATA_DEPAN_SET = {
    "di", "ke", "dari", "pada", "untuk", "dengan", "tentang",
    "oleh", "dalam", "antara", "sampai", "sejak", "terhadap",
    "kepada", "bagi", "menuju",
}

KATA_KETERANGAN_SET = {
    "sangat", "sekali", "juga", "sudah", "sudah", "belum",
    "selalu", "sering", "jarang", "pernah", "segera", "cepat",
    "lambat", "masih", "lagi", "terlalu", "agak", "cukup",
    "selalu", "paling", "lebih", "kurang", "hampir", "bahkan",
    "hanya", "saja", "pun", "sudah",
}

KATA_SIFAT_SET = {
    "baik", "buruk", "besar", "kecil", "panjang", "pendek",
    "tinggi", "rendah", "cantik", "tampan", "jelek", "indah",
    "bagus", "enak", "pahit", "manis", "asam", "asin", "pedas",
    "dingin", "panas", "hangat", "baru", "lama", "tua", "muda",
    "sehat", "sakit", "pintar", "bodoh", "rajin", "malas",
    "senang", "sedih", "takut", "berani", "kuat", "lemah",
    "bersih", "kotor", "ramai", "sepi", "dekat", "jauh",
    "mudah", "susah", "sulit", "gampang",
}

KATA_KERJA_SET = {
    "makan", "minum", "tidur", "bangun", "pergi", "datang",
    "beli", "membeli", "jual", "menjual", "baca", "membaca",
    "tulis", "menulis", "bicara", "berbicara", "dengar",
    "mendengar", "lihat", "melihat", "kerja", "bekerja",
    "belajar", "mengajar", "masak", "memasak", "cuci",
    "mencuci", "mandi", "main", "bermain", "lari", "berlari",
    "duduk", "berdiri", "jalan", "berjalan", "naik",
    "turun", "ambil", "mengambil", "bawa", "membawa",
    "taruh", "menaruh", "cari", "mencari", "temukan",
    "bertemu", "bayar", "membayar", "tolong", "membantu",
    "tanya", "bertanya", "jawab", "menjawab", "suka",
    "cinta", "kasih", "beri", "memberi", "terima", "menerima",
    "pulang", "tinggal", "hidup", "mati", "lahir",
    "mencoba", "ingin", "mau", "pikir", "rasa", "dengar",
    "tau", "tahu", "mengetahui", "ingat", "lupa", "harap",
    "tunggu", "menunggu", "sayang", "ada", "adalah",
}

KATA_BENDA_SET = {
    "rumah", "sekolah", "kantor", "pasar", "jalan", "kota",
    "desa", "negara", "dunia", "langit", "bumi", "air",
    "api", "tanah", "udara", "pohon", "bunga", "buah",
    "makanan", "minuman", "baju", "celana", "sepatu",
    "buku", "pensil", "meja", "kursi", "pintu", "jendela",
    "mobil", "motor", "sepeda", "pesawat", "kapal", "kereta",
    "ayah", "ibu", "kakak", "adik", "anak", "keluarga",
    "teman", "guru", "dokter", "polisi", "petani",
    "uang", "harga", "waktu", "hari", "minggu", "bulan",
    "tahun", "pagi", "siang", "sore", "malam",
    "nama", "tempat", "hal", "cara", "masalah",
    "pekerjaan", "kesehatan", "pendidikan",
    "nasi", "sayur", "ikan", "ayam", "daging",
    "kopi", "teh", "susu",
    "kata", "kalimat", "bahasa", "cerita",
    "orang", "manusia",
}


class Lexer:
    """
    Memecah string kalimat Indonesia menjadi daftar Token.
    """

    def __init__(self, teks: str):
        self.teks = teks.lower().strip()
        self.tokens: List[Token] = []
        self.log: List[str] = []

    def analisis(self) -> List[Token]:
        """Jalankan analisis leksikal, kembalikan daftar token."""
        self.tokens = []
        self.log = []

        # Pisahkan tanda baca dari kata
        pola = r"[^\w\s]|\w+"
        cocok_list = list(re.finditer(pola, self.teks))

        self.log.append("=== ANALISIS LEKSIKAL ===")
        self.log.append(f"Input  : \"{self.teks}\"")
        self.log.append("-" * 40)

        for cocok in cocok_list:
            kata = cocok.group()
            posisi = cocok.start()
            tipe = self._klasifikasi(kata)
            token = Token(tipe, kata, posisi)
            self.tokens.append(token)
            self.log.append(f"  [{posisi:>3}] {kata:<20} → {tipe.name}")

        self.log.append("-" * 40)
        self.log.append(f"Total token: {len(self.tokens)}")
        return self.tokens

    def _klasifikasi(self, kata: str) -> TokenType:
        """Tentukan tipe token dari sebuah kata."""
        if re.fullmatch(r"\d+", kata):
            return TokenType.ANGKA
        if re.fullmatch(r"[^\w\s]", kata):
            return TokenType.TANDA_BACA
        if kata in KATA_GANTI_SET:
            return TokenType.KATA_GANTI
        if kata in KATA_TANYA_SET:
            return TokenType.KATA_TANYA
        if kata in KATA_NEGASI_SET:
            return TokenType.KATA_NEGASI
        if kata in KATA_MODAL_SET:
            return TokenType.KATA_MODAL
        if kata in KATA_SAMBUNG_SET:
            return TokenType.KATA_SAMBUNG
        if kata in KATA_DEPAN_SET:
            return TokenType.KATA_DEPAN
        if kata in KATA_KETERANGAN_SET:
            return TokenType.KATA_KETERANGAN
        if kata in KATA_SIFAT_SET:
            return TokenType.KATA_SIFAT
        if kata in KATA_KERJA_SET:
            return TokenType.KATA_KERJA
        if kata in KATA_BENDA_SET:
            return TokenType.KATA_BENDA
        return TokenType.TIDAK_DIKENAL

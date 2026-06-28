"""
=============================================================
  TRANSLATOR - Penerjemah Indonesia → Sunda
=============================================================
  Tugasnya: berjalan melintasi AST dari Parser, lalu
  menerjemahkan setiap node menggunakan kamus kata dan
  aturan morfologi Sunda.
=============================================================
"""

from typing import List, Optional
from lexer import TokenType, Token
from parser import (NodeKalimat, NodeFrase, NodeToken, Node)


# ══════════════════════════════════════════════════════════
#  KAMUS INDONESIA → SUNDA
#  (Sunda Lemes / Halus — tingkat kesopanan sedang)
# ══════════════════════════════════════════════════════════

KAMUS: dict[str, str] = {
    # ── Kata Ganti ──────────────────────────────────────
    "saya"      : "abdi",
    "aku"       : "abdi",
    "kamu"      : "anjeun",
    "kau"       : "anjeun",
    "anda"      : "anjeun",
    "dia"       : "manéhna",
    "ia"        : "manéhna",
    "mereka"    : "maranéhna",
    "kami"      : "urang",
    "kita"      : "urang sadayana",
    "kalian"    : "maranéh",
    "beliau"    : "anjeunna",

    # ── Kata Tanya ──────────────────────────────────────
    "apa"       : "naon",
    "siapa"     : "saha",
    "dimana"    : "di mana",
    "di mana"   : "di mana",
    "kemana"    : "ka mana",
    "ke mana"   : "ka mana",
    "mengapa"   : "naha",
    "kenapa"    : "naha",
    "bagaimana" : "kumaha",
    "kapan"     : "iraha",
    "berapa"    : "sabaraha",

    # ── Kata Negasi ──────────────────────────────────────
    "tidak"     : "henteu",
    "tak"       : "henteu",
    "bukan"     : "lain",
    "jangan"    : "ulah",
    "belum"     : "can",
    "tiada"     : "taya",

    # ── Kata Modal ──────────────────────────────────────
    "bisa"      : "bisa",
    "dapat"     : "tiasa",
    "boleh"     : "meunang",
    "harus"     : "kudu",
    "mau"       : "hayang",
    "ingin"     : "hayang",
    "mungkin"   : "meureun",
    "perlu"     : "perlu",
    "wajib"     : "wajib",
    "mampu"     : "mampu",

    # ── Kata Kerja ──────────────────────────────────────
    "makan"     : "dahar",
    "minum"     : "nginum",
    "tidur"     : "kulem",
    "bangun"    : "hudang",
    "pergi"     : "indit",
    "datang"    : "datang",
    "beli"      : "meuli",
    "membeli"   : "meuli",
    "jual"      : "ngajual",
    "menjual"   : "ngajual",
    "baca"      : "maca",
    "membaca"   : "maca",
    "tulis"     : "nulis",
    "menulis"   : "nulis",
    "bicara"    : "nyarita",
    "berbicara" : "nyarita",
    "dengar"    : "ngadangu",
    "mendengar" : "ngadangu",
    "lihat"     : "ningali",
    "melihat"   : "ningali",
    "kerja"     : "digawe",
    "bekerja"   : "digawe",
    "belajar"   : "diajar",
    "mengajar"  : "ngajar",
    "masak"     : "masak",
    "memasak"   : "masak",
    "cuci"      : "ngumbah",
    "mencuci"   : "ngumbah",
    "mandi"     : "mandi",
    "main"      : "ulin",
    "bermain"   : "ulin",
    "lari"      : "lumpat",
    "berlari"   : "lumpat",
    "duduk"     : "diuk",
    "berdiri"   : "nangtung",
    "jalan"     : "leumpang",
    "berjalan"  : "leumpang",
    "naik"      : "naék",
    "turun"     : "turun",
    "ambil"     : "candak",
    "mengambil" : "candak",
    "bawa"      : "mawa",
    "membawa"   : "mawa",
    "taruh"     : "simpen",
    "menaruh"   : "simpen",
    "cari"      : "néangan",
    "mencari"   : "néangan",
    "temukan"   : "manggihan",
    "bertemu"   : "papanggih",
    "bayar"     : "mayar",
    "membayar"  : "mayar",
    "tolong"    : "tulung",
    "membantu"  : "mantuan",
    "tanya"     : "nanya",
    "bertanya"  : "nanya",
    "jawab"     : "ngajawab",
    "menjawab"  : "ngajawab",
    "suka"      : "resep",
    "cinta"     : "cinta",
    "kasih"     : "nyaah",
    "beri"      : "masihan",
    "memberi"   : "masihan",
    "terima"    : "narima",
    "menerima"  : "narima",
    "pulang"    : "mulang",
    "tinggal"   : "cicing",
    "hidup"     : "hirup",
    "mati"      : "maot",
    "lahir"     : "lahir",
    "mencoba"   : "nyobian",
    "pikir"     : "pikir",
    "rasa"      : "karasa",
    "tau"       : "nyaho",
    "tahu"      : "nyaho",
    "mengetahui": "nyaho",
    "ingat"     : "inget",
    "lupa"      : "poho",
    "harap"     : "miharep",
    "tunggu"    : "antosan",
    "menunggu"  : "antosan",
    "sayang"    : "nyaah",
    "ada"       : "aya",
    "adalah"    : "nyaéta",

    # ── Kata Benda ──────────────────────────────────────
    "rumah"     : "imah",
    "sekolah"   : "sakola",
    "kantor"    : "kantor",
    "pasar"     : "pasar",
    "jalan"     : "jalan",
    "kota"      : "kota",
    "desa"      : "désa",
    "negara"    : "nagara",
    "dunia"     : "dunya",
    "langit"    : "langit",
    "bumi"      : "bumi",
    "air"       : "cai",
    "api"       : "seuneu",
    "tanah"     : "taneuh",
    "udara"     : "hawa",
    "pohon"     : "tangkal",
    "bunga"     : "kembang",
    "buah"      : "buah",
    "makanan"   : "dahareun",
    "minuman"   : "inuman",
    "baju"      : "baju",
    "celana"    : "calana",
    "sepatu"    : "sapatu",
    "buku"      : "buku",
    "pensil"    : "potlot",
    "meja"      : "méja",
    "kursi"     : "korsi",
    "pintu"     : "panto",
    "jendela"   : "jandéla",
    "mobil"     : "mobil",
    "motor"     : "motor",
    "sepeda"    : "sapéda",
    "pesawat"   : "kapal udara",
    "kapal"     : "kapal",
    "kereta"    : "karéta",
    "ayah"      : "bapa",
    "ibu"       : "ibu",
    "kakak"     : "lanceuk",
    "adik"      : "adi",
    "anak"      : "budak",
    "keluarga"  : "kulawarga",
    "teman"     : "babaturan",
    "guru"      : "guru",
    "dokter"    : "dokter",
    "polisi"    : "polisi",
    "petani"    : "patani",
    "uang"      : "duit",
    "harga"     : "harga",
    "waktu"     : "waktu",
    "hari"      : "poé",
    "minggu"    : "minggu",
    "bulan"     : "bulan",
    "tahun"     : "taun",
    "pagi"      : "isuk",
    "siang"     : "beurang",
    "sore"      : "soré",
    "malam"     : "peuting",
    "nama"      : "ngaran",
    "tempat"    : "tempat",
    "hal"       : "hal",
    "cara"      : "cara",
    "masalah"   : "masalah",
    "pekerjaan" : "pagawéan",
    "kesehatan" : "kasehatan",
    "pendidikan": "atikan",
    "nasi"      : "sangu",
    "sayur"     : "sayur",
    "ikan"      : "lauk",
    "ayam"      : "hayam",
    "daging"    : "daging",
    "kopi"      : "kopi",
    "teh"       : "téh",
    "susu"      : "susu",
    "kata"      : "kecap",
    "kalimat"   : "kalimah",
    "bahasa"    : "basa",
    "cerita"    : "carita",
    "orang"     : "jalma",
    "manusia"   : "manusa",

    # ── Kata Sifat ──────────────────────────────────────
    "baik"      : "hadé",
    "buruk"     : "goréng",
    "besar"     : "gedé",
    "kecil"     : "leutik",
    "panjang"   : "panjang",
    "pendek"    : "pondok",
    "tinggi"    : "luhur",
    "rendah"    : "handap",
    "cantik"    : "geulis",
    "tampan"    : "kasép",
    "jelek"     : "goreng",
    "indah"     : "éndah",
    "bagus"     : "alus",
    "enak"      : "ngeunah",
    "pahit"     : "pait",
    "manis"     : "amis",
    "asam"      : "haseum",
    "asin"      : "asin",
    "pedas"     : "pedes",
    "dingin"    : "tiis",
    "panas"     : "panas",
    "hangat"    : "haneut",
    "baru"      : "anyar",
    "lama"      : "lila",
    "tua"       : "sepuh",
    "muda"      : "ngora",
    "sehat"     : "séhat",
    "sakit"     : "gering",
    "pintar"    : "pinter",
    "bodoh"     : "bodo",
    "rajin"     : "rajin",
    "malas"     : "males",
    "senang"    : "senang",
    "sedih"     : "sedih",
    "takut"     : "sieun",
    "berani"    : "wani",
    "kuat"      : "kuat",
    "lemah"     : "lemah",
    "bersih"    : "beresih",
    "kotor"     : "kotor",
    "ramai"     : "rame",
    "sepi"      : "sepi",
    "dekat"     : "deukeut",
    "jauh"      : "jauh",
    "mudah"     : "gampang",
    "susah"     : "hésé",
    "sulit"     : "hésé",
    "gampang"   : "gampang",

    # ── Kata Keterangan ──────────────────────────────────
    "sangat"    : "pisan",
    "sekali"    : "pisan",
    "juga"      : "ogé",
    "sudah"     : "geus",
    "selalu"    : "salawasna",
    "sering"    : "mindeng",
    "jarang"    : "jarang",
    "pernah"    : "kungsi",
    "segera"    : "geura",
    "cepat"     : "gancang",
    "lambat"    : "lalaunan",
    "masih"     : "masih",
    "lagi"      : "deui",
    "terlalu"   : "teuing",
    "agak"      : "rada",
    "cukup"     : "cukup",
    "paling"    : "pangna",
    "lebih"     : "leuwih",
    "kurang"    : "kurang",
    "hampir"    : "ampir",
    "bahkan"    : "malah",
    "hanya"     : "ngan",
    "saja"      : "waé",
    "pun"       : "ogé",

    # ── Kata Depan ───────────────────────────────────────
    "di"        : "di",
    "ke"        : "ka",
    "dari"      : "ti",
    "pada"      : "dina",
    "untuk"     : "pikeun",
    "dengan"    : "jeung",
    "tentang"   : "ngeunaan",
    "oleh"      : "ku",
    "dalam"     : "dina",
    "antara"    : "antara",
    "sampai"    : "nepi",
    "sejak"     : "ti",
    "terhadap"  : "kana",
    "kepada"    : "ka",
    "bagi"      : "pikeun",
    "menuju"    : "ka arah",

    # ── Kata Sambung ─────────────────────────────────────
    "dan"       : "jeung",
    "atau"      : "atawa",
    "tetapi"    : "tapi",
    "tapi"      : "tapi",
    "namun"     : "tapi",
    "karena"    : "lantaran",
    "sebab"     : "sabab",
    "supaya"    : "supaya",
    "agar"      : "supaya",
    "jika"      : "lamun",
    "kalau"     : "lamun",
    "ketika"    : "waktu",
    "sehingga"  : "nepi ka",
    "maka"      : "mangka",
    "bahwa"     : "yén",
    "sedangkan" : "sedengkeun",
    "walaupun"  : "sanajan",
    "meskipun"  : "sanajan",
    "lalu"      : "tuluy",
    "kemudian"  : "tuluy",
    "setelah"   : "sanggeus",
    "sebelum"   : "saméméh",
}


# ══════════════════════════════════════════════════════════
#  TRANSLATOR
# ══════════════════════════════════════════════════════════

class Translator:
    """
    Berjalan melintasi AST dari Parser dan menerjemahkan
    setiap token ke Bahasa Sunda.
    """

    def __init__(self):
        self.log: List[str] = []

    def terjemahkan(self, node_kalimat: NodeKalimat) -> str:
        """
        Terjemahkan NodeKalimat menjadi string Bahasa Sunda.
        Urutan: Subjek → Predikat → Objek → Keterangan
        """
        self.log = []
        self.log.append("=== PROSES PENERJEMAHAN ===")

        bagian: List[str] = []

        # Subjek
        if node_kalimat.subjek:
            s = self._terjemahkan_frase(node_kalimat.subjek)
            if s:
                bagian.append(s)

        # Predikat
        if node_kalimat.predikat:
            p = self._terjemahkan_frase(node_kalimat.predikat)
            if p:
                bagian.append(p)

        # Objek
        if node_kalimat.objek:
            o = self._terjemahkan_frase(node_kalimat.objek)
            if o:
                bagian.append(o)

        # Keterangan
        for ket in node_kalimat.keterangan:
            k = self._terjemahkan_frase(ket)
            if k:
                bagian.append(k)

        hasil = " ".join(bagian).strip()

        # Tanda baca
        if node_kalimat.tanda_baca:
            hasil += node_kalimat.tanda_baca.nilai

        # Kapitalisasi
        if hasil:
            hasil = hasil[0].upper() + hasil[1:]

        self.log.append(f"Hasil terjemahan: \"{hasil}\"")
        return hasil

    def _terjemahkan_frase(self, frase: Node) -> str:
        """Rekursif terjemahkan semua node dalam frase."""
        if isinstance(frase, NodeToken):
            return self._terjemahkan_token(frase.token)

        if isinstance(frase, NodeFrase):
            bagian = []
            for anak in frase.anak:
                t = self._terjemahkan_frase(anak)
                if t:
                    bagian.append(t)
            return " ".join(bagian)

        return ""

    def _terjemahkan_token(self, token: Token) -> str:
        """Terjemahkan satu token menggunakan kamus."""
        if token.tipe == TokenType.TANDA_BACA:
            return ""
        if token.tipe == TokenType.ANGKA:
            return token.nilai

        kata = token.nilai.lower()
        hasil = KAMUS.get(kata, token.nilai)  # fallback ke kata asli
        self.log.append(f"  {kata} → {hasil}")
        return hasil

    def terjemahkan_kata(self, kata: str) -> str:
        """Terjemahkan satu kata secara langsung (tanpa AST)."""
        return KAMUS.get(kata.lower(), kata)

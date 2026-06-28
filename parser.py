"""
=============================================================
  PARSER - Analisis Sintaksis (Pembentuk AST)
=============================================================
  Tugasnya: menerima daftar token dari Lexer, lalu menyusun
  struktur pohon (AST = Abstract Syntax Tree) yang
  merepresentasikan frase-frase dalam kalimat.
=============================================================
"""

from dataclasses import dataclass, field
from typing import List, Optional
from lexer import Token, TokenType


# ──────────────────────────────────────────────────────────
#  Node-node pohon sintaksis
# ──────────────────────────────────────────────────────────

@dataclass
class Node:
    """Node dasar dalam AST."""
    tipe: str

    def __repr__(self):
        return f"Node({self.tipe})"


@dataclass
class NodeToken(Node):
    """Node yang membungkus satu token."""
    token: Token

    def __repr__(self):
        return f"NodeToken({self.token.nilai!r})"


@dataclass
class NodeFrase(Node):
    """Node untuk sebuah frase (NP, VP, AP, dsb)."""
    anak: List = field(default_factory=list)

    def tambah(self, node):
        self.anak.append(node)

    def __repr__(self):
        return f"NodeFrase({self.tipe}, anak={len(self.anak)})"


@dataclass
class NodeKalimat(Node):
    """Node akar kalimat."""
    subjek:    Optional[NodeFrase] = None
    predikat:  Optional[NodeFrase] = None
    objek:     Optional[NodeFrase] = None
    pelengkap: Optional[NodeFrase] = None
    keterangan: List[NodeFrase]    = field(default_factory=list)
    tanda_baca: Optional[Token]    = None
    jenis: str = "deklaratif"  # deklaratif | interogatif | imperatif | negatif

    def __repr__(self):
        return (f"NodeKalimat(jenis={self.jenis}, "
                f"S={self.subjek is not None}, "
                f"P={self.predikat is not None}, "
                f"O={self.objek is not None})")


# ──────────────────────────────────────────────────────────
#  Parser Rekursif-Turun
# ──────────────────────────────────────────────────────────

class Parser:
    """
    Recursive-Descent Parser sederhana untuk Bahasa Indonesia.
    Menghasilkan NodeKalimat sebagai akar AST.
    """

    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.posisi = 0
        self.log: List[str] = []

    # ── Navigasi token ──────────────────────────────────

    def _sekarang(self) -> Optional[Token]:
        if self.posisi < len(self.tokens):
            return self.tokens[self.posisi]
        return None

    def _lihat_depan(self, langkah=1) -> Optional[Token]:
        idx = self.posisi + langkah
        if idx < len(self.tokens):
            return self.tokens[idx]
        return None

    def _maju(self) -> Optional[Token]:
        token = self._sekarang()
        self.posisi += 1
        return token

    def _cek_tipe(self, *tipe_list) -> bool:
        t = self._sekarang()
        return t is not None and t.tipe in tipe_list

    # ── Aturan Produksi ─────────────────────────────────

    def parse(self) -> NodeKalimat:
        """Titik masuk parser: parse satu kalimat."""
        self.log = []
        self.log.append("=== ANALISIS SINTAKSIS ===")
        node = self._kalimat()
        self.log.append(f"Hasil: {node}")
        return node

    def _kalimat(self) -> NodeKalimat:
        """
        Produksi kalimat:
          Kalimat → [Subjek] Predikat [Objek] [Pelengkap] [Keterangan]* [TandaBaca]
        """
        self.log.append("→ Parse kalimat")
        kalimat = NodeKalimat(tipe="Kalimat")

        # Deteksi jenis kalimat
        if self._mengandung_tanya():
            kalimat.jenis = "interogatif"
        elif self._mengandung_negasi_awal():
            kalimat.jenis = "imperatif_negatif"
        elif self._token_pertama_adalah(TokenType.KATA_NEGASI):
            kalimat.jenis = "negatif"

        # Skip keterangan awal (misalnya "kemarin", "di sana")
        while self._cek_tipe(TokenType.KATA_DEPAN):
            ket = self._frase_keterangan()
            kalimat.keterangan.append(ket)

        # Subjek
        if self._cek_tipe(TokenType.KATA_GANTI, TokenType.KATA_BENDA):
            kalimat.subjek = self._frase_nominal()
            self.log.append(f"  Subjek ditemukan: {kalimat.subjek}")

        # Kata negasi (tidak, bukan, jangan, dsb)
        if self._cek_tipe(TokenType.KATA_NEGASI):
            neg_token = self._maju()
            neg_node = NodeFrase(tipe="FrasaNegasi")
            neg_node.tambah(NodeToken(tipe="Token", token=neg_token))
            if kalimat.jenis == "deklaratif":
                kalimat.jenis = "negatif"

            # Predikat setelah negasi
            if self._cek_tipe(TokenType.KATA_KERJA, TokenType.KATA_MODAL):
                predikat = self._frase_verbal()
                predikat.anak.insert(0, neg_node)
                kalimat.predikat = predikat
                self.log.append(f"  Predikat (negasi) ditemukan: {kalimat.predikat}")
            else:
                kalimat.predikat = neg_node
        # Predikat normal
        elif self._cek_tipe(TokenType.KATA_KERJA, TokenType.KATA_MODAL):
            kalimat.predikat = self._frase_verbal()
            self.log.append(f"  Predikat ditemukan: {kalimat.predikat}")

        # Objek
        if self._cek_tipe(TokenType.KATA_BENDA, TokenType.KATA_GANTI, TokenType.KATA_TANYA):
            kalimat.objek = self._frase_nominal()
            self.log.append(f"  Objek ditemukan: {kalimat.objek}")

        # Keterangan sisa
        while self._cek_tipe(TokenType.KATA_DEPAN, TokenType.KATA_KETERANGAN,
                              TokenType.KATA_SAMBUNG):
            ket = self._frase_keterangan()
            kalimat.keterangan.append(ket)
            self.log.append(f"  Keterangan ditemukan: {ket}")

        # Tanda baca
        if self._cek_tipe(TokenType.TANDA_BACA):
            kalimat.tanda_baca = self._maju()

        # Kata yang tidak cocok dengan aturan → tetap disimpan
        while self._sekarang() is not None and not self._cek_tipe(TokenType.TANDA_BACA):
            sisa = self._maju()
            if sisa:
                extra = NodeFrase(tipe="Sisa")
                extra.tambah(NodeToken(tipe="Token", token=sisa))
                kalimat.keterangan.append(extra)

        if kalimat.tanda_baca is None and self._cek_tipe(TokenType.TANDA_BACA):
            kalimat.tanda_baca = self._maju()

        return kalimat

    def _frase_nominal(self) -> NodeFrase:
        """FrasaNominal → (KataGanti | KataBenda) [KataSifat]*"""
        self.log.append("  → Parse Frase Nominal")
        frase = NodeFrase(tipe="FrasaNominal")
        inti = self._maju()
        if inti:
            frase.tambah(NodeToken(tipe="Inti", token=inti))

        # Modifikator sifat
        while self._cek_tipe(TokenType.KATA_SIFAT):
            mod = self._maju()
            if mod:
                frase.tambah(NodeToken(tipe="Modifikator", token=mod))

        return frase

    def _frase_verbal(self) -> NodeFrase:
        """FrasaVerbal → [KataModal] KataKerja [KataKeterangan]*"""
        self.log.append("  → Parse Frase Verbal")
        frase = NodeFrase(tipe="FrasaVerbal")

        if self._cek_tipe(TokenType.KATA_MODAL):
            modal = self._maju()
            if modal:
                frase.tambah(NodeToken(tipe="Modal", token=modal))

        if self._cek_tipe(TokenType.KATA_KERJA):
            kerja = self._maju()
            if kerja:
                frase.tambah(NodeToken(tipe="Verba", token=kerja))

        while self._cek_tipe(TokenType.KATA_KETERANGAN):
            ket = self._maju()
            if ket:
                frase.tambah(NodeToken(tipe="Keterangan", token=ket))

        return frase

    def _frase_keterangan(self) -> NodeFrase:
        """FrasaKeterangan → [KataDepan] KataBenda | KataKeterangan | KataSambung ..."""
        self.log.append("  → Parse Frase Keterangan")
        frase = NodeFrase(tipe="FrasaKeterangan")

        while self._cek_tipe(TokenType.KATA_DEPAN, TokenType.KATA_KETERANGAN,
                              TokenType.KATA_SAMBUNG):
            token = self._maju()
            if token:
                frase.tambah(NodeToken(tipe="Token", token=token))

            if self._cek_tipe(TokenType.KATA_BENDA, TokenType.KATA_GANTI):
                nb = self._maju()
                if nb:
                    frase.tambah(NodeToken(tipe="Token", token=nb))

        return frase

    # ── Utilitas ────────────────────────────────────────

    def _mengandung_tanya(self) -> bool:
        return any(t.tipe == TokenType.KATA_TANYA for t in self.tokens)

    def _mengandung_negasi_awal(self) -> bool:
        non_punctuation = [t for t in self.tokens if t.tipe != TokenType.TANDA_BACA]
        return bool(non_punctuation and non_punctuation[0].tipe == TokenType.KATA_NEGASI
                    and non_punctuation[0].nilai == "jangan")

    def _token_pertama_adalah(self, tipe: TokenType) -> bool:
        non_punctuation = [t for t in self.tokens if t.tipe != TokenType.TANDA_BACA]
        return bool(non_punctuation and non_punctuation[0].tipe == tipe)

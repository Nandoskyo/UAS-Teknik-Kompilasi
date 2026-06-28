"""
=============================================================
  COMPILER TRANSLATOR — Bahasa Indonesia → Bahasa Sunda
=============================================================
  Pipeline: Teks → Lexer → Parser → Translator → Hasil
=============================================================
"""

import sys
import json
from lexer import Lexer
from parser import Parser
from translator import Translator


class CompilerTranslator:
    """
    Kelas utama yang mengorkestrasikan seluruh pipeline
    kompilasi dan penerjemahan.
    """

    def __init__(self, verbose: bool = False):
        self.verbose = verbose

    def kompilasi(self, teks: str) -> dict:
        """
        Proses lengkap dari teks Indonesia ke Sunda.

        Mengembalikan dict dengan:
          - input       : teks asli
          - tokens      : daftar token
          - ast         : representasi AST
          - output      : hasil terjemahan Sunda
          - log_lexer   : log analisis leksikal
          - log_parser  : log analisis sintaksis
          - log_trans   : log penerjemahan
          - jenis_kalimat: jenis kalimat yang terdeteksi
        """
        # ── FASE 1: Analisis Leksikal ─────────────────────
        lexer = Lexer(teks)
        tokens = lexer.analisis()

        # ── FASE 2: Analisis Sintaksis ────────────────────
        parser = Parser(tokens)
        ast = parser.parse()

        # ── FASE 3: Penerjemahan ──────────────────────────
        translator = Translator()
        hasil = translator.terjemahkan(ast)

        # Representasi token untuk output
        token_list = [
            {
                "nilai" : t.nilai,
                "tipe"  : t.tipe.name,
                "posisi": t.posisi
            }
            for t in tokens
        ]

        # Representasi AST untuk tampilan
        ast_dict = self._ast_ke_dict(ast)

        return {
            "input"          : teks,
            "output"         : hasil,
            "jenis_kalimat"  : ast.jenis,
            "tokens"         : token_list,
            "ast"            : ast_dict,
            "log_lexer"      : lexer.log,
            "log_parser"     : parser.log,
            "log_translator" : translator.log,
        }

    def _ast_ke_dict(self, node) -> dict:
        """Konversi AST node menjadi dict yang bisa diserialisasi."""
        from parser import NodeKalimat, NodeFrase, NodeToken

        if isinstance(node, NodeKalimat):
            d = {
                "tipe"       : "Kalimat",
                "jenis"      : node.jenis,
                "subjek"     : self._ast_ke_dict(node.subjek) if node.subjek else None,
                "predikat"   : self._ast_ke_dict(node.predikat) if node.predikat else None,
                "objek"      : self._ast_ke_dict(node.objek) if node.objek else None,
                "keterangan" : [self._ast_ke_dict(k) for k in node.keterangan],
                "tanda_baca" : node.tanda_baca.nilai if node.tanda_baca else None,
            }
            return d

        if isinstance(node, NodeFrase):
            return {
                "tipe" : node.tipe,
                "anak" : [self._ast_ke_dict(a) for a in node.anak],
            }

        if isinstance(node, NodeToken):
            return {
                "tipe"  : "Token",
                "nilai" : node.token.nilai,
                "kelas" : node.token.tipe.name,
            }

        return {"tipe": "tidak_dikenal"}


# ──────────────────────────────────────────────────────────
#  Mode CLI
# ──────────────────────────────────────────────────────────

def tampilkan_hasil(hasil: dict, verbose: bool = False):
    garis = "═" * 60

    print(f"\n{garis}")
    print(f"  COMPILER TRANSLATOR: Indonesia → Sunda")
    print(garis)
    print(f"  INPUT   : {hasil['input']}")
    print(f"  OUTPUT  : {hasil['output']}")
    print(f"  JENIS   : {hasil['jenis_kalimat']}")
    print(garis)

    if verbose:
        print("\n" + "\n".join(hasil["log_lexer"]))
        print("\n" + "\n".join(hasil["log_parser"]))
        print("\n" + "\n".join(hasil["log_translator"]))

        print("\n=== TOKEN ===")
        for t in hasil["tokens"]:
            print(f"  [{t['posisi']:>3}] {t['nilai']:<20} | {t['tipe']}")

        print("\n=== AST (JSON) ===")
        print(json.dumps(hasil["ast"], ensure_ascii=False, indent=2))


def main():
    import argparse

    ap = argparse.ArgumentParser(
        description="Compiler Translator Bahasa Indonesia → Bahasa Sunda"
    )
    ap.add_argument("kalimat", nargs="?",
                    help="Kalimat Indonesia yang akan diterjemahkan")
    ap.add_argument("-v", "--verbose", action="store_true",
                    help="Tampilkan log Lexer, Parser, dan Translator")
    ap.add_argument("--json", action="store_true",
                    help="Output dalam format JSON")
    ap.add_argument("--demo", action="store_true",
                    help="Jalankan demo beberapa kalimat")
    args = ap.parse_args()

    compiler = CompilerTranslator(verbose=args.verbose)

    if args.demo:
        contoh = [
            "Saya makan nasi.",
            "Kamu minum teh?",
            "Dia pergi ke sekolah.",
            "Ibu memasak sayur dan ikan.",
            "Saya tidak suka sayur.",
            "Jangan lupa buku!",
            "Kita bisa belajar bersama.",
            "Rumah itu sangat besar.",
            "Apakah kamu sudah makan?",
            "Teman saya bekerja di kantor.",
        ]
        print("\n✦ DEMO COMPILER TRANSLATOR INDONESIA → SUNDA ✦\n")
        for kalimat in contoh:
            h = compiler.kompilasi(kalimat)
            print(f"  ID: {h['input']:<40}  SU: {h['output']}")
        print()
        return

    if args.kalimat:
        hasil = compiler.kompilasi(args.kalimat)
    else:
        print("Compiler Translator Bahasa Indonesia → Bahasa Sunda")
        print("Ketik kalimat, atau 'keluar' untuk berhenti.\n")
        while True:
            try:
                masukan = input("Masukkan kalimat: ").strip()
                if masukan.lower() in ("keluar", "exit", "quit"):
                    print("Sampai jumpa! (Dugi ka payun!)")
                    break
                if not masukan:
                    continue
                hasil = compiler.kompilasi(masukan)
                if args.json:
                    print(json.dumps(hasil, ensure_ascii=False, indent=2))
                else:
                    tampilkan_hasil(hasil, args.verbose)
            except KeyboardInterrupt:
                print("\nSampai jumpa!")
                break
        return

    if args.json:
        print(json.dumps(hasil, ensure_ascii=False, indent=2))
    else:
        tampilkan_hasil(hasil, args.verbose)


if __name__ == "__main__":
    main()

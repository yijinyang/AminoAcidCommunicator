import tkinter as tk
from tkinter import ttk, messagebox

class ConverterApp:
    """GUI application for converting between single-letter amino acid sequences and DNA sequences (ATCG)."""

    # Standard genetic code: codon -> one-letter amino acid (stop codons -> '*')
    CODON_TO_AA = {
        'TTT':'F', 'TTC':'F', 'TTA':'L', 'TTG':'L',
        'CTT':'L', 'CTC':'L', 'CTA':'L', 'CTG':'L',
        'ATT':'I', 'ATC':'I', 'ATA':'I', 'ATG':'M',
        'GTT':'V', 'GTC':'V', 'GTA':'V', 'GTG':'V',
        'TCT':'S', 'TCC':'S', 'TCA':'S', 'TCG':'S',
        'CCT':'P', 'CCC':'P', 'CCA':'P', 'CCG':'P',
        'ACT':'T', 'ACC':'T', 'ACA':'T', 'ACG':'T',
        'GCT':'A', 'GCC':'A', 'GCA':'A', 'GCG':'A',
        'TAT':'Y', 'TAC':'Y', 'TAA':'*', 'TAG':'*', 'TGA':'*',
        'CAT':'H', 'CAC':'H', 'CAA':'Q', 'CAG':'Q',
        'AAT':'N', 'AAC':'N', 'AAA':'K', 'AAG':'K',
        'GAT':'D', 'GAC':'D', 'GAA':'E', 'GAG':'E',
        'TGT':'C', 'TGC':'C', 'TGG':'W',
        'CGT':'R', 'CGC':'R', 'CGA':'R', 'CGG':'R',
        'AGT':'S', 'AGC':'S', 'AGA':'R', 'AGG':'R',
        'GGT':'G', 'GGC':'G', 'GGA':'G', 'GGG':'G'
    }

    # Mapping from single-letter amino acid to a representative DNA codon.
    # Used when converting AA -> DNA.
    AA_TO_DNA = {
        'A':'GCT', 'C':'TGT', 'D':'GAT', 'E':'GAA',
        'F':'TTT', 'G':'GGT', 'H':'CAT', 'I':'ATT',
        'K':'AAA', 'L':'TTA', 'M':'ATG', 'N':'AAT',
        'P':'CCT', 'Q':'CAA', 'R':'CGT', 'S':'TCT',
        'T':'ACT', 'V':'GTT', 'W':'TGG', 'Y':'TAT'
    }

    # List of standard amino acids (one-letter code, full name)
    AMINO_ACIDS = [
        ('A', 'Ala'), ('C', 'Cys'), ('D', 'Asp'), ('E', 'Glu'),
        ('F', 'Phe'), ('G', 'Gly'), ('H', 'His'), ('I', 'Ile'),
        ('K', 'Lys'), ('L', 'Leu'), ('M', 'Met'), ('N', 'Asn'),
        ('P', 'Pro'), ('Q', 'Gln'), ('R', 'Arg'), ('S', 'Ser'),
        ('T', 'Thr'), ('V', 'Val'), ('W', 'Trp'), ('Y', 'Tyr')
    ]

    def __init__(self, root):
        self.root = root
        self.root.title("Amino Acid / DNA Converter")
        self.root.geometry("700x700")
        self.root.resizable(True, True)

        # Variables
        self.aa_seq = tk.StringVar()          # AA sequence entry
        self.dna_output = tk.StringVar()      # DNA output from AA conversion
        self.dna_input = tk.StringVar()       # DNA input for reverse conversion
        self.aa_output = tk.StringVar()       # AA output from DNA conversion
        self.status = tk.StringVar()
        self.status.set("Ready")

        self._build_ui()

    def _build_ui(self):
        """Build the complete user interface."""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ---------- Section 1: Amino Acid -> DNA ----------
        aa_to_dna_frame = ttk.LabelFrame(main_frame, text="Amino Acid → DNA", padding="10")
        aa_to_dna_frame.pack(fill=tk.BOTH, expand=True, pady=(0,10))

        # AA sequence entry
        ttk.Label(aa_to_dna_frame, text="Amino Acid Sequence (single-letter):").grid(row=0, column=0, sticky=tk.W, pady=(0,5))
        aa_entry = ttk.Entry(aa_to_dna_frame, textvariable=self.aa_seq, width=50, font=("Courier", 10))
        aa_entry.grid(row=1, column=0, columnspan=3, sticky=tk.W+tk.E, pady=(0,10))

        # Buttons for each amino acid
        btn_frame = ttk.Frame(aa_to_dna_frame)
        btn_frame.grid(row=2, column=0, columnspan=3, pady=(0,10), sticky=tk.W+tk.E)
        # Create buttons in a grid (5 columns)
        for idx, (code, name) in enumerate(self.AMINO_ACIDS):
            row = idx // 5
            col = idx % 5
            btn = ttk.Button(btn_frame, text=f"{code} ({name})",
                             command=lambda c=code: self._append_aa(c))
            btn.grid(row=row, column=col, padx=2, pady=2, sticky=tk.W+tk.E)

        # Action buttons for AA -> DNA
        action_frame = ttk.Frame(aa_to_dna_frame)
        action_frame.grid(row=3, column=0, columnspan=3, pady=(5,10), sticky=tk.W+tk.E)
        ttk.Button(action_frame, text="Clear AA Sequence", command=self._clear_aa).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Convert to DNA", command=self._convert_aa_to_dna).pack(side=tk.LEFT, padx=5)

        # DNA output
        ttk.Label(aa_to_dna_frame, text="DNA Sequence (output):").grid(row=4, column=0, sticky=tk.W, pady=(5,0))
        dna_out_entry = ttk.Entry(aa_to_dna_frame, textvariable=self.dna_output, width=50, font=("Courier", 10), state='readonly')
        dna_out_entry.grid(row=5, column=0, columnspan=3, sticky=tk.W+tk.E, pady=(0,10))

        # ---------- Section 2: DNA -> Amino Acid ----------
        dna_to_aa_frame = ttk.LabelFrame(main_frame, text="DNA → Amino Acid", padding="10")
        dna_to_aa_frame.pack(fill=tk.BOTH, expand=True)

        # DNA input
        ttk.Label(dna_to_aa_frame, text="DNA Sequence (ATCG only):").grid(row=0, column=0, sticky=tk.W, pady=(0,5))
        dna_entry = ttk.Entry(dna_to_aa_frame, textvariable=self.dna_input, width=50, font=("Courier", 10))
        dna_entry.grid(row=1, column=0, columnspan=3, sticky=tk.W+tk.E, pady=(0,10))

        # Action buttons for DNA -> AA
        dna_action_frame = ttk.Frame(dna_to_aa_frame)
        dna_action_frame.grid(row=2, column=0, columnspan=3, pady=(5,10), sticky=tk.W+tk.E)
        ttk.Button(dna_action_frame, text="Clear DNA", command=self._clear_dna).pack(side=tk.LEFT, padx=5)
        ttk.Button(dna_action_frame, text="Convert to Amino Acids", command=self._convert_dna_to_aa).pack(side=tk.LEFT, padx=5)

        # Amino Acid output
        ttk.Label(dna_to_aa_frame, text="Amino Acid Sequence (output):").grid(row=3, column=0, sticky=tk.W, pady=(5,0))
        aa_out_entry = ttk.Entry(dna_to_aa_frame, textvariable=self.aa_output, width=50, font=("Courier", 10), state='readonly')
        aa_out_entry.grid(row=4, column=0, columnspan=3, sticky=tk.W+tk.E, pady=(0,10))

        # Status bar
        status_bar = ttk.Label(main_frame, textvariable=self.status, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(fill=tk.X, pady=(10,0))

        # Configure grid weights for responsive resizing
        aa_to_dna_frame.columnconfigure(0, weight=1)
        dna_to_aa_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        btn_frame.columnconfigure(list(range(5)), weight=1)

    # ---------- Helper methods ----------
    def _append_aa(self, letter):
        """Append a single-letter amino acid to the AA sequence."""
        current = self.aa_seq.get().strip()
        self.aa_seq.set(current + letter)
        self.status.set(f"Added {letter}")

    def _clear_aa(self):
        """Clear the AA sequence entry."""
        self.aa_seq.set("")
        self.dna_output.set("")
        self.status.set("AA sequence cleared")

    def _clear_dna(self):
        """Clear the DNA input and output fields."""
        self.dna_input.set("")
        self.aa_output.set("")
        self.status.set("DNA input cleared")

    def _convert_aa_to_dna(self):
        """Convert the amino acid sequence to a DNA string using fixed codon mapping."""
        aa_seq = self.aa_seq.get().strip().upper()
        if not aa_seq:
            messagebox.showwarning("Empty input", "Please enter an amino acid sequence.")
            return

        dna_parts = []
        valid = True
        for ch in aa_seq:
            if ch in self.AA_TO_DNA:
                dna_parts.append(self.AA_TO_DNA[ch])
            else:
                messagebox.showerror("Invalid character", f"Unknown amino acid letter: '{ch}'. Only single-letter codes (A, C, D, E, F, G, H, I, K, L, M, N, P, Q, R, S, T, V, W, Y) are allowed.")
                valid = False
                break

        if valid:
            dna_result = "".join(dna_parts)
            self.dna_output.set(dna_result)
            self.status.set(f"Converted {len(aa_seq)} AA -> {len(dna_result)} nt")
        else:
            self.dna_output.set("")

    def _convert_dna_to_aa(self):
        """Convert a DNA sequence (ATCG) to an amino acid sequence.
           Non-ATCG characters are filtered out. Codons are read in frames of 3.
        """
        dna_raw = self.dna_input.get().strip().upper()
        if not dna_raw:
            messagebox.showwarning("Empty input", "Please enter a DNA sequence.")
            return

        # Keep only A, T, C, G
        filtered = [ch for ch in dna_raw if ch in "ATCG"]
        if not filtered:
            messagebox.showerror("Invalid DNA", "No valid ATCG characters found.")
            return

        clean_dna = "".join(filtered)
        # Split into triplets
        codons = [clean_dna[i:i+3] for i in range(0, len(clean_dna) - len(clean_dna) % 3, 3)]

        if not codons:
            self.aa_output.set("")
            self.status.set("Not enough bases to form a complete codon.")
            return

        aa_list = []
        stop_encountered = False
        for codon in codons:
            aa = self.CODON_TO_AA.get(codon, '?')  # '?' for unknown codon (should not happen with valid ATCG)
            if aa == '*':
                aa_list.append('*')
                stop_encountered = True
                # Optionally break at stop? We'll include '*' and continue to show all stops.
            else:
                aa_list.append(aa)

        result = "".join(aa_list)
        self.aa_output.set(result)

        # Show warning if there were extra bases not forming a full codon
        remainder = len(clean_dna) % 3
        msg = f"Translated {len(codons)} codons → {len(result)} AA."
        if remainder:
            msg += f" Warning: {remainder} extra base(s) ignored."
        if stop_encountered:
            msg += " Stop codon(s) (*) present."
        self.status.set(msg)


def main():
    root = tk.Tk()
    app = ConverterApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
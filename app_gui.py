import html
import os
import webbrowser
import customtkinter as ctk

from demo_program import PasienUmum, PasienBPJS, PasienAsuransi
from db_klinik import DatabaseKlinik


def buat_nota_html(pasien):
    subtotal = pasien.get_biaya_tindakan() + pasien.get_biaya_obat()
    total_bayar = pasien.hitung_tagihan()
    potongan = subtotal - total_bayar

    id_pasien = html.escape(str(pasien.get_id_pasien()))
    nama_pasien = html.escape(str(pasien.get_nama()))

    if isinstance(pasien, PasienUmum):
        tipe_str = "Pasien Umum"
        ket_str = "Membayar 100% biaya tindakan & obat"
        diskon_str = "Rp 0"
    elif isinstance(pasien, PasienBPJS):
        tipe_str = "Pasien BPJS"
        ket_str = "Biaya obat dikover penuh oleh BPJS"
        diskon_str = f"Rp {pasien.get_biaya_obat():,.0f}"
    elif isinstance(pasien, PasienAsuransi):
        tipe_str = "Pasien Asuransi"
        ket_str = "Diskon Klaim Polis Asuransi"
        diskon_str = f"Rp {potongan:,.0f}"

    html_content = f"""<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nota Pembayaran | Klinik Kelompok 7</title>
    <style>
        :root {{
            --ink: #1e293b;
            --muted: #64748b;
            --teal: #0d9488;
            --teal-dark: #0f766e;
            --teal-light: #f0fdfa;
            --teal-border: #ccfbf1;
            --line: #e2e8f0;
            --red: #f43f5e;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            min-height: 100vh;
            padding: 40px 15px;
            display: grid;
            place-items: center;
            color: var(--ink);
            background-color: #f8fafc;
            background-image: 
                radial-gradient(at 10% 10%, rgba(13, 148, 136, 0.08) 0px, transparent 50%),
                radial-gradient(at 90% 90%, rgba(20, 184, 166, 0.06) 0px, transparent 50%);
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
        }}
        .card {{
            position: relative;
            width: 100%;
            max-width: 460px;
            padding: 32px;
            border-radius: 20px;
            background: #ffffff;
            border: 1px solid rgba(226, 232, 240, 0.8);
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05), 0 8px 10px -6px rgba(0, 0, 0, 0.01);
        }}
        .clinic-heading {{ display: flex; align-items: center; gap: 14px; margin-bottom: 24px; }}
        .clinic-mark {{
            flex: 0 0 46px;
            width: 46px;
            height: 46px;
            display: grid;
            place-items: center;
            border-radius: 14px;
            background: var(--teal-light);
            color: var(--teal);
            border: 1px solid var(--teal-border);
        }}
        .clinic-mark svg {{ width: 26px; height: 26px; }}
        .clinic-name {{ margin: 0; font-size: 18px; font-weight: 700; color: #0f172a; letter-spacing: -0.3px; }}
        .clinic-address {{ margin: 3px 0 0; color: var(--muted); font-size: 12px; }}
        .receipt-title {{
            margin: 0 0 24px;
            padding: 16px 18px;
            border-radius: 14px;
            background: var(--teal-light);
            border: 1px solid var(--teal-border);
        }}
        .receipt-title span {{ display: block; color: var(--teal); font-size: 11px; font-weight: 800; letter-spacing: 1.2px; text-transform: uppercase; }}
        .receipt-title strong {{ display: block; margin-top: 4px; font-size: 15px; font-weight: 700; color: #0f172a; }}
        .section-label {{
            margin: 20px 0 10px;
            color: #94a3b8;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1px;
            text-transform: uppercase;
        }}
        table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
        td {{ padding: 8px 0; vertical-align: middle; }}
        td:first-child {{ color: var(--muted); }}
        td.right {{ padding-left: 12px; color: var(--ink); text-align: right; font-weight: 600; }}
        tr + tr td {{ border-top: 1px solid var(--line); }}
        .subtotal td {{ padding-top: 10px; color: var(--ink); font-weight: 700; }}
        .discount {{ color: var(--red) !important; }}
        .total-box {{
            margin-top: 22px;
            padding: 16px 20px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            border-radius: 14px;
            background: var(--teal-light);
            border: 1px solid var(--teal-border);
        }}
        .total-box span {{ color: var(--teal-dark); font-size: 13px; font-weight: 800; letter-spacing: 0.8px; }}
        .total-box strong {{ color: var(--teal-dark); font-size: 19px; font-weight: 800; white-space: nowrap; }}
        .thank-you {{ margin: 24px 0 0; color: #94a3b8; font-size: 12px; line-height: 1.5; text-align: center; }}
        .actions {{ display: flex; gap: 12px; margin-top: 22px; }}
        .actions button {{
            flex: 1;
            padding: 12px 14px;
            border-radius: 12px;
            cursor: pointer;
            font: inherit;
            font-size: 13px;
            font-weight: 600;
            transition: all 0.2s ease;
        }}
        .print-button {{
            background: var(--teal);
            border: none;
            color: white;
            box-shadow: 0 4px 12px rgba(13, 148, 136, 0.25);
        }}
        .print-button:hover {{ background: var(--teal-dark); }}
        .download-button {{
            border: 1px solid #cbd5e1;
            background: #ffffff;
            color: var(--teal-dark);
        }}
        .download-button:hover {{ background: #f8fafc; border-color: #94a3b8; }}
        .download-status {{ min-height: 18px; margin: 10px 0 0; color: var(--muted); font-size: 11px; text-align: center; }}
        @media (max-width: 520px) {{
            body {{ padding: 20px 10px; }}
            .card {{ padding: 24px 18px; border-radius: 16px; }}
        }}
        @media print {{
            @page {{ margin: 10mm; }}
            body {{ min-height: auto; padding: 0; background: white; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
            .card {{ width: 100%; max-width: 460px; margin: 0 auto; border: 1px solid var(--line); box-shadow: none; }}
            .actions, .download-status {{ display: none !important; }}
        }}
    </style>
</head>
<body>
    <main class="card" id="receipt">
        <header class="clinic-heading">
            <div class="clinic-mark" aria-hidden="true">
                <svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M8 5v7a6 6 0 0 0 12 0V5M8 5H6v3m14-3h2v3M14 18v1a7 7 0 0 0 14 0v-3" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
                    <circle cx="26" cy="14" r="2" fill="currentColor"/>
                </svg>
            </div>
            <div>
                <h1 class="clinic-name">Klinik Kelompok 7</h1>
                <p class="clinic-address">Jl. Sipelem, Kampus UBSI Tegal</p>
            </div>
        </header>
        <h2 class="receipt-title">
            <span>BUKTI PEMBAYARAN</span>
            <strong>Terima kasih atas kepercayaan Anda</strong>
        </h2>
        <h3 class="section-label">Informasi pasien</h3>
        <table class="patient-table">
            <tbody>
                <tr><td>ID Pasien</td><td class="right">{id_pasien}</td></tr>
                <tr><td>Nama Pasien</td><td class="right">{nama_pasien}</td></tr>
                <tr><td>Kategori</td><td class="right">{html.escape(tipe_str)}</td></tr>
            </tbody>
        </table>
        <h3 class="section-label">Rincian pembayaran</h3>
        <table class="payment-table">
            <tbody>
                <tr><td>Biaya Tindakan Medis</td><td class="right">Rp {pasien.get_biaya_tindakan():,.0f}</td></tr>
                <tr><td>Biaya Obat-obatan</td><td class="right">Rp {pasien.get_biaya_obat():,.0f}</td></tr>
                <tr class="subtotal"><td>Subtotal</td><td class="right">Rp {subtotal:,.0f}</td></tr>
                <tr><td>{html.escape(ket_str)}</td><td class="right discount">- {diskon_str}</td></tr>
            </tbody>
        </table>
        <div class="total-box">
            <span>TOTAL BAYAR</span>
            <strong>Rp {total_bayar:,.0f}</strong>
        </div>
        <p class="thank-you">Semoga lekas sehat. Terima kasih telah berobat di Klinik Kelompok 7.</p>
        <div class="actions" aria-label="Aksi struk">
            <button class="print-button" type="button" onclick="window.print()">Cetak / Simpan PDF</button>
            <button class="download-button" type="button" onclick="downloadReceipt()">Unduh JPG</button>
        </div>
        <p class="download-status" role="status" aria-live="polite"></p>
    </main>
    <script>
        async function downloadReceipt() {{
            const status = document.querySelector(".download-status");
            let imageUrl;
            try {{
                const text = selector => document.querySelector(selector).textContent.trim();
                const patientRows = [...document.querySelectorAll(".patient-table tr")];
                const paymentRows = [...document.querySelectorAll(".payment-table tr")];
                const data = {{
                    clinic: text(".clinic-name"),
                    address: text(".clinic-address"),
                    title: text(".receipt-title span"),
                    subtitle: text(".receipt-title strong"),
                    patientHeading: "INFORMASI PASIEN",
                    patient: patientRows.map(row => [...row.cells].map(cell => cell.textContent.trim())),
                    paymentHeading: "RINCIAN PEMBAYARAN",
                    payment: paymentRows.map(row => [...row.cells].map(cell => cell.textContent.trim())),
                    totalLabel: text(".total-box span"),
                    total: text(".total-box strong"),
                    thankYou: text(".thank-you")
                }};
                const escapeXml = value => String(value).replace(/[&<>"']/g, char => ({{
                    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&apos;"
                }})[char]);
                const line = (value, x, y, options = {{}}) =>
                    `<text x="${{x}}" y="${{y}}" fill="${{options.color || "#17323b"}}" font-family="Segoe UI, Arial, sans-serif" font-size="${{options.size || 13}}" font-weight="${{options.weight || 400}}" text-anchor="${{options.anchor || "start"}}" letter-spacing="${{options.spacing || 0}}">${{escapeXml(value)}}</text>`;
                const parts = [
                    '<svg xmlns="http://www.w3.org/2000/svg" width="940" height="1320" viewBox="0 0 470 660">',
                    '<defs><radialGradient id="glow"><stop stop-color="#69cfb1" stop-opacity=".24"/><stop offset="1" stop-color="#69cfb1" stop-opacity="0"/></radialGradient></defs>',
                    '<rect width="470" height="660" rx="24" fill="#ffffff"/>',
                    '<ellipse cx="420" cy="24" rx="130" ry="118" fill="url(#glow)"/>',
                    '<rect x="34" y="34" width="52" height="52" rx="17" fill="#e1f5ee" stroke="#d4ebe4"/>',
                    '<g transform="translate(46 46)" fill="none" stroke="#087f82" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M8 5v7a6 6 0 0 0 12 0V5M8 5H6v3m14-3h2v3M14 18v1a7 7 0 0 0 14 0v-3"/><circle cx="26" cy="14" r="2" fill="#087f82" stroke="none"/></g>',
                    line(data.clinic, 100, 57, {{ size: 19, weight: 750 }}),
                    line(data.address, 100, 77, {{ size: 12, color: "#6f858b" }}),
                    '<rect x="34" y="108" width="402" height="66" rx="16" fill="#eaf8f3" stroke="#e1efeb"/>',
                    line(data.title, 52, 134, {{ size: 10, weight: 800, color: "#087f82", spacing: 1.8 }}),
                    line(data.subtitle, 52, 158, {{ size: 16, weight: 700 }}),
                    line(data.patientHeading, 34, 207, {{ size: 10, weight: 800, color: "#6f858b", spacing: 1.4 }})
                ];
                let y = 235;
                for (const [label, value] of data.patient) {{
                    parts.push(line(label, 34, y, {{ color: "#6f858b" }}));
                    parts.push(line(value, 436, y, {{ anchor: "end" }}));
                    y += 34;
                }}
                y += 8;
                parts.push(line(data.paymentHeading, 34, y, {{ size: 10, weight: 800, color: "#6f858b", spacing: 1.4 }}));
                y += 28;
                for (const [index, [label, value]] of data.payment.entries()) {{
                    const isSubtotal = index === 2;
                    const isDiscount = index === 3;
                    parts.push(line(label, 34, y, {{ color: isSubtotal ? "#17323b" : "#6f858b", weight: isSubtotal ? 700 : 400, size: 12 }}));
                    parts.push(line(value, 436, y, {{ anchor: "end", color: isDiscount ? "#d45e4b" : "#17323b", weight: isSubtotal ? 700 : 400, size: 12 }}));
                    y += isSubtotal ? 38 : 32;
                }}
                y += 2;
                parts.push(`<rect x="34" y="${{y}}" width="402" height="58" rx="16" fill="#eaf5f3" stroke="#dcebe8"/>`);
                parts.push(line(data.totalLabel, 52, y + 35, {{ size: 14, weight: 800, color: "#087f82", spacing: 1.2 }}));
                parts.push(line(data.total, 418, y + 36, {{ size: 19, weight: 750, color: "#087f82", anchor: "end" }}));
                y += 91;
                parts.push(line(data.thankYou, 235, y, {{ size: 11, color: "#6f858b", anchor: "middle" }}));
                parts[0] = `<svg xmlns="http://www.w3.org/2000/svg" width="940" height="${{(y + 28) * 2}}" viewBox="0 0 470 ${{y + 28}}">`;
                parts.push("</svg>");

                const svgBlob = new Blob(parts, {{ type: "image/svg+xml;charset=utf-8" }});
                imageUrl = URL.createObjectURL(svgBlob);
                const image = new Image();
                image.src = imageUrl;
                await image.decode();

                const canvas = document.createElement("canvas");
                canvas.width = image.naturalWidth;
                canvas.height = image.naturalHeight;
                const context = canvas.getContext("2d");
                if (!context) throw new Error("Tidak dapat membuat gambar struk.");
                context.fillStyle = "#ffffff";
                context.fillRect(0, 0, canvas.width, canvas.height);
                context.drawImage(image, 0, 0);

                const jpg = await new Promise((resolve, reject) => {{
                    canvas.toBlob(file => file ? resolve(file) : reject(new Error("Gambar struk gagal dibuat.")), "image/jpeg", .95);
                }});
                const patientId = document.querySelector(".patient-table tr td.right").textContent.trim().replace(/[^a-zA-Z0-9_-]/g, "_");
                const link = document.createElement("a");
                link.href = URL.createObjectURL(jpg);
                link.download = `struk-klinik-${{patientId}}.jpg`;
                document.body.appendChild(link);
                link.click();
                link.remove();
                status.textContent = "Struk berhasil diunduh sebagai gambar JPG.";
                window.setTimeout(() => URL.revokeObjectURL(link.href), 1000);
            }} catch (error) {{
                console.error("Gagal mengunduh struk sebagai JPG.", error);
                status.textContent = "Gagal membuat gambar struk. Silakan coba tombol cetak.";
            }} finally {{
                if (imageUrl) URL.revokeObjectURL(imageUrl);
            }}
        }}
    </script>
</body>
</html>
"""
    filename = "nota_pembayaran.html"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)

    webbrowser.open("file://" + os.path.realpath(filename))


ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")


class AppKlinik(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.FONT_MAIN = "Arial"
        self.db = DatabaseKlinik()
        self.user_aktif = None

        self.title("Sistem Tagihan Klinik — Kelompok 7")
        self.geometry("740x520")
        self.resizable(False, False)
        self.configure(fg_color="#f8fafc")

        # Container utama untuk berganti halaman Login / Daftar / Kasir
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        self.tampilkan_login()

    def _clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def _buat_header(self, parent, dengan_logout=False):
        frame_header = ctk.CTkFrame(parent, fg_color="transparent")
        frame_header.pack(padx=24, pady=(16, 10), fill="x")

        lbl_logo = ctk.CTkLabel(
            frame_header,
            text="🩺",
            font=ctk.CTkFont(size=22),
            width=46,
            height=46,
            fg_color="#f0fdfa",
            text_color="#0d9488",
            corner_radius=14
        )
        lbl_logo.pack(side="left", padx=(0, 12))

        frame_header_text = ctk.CTkFrame(frame_header, fg_color="transparent")
        frame_header_text.pack(side="left", fill="both", expand=True)

        lbl_clinic_name = ctk.CTkLabel(
            frame_header_text,
            text="Klinik Kelompok 7",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=18, weight="bold"),
            text_color="#0f172a"
        )
        lbl_clinic_name.pack(anchor="w")

        lbl_clinic_addr = ctk.CTkLabel(
            frame_header_text,
            text="Jl. Sipelem, Kampus UBSI Tegal",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12),
            text_color="#64748b"
        )
        lbl_clinic_addr.pack(anchor="w")

        if dengan_logout:
            btn_logout = ctk.CTkButton(
                frame_header,
                text="Logout",
                width=74,
                height=34,
                command=self.logout,
                fg_color="#fff1f2",
                hover_color="#ffe4e6",
                text_color="#f43f5e",
                border_width=1,
                border_color="#fecdd3",
                corner_radius=10,
                font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold")
            )
            btn_logout.pack(side="right")

# HALAMAN LOGIN PASIEN (LANDSCAPE 2 KOLOM)

    def tampilkan_login(self, pesan_sukses=""):
        self._clear_container()
        self._buat_header(self.container, dengan_logout=False)

        card = ctk.CTkFrame(
            self.container,
            corner_radius=20,
            fg_color="#ffffff",
            border_width=1,
            border_color="#e2e8f0"
        )
        card.pack(padx=24, pady=(0, 20), fill="both", expand=True)

        banner = ctk.CTkFrame(
            card,
            corner_radius=12,
            fg_color="#f0fdfa",
            border_width=1,
            border_color="#ccfbf1"
        )
        banner.pack(padx=20, pady=(16, 12), fill="x")

        ctk.CTkLabel(
            banner,
            text="LOGIN PASIEN",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#0d9488"
        ).pack(anchor="w", padx=14, pady=(7, 1))

        ctk.CTkLabel(
            banner,
            text="Masuk Sesuai Kepesertaan",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=14, weight="bold"),
            text_color="#0f172a"
        ).pack(anchor="w", padx=14, pady=(0, 7))

        # Body 2 Kolom
        body_cols = ctk.CTkFrame(card, fg_color="transparent")
        body_cols.pack(padx=20, pady=(0, 14), fill="both", expand=True)
        body_cols.columnconfigure(0, weight=3)
        body_cols.columnconfigure(1, weight=2)
        body_cols.rowconfigure(0, weight=1)

        left_col = ctk.CTkFrame(body_cols, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        right_col = ctk.CTkFrame(body_cols, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        # Kolom Kiri: Form Login
        ctk.CTkLabel(
            left_col,
            text="Nama Pasien:",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#1e293b"
        ).pack(anchor="w", pady=(2, 3))

        self.entry_user = ctk.CTkEntry(
            left_col,
            placeholder_text="Contoh: Nancy / Alwan / Samudra / Izul",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12),
            fg_color="#f8fafc",
            border_color="#cbd5e1",
            text_color="#1e293b",
            placeholder_text_color="#94a3b8",
            corner_radius=10,
            height=36
        )
        self.entry_user.pack(pady=(0, 10), fill="x")
        self.entry_user.bind("<Return>", lambda e: self.entry_pass.focus())

        ctk.CTkLabel(
            left_col,
            text="Password:",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#1e293b"
        ).pack(anchor="w", pady=(2, 3))

        self.entry_pass = ctk.CTkEntry(
            left_col,
            placeholder_text="Masukkan password",
            show="•",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12),
            fg_color="#f8fafc",
            border_color="#cbd5e1",
            text_color="#1e293b",
            placeholder_text_color="#94a3b8",
            corner_radius=10,
            height=36
        )
        self.entry_pass.pack(pady=(0, 14), fill="x")
        self.entry_pass.bind("<Return>", lambda e: self.proses_login())

        btn_row = ctk.CTkFrame(left_col, fg_color="transparent")
        btn_row.pack(pady=(0, 6), fill="x")

        btn_login = ctk.CTkButton(
            btn_row,
            text="LOGIN",
            command=self.proses_login,
            fg_color="#0d9488",
            hover_color="#0f766e",
            text_color="#ffffff",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=13, weight="bold"),
            height=38
        )
        btn_login.pack(side="left", expand=True, fill="x", padx=(0, 5))

        btn_daftar_nav = ctk.CTkButton(
            btn_row,
            text="Daftar Pasien Baru",
            command=self.tampilkan_daftar,
            fg_color="#f0fdfa",
            hover_color="#ccfbf1",
            text_color="#0f766e",
            border_width=1,
            border_color="#99f6e4",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=38
        )
        btn_daftar_nav.pack(side="right", expand=True, fill="x", padx=(5, 0))

        self.lbl_login_status = ctk.CTkLabel(
            left_col,
            text=pesan_sukses,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#0d9488" if pesan_sukses else "#f43f5e",
            wraplength=360,
            justify="left"
        )
        self.lbl_login_status.pack(anchor="w", pady=(4, 0))

        # Kolom Kanan: Info Akun Demo
        info_box = ctk.CTkFrame(
            right_col,
            corner_radius=12,
            fg_color="#f8fafc",
            border_width=1,
            border_color="#e2e8f0"
        )
        info_box.pack(pady=(2, 0), fill="both", expand=True)

        ctk.CTkLabel(
            info_box,
            text="AKUN DEMO TERDAFTAR (SQLite)",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#64748b"
        ).pack(anchor="w", padx=14, pady=(12, 8))

        ctk.CTkLabel(
            info_box,
            text="• Nancy     :  Pasien BPJS  (pass: 123)\n\n"
                 "• Alwan     :  Pasien Asuransi  (pass: 123)\n\n"
                 "• Samudra :  Pasien Umum  (pass: 123)\n\n"
                 "• Izul          :  Pasien BPJS  (pass: 123)",
            justify="left",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11),
            text_color="#334155"
        ).pack(anchor="w", padx=14, pady=(0, 12))

        self.entry_user.focus()

    def proses_login(self):
        nama = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()

        if not nama or not password:
            self.lbl_login_status.configure(text="Nama pasien dan password wajib diisi!", text_color="#f43f5e")
            return

        akun = self.db.login_pasien(nama, password)
        if akun:
            self.user_aktif = akun
            self.tampilkan_kasir()
        else:
            self.lbl_login_status.configure(text="Login gagal! Nama pasien belum terdaftar atau password salah.", text_color="#f43f5e")

    # =========================================================================
    # HALAMAN DAFTAR PASIEN BARU (OTOMATIS PASIEN UMUM)
    # =========================================================================
    def tampilkan_daftar(self):
        self._clear_container()
        self._buat_header(self.container, dengan_logout=False)

        card = ctk.CTkFrame(
            self.container,
            corner_radius=20,
            fg_color="#ffffff",
            border_width=1,
            border_color="#e2e8f0"
        )
        card.pack(padx=24, pady=(0, 20), fill="both", expand=True)

        banner = ctk.CTkFrame(
            card,
            corner_radius=12,
            fg_color="#f0fdfa",
            border_width=1,
            border_color="#ccfbf1"
        )
        banner.pack(padx=20, pady=(16, 14), fill="x")

        ctk.CTkLabel(
            banner,
            text="PENDAFTARAN PASIEN",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#0d9488"
        ).pack(anchor="w", padx=14, pady=(7, 1))

        ctk.CTkLabel(
            banner,
            text="Registrasi Pasien Umum Baru",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=14, weight="bold"),
            text_color="#0f172a"
        ).pack(anchor="w", padx=14, pady=(0, 7))

        form_wrap = ctk.CTkFrame(card, fg_color="transparent")
        form_wrap.pack(padx=120, pady=(2, 10), fill="both", expand=True)

        ctk.CTkLabel(
            form_wrap,
            text="Nama Pasien Baru:",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#1e293b"
        ).pack(anchor="w", pady=(2, 3))

        self.entry_reg_nama = ctk.CTkEntry(
            form_wrap,
            placeholder_text="Masukkan nama lengkap pasien",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12),
            fg_color="#f8fafc",
            border_color="#cbd5e1",
            text_color="#1e293b",
            placeholder_text_color="#94a3b8",
            corner_radius=10,
            height=36
        )
        self.entry_reg_nama.pack(pady=(0, 10), fill="x")
        self.entry_reg_nama.bind("<Return>", lambda e: self.entry_reg_pass.focus())

        ctk.CTkLabel(
            form_wrap,
            text="Password (Default: 123):",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#1e293b"
        ).pack(anchor="w", pady=(2, 3))

        self.entry_reg_pass = ctk.CTkEntry(
            form_wrap,
            placeholder_text="Kosongkan untuk password default 123",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12),
            fg_color="#f8fafc",
            border_color="#cbd5e1",
            text_color="#1e293b",
            placeholder_text_color="#94a3b8",
            corner_radius=10,
            height=36
        )
        self.entry_reg_pass.insert(0, "123")
        self.entry_reg_pass.pack(pady=(0, 14), fill="x")
        self.entry_reg_pass.bind("<Return>", lambda e: self.proses_daftar())

        btn_row = ctk.CTkFrame(form_wrap, fg_color="transparent")
        btn_row.pack(pady=(0, 6), fill="x")

        btn_simpan_daftar = ctk.CTkButton(
            btn_row,
            text="Daftar Sebagai Pasien Umum",
            command=self.proses_daftar,
            fg_color="#0d9488",
            hover_color="#0f766e",
            text_color="#ffffff",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=38
        )
        btn_simpan_daftar.pack(side="left", expand=True, fill="x", padx=(0, 5))

        btn_batal = ctk.CTkButton(
            btn_row,
            text="Kembali ke Login",
            command=self.tampilkan_login,
            fg_color="#ffffff",
            hover_color="#fff1f2",
            text_color="#f43f5e",
            border_width=1,
            border_color="#fecdd3",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=38
        )
        btn_batal.pack(side="right", expand=True, fill="x", padx=(5, 0))

        self.lbl_reg_status = ctk.CTkLabel(
            form_wrap,
            text="",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#f43f5e"
        )
        self.lbl_reg_status.pack(pady=(4, 0))

        self.entry_reg_nama.focus()

    def proses_daftar(self):
        nama = self.entry_reg_nama.get().strip()
        password = self.entry_reg_pass.get().strip() or "123"

        sukses, pesan = self.db.daftar_pasien_baru(nama, password)
        if sukses:
            self.tampilkan_login(pesan_sukses=pesan)
        else:
            self.lbl_reg_status.configure(text=pesan, text_color="#f43f5e")

    def logout(self):
        self.user_aktif = None
        self.tampilkan_login()

# TRANSAKSI KASIR (LANDSCAPE 2 KOLOM)

    def tampilkan_kasir(self, pesan_upgrade=""):
        self._clear_container()
        self._buat_header(self.container, dengan_logout=True)

        self.frame = ctk.CTkFrame(
            self.container,
            corner_radius=20,
            fg_color="#ffffff",
            border_width=1,
            border_color="#e2e8f0"
        )
        self.frame.pack(padx=24, pady=(0, 20), fill="both", expand=True)

        jenis_aktif = self.user_aktif["jenis_pasien"]

        self.frame_banner = ctk.CTkFrame(
            self.frame,
            corner_radius=12,
            fg_color="#f0fdfa",
            border_width=1,
            border_color="#ccfbf1"
        )
        self.frame_banner.pack(padx=20, pady=(14, 10), fill="x")

        ctk.CTkLabel(
            self.frame_banner,
            text=f"SESI AKTIF • {jenis_aktif.upper()}",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#0d9488"
        ).pack(anchor="w", padx=14, pady=(6, 1))

        ctk.CTkLabel(
            self.frame_banner,
            text="Input Data Tagihan & Pembayaran",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=14, weight="bold"),
            text_color="#0f172a"
        ).pack(anchor="w", padx=14, pady=(0, 6))

        # Grid 2 Kolom: Kiri (Identitas & Kepesertaan), Kanan (Nominal Biaya & Aksi)
        body_cols = ctk.CTkFrame(self.frame, fg_color="transparent")
        body_cols.pack(padx=20, pady=(0, 12), fill="both", expand=True)
        body_cols.columnconfigure(0, weight=1)
        body_cols.columnconfigure(1, weight=1)
        body_cols.rowconfigure(0, weight=1)

        left_col = ctk.CTkFrame(body_cols, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        right_col = ctk.CTkFrame(body_cols, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(12, 0))

        # --- KOLOM KIRI: IDENTITAS & KEPESERTAAN ---
        self.entry_id = self._buat_input(left_col, "ID Pasien:", "", locked=True)
        self.entry_nama = self._buat_input(left_col, "Nama Pasien:", "", locked=True)

        ctk.CTkLabel(
            left_col,
            text="Jenis Kepesertaan Pasien (Terkunci Sesuai Login):",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#1e293b"
        ).pack(anchor="w", pady=(3, 2))

        self.combo_jenis = ctk.CTkOptionMenu(
            left_col,
            values=["Pasien Umum", "Pasien BPJS", "Pasien Asuransi"],
            fg_color="#f0fdfa",
            button_color="#0d9488",
            text_color="#0f766e",
            text_color_disabled="#0f766e",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            state="disabled"
        )
        self.combo_jenis.pack(pady=(0, 6), fill="x")

        self.frame_extra = ctk.CTkFrame(left_col, fg_color="transparent")
        self.lbl_extra = ctk.CTkLabel(
            self.frame_extra,
            text="",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#1e293b"
        )
        self.entry_extra = ctk.CTkEntry(
            self.frame_extra,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12),
            fg_color="#eef2f6",
            border_color="#cbd5e1",
            text_color="#334155",
            corner_radius=10
        )

        # --- KOLOM KANAN: INPUT BIAYA & TOMBOL AKSI ---
        self.entry_tindakan = self._buat_input(right_col, "Biaya Tindakan Medis (Rp):", "0", locked=False)
        self.entry_obat = self._buat_input(right_col, "Biaya Obat-obatan (Rp):", "0", locked=False)

        self.frame_btn = ctk.CTkFrame(right_col, fg_color="transparent")
        self.frame_btn.pack(pady=(14, 8), fill="x")

        self.btn_hitung = ctk.CTkButton(
            self.frame_btn,
            text="Hitung & Cetak Nota HTML",
            command=self.proses_transaksi,
            fg_color="#0d9488",
            hover_color="#0f766e",
            text_color="#ffffff",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=40
        )
        self.btn_hitung.pack(side="left", expand=True, fill="x", padx=(0, 5))

        self.btn_reset = ctk.CTkButton(
            self.frame_btn,
            text="Reset Biaya",
            command=self.reset_biaya,
            fg_color="#ffffff",
            hover_color="#fff1f2",
            text_color="#f43f5e",
            border_width=1,
            border_color="#fecdd3",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=40
        )
        self.btn_reset.pack(side="right", expand=True, fill="x", padx=(5, 0))

        self.lbl_hasil = ctk.CTkLabel(
            right_col,
            text=pesan_upgrade,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#0d9488",
            wraplength=310,
            justify="center"
        )
        self.lbl_hasil.pack(pady=(6, 0))

        self._isi_data_pasien_login()
        self.entry_tindakan.focus()

    def _buat_input(self, parent, label_text, placeholder, locked=False):
        lbl = ctk.CTkLabel(
            parent,
            text=label_text,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#1e293b"
        )
        lbl.pack(anchor="w", pady=(3, 2))

        entry = ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12),
            fg_color="#eef2f6" if locked else "#f8fafc",
            border_color="#cbd5e1",
            text_color="#334155" if locked else "#1e293b",
            placeholder_text_color="#94a3b8",
            corner_radius=10
        )
        entry.pack(pady=(0, 6), fill="x")
        return entry

    def _isi_data_pasien_login(self):
        """Mengisi otomatis identitas & nomor kartu dari akun yang login, atau opsi daftar BPJS/Asuransi untuk Pasien Umum."""
        akun = self.user_aktif
        jenis = akun["jenis_pasien"]
        no_kartu = akun.get("no_kartu") or ""

        self.entry_id.insert(0, akun["id_pasien"])
        self.entry_id.configure(state="disabled")

        self.entry_nama.insert(0, akun["nama_pasien"])
        self.entry_nama.configure(state="disabled")

        self.combo_jenis.set(jenis)

        if jenis == "Pasien Umum":
            self.frame_extra.pack(pady=(2, 0), fill="x")
            self.lbl_extra.configure(text="Upgrade Kepesertaan Pasien:")
            self.lbl_extra.pack(anchor="w", pady=(3, 4))

            frame_upgrade = ctk.CTkFrame(self.frame_extra, fg_color="transparent")
            frame_upgrade.pack(fill="x")

            ctk.CTkButton(
                frame_upgrade,
                text="Daftar BPJS",
                command=lambda: self.proses_upgrade_kepesertaan("Pasien BPJS"),
                fg_color="#f0fdfa",
                hover_color="#ccfbf1",
                text_color="#0f766e",
                border_width=1,
                border_color="#99f6e4",
                corner_radius=10,
                font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
                height=34
            ).pack(side="left", expand=True, fill="x", padx=(0, 5))

            ctk.CTkButton(
                frame_upgrade,
                text="Daftar Asuransi",
                command=lambda: self.proses_upgrade_kepesertaan("Pasien Asuransi"),
                fg_color="#f0fdfa",
                hover_color="#ccfbf1",
                text_color="#0f766e",
                border_width=1,
                border_color="#99f6e4",
                corner_radius=10,
                font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
                height=34
            ).pack(side="right", expand=True, fill="x", padx=(5, 0))

        elif jenis == "Pasien BPJS":
            self.frame_extra.pack(pady=(2, 0), fill="x")
            self.lbl_extra.configure(text="Nomor Kartu BPJS:")
            self.lbl_extra.pack(anchor="w", pady=(3, 2))
            self.entry_extra.pack(fill="x")
            self.entry_extra.insert(0, no_kartu)
            self.entry_extra.configure(state="disabled")
        elif jenis == "Pasien Asuransi":
            self.frame_extra.pack(pady=(2, 0), fill="x")
            self.lbl_extra.configure(text="No. Polis Asuransi:")
            self.lbl_extra.pack(anchor="w", pady=(3, 2))
            self.entry_extra.pack(fill="x")
            self.entry_extra.insert(0, no_kartu)
            self.entry_extra.configure(state="disabled")

    def proses_upgrade_kepesertaan(self, jenis_baru):
        tindakan_temp = self.entry_tindakan.get()
        obat_temp = self.entry_obat.get()

        akun_terbaru = self.db.upgrade_kepesertaan(self.user_aktif["id_pasien"], jenis_baru)
        if akun_terbaru:
            self.user_aktif = akun_terbaru
            label_nomor = "No. BPJS" if jenis_baru == "Pasien BPJS" else "No. Polis"
            self.tampilkan_kasir(
                pesan_upgrade=f"Berhasil daftar {jenis_baru} ({label_nomor}: {akun_terbaru['no_kartu']})!"
            )
            if tindakan_temp:
                self.entry_tindakan.insert(0, tindakan_temp)
            if obat_temp:
                self.entry_obat.insert(0, obat_temp)

    def reset_biaya(self):
        self.entry_tindakan.delete(0, "end")
        self.entry_obat.delete(0, "end")
        self.lbl_hasil.configure(text="")
        self.entry_tindakan.focus()

    def proses_transaksi(self):
        try:
            akun = self.user_aktif
            id_p = akun["id_pasien"]
            nama = akun["nama_pasien"]
            jenis = akun["jenis_pasien"]
            no_kartu = akun.get("no_kartu")

            tindakan = float(self.entry_tindakan.get().strip() or 0)
            obat = float(self.entry_obat.get().strip() or 0)

            if tindakan < 0 or obat < 0:
                self.lbl_hasil.configure(text="Nominal biaya tidak boleh negatif!", text_color="#f43f5e")
                return

            # Pembuatan objek sesuai class PBO berdasarkan akun yang login
            obj_pasien = None
            if jenis == "Pasien Umum":
                obj_pasien = PasienUmum(id_p, nama, tindakan, obat)
            elif jenis == "Pasien BPJS":
                obj_pasien = PasienBPJS(id_p, nama, tindakan, obat, no_kartu)
            elif jenis == "Pasien Asuransi":
                obj_pasien = PasienAsuransi(id_p, nama, tindakan, obat, no_kartu, 20.0)

            total = obj_pasien.hitung_tagihan()

            # Simpan riwayat transaksi ke SQLite
            self.db.simpan_transaksi(id_p, tindakan, obat, total)

            self.lbl_hasil.configure(
                text=f"Tersimpan ke SQLite ({jenis})!\nTotal Tagihan: Rp {total:,.0f}",
                text_color="#0d9488"
            )
            buat_nota_html(obj_pasien)

        except ValueError:
            self.lbl_hasil.configure(text="Error: Format input angka tidak valid!", text_color="#f43f5e")


if __name__ == "__main__":
    app = AppKlinik()
    app.mainloop()
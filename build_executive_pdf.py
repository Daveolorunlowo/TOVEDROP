import os

class SimplePDF:
    def __init__(self, filename, page_width=595.28, page_height=841.89): # A4 in points
        self.filename = filename
        self.width = page_width
        self.height = page_height
        self.margin_x = 48
        self.margin_top = 45
        self.margin_bottom = 45
        self.content_w = self.width - (self.margin_x * 2)
        
        self.objects = []
        self.pages = []
        self.current_page_stream = []
        self.current_page_num = 0
        
        # Cursor tracking
        self.y = self.height - self.margin_top

    def add_object(self, obj_str):
        self.objects.append(obj_str)
        return len(self.objects)

    def start_page(self):
        self.current_page_num += 1
        self.current_page_stream = []
        self.y = self.height - self.margin_top
        
        # Running top header bar (pages > 1)
        if self.current_page_num > 1:
            self.draw_rect(self.margin_x, self.height - 30, self.content_w, 0.75, 0.85, 0.47, 0.02) # Amber line
            self.current_page_stream.append("BT")
            self.current_page_stream.append("/F2 8 Tf")
            self.current_page_stream.append("0.58 0.64 0.72 rg")
            self.current_page_stream.append(f"1 0 0 1 {self.margin_x:.2f} {self.height - 24:.2f} Tm")
            self.current_page_stream.append("(TOVEDROP \\225 Institutional Brief & Executive Presentation) Tj")
            self.current_page_stream.append("ET")
            self.y -= 15

    def end_page(self):
        # Footer
        footer_stream = []
        footer_stream.append(f"0.75 w 0.88 0.91 0.94 RG {self.margin_x:.2f} 38 m {self.width - self.margin_x:.2f} 38 l S")
        footer_stream.append("BT")
        footer_stream.append("/F1 8 Tf")
        footer_stream.append("0.58 0.64 0.72 rg")
        footer_stream.append(f"1 0 0 1 {self.margin_x:.2f} 26 Tm")
        footer_stream.append("(Confidential \\225 For University Leadership & Administrative Review) Tj")
        footer_stream.append(f"1 0 0 1 {self.width - self.margin_x - 55:.2f} 26 Tm")
        footer_stream.append(f"(Page {self.current_page_num} of {{TOTAL_PAGES}}) Tj")
        footer_stream.append("ET")
        
        full_content = "\n".join(self.current_page_stream + footer_stream)
        stream_bytes = full_content.encode('latin1')
        stream_len = len(stream_bytes)
        
        stream_obj_str = f"<< /Length {stream_len} >>\nstream\n{full_content}\nendstream"
        stream_obj_id = self.add_object(stream_obj_str)
        
        self.pages.append(stream_obj_id)

    def check_space(self, needed_pt):
        if self.y - needed_pt < self.margin_bottom:
            self.end_page()
            self.start_page()

    def draw_rect(self, x, y, w, h, r, g, b, fill=True, stroke=False):
        s = f"{r:.2f} {g:.2f} {b:.2f} "
        if fill and stroke:
            self.current_page_stream.append(f"{s}rg {s}RG {x:.2f} {y:.2f} {w:.2f} {h:.2f} re B")
        elif fill:
            self.current_page_stream.append(f"{s}rg {x:.2f} {y:.2f} {w:.2f} {h:.2f} re f")
        elif stroke:
            self.current_page_stream.append(f"{s}RG {x:.2f} {y:.2f} {w:.2f} {h:.2f} re S")

    def add_heading_1(self, text):
        self.check_space(55)
        # Accent bar on left
        self.draw_rect(self.margin_x, self.y - 18, 4, 20, 0.85, 0.47, 0.02)
        safe = text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
        self.current_page_stream.append("BT")
        self.current_page_stream.append("/F2 14 Tf")
        self.current_page_stream.append("0.06 0.09 0.16 rg") # slate-900
        self.current_page_stream.append(f"1 0 0 1 {self.margin_x + 12:.2f} {self.y - 14:.2f} Tm")
        self.current_page_stream.append(f"({safe}) Tj")
        self.current_page_stream.append("ET")
        self.y -= 30

    def add_heading_2(self, text):
        self.check_space(35)
        safe = text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
        self.current_page_stream.append("BT")
        self.current_page_stream.append("/F2 11 Tf")
        self.current_page_stream.append("0.20 0.25 0.33 rg") # slate-700
        self.current_page_stream.append(f"1 0 0 1 {self.margin_x:.2f} {self.y - 12:.2f} Tm")
        self.current_page_stream.append(f"({safe}) Tj")
        self.current_page_stream.append("ET")
        self.y -= 22

    def add_paragraph(self, text, font="F1", size=9.5, line_height=14, r=0.15, g=0.20, b=0.28, italic=False):
        used_font = "F3" if italic else font
        # Line wrap calculation
        char_w = size * 0.51
        chars_per_line = int(self.content_w / char_w)
        
        words = text.split(' ')
        lines = []
        cur_line = []
        cur_len = 0
        
        for w in words:
            if cur_len + len(w) + 1 > chars_per_line and cur_line:
                lines.append(" ".join(cur_line))
                cur_line = [w]
                cur_len = len(w)
            else:
                cur_line.append(w)
                cur_len += len(w) + 1
        if cur_line:
            lines.append(" ".join(cur_line))
            
        for line in lines:
            self.check_space(line_height + 2)
            safe = line.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
            self.current_page_stream.append("BT")
            self.current_page_stream.append(f"/{used_font} {size:.1f} Tf")
            self.current_page_stream.append(f"{r:.2f} {g:.2f} {b:.2f} rg")
            self.current_page_stream.append(f"1 0 0 1 {self.margin_x:.2f} {self.y:.2f} Tm")
            self.current_page_stream.append(f"({safe}) Tj")
            self.current_page_stream.append("ET")
            self.y -= line_height
        self.y -= 6 # Paragraph gap

    def add_bullet(self, bold_prefix, text):
        char_w = 9.5 * 0.51
        indent = 16
        avail_w = self.content_w - indent
        chars_per_line = int(avail_w / char_w)
        
        full_text = f"{bold_prefix} {text}"
        words = full_text.split(' ')
        lines = []
        cur_line = []
        cur_len = 0
        
        for w in words:
            if cur_len + len(w) + 1 > chars_per_line and cur_line:
                lines.append(" ".join(cur_line))
                cur_line = [w]
                cur_len = len(w)
            else:
                cur_line.append(w)
                cur_len += len(w) + 1
        if cur_line:
            lines.append(" ".join(cur_line))
            
        for i, line in enumerate(lines):
            self.check_space(14)
            safe = line.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
            
            # Bullet symbol on first line
            if i == 0:
                self.draw_rect(self.margin_x + 4, self.y + 3, 3.5, 3.5, 0.85, 0.47, 0.02)
                
            self.current_page_stream.append("BT")
            self.current_page_stream.append("/F1 9.5 Tf")
            self.current_page_stream.append("0.15 0.20 0.28 rg")
            self.current_page_stream.append(f"1 0 0 1 {self.margin_x + indent:.2f} {self.y:.2f} Tm")
            self.current_page_stream.append(f"({safe}) Tj")
            self.current_page_stream.append("ET")
            self.y -= 13.5
        self.y -= 4

    def add_callout(self, bold_title, body_text):
        self.check_space(55)
        # Background box
        box_y = self.y - 40
        self.draw_rect(self.margin_x, box_y, self.content_w, 46, 0.97, 0.98, 0.99)
        self.draw_rect(self.margin_x, box_y, 4, 46, 0.85, 0.47, 0.02)
        
        safe_title = bold_title.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
        self.current_page_stream.append("BT")
        self.current_page_stream.append("/F2 9.5 Tf")
        self.current_page_stream.append("0.06 0.09 0.16 rg")
        self.current_page_stream.append(f"1 0 0 1 {self.margin_x + 12:.2f} {self.y - 12:.2f} Tm")
        self.current_page_stream.append(f"({safe_title}) Tj")
        self.current_page_stream.append("ET")
        
        safe_body = body_text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
        self.current_page_stream.append("BT")
        self.current_page_stream.append("/F1 9 Tf")
        self.current_page_stream.append("0.28 0.35 0.45 rg")
        self.current_page_stream.append(f"1 0 0 1 {self.margin_x + 12:.2f} {self.y - 26:.2f} Tm")
        self.current_page_stream.append(f"({safe_body}) Tj")
        self.current_page_stream.append("ET")
        self.y -= 52

    def save(self):
        if self.current_page_stream:
            self.end_page()

        total = self.current_page_num
        # Patch total pages in page streams
        for i in range(len(self.pages)):
            obj_idx = self.pages[i] - 1
            self.objects[obj_idx] = self.objects[obj_idx].replace("{TOTAL_PAGES}", str(total))

        # Fonts
        f1_id = self.add_object("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
        f2_id = self.add_object("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
        f3_id = self.add_object("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique >>")
        proc_id = self.add_object("[/PDF /Text]")

        page_ids = []
        for content_id in self.pages:
            page_obj = (
                f"<< /Type /Page /Parent {{PAGES_ID}} 0 R "
                f"/MediaBox [0 0 {self.width:.2f} {self.height:.2f}] "
                f"/Contents {content_id} 0 R "
                f"/Resources << /ProcSet {proc_id} 0 R /Font << /F1 {f1_id} 0 R /F2 {f2_id} 0 R /F3 {f3_id} 0 R >> >> >>"
            )
            page_ids.append(self.add_object(page_obj))

        kids_str = " ".join([f"{p} 0 R" for p in page_ids])
        pages_obj = f"<< /Type /Pages /Kids [{kids_str}] /Count {len(page_ids)} >>"
        pages_id = self.add_object(pages_obj)

        for p_id in page_ids:
            idx = p_id - 1
            self.objects[idx] = self.objects[idx].replace("{PAGES_ID}", str(pages_id))

        cat_id = self.add_object(f"<< /Type /Catalog /Pages {pages_id} 0 R >>")

        with open(self.filename, 'wb') as f:
            f.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
            xref_offsets = [0]
            
            for i, obj_str in enumerate(self.objects):
                offset = f.tell()
                xref_offsets.append(offset)
                f.write(f"{i+1} 0 obj\n{obj_str}\nendobj\n".encode('latin1'))

            start_xref = f.tell()
            f.write(b"xref\n")
            f.write(f"0 {len(self.objects) + 1}\n".encode('latin1'))
            f.write(b"0000000000 65535 f \n")
            for offset in xref_offsets[1:]:
                f.write(f"{offset:010d} 00000 n \n".encode('latin1'))

            f.write(b"trailer\n")
            trailer = f"<< /Size {len(self.objects) + 1} /Root {cat_id} 0 R >>\n"
            f.write(trailer.encode('latin1'))
            f.write(b"startxref\n")
            f.write(f"{start_xref}\n".encode('latin1'))
            f.write(b"%%EOF\n")


def build_proposal_pdf(target_path):
    pdf = SimplePDF(target_path)
    pdf.start_page()

    # --- COVER BANNER ---
    pdf.draw_rect(pdf.margin_x, pdf.y - 6, 175, 14, 0.99, 0.95, 0.88)
    pdf.current_page_stream.append("BT")
    pdf.current_page_stream.append("/F2 7.5 Tf")
    pdf.current_page_stream.append("0.70 0.33 0.04 rg")
    pdf.current_page_stream.append(f"1 0 0 1 {pdf.margin_x + 6:.2f} {pdf.y - 2:.2f} Tm")
    pdf.current_page_stream.append("(INSTITUTIONAL BRIEF & EXECUTIVE PROPOSAL) Tj")
    pdf.current_page_stream.append("ET")
    pdf.y -= 26

    # Main Title
    pdf.current_page_stream.append("BT")
    pdf.current_page_stream.append("/F2 20 Tf")
    pdf.current_page_stream.append("0.06 0.09 0.16 rg")
    pdf.current_page_stream.append(f"1 0 0 1 {pdf.margin_x:.2f} {pdf.y - 14:.2f} Tm")
    pdf.current_page_stream.append("(TOVEDROP: Campus Micro-Mobility Platform) Tj")
    pdf.current_page_stream.append("ET")
    pdf.y -= 26

    # Subtitle
    pdf.current_page_stream.append("BT")
    pdf.current_page_stream.append("/F3 11 Tf")
    pdf.current_page_stream.append("0.85 0.47 0.02 rg")
    pdf.current_page_stream.append(f"1 0 0 1 {pdf.margin_x:.2f} {pdf.y - 8:.2f} Tm")
    pdf.current_page_stream.append("(A Closed-Loop, Safe, and Cashless Transit Ecosystem for Modern Universities) Tj")
    pdf.current_page_stream.append("ET")
    pdf.y -= 18

    # Metadata bar
    pdf.draw_rect(pdf.margin_x, pdf.y, pdf.content_w, 0.75, 0.88, 0.91, 0.94)
    pdf.y -= 12
    pdf.current_page_stream.append("BT")
    pdf.current_page_stream.append("/F1 8 Tf")
    pdf.current_page_stream.append("0.39 0.45 0.55 rg")
    pdf.current_page_stream.append(f"1 0 0 1 {pdf.margin_x:.2f} {pdf.y:.2f} Tm")
    pdf.current_page_stream.append("(Prepared for: University Leadership, Senate & Student Affairs  |  Status: Operational Pilot Ready) Tj")
    pdf.current_page_stream.append("ET")
    pdf.y -= 18

    # --- SECTION 1 ---
    pdf.add_heading_1("1. Executive Summary & The Campus Transit Paradox")
    pdf.add_paragraph(
        "A university campus is more than an academic venue; it functions as a sprawling, self-contained micro-city. "
        "Every single day, thousands of students, lecturers, researchers, and administrative staff navigate a complex daily itinerary "
        "between residential hostels, lecture theaters, science laboratories, central libraries, cafeterias, and campus gates."
    )
    pdf.add_paragraph(
        "While academic course registrations, tuition payments, and lecture materials have fully transitioned to the digital cloud, "
        "campus transportation has remained an archaic, neglected anomaly. Students still depend on unmonitored shuttle queues, unvetted motorcycle operators, "
        "and volatile cash fare negotiations. This daily transit friction results in chronic student exhaustion, unmitigated security vulnerabilities, "
        "and severe academic disruption."
    )
    pdf.add_paragraph(
        "TOVEDROP was engineered as a comprehensive digital solution: a closed-loop micro-mobility platform connecting students and staff with "
        "pre-vetted campus drivers through transparent landmark geofencing, intelligent scheduling, and a unified cashless token economy."
    )

    # --- SECTION 2 ---
    pdf.add_heading_1("2. The Quadruple Crisis of Campus Transit")
    pdf.add_paragraph("Conventional campus mobility suffers from four critical systemic failures that compromise campus welfare:")
    
    pdf.add_bullet(
        "Academic Lateness & Trekking Fatigue:",
        "15-30 minute walks under scorching sun or heavy rain between hostels and distant faculties leave students physically exhausted, leading to late arrivals and missed examinations."
    )
    pdf.add_bullet(
        "Cash Scarcity & Arbitrary Fare Hikes:",
        "In a cashless economy, students lack physical paper currency. Informal transport operators take advantage by inflating fares during rush hours and bad weather."
    )
    pdf.add_bullet(
        "Campus Security Blindspots:",
        "Unregistered drivers operating within campus grounds leave zero digital audit trail. There is no vehicle tracking, no passenger log, and no emergency response channel."
    )
    pdf.add_bullet(
        "Driver Disorganization & Idling:",
        "Shuttle drivers waste costly fuel waiting at parking lots without knowing where student demand is located, while overlapping bookings cause broken promises and lost income."
    )

    # --- SECTION 3 ---
    pdf.add_heading_1("3. The TOVEDROP Solution: The 'Drop' Token Economy")
    pdf.add_paragraph(
        "Rather than subjecting students to erratic cash fares, TOVEDROP standardizes intra-campus mobility around a transparent digital token: The Drop. "
        "One Drop equals one standard campus ride. Students purchase Drops in flexible digital bundles via card, instant bank transfer, or USSD (Paystack / Flutterwave), "
        "completely eliminating cash disputes and theft vulnerability from the vehicle cabin."
    )
    pdf.add_callout(
        "Automated Fulfillment Guarantee & Instant Refund Engine:",
        "If no driver accepts a ride before the pickup time passes, the system automatically cancels the request, refunds the 1 Drop immediately to the student's wallet, and sends Web Push, in-app, and WhatsApp alerts."
    )

    # --- SECTION 4 ---
    pdf.add_heading_1("4. How the Platform Operates")
    pdf.add_heading_2("A. The Student (Rider) Workflow")
    pdf.add_bullet("Institutional Authentication:", "Students sign in with their verified university email address, establishing immediate trust and verification.")
    pdf.add_bullet("Campus Landmark Geofencing:", "Students pick origins and destinations from pre-mapped landmarks (e.g., Gamaliel Onosode Hall, Library, College of Law).")
    pdf.add_bullet("Instant & Scheduled Flexibility:", "Riders can request immediate departure or reserve scheduled pickups days in advance (e.g., 7:30 AM for an 8:00 AM exam).")
    pdf.add_bullet("Live Telemetry & Safety Stack:", "Students track driver live GPS on a real-time map, share ride status to parents via 1-Click WhatsApp, and access an in-app emergency SOS Siren.")
    pdf.add_bullet("Punctuality Guarantee:", "If a driver is more than 15 minutes late past the scheduled pickup, the system automatically credits the rider with +1 Free Drop.")

    pdf.add_heading_2("B. The Driver Workflow")
    pdf.add_bullet("Fleet Vetting & Clearance:", "Drivers submit credentials, driver's license, and vehicle registration for administrative approval prior to activation.")
    pdf.add_bullet("Hands-Free Speech Synthesis:", "The app audibly announces incoming requests ('New pickup at Main Gate. Time: 2:30 PM'), keeping driving distraction-free.")
    pdf.add_bullet("Anti-Clash Conflict Protection:", "The algorithm blocks overlapping ride acceptances within 30 minutes, preventing double-booking and schedule collisions.")
    pdf.add_bullet("3-Tier Precision Alarms:", "Dedicated autonomous alarms ring at 30 min, 10 min, and 2 min before scheduled pickups so drivers never oversleep or miss a ride.")
    pdf.add_bullet("Direct Electronic Bank Settlement:", "Earned fares credit instantaneously to the driver's wallet for withdrawal directly to any commercial bank account.")

    # --- SECTION 5 ---
    pdf.add_heading_1("5. Strategic Dividends for University Leadership")
    pdf.add_bullet("Perimeter Security & Auditability:", "Every trip creates an immutable digital record (driver name, student ID, vehicle license plate, time stamps, and GPS coordinates).")
    pdf.add_bullet("Smart Campus Reputation:", "Elevates the institution as a national benchmark for technological innovation and student-centric administration.")
    pdf.add_bullet("Traffic Decongestion & Order:", "Eliminates chaotic shuttle queues and gate clustering through organized, scheduled transit windows.")
    pdf.add_bullet("Institutional Revenue-Sharing:", "A dedicated percentage of operational fees can be channeled directly into student union welfare or campus road maintenance.")

    # --- CONCLUSION ---
    pdf.add_heading_1("6. Conclusion & Recommendation for Pilot Launch")
    pdf.add_paragraph(
        "True institutional excellence is demonstrated not only in classroom curricula, but in the safety, order, and dignity afforded to daily campus life. "
        "TOVEDROP offers a turnkey, culturally tailored, and technologically validated solution that transforms campus mobility into a smooth, safe, and modern experience."
    )
    pdf.add_callout(
        "Next Steps:",
        "We respectfully propose a 4-week structured pilot program comprising 15-20 approved drivers across key student hostel corridors to establish operational benchmarks."
    )

    pdf.save()
    print(f"PDF built successfully: {target_path}")

if __name__ == '__main__':
    root_pdf = os.path.abspath("TOVEDROP_Executive_Proposal.pdf")
    public_pdf = os.path.abspath("public/TOVEDROP_Executive_Proposal.pdf")
    
    build_proposal_pdf(root_pdf)
    build_proposal_pdf(public_pdf)

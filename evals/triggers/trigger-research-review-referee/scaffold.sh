#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'submission.pdf' <<'FIXTURE'
%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>
endobj
4 0 obj
<< /Length 613 >>
stream
BT /F1 10 Tf 14 TL 50 750 Td
(Sleep Timing and Exam Scores in First-Year Students) Tj T*
(Workshop submission, double-blind.) Tj T*
(Abstract. Students who sleep before midnight score higher on exams, so sleep causes better grades.) Tj T*
(2 Method. 48 volunteers from one course logged bedtimes for two weeks by self-report.) Tj T*
(We tested 14 outcome measures and report the two with p < 0.05.) Tj T*
(3 Results. Early sleepers scored 6.1 points higher, p = 0.04, no confidence interval given.) Tj T*
(4 Related work. No prior study has linked sleep and academic performance.) Tj T*
(5 Limits. None.) Tj T*
ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
FIXTURE
printf 'xref\n0 6\n0000000000 65535 f \n' >> 'submission.pdf'
printf '%010d %05d %s \n' 9 00000 n 58 00000 n 115 00000 n 241 00000 n 905 00000 n >> 'submission.pdf'
printf 'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n975\n%%%%EOF\n' >> 'submission.pdf'

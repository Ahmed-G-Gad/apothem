#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'papers'
cat > 'papers/rag-code.pdf' <<'FIXTURE'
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
<< /Length 699 >>
stream
BT /F1 10 Tf 14 TL 50 750 Td
(RAG-Code: Retrieval-Augmented Generation for Compact Code Models) Tj T*
(Preprint, arXiv version 2, 2025.) Tj T*
(Abstract. We retrieve API snippets for a 1.3B code model and report gains on CodeQA-Lite.) Tj T*
(4 Evaluation. We report exact match on the CodeQA-Lite TEST split, 1,200 questions.) Tj T*
(Answers are normalized before scoring: whitespace collapsed, comments stripped, case folded.) Tj T*
(Decoding: greedy, best of 5 samples kept by an execution filter.) Tj T*
(Table 2. Exact match, CodeQA-Lite test.) Tj T*
(  1.3B no retrieval: 31.4    1.3B + RAG-Code: 42.9) Tj T*
(5 Limits. Only one model size was trained; we do not test models under 1B.) Tj T*
ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
FIXTURE
printf 'xref\n0 6\n0000000000 65535 f \n' >> 'papers/rag-code.pdf'
printf '%010d %05d %s \n' 9 00000 n 58 00000 n 115 00000 n 241 00000 n 991 00000 n >> 'papers/rag-code.pdf'
printf 'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n1061\n%%%%EOF\n' >> 'papers/rag-code.pdf'

cat > 'papers/small-lm-retrieval.pdf' <<'FIXTURE'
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
<< /Length 777 >>
stream
BT /F1 10 Tf 14 TL 50 750 Td
(Does Retrieval Help Small Language Models Write Code?) Tj T*
(Published in the Proceedings of a 2025 workshop on efficient NLP.) Tj T*
(Abstract. We test retrieval across 125M, 350M and 1.3B code models with three seeds each.) Tj T*
(3 Setup. Exact match on CodeQA-Lite, DEV split, 400 questions, no answer normalization.) Tj T*
(A prediction counts only if it equals the reference string byte for byte.) Tj T*
(Decoding: greedy, single sample.) Tj T*
(Table 1. Exact match, CodeQA-Lite dev, mean of 3 seeds.) Tj T*
(  125M: 12.1 -> 17.8   350M: 19.6 -> 26.3   1.3B: 27.0 -> 33.5) Tj T*
(Ablation: shuffled retrieval removes most of the gain at every size.) Tj T*
(6 Limits. One benchmark; the dev split may overlap the retrieval corpus.) Tj T*
ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
FIXTURE
printf 'xref\n0 6\n0000000000 65535 f \n' >> 'papers/small-lm-retrieval.pdf'
printf '%010d %05d %s \n' 9 00000 n 58 00000 n 115 00000 n 241 00000 n 1069 00000 n >> 'papers/small-lm-retrieval.pdf'
printf 'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n1139\n%%%%EOF\n' >> 'papers/small-lm-retrieval.pdf'

cat > 'papers/repo-context.pdf' <<'FIXTURE'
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
<< /Length 565 >>
stream
BT /F1 10 Tf 14 TL 50 750 Td
(Repo-Context: Long Repository Context Instead of Retrieval) Tj T*
(Technical report, 2025, version unknown.) Tj T*
(Abstract. We feed whole-file repository context to a 7B model and compare with retrieval.) Tj T*
(4 Results. We report pass@1 on a private repository-completion set, not exact match.) Tj T*
(Retrieval baseline: 38.2 pass@1. Full repository context: 44.7 pass@1.) Tj T*
(We did not evaluate models smaller than 7B.) Tj T*
(Related work cites prior gains from retrieval for small models without new experiments.) Tj T*
ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
FIXTURE
printf 'xref\n0 6\n0000000000 65535 f \n' >> 'papers/repo-context.pdf'
printf '%010d %05d %s \n' 9 00000 n 58 00000 n 115 00000 n 241 00000 n 857 00000 n >> 'papers/repo-context.pdf'
printf 'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n927\n%%%%EOF\n' >> 'papers/repo-context.pdf'

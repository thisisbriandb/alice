# Post LinkedIn 01 : extracteurs PDF

Format : carrousel (document PDF) → `carrousel.pdf`. Slides seules : `slides/01.png` … `10.png` (1080×1350).
Régénérer : `node build.mjs` (Playwright requis).

Identité : Geist + Geist Mono, noir sur blanc, filets fins 1 px, icônes Lucide au trait fin (licence ISC).

## Texte

Which PDF extractor should you choose for your RAG?

On our benchmark, the one that recovered the most text was the worst of the three.

On 235 scientific articles, I compared three PDF extractors against the publisher's XML version, used as ground truth.

PyMuPDF recovered 98.7% of the text. The best score.

But:
→ 0% of section headings
→ 0% of table cells
→ 0% of figure captions
→ almost one extracted word in three was noise: page headers, author lists, references

For RAG, that's a dealbreaker. Without headings, you chunk blindly. Without tables, you lose the numbers, which is exactly what people come looking for.

Docling is much slower (2.5 s per page vs 0.003 s), but it recovered 94% of the numbers and 61.5% of table cells. With a small custom adapter on top, it gets 87.6% of section headings.

The lesson: "text recovered" is the wrong metric. Measure what your use case actually needs: structure, numbers, tables.

PyMuPDF didn't go away. It now runs our quality checks, where its speed is a real asset.

So: Docling when you need structure, PyMuPDF when you need speed. And either way, test on your own documents against a ground truth.

Which one do you use, and why?

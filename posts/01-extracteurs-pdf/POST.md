# Post LinkedIn 01 : extracteurs PDF

Format : une seule image animée, 1080×1350.
- `image.mp4` : à publier sur LinkedIn (14 s, sans son)
- `image.gif` : variante légère (810 px)
- `image.png` : image fixe finale

Régénérer : `node image.mjs` (Playwright + ffmpeg).
Identité : Geist + Geist Mono, blanc, noir, un seul accent orange #FF4D00, icônes Lucide (ISC) tracées à l'écran.
Chiffres : biblio/rag/CHOIX_TECHNIQUES.md § 1 (235 articles, XML éditeur comme référence).

## Texte

Which PDF extractor should you choose for your RAG?

On our benchmark, the one that recovered the most text was the worst of the three.

235 scientific articles. 3 extractors: PyMuPDF, GROBID, Docling. The publisher's XML version as ground truth.

PyMuPDF recovered 98.7% of the text. The best score. But:
→ 0% of section headings
→ 0% of table cells
→ 0% of figure captions
→ almost one extracted word in three was noise

For RAG, that's a dealbreaker. Without headings, you chunk blindly. Without tables, you lose the numbers, which is exactly what people come looking for.

GROBID gives the cleanest text, but loses the tables: half of the cells, and only 77% of the numbers.

Docling is much slower (2.5 s per page vs 0.003 s), but it keeps what RAG needs: 94% of the numbers, 61.5% of table cells, and 87.6% of section headings with a small custom adapter.

The lesson: "text recovered" is the wrong metric. Measure what your use case actually needs.

None of them went away. PyMuPDF runs our quality checks, GROBID reads article titles.

Which one do you use, and why?

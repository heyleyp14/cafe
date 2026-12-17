# Ingeniería Solidaria submission packages (BioCafe)

Objective: retarget the research article and the systematic review from Entre Ciencia e Ingeniería to Ingeniería Solidaria (UCC). Branch `feat/ingenieria-solidaria-package`; delivery `ask-on-risk`; runner: `.venv/bin/python` (python-docx, pypdf, matplotlib, openpyxl), checks are scripted structural checks over the generated files.

## Specs

- S1 Target journal: "https://revistas.ucc.edu.co/index.php/in/es/about/submissions" (Ingeniería Solidaria, Ediciones UCC). Both articles: "ambos" (research article and systematic review).
- S2 Manuscript: Word .docx "adaptado estrictamente a la Plantilla oficial del artículo"; "Archivo principal del manuscrito anonimizado".
- S3 Length: "entre 6.000 y 8.000 palabras para artículos de investigación, reflexión o revisión". Review: "al menos 50 referencias".
- S4 Title "no supera las 20 palabras"; abstract "no excede las 250 palabras" with structure "Introducción, Metodología, Resultados, Conclusiones, Originalidad y Limitaciones"; "De 3 a 6 palabras clave normalizadas"; title, abstract and keywords "en inglés y español".
- S5 Authors: "URL completa del ORCID iD de cada autor" and "El ID de CvLAC es obligatorio para autores colombianos".
- S6 IEEE: references numbered by order of appearance, initials then surname, "DOI ... o URL activos"; every cited reference listed and vice versa.
- S7 "Las tablas y figuras se adjuntan por separado como archivos complementarios editables, en formato JPG o PNG, con una resolución mínima de 300 dpi y un peso máximo de 500 KB por imagen"; "Cada tabla, figura o gráfico debe indicar su fuente"; tables editable ("se sugiere Excel").
- S8 Mandatory forms: "Declaración de Honestidad Creativa (Uso de IA)", "Formulario de Licencia de Publicación, Declaración de Autoría y Compromiso Ético" and "Ficha de autor(es)" (one per author).
- S9 Assumptions (not user-stated): manuscripts stay in Spanish (journal accepts Spanish; English only "sugiere"); authors are the 4 of the corrected packages (Parada, Cordero, Escalante, Chacón); author data the repo lacks is marked "POR COMPLETAR"; author identities go in a separate title page so the main file stays anonymized; no fact is invented — new content comes only from repository data and verified reference metadata.

## Tasks

| ID | Specs | Route | Status | Commit |
|---|---|---|---|---|
| T1 Research article content for UCC (≥6000 words, structured bilingual abstract, figures 300 dpi) | S2-S4, S6, S7 | delegated (writer trigger a: parallel with T2) | done: 6780 words (builder count), 42 refs, 15 tables, 6 figures | commit 2 |
| T2 Systematic review content for UCC (≥6000 words, ≥50 refs) | S2-S4, S6, S7 | delegated (writer trigger a: parallel with T1) | done: 6602 words, 73 refs (72 + AI tool), 9 tables, 3 figures | commit 3 |
| T3 Builder: UCC template manuscript (anonymized), title page, figures/tables files | S2, S4-S7 | inline | done | commit 1 |
| T4 Forms: license docx, author sheets PDF x4, AI declaration PDF | S5, S8 | inline | done (rendered and inspected) | commit 1 |
| T5 Package check against S2-S8 and report | S1-S8 | inline | done | commit 3 |

## Log

- L1 (2026-12-17) User: "valide por favor si existen archivos preparados para subir a una revista" → "para que revista estaban orientados?" → "ahora se quiere orientar a esta: \"https://revistas.ucc.edu.co/index.php/in/es/about/submissions\"" → asked which article → "ambos".
- L2 Mapping: corrected docx = old generator output + 2 co-authors; review body ~1200 words / ~44 refs, research ~3600 words; Scopus export (50 entries) in nueva_actividad/zotero_scopus_zeed.bib; journal templates stored in articulo/ingenieria_solidaria/plantillas/.
- L3 Builder asserts S3/S4/S6/S7 on every run (title ≤20 words, abstract labels and ≤250 words, 3-6 keywords, headings, body 6000-8000 words, ≥50 refs for the review, every ref cited, figures ≥300 dpi ≤500 KB). Word export: research 26 pages, review 27 pages, inspected visually. Anonymization scan of both manuscripts (names, emails, groups, university, old journal): no hits.
- L4 Form defects of the journal PDFs handled by drawing text: reviewer fields of the author sheet share names; citation style and AI yes/no share one radio group; AI declaration has 2 co-investigator blocks for 3 co-authors (third block copied). Repository paths in table/figure sources replaced by "Elaboración propia con datos experimentales del proyecto".
- L5 Pending for the authors (marked POR COMPLETAR): CvLAC, document type/number and phone of Escalante and Chacón; recent publications of all authors; evaluator yes/no; signatures of Parada, Escalante and Chacón; signing date set to 17/12/2026. The 40 Scopus studies were cited from RIS abstracts without Crossref DOI verification. Engram mirror pending (memory tools not loaded this session).
- L6 (2026-12-17) User: "Investigue si no esta el CvLAC de ellos, las firmas si estan por favor valide". CvLAC found on GrupLAC: Escalante cod_rh=0000154136 (Observatorio Público COL0140622, same ORCID), Chacón cod_rh=0000014216 (GIIDAC COL0198711; CvLAC links a second ORCID 0000-0003-3615-5787 and lists the master's at Universidad Lisandro Alvarado, not UNET; no postdoc listed). Signatures: only Lisbeth Cordero's exists (repo, corrected packages and Downloads searched).
- L7 (2026-12-17) User: "los documentos de juan carlos es cc 2.000.011.164, chacón es 1.127.349.566 y telefonos son : juan ->3178128415 , chacon -> 3153964235, marque como no la de evaluador, el orcid de cahcon el que mencione la universidad de pamplona al finaliar me indica que queda pendiente". Applied: documents, phones, evaluator = No on the 4 sheets, Chacón ORCID 0000-0002-6582-3142 kept. Pending: recent publications of the 4 authors; signatures of Parada, Escalante and Chacón.
- L8 (2026-12-17) User: "las firmas estan en afiliaciones 2026_2 y el png la de Heyley en ~/Descargas". Heyley: ~/Descargas/firma.png. Escalante and Chacón: images under their blocks in ~/Descargas/afiliaciones 2026_2 noviembre.docx (Escalante's reads like "JGC": to confirm). Signatures placed in the license (4 blocks, kept on one page each) and the AI declaration (investigator + 3 co-investigators, with dates). Pending: recent publications of the 4 authors.
- L9 (2026-12-17) User: "parada y cordero no, de los ostros consulte en el orcid o en el cvlac". Parada/Cordero: "No.". Escalante: 6 of his 12 2025-2026 works (ORCID). Chacón: no 2025-2026 works in CvLAC or either ORCID; his latest are two 2024 SpringerBriefs chapters. Final scan: 0 yellow or red fields in both packages.

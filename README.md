# ocr_10: raw OCR text

Machine-read text (Chandra 2) of 1,602 printed works on Ceylon, from the seventeenth century to 1949, read from scans
on the Internet Archive: Blue Books, administration reports, gazettes, censuses, ordinances and law reports; reports
of the medical, agricultural and research departments; directories and almanacs; journals and bulletins; books on
coffee, tea, rubber, coconut, cinchona and pearl fisheries; natural history; histories, memoirs and travel accounts.
559,027 scan pages.

This is raw OCR, uncorrected, as the model produced it. It is a data repository: research projects cite and display
passages from these files. The landing page for all the OCR repositories is [jimclifford.ca/ocr](https://jimclifford.ca/ocr/).

## What is not here

- The *Colonial Office List* volumes read in the same run: they are in [ocr_6](https://github.com/jburnford/ocr_6).
- *The Tropical Agriculturist*: it is in [ocr_9](https://github.com/jburnford/ocr_9).
- Modern scholarship and works first published in 1950 or later, a scan whose licence forbids derivatives, a
  manuscript register released for research use only, and bulk uploads unrelated to Ceylon. `manifest/excluded.tsv`
  lists all 55 left out, with the reason for each.

## Layout

| Path | What |
|---|---|
| `manifest/volumes.tsv` | One row per work: archive.org identifier, title, date (and how it was found), the scan it was read from (`source_url`), subject group, pages, OCR settings and dates, licence, and the path of its text |
| `manifest/pieces.tsv` | The OCR output each text comes from, and its run date |
| `manifest/excluded.tsv` | Items in the source list that are not published here, with the reason |
| `manifest/decisions.tsv` | Items checked by hand: dropped, or dated from the title page |
| `text/<id>/<id>.md` | The whole work as one Markdown file. Tables are HTML `<table>` elements |
| `text/<id>/<id>_metadata.json` | Chandra's page metadata (page size, token counts), `page_num` = scan page |
| `scripts/` | `make_inputs.py` builds the input list from the selection and the hand decisions; `build_ocr_release.py` builds this tree |

Most identifiers are the archive.org item. Three archive.org items each hold several almanacs; those are split by year
as `<item>__<file>`.

**Page markers.** A line of the form `12------…` opens scan page 12 (pages count from 0, in the order of the PDF;
page 0 has no marker).

**Dates.** `date` is the printing date where the scan or catalogue gives one. Where it did not, the date was taken from
the title page: `date_note` says so, and `c. YYYY` marks an estimate from the latest year printed on the first pages
(for reprints, such as the Asian Educational Services facsimiles, this is the reprint's year, not the first edition's).
Ten works remain undated.

## Citing a passage

Cite the printed work by volume and page as usual, and point to the OCR text at a fixed commit, so that line numbers
never move:

    https://raw.githubusercontent.com/jburnford/ocr_10/<commit>/text/<id>/<id>.md

with the scan page (from the page marker) and the line range.

## OCR

Chandra 2 (`datalab-to/chandra-ocr-2`) served by vLLM, paginated output, 2026, on Alliance Canada and university GPU
clusters; other settings were not recorded. Known limits of the model: rows of large tables can slip; images are
described in alt text, not included; on blank or near-blank pages it sometimes writes invented text (in one volume, a
copyright notice that is not in the scan).

## Licences

- **CC0 1.0** (1,591 works): the OCR text is dedicated to the public domain under
  [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
- **CC BY-NC 3.0** (7 works, the `biostor-*` articles): the scans are licensed
  [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/) on the Internet Archive, so the OCR text carries the
  same licence.
- **CC BY 4.0** (4 works): the scans are licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) by their
  contributors; credit the scan's contributor (see `source_url`).

Each work's licence is in `manifest/volumes.tsv`, column `licence`. If you hold rights in any work here, open an issue
and it will be removed.

## Contact

Jim Clifford, HGIS Lab, University of Saskatchewan.

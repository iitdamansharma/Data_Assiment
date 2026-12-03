#!/usr/bin/env python3
"""
Generate a valid multi-sheet Excel (.xlsx) workbook using Python standard library
(zipfile + xml.sax.saxutils) containing raw sheets, cleaned sheets, cleaning_log,
quarantined_records, and data_dictionary.
"""

import csv
import os
import zipfile
from xml.sax.saxutils import escape

ROOT = "/home/aman/.gemini/antigravity/scratch/myna-mahila-assignment"
RAW_DIR = os.path.join(ROOT, "data", "raw")
CLEAN_DIR = os.path.join(ROOT, "data", "cleaned")
OUT_XLSX = os.path.join(CLEAN_DIR, "myna_bolo_cleaned.xlsx")


def read_csv_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        return list(reader)


def col_letter(idx):
    """1-based column index to Excel column letters (1 -> A, 27 -> AA)."""
    res = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        res = chr(65 + rem) + res
    return res


def is_int_or_float(val):
    if val == "" or val is None:
        return False
    try:
        int(val)
        return True
    except ValueError:
        return False


def build_sheet_xml(rows):
    lines = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>',
        "<sheetData>",
    ]
    for r_idx, row in enumerate(rows, start=1):
        lines.append(f'<row r="{r_idx}">')
        for c_idx, val in enumerate(row, start=1):
            ref = f"{col_letter(c_idx)}{r_idx}"
            style = ' s="1"' if r_idx == 1 else ""
            if val is None or val == "":
                continue
            if r_idx > 1 and is_int_or_float(val):
                lines.append(f'<c r="{ref}"{style}><v>{val}</v></c>')
            else:
                lines.append(
                    f'<c r="{ref}" t="inlineStr"{style}><is><t>{escape(str(val))}</t></is></c>'
                )
        lines.append("</row>")
    lines.append("</sheetData></worksheet>")
    return "\n".join(lines)


def create_workbook(sheets, out_path):
    """sheets: list of (sheet_name, rows_list)"""
    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
    ]
    for i in range(1, len(sheets) + 1):
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
    content_types.append("</Types>")

    root_rels = "\n".join([
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>',
        "</Relationships>",
    ])

    wb_xml = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">',
        "<sheets>",
    ]
    wb_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
        '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
    ]
    for i, (name, _) in enumerate(sheets, start=1):
        wb_xml.append(f'<sheet name="{escape(name[:31])}" sheetId="{i}" r:id="rId{i}"/>')
        wb_rels.append(
            f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
        )
    wb_xml.append("</sheets></workbook>")
    wb_rels.append("</Relationships>")

    styles_xml = "\n".join([
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        '<fonts count="2">'
        '<font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>'
        "</fonts>",
        '<fills count="3">'
        '<fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FF8B1E63"/><bgColor indexed="64"/></patternFill></fill>'
        "</fills>",
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>',
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>',
        '<cellXfs count="2">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>'
        "</cellXfs>",
        "</styleSheet>",
    ])

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "\n".join(content_types))
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", "\n".join(wb_xml))
        zf.writestr("xl/_rels/workbook.xml.rels", "\n".join(wb_rels))
        zf.writestr("xl/styles.xml", styles_xml)
        for i, (_, rows) in enumerate(sheets, start=1):
            zf.writestr(f"xl/worksheets/sheet{i}.xml", build_sheet_xml(rows))


def main():
    sheets = [
        ("users_cleaned", read_csv_rows(os.path.join(CLEAN_DIR, "users_cleaned.csv"))),
        ("events_cleaned", read_csv_rows(os.path.join(CLEAN_DIR, "events_cleaned.csv"))),
        ("chatbot_interactions_cleaned", read_csv_rows(os.path.join(CLEAN_DIR, "chatbot_interactions_cleaned.csv"))),
        ("cleaning_log", read_csv_rows(os.path.join(CLEAN_DIR, "cleaning_log.csv"))),
        ("quarantined_records", read_csv_rows(os.path.join(CLEAN_DIR, "quarantined_records.csv"))),
        ("data_dictionary", read_csv_rows(os.path.join(RAW_DIR, "data_dictionary.csv"))),
        ("users_raw", read_csv_rows(os.path.join(RAW_DIR, "users_raw.csv"))),
        ("events_raw", read_csv_rows(os.path.join(RAW_DIR, "events_raw.csv"))),
        ("chatbot_interactions_raw", read_csv_rows(os.path.join(RAW_DIR, "chatbot_interactions_raw.csv"))),
    ]
    create_workbook(sheets, OUT_XLSX)
    print(f"Workbook generated: {OUT_XLSX} ({os.path.getsize(OUT_XLSX)} bytes)")

    # Verify zip & XML integrity
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(OUT_XLSX, "r") as zf:
        for name in zf.namelist():
            if name.endswith(".xml") or name.endswith(".rels"):
                ET.fromstring(zf.read(name))
        print(f"Verified {len(zf.namelist())} OOXML parts inside {OUT_XLSX}")


if __name__ == "__main__":
    main()

# Dependency-free XLSX export for MindBridge.
import json
import math
import re
import sqlite3
import zipfile
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

TABLES = [
    ("sessions", "Sessions"),
    ("messages", "Chat History"),
    ("mood_logs", "Mood Tracking"),
    ("thought_records", "Thought Diary"),
    ("sleep_logs", "Sleep Journal"),
    ("tests", "Assessments"),
    ("activities", "Activities"),
    ("session_summaries", "Session Summaries"),
    ("session_profiles", "Session Profiles"),
]

def _clean_text(value):
    text = str(value)
    text = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", text)
    return text[:32767]

def _excel_col(number):
    result = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result

def _json_safe(value):
    if value is None:
        return ""
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, ensure_ascii=False, default=str)
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    return value

def _cell_xml(reference, value, style=None):
    style_attr = f' s="{style}"' if style is not None else ""
    value = _json_safe(value)
    if value == "":
        return f'<c r="{reference}"{style_attr}/>'
    if isinstance(value, bool):
        return f'<c r="{reference}" t="b"{style_attr}><v>{1 if value else 0}</v></c>'
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f'<c r="{reference}"{style_attr}><v>{value}</v></c>'
    text = escape(_clean_text(value))
    return f'<c r="{reference}" t="inlineStr"{style_attr}><is><t xml:space="preserve">{text}</t></is></c>'

def _worksheet_xml(headers, rows):
    all_rows = [headers] + list(rows)
    column_count = max(1, len(headers))
    last_col = _excel_col(column_count)
    last_row = max(1, len(all_rows))
    widths = []
    for index in range(column_count):
        longest = 10
        for row in all_rows[:250]:
            if index < len(row):
                longest = max(longest, min(len(str(_json_safe(row[index]))), 48))
        widths.append(min(max(longest + 2, 12), 50))
    cols_xml = "".join(
        f'<col min="{i + 1}" max="{i + 1}" width="{width}" customWidth="1"/>'
        for i, width in enumerate(widths)
    )
    row_xml = []
    for row_index, row in enumerate(all_rows, start=1):
        cells = []
        for col_index in range(column_count):
            value = row[col_index] if col_index < len(row) else ""
            cells.append(_cell_xml(f"{_excel_col(col_index + 1)}{row_index}", value, 1 if row_index == 1 else None))
        row_xml.append(f'<row r="{row_index}">{"".join(cells)}</row>')
    freeze = (
        '<sheetViews><sheetView workbookViewId="0">'
        '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
        '<selection pane="bottomLeft" activeCell="A2" sqref="A2"/>'
        '</sheetView></sheetViews>'
    )
    autofilter = f'<autoFilter ref="A1:{last_col}{last_row}"/>' if headers and len(all_rows) > 1 else ""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'{freeze}<cols>{cols_xml}</cols><sheetData>{"".join(row_xml)}</sheetData>'
        f'{autofilter}<pageMargins left="0.25" right="0.25" top="0.5" bottom="0.5" header="0.2" footer="0.2"/>'
        '</worksheet>'
    )

def _styles_xml():
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="2">
    <font><sz val="11"/><name val="Aptos"/></font>
    <font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Aptos"/></font>
  </fonts>
  <fills count="3">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF514A7A"/><bgColor indexed="64"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border><left/><right/><top/><bottom style="thin"><color rgb="FFD9D6E8"/></bottom><diagonal/></border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="2">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"/>
  </cellXfs>
  <cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>'''

def _read_table(connection, table_name):
    exists = connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table_name,)
    ).fetchone()
    if not exists:
        return [], []
    cursor = connection.execute(f'SELECT * FROM "{table_name}"')
    columns = [item[0] for item in cursor.description or []]
    rows = [tuple(row) for row in cursor.fetchall()]
    return [name.replace("_", " ").title() for name in columns], rows

def _browser_rows(items):
    if not isinstance(items, list):
        return [], []
    normalized, keys = [], []
    for item in items:
        if isinstance(item, dict):
            normalized.append(item)
            for key in item:
                if key not in keys:
                    keys.append(key)
        else:
            normalized.append({"Record": item})
            if "Record" not in keys:
                keys.append("Record")
    headers = [key.replace("_", " ").title() for key in keys]
    rows = [[item.get(key, "") for key in keys] for item in normalized]
    return headers, rows

def build_excel_workbook(database_path, browser_data=None):
    browser_data = browser_data if isinstance(browser_data, dict) else {}
    connection = sqlite3.connect(str(database_path))
    sheets = []
    overview_rows = [
        ["Export generated", datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")],
        ["Database", "MindBridge local SQLite database"],
        ["Export scope", "All records in the listed database tables, across all sessions"],
        ["Browser data", "Separate browser-local snapshot sheets; these may overlap with synced database records"],
        ["", ""],
    ]
    try:
        for table_name, sheet_name in TABLES:
            headers, rows = _read_table(connection, table_name)
            if not headers:
                headers = ["No columns found"]
            sheets.append((sheet_name, headers, rows))
            overview_rows.append([sheet_name, len(rows)])
    finally:
        connection.close()

    for sheet_name, key in [
        ("Browser Assessments", "assessments"),
        ("Browser Mood", "mood"),
        ("Browser Sleep", "sleep"),
        ("Browser Activities", "activities"),
    ]:
        headers, rows = _browser_rows(browser_data.get(key, []))
        if not headers:
            headers = ["No browser-local records"]
        sheets.append((sheet_name, headers, rows))
        overview_rows.append([sheet_name, len(rows)])

    sheets.insert(0, ("Overview", ["Item", "Count / Details"], overview_rows))
    output = BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        content_types = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
            + "".join(
                f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                for i in range(1, len(sheets) + 1)
            ) + '</Types>'
        )
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>',
        )
        workbook_sheets = "".join(
            f'<sheet name="{escape(name)}" sheetId="{i}" r:id="rId{i}"/>'
            for i, (name, _, _) in enumerate(sheets, start=1)
        )
        archive.writestr(
            "xl/workbook.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f'<sheets>{workbook_sheets}</sheets></workbook>',
        )
        relationships = "".join(
            f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
            for i in range(1, len(sheets) + 1)
        )
        relationships += (
            f'<Relationship Id="rId{len(sheets) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        )
        archive.writestr(
            "xl/_rels/workbook.xml.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f'{relationships}</Relationships>',
        )
        archive.writestr("xl/styles.xml", _styles_xml())
        for index, (_, headers, rows) in enumerate(sheets, start=1):
            archive.writestr(f"xl/worksheets/sheet{index}.xml", _worksheet_xml(headers, rows))
    return output.getvalue()

"""タスク一覧xlsx(プルダウン・オートフィルター付き)の読み書き共通処理。

read_tasklist.py / write_tasklist.py から import される。
openpyxl等の外部ライブラリを前提にせず、標準ライブラリのみでOOXMLパッケージを
直接組み立てる(このプロジェクトの実行環境にはpipが無く外部ライブラリを追加できないため)。
"""
import os
import re
import shutil
import tempfile
import time
import zipfile
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
HEADERS = [
    "No.", "タスク", "優先度", "担当", "主なアウトプット",
    "開始予定日", "終了予定日", "開始日", "終了日", "ステータス", "遅延", "備考",
]
COLS = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"]
STATUS_OPTIONS = ["未着手", "着手中", "継続中", "完了", "却下"]
PRIORITY_OPTIONS = ["高", "中", "低"]

_COL_WIDTHS = {
    "A": "6", "B": "45", "C": "12", "D": "12", "E": "30",
    "F": "12", "G": "12", "H": "12", "I": "12", "J": "10", "K": "8", "L": "35",
}
_PRIORITY_COL = "C"
_STATUS_COL = "J"


def _col_of(ref):
    return "".join(ch for ch in ref if ch.isalpha())


def load_shared_strings(z):
    try:
        data = z.read("xl/sharedStrings.xml")
    except KeyError:
        return []
    root = ET.fromstring(data)
    strings = []
    for si in root.findall("m:si", NS):
        texts = si.findall(".//m:t", NS)
        strings.append("".join(t.text or "" for t in texts))
    return strings


def read_tasks(path):
    """タスク一覧xlsxを読み、[{ヘッダー名: 値, ...}, ...] を返す(1行目のヘッダーは除く)。"""
    z = zipfile.ZipFile(path)
    shared = load_shared_strings(z)
    sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = {}
    for row in sheet.findall(".//m:sheetData/m:row", NS):
        r = int(row.get("r"))
        if r == 1:
            continue
        cells = {}
        for c in row.findall("m:c", NS):
            col = _col_of(c.get("r"))
            t = c.get("t")
            v = c.find("m:v", NS)
            if v is None:
                continue
            val = v.text
            if t == "s":
                val = shared[int(val)]
            cells[col] = val
        if cells:
            rows[r] = cells
    tasks = []
    for r in sorted(rows):
        cells = rows[r]
        tasks.append({h: cells.get(col, "") for h, col in zip(HEADERS, COLS)})
    return tasks


def _escape(s):
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def build_xlsx(tasks, title="タスク一覧"):
    """タスクのリスト([{ヘッダー名: 値}, ...])から、プルダウン・オートフィルター付きの
    xlsxファイルのバイト列を組み立てて返す。"""
    shared_strings = []

    def sstr(s):
        s = "" if s is None else str(s)
        if s == "":
            return None
        if s not in shared_strings:
            shared_strings.append(s)
        return shared_strings.index(s)

    rows_xml = []
    cells = []
    for col, h in zip(COLS, HEADERS):
        cells.append(f'<c r="{col}1" t="s" s="1"><v>{sstr(h)}</v></c>')
    rows_xml.append(f'<row r="1">{"".join(cells)}</row>')

    for i, task in enumerate(tasks, start=2):
        cells = []
        for col, h in zip(COLS, HEADERS):
            val = task.get(h, "")
            if val == "" or val is None:
                continue
            cells.append(f'<c r="{col}{i}" t="s"><v>{sstr(val)}</v></c>')
        rows_xml.append(f'<row r="{i}">{"".join(cells)}</row>')

    last_row = max(200, len(tasks) + 100)
    status_list = ",".join(STATUS_OPTIONS)
    priority_list = ",".join(PRIORITY_OPTIONS)

    cols_xml = "".join(
        f'<col min="{i+1}" max="{i+1}" width="{_COL_WIDTHS[c]}" customWidth="1"/>'
        for i, c in enumerate(COLS)
    )

    sheet_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<cols>{cols_xml}</cols>
<sheetData>{"".join(rows_xml)}</sheetData>
<autoFilter ref="A1:{COLS[-1]}{last_row}"/>
<dataValidations count="2">
<dataValidation type="list" allowBlank="1" showInputMessage="1" showErrorMessage="1" sqref="{_PRIORITY_COL}2:{_PRIORITY_COL}{last_row}"><formula1>"{priority_list}"</formula1></dataValidation>
<dataValidation type="list" allowBlank="1" showInputMessage="1" showErrorMessage="1" sqref="{_STATUS_COL}2:{_STATUS_COL}{last_row}"><formula1>"{status_list}"</formula1></dataValidation>
</dataValidations>
</worksheet>'''

    sst_items = "".join(f'<si><t xml:space="preserve">{_escape(s)}</t></si>' for s in shared_strings)
    sst_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{len(shared_strings)}" uniqueCount="{len(shared_strings)}">{sst_items}</sst>'''

    styles_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<numFmts count="0"/>
<fonts count="2">
<font><sz val="11"/><name val="Calibri"/></font>
<font><b/><sz val="11"/><name val="Calibri"/></font>
</fonts>
<fills count="2">
<fill><patternFill patternType="none"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFD9E1F2"/><bgColor indexed="64"/></patternFill></fill>
</fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="2">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="1" borderId="0" xfId="0" applyFont="1" applyFill="1"/>
</cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>'''

    workbook_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets><sheet name="{_escape(title)}" sheetId="1" r:id="rId1"/></sheets>
</workbook>'''

    workbook_rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>
</Relationships>'''

    content_types_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>
<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>'''

    root_rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>'''

    core_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<dc:title>{_escape(title)}</dc:title>
<dc:creator>sample-project</dc:creator>
<cp:lastModifiedBy>sample-project</cp:lastModifiedBy>
</cp:coreProperties>'''

    app_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
<Application>Microsoft Excel</Application>
<DocSecurity>0</DocSecurity>
<ScaleCrop>false</ScaleCrop>
<HeadingPairs><vt:vector size="2" baseType="variant"><vt:variant><vt:lpstr>Worksheets</vt:lpstr></vt:variant><vt:variant><vt:i4>1</vt:i4></vt:variant></vt:vector></HeadingPairs>
<TitlesOfParts><vt:vector size="1" baseType="lpstr"><vt:lpstr>{_escape(title)}</vt:lpstr></vt:vector></TitlesOfParts>
<Company></Company>
<LinksUpToDate>false</LinksUpToDate>
<SharedDoc>false</SharedDoc>
<HyperlinksChanged>false</HyperlinksChanged>
<AppVersion>16.0300</AppVersion>
</Properties>'''

    buf_path = tempfile.mktemp(suffix=".xlsx")
    with zipfile.ZipFile(buf_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types_xml)
        z.writestr("_rels/.rels", root_rels_xml)
        z.writestr("docProps/core.xml", core_xml)
        z.writestr("docProps/app.xml", app_xml)
        z.writestr("xl/workbook.xml", workbook_xml)
        z.writestr("xl/_rels/workbook.xml.rels", workbook_rels_xml)
        z.writestr("xl/styles.xml", styles_xml)
        z.writestr("xl/sharedStrings.xml", sst_xml)
        z.writestr("xl/worksheets/sheet1.xml", sheet_xml)
    with open(buf_path, "rb") as f:
        data = f.read()
    os.remove(buf_path)
    return data


def _verify(path, expected_row_count=None):
    z = zipfile.ZipFile(path)
    bad = z.testzip()
    if bad is not None:
        raise RuntimeError(f"zip整合性エラー: {path} 内の {bad} が壊れています")
    sheet = z.read("xl/worksheets/sheet1.xml").decode("utf-8")
    if "<autoFilter" not in sheet or "<dataValidations" not in sheet:
        raise RuntimeError(f"{path} にautoFilter/dataValidationsが含まれていません")
    if expected_row_count is not None:
        rows = re.findall(r'<row r="(\d+)"', sheet)
        if len(rows) != expected_row_count:
            raise RuntimeError(
                f"{path} の行数が想定と異なります: {len(rows)}行 (期待値 {expected_row_count}行)"
            )


def safe_write(final_path, data, expected_row_count=None, settle_seconds=6):
    """xlsxバイト列を安全に保存する。

    OneDrive等の同期フォルダに直接zipを書き込むと、保存直後にバックグラウンド処理
    (Windows検索インデクサーのOffice用インデックス機能と見られる)が走り、
    customXml等の無害な部品を追加して書き換えることがある。まずネイティブな一時
    領域に書き込んで整合性を確認し、そこから最終パスへコピーしたうえで、
    バックグラウンド処理が落ち着くのを待って再検証する。
    """
    tmp_dir = tempfile.mkdtemp(prefix="tasklist_")
    try:
        tmp_path = os.path.join(tmp_dir, os.path.basename(final_path))
        with open(tmp_path, "wb") as f:
            f.write(data)
        _verify(tmp_path, expected_row_count)

        out_dir = os.path.dirname(final_path)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        shutil.copy2(tmp_path, final_path)
        time.sleep(settle_seconds)
        _verify(final_path, expected_row_count)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

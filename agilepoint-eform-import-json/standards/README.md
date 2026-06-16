# AgilePoint Japan eForm Standards

AgilePoint eFormを設計・生成する際は、DataNameを含む命名に以下の規則を適用する。

- `AgilePoint_Japan_Naming_Standards_v1.1.xlsx`: DataName等の命名規則
- `AgilePoint_Japan_eForm_Standards_v1.1.docx`: eForm設計標準
- `eForm_design_book_layout_sample.xlsx`（経費精算 レイアウト例）: 読みやすさとシート構成の参照例。DataNameは必ずv1.1規則で再検証する

規則間に差異がある場合は、対象を直接定義している資料を優先する。DataNameについては、Excelの命名規則を優先する。

`Reserved Names`はAgilePointのシステム変数名であり、画面Controlの内部名には使用しない。起票者表示TextBoxの内部名は`s_Initiator_Name`とし、ログインユーザーのフルネームを初期表示する場合は`FieldText=${UserFullName}`を設定する。

新規の設計Excelは`<フォーム名>_eForm設計書.xlsx`とし、`_施工リスト.xlsx`および`_eForm設定書.xlsx`は使用しない。

v1.1では表示専用Controlを入力項目と区別する。Headingは`hdr_`、Label／PlainTextは`lbl_`、Buttonは`btn_`、Imageは`img_`、RawHtmlは`html_`を使用し、`sec_`は実際のeForm Sectionだけに使用する。

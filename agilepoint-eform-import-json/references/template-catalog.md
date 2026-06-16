# Verified attached template catalog

The attached export uses a flattened form object with keys such as `fields[0].id`, not a JSON array.

Verified templates:

| Requested type | Export type / sample |
|---|---|
| PlainText | `PlainText` / `plainText1` |
| Heading | `Heading` / `heading1` |
| HTML | `RawHtml` / `rawHtml1` |
| TextBox | `SingleLineText` / `singleLineText1` (required), `singleLineText2` (optional) |
| TextArea | `MultiLineText` / `multiLineText1` |
| Number | `NumericBox` / `numericBox1` |
| Currency | `Money` / `money1` |
| Date | `Date` / `date1` |
| Dropdown | `ComboBox` / `comboBox1` |
| RadioButton | `RadioButton` / `radioButton1` |
| CheckBox | `CheckBox` / `checkBox1` |
| Switch | `Switch` / `switch1` |
| PeoplePicker | `PeoplePicker` / `peoplePicker1` |
| Lookup | `ManualLookup` / `manualLookup1` |
| Attachment | `MultiFile` / `multiFile1` |
| Button | `Button` / `button1` |
| Auto increment / sequence number | `AutoIncrement` / `autoIncrement1` |
| Formula / calculation | `CalculatedField` / `calculatedField1` |
| Modern SubForm rows | `SubFormV2` / DataName `SubForm11` |
| Modern SubForm columns | `SubFormV2` / DataName `SubForm12` |
| DataGrid | `KendoGrid` / DataName `DataGrid1` |

`SubForm` / DataName `SubForm1` is legacy and must never be selected.

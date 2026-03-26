from utils.link_parser import parse_drive_input


def test_parse_folder_link() -> None:
    parsed = parse_drive_input("https://drive.google.com/drive/folders/abcDEF12345")
    assert parsed.item_id == "abcDEF12345"
    assert parsed.kind == "folder"


def test_parse_file_link() -> None:
    parsed = parse_drive_input("https://drive.google.com/file/d/xyzXYZ12345/view")
    assert parsed.item_id == "xyzXYZ12345"
    assert parsed.kind == "file"

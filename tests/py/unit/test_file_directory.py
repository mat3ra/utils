from mat3ra.utils.file import directory

FILE_CONTENT_BY_PATH = {"script.py": "print(1)\n", "scripts/nested.py": "print(2)\n", "scripts/notes.md": "# Notes\n"}
PYTHON_FILE_REGEX = r"\.py$"
PYTHON_FILE_PATHS = ["script.py", "scripts/nested.py"]


def write_files(directory_path):
    for relative_path, content in FILE_CONTENT_BY_PATH.items():
        (directory_path / relative_path).parent.mkdir(parents=True, exist_ok=True)
        (directory_path / relative_path).write_text(content)


def test_get_file_paths_by_regex(tmp_path):
    write_files(tmp_path)
    relative_paths = directory.get_file_paths_by_regex(tmp_path, PYTHON_FILE_REGEX)
    assert [path.as_posix() for path in relative_paths] == PYTHON_FILE_PATHS


def test_read_files_by_regex(tmp_path):
    write_files(tmp_path)
    text_by_path = directory.read_files_by_regex(tmp_path, PYTHON_FILE_REGEX)
    assert text_by_path == {path: FILE_CONTENT_BY_PATH[path] for path in PYTHON_FILE_PATHS}


def test_copy_files_by_regex(tmp_path):
    source_path, destination_path = tmp_path / "source", tmp_path / "destination"
    write_files(source_path)

    directory.copy_files_by_regex(source_path, destination_path, PYTHON_FILE_REGEX)

    copied_paths = sorted(path.relative_to(destination_path).as_posix() for path in destination_path.rglob("*.*"))
    assert copied_paths == PYTHON_FILE_PATHS
    assert (destination_path / "scripts/nested.py").read_text() == FILE_CONTENT_BY_PATH["scripts/nested.py"]

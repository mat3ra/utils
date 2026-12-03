import shutil
from pathlib import Path

from mat3ra.utils.file import get_file_content
from mat3ra.utils.file import system as utils

REFERENCE_FILE_PATH = Path(__file__).parent / "./fixtures/file_with_content.txt"


def test_file_remove_line():
    pattern = "Content Line 2"
    reference_file_copy_path = REFERENCE_FILE_PATH.with_name("file_with_content_test_file_remove_line.txt")
    shutil.copy(REFERENCE_FILE_PATH, reference_file_copy_path)
    utils.remove_line_containing_pattern(pattern, reference_file_copy_path)
    content = get_file_content(reference_file_copy_path)
    assert pattern not in content
    Path.unlink(reference_file_copy_path)

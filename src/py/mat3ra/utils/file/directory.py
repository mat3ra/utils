import re
import shutil
from pathlib import Path
from typing import Dict, List, Union


def get_file_paths_by_regex(directory_path: Union[str, Path], regex: str) -> List[Path]:
    """
    Returns the path, relative to the directory, of each file in it, at any depth, whose relative path matches the
    regular expression, sorted.

    Args:
        directory_path (str | Path): directory to look for the files in.
        regex (str): regular expression searched in the relative path, with "/" separators, e.g. "py$" for Python files.

    Returns:
        List[Path]
    """
    directory_path = Path(directory_path)
    pattern = re.compile(regex)
    relative_paths = [path.relative_to(directory_path) for path in directory_path.rglob("*") if path.is_file()]
    return sorted(path for path in relative_paths if pattern.search(path.as_posix()))


def read_files_by_regex(directory_path: Union[str, Path], regex: str, encoding: str = "utf-8") -> Dict[str, str]:
    """
    Returns the text of each file in the directory, at any depth, whose path relative to it matches the regular
    expression, by that relative path with "/" separators.

    Args:
        directory_path (str | Path): directory to read the files from.
        regex (str): regular expression searched in the relative path, with "/" separators, e.g. "py$" for Python files.
        encoding (str): encoding of the files. Default is "utf-8".

    Returns:
        Dict[str, str]
    """
    relative_paths = get_file_paths_by_regex(directory_path, regex)
    return {path.as_posix(): (Path(directory_path) / path).read_text(encoding=encoding) for path in relative_paths}


def copy_files_by_regex(source_path: Union[str, Path], destination_path: Union[str, Path], regex: str):
    """
    Copies each file in the source directory, at any depth, whose path relative to it matches the regular expression
    to the same relative path in the destination directory.

    Args:
        source_path (str | Path): directory to copy the files from.
        destination_path (str | Path): directory to copy the files to, created when missing.
        regex (str): regular expression searched in the relative path, with "/" separators, e.g. "py$" for Python files.
    """
    for relative_path in get_file_paths_by_regex(source_path, regex):
        (Path(destination_path) / relative_path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(Path(source_path) / relative_path, Path(destination_path) / relative_path)

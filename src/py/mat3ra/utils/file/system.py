import fcntl


def remove_line_containing_pattern(pattern: str, file_path: str):
    """
    Removes line containing given pattern form the file.

    Args:
        pattern (str): pattern to look for.
        file_path (str): file path
    """
    with open(file_path, "r+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        lines = f.readlines()
        f.seek(0)
        f.truncate()
        for line in lines:
            if pattern not in line:
                f.write(line)

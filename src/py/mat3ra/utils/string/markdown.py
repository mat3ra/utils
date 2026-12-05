import re

# Markdown allows up to three spaces before a heading.
MARKDOWN_HEADING_REGEX = r"^ {0,3}#+ +(.+)$"


def get_markdown_title(markdown: str) -> str:
    """
    Returns the text of the first heading of the Markdown text, or "" when it has none.

    Args:
        markdown (str): Markdown text.

    Returns:
        str
    """
    heading = re.search(MARKDOWN_HEADING_REGEX, markdown, re.MULTILINE)
    return heading.group(1).strip() if heading else ""

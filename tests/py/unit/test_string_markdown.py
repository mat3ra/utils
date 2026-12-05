from mat3ra.utils.string import markdown


def test_get_markdown_title():
    assert markdown.get_markdown_title("Text.\n\n ## Create a slab \n\n# Later heading\n") == "Create a slab"
    assert markdown.get_markdown_title("Text without a heading.\n#hashtag\n") == ""

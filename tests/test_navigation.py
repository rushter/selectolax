import pytest

from selectolax.lexbor import LexborHTMLParser
from tests.helpers import clean_doc

_HEAD_BODY_HTML = (
    "<html><head><title>Title</title></head><body><div>hi</div></body></html>"
)

_EMPTY_HEAD_BODY_HTML = "<html><head></head><body></body></html>"

_HEAD_BODY_DETACHING_OPS = [
    "unwrap",
    "unwrap_empty",
    "decompose",
    "decompose_shallow",
    "remove",
    "replace_with",
    "strip_tags",
    "unwrap_tags",
    "parser_strip_tags",
]


def test_checking_attributes_does_not_segfault():
    parser = LexborHTMLParser("")
    root_node = parser.root
    assert root_node is not None
    for node in root_node.traverse():
        parent = node.parent
        assert parent is not None
        parent = parent.attributes.get("anything")


@pytest.mark.parametrize("target", ["head", "body"])
@pytest.mark.parametrize("operation", _HEAD_BODY_DETACHING_OPS)
def test_head_and_body_are_cleared_once_detached(target: str, operation: str):
    """Regression test: ``parser.head`` / ``parser.body`` returned a stale node.

    Lexbor writes ``document->head`` and ``document->body`` from the parser's
    insertion modes and never clears them again, and
    ``lxb_html_document_head_element_noi`` returns that cache verbatim. So
    unlinking either element left the cache pointing at a node that was no
    longer part of the document, and ``parser.body`` happily handed out a
    detached ``<body></body>`` after ``parser.body.unwrap()``.
    """
    # ``unwrap(delete_empty=True)`` only removes a childless node, so that one
    # case needs an empty <head>/<body>.
    parser = LexborHTMLParser(
        _EMPTY_HEAD_BODY_HTML if operation == "unwrap_empty" else _HEAD_BODY_HTML
    )
    node = parser.css_first(target)
    assert node is not None

    if operation == "unwrap":
        node.unwrap()
    elif operation == "unwrap_empty":
        node.unwrap(delete_empty=True)
    elif operation == "decompose":
        node.decompose()
    elif operation == "decompose_shallow":
        node.decompose(recursive=False)
    elif operation == "remove":
        node.remove()
    elif operation == "replace_with":
        node.replace_with("<div>replacement</div>")
    elif operation == "strip_tags":
        node.strip_tags([target])
    elif operation == "unwrap_tags":
        node.unwrap_tags([target])
    elif operation == "parser_strip_tags":
        parser.strip_tags([target])
    else:  # pragma: no cover - guards against an unhandled new case
        raise AssertionError(f"unhandled operation {operation!r}")

    assert node.parent is None
    assert getattr(parser, target) is None


def test_unwrapping_html_keeps_head_and_body():
    """Removing ``<html>`` must not orphan the elements it still contains.

    ``unwrap()`` promotes ``<head>``/``<body>`` to children of the document
    rather than destroying them, so the caches stay valid and both elements
    must still be reported. Only detaching ``<head>``/``<body>`` themselves
    clears them.
    """
    parser = LexborHTMLParser(_HEAD_BODY_HTML)
    parser.css_first("html").unwrap()

    head, body = parser.head, parser.body
    assert head is not None
    assert body is not None
    assert head.tag == "head"
    assert body.tag == "body"
    assert head.parent is not None
    assert head.parent.tag == "-document"
    assert body.parent is not None
    assert body.parent.tag == "-document"
    assert head.html == "<head><title>Title</title></head>"
    assert body.html == "<body><div>hi</div></body>"


def test_detaching_body_leaves_head_reported():
    """Clearing one must not disturb the other."""
    parser = LexborHTMLParser(_HEAD_BODY_HTML)
    head_before = parser.head
    assert head_before is not None

    parser.body.unwrap()

    assert parser.body is None
    head_after = parser.head
    assert head_after is not None
    assert head_after.mem_id == head_before.mem_id
    assert head_after.html == "<head><title>Title</title></head>"
    assert parser.html == "<html><head><title>Title</title></head><div>hi</div></html>"


@pytest.mark.parametrize("target", ["head", "body"])
@pytest.mark.parametrize(
    "operation", ["insert_child", "insert_sibling", "replace_with"]
)
@pytest.mark.parametrize("move", [False, True])
def test_head_and_body_follow_inserted_nodes(target: str, operation: str, move: bool):
    source = LexborHTMLParser(_HEAD_BODY_HTML)
    destination = LexborHTMLParser(_EMPTY_HEAD_BODY_HTML)
    original = getattr(destination, target)
    incoming = getattr(source, target)
    other = "body" if target == "head" else "head"
    source_other = getattr(source, other)
    destination_other = getattr(destination, other)

    if operation == "replace_with":
        original.replace_with(incoming, move=move)
    else:
        original.decompose()
        if operation == "insert_child":
            root = destination.root
            assert root is not None
            root.insert_child(incoming, move=move)
        elif target == "head":
            destination_other.insert_before(incoming, move=move)
        else:
            destination_other.insert_after(incoming, move=move)

    inserted = destination.css_first(target)
    assert inserted is not None
    assert inserted.html == incoming.html
    assert getattr(destination, target) is not None
    assert getattr(destination, target).mem_id == inserted.mem_id
    assert getattr(destination, other).mem_id == destination_other.mem_id
    assert getattr(source, other).mem_id == source_other.mem_id
    if move:
        assert getattr(source, target) is None
        assert source.css_first(target) is None
    else:
        assert getattr(source, target).mem_id == incoming.mem_id


def test_reinserting_a_detached_body_in_the_same_document():
    parser = LexborHTMLParser(_HEAD_BODY_HTML)
    body = parser.body
    assert body is not None
    body.decompose(recursive=False)
    assert parser.body is None
    root = parser.root
    assert root is not None
    root.insert_child(body, move=True)
    assert parser.body is not None
    assert parser.body.mem_id == body.mem_id


def test_moving_body_after_unwrapping_html_keeps_head_reported():
    source = LexborHTMLParser(_HEAD_BODY_HTML)
    root = source.root
    assert root is not None
    root.unwrap()
    head = source.head
    body = source.body
    assert head is not None and body is not None
    destination = LexborHTMLParser(_EMPTY_HEAD_BODY_HTML)
    original = destination.body
    assert original is not None
    original.replace_with(body, move=True)
    assert source.body is None
    assert source.head is not None
    assert source.head.mem_id == head.mem_id
    assert destination.body is not None
    assert destination.body.html == body.html


def test_inserting_head_or_body_into_a_fragment_keeps_properties_absent():
    source = LexborHTMLParser(_HEAD_BODY_HTML)
    fragment = LexborHTMLParser("<div></div>", is_fragment=True)
    root, head, body = fragment.root, source.head, source.body
    assert root is not None and head is not None and body is not None
    root.insert_child(head)
    root.insert_child(body)
    assert fragment.head is None
    assert fragment.body is None


def test_iter_includes_text_nodes_when_requested():
    parser = LexborHTMLParser("<div><span>value</span><title>\n   \n</title></div>")
    div = parser.css_first("div")
    children = [node for node in div.iter(include_text=True, skip_empty=True)]
    assert (
        ", ".join(
            node.tag for node in children[0].iter(include_text=True, skip_empty=True)
        )
        == "-text"
    )
    assert (
        ", ".join(
            node.tag for node in children[1].iter(include_text=True, skip_empty=True)
        )
        == ""
    )


def test_traverse_respects_skip_empty_on_text_nodes():
    parser = LexborHTMLParser("<div><span>value</span><title>\n   \n</title></div>")
    div = parser.css_first("div")
    children = [node.tag for node in div.traverse(include_text=True, skip_empty=True)]
    assert ", ".join(children) == "div, span, -text, title"


def test_traverse_with_skip_empty_on_a_full_html_document():
    html = clean_doc(
        """
        <!doctype html>
        <html lang="en">
          <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width,initial-scale=1">
            <title>Title!</title>
            <!-- My crazy comment -->
          </head>
          <body>
            <p>Hello <strong>World</strong>!</p>
            <div hidden draggable="true" translate="no" contenteditable="true" tabindex="3">
              Div
            </div>
          </body>
        </html>
        """
    )
    parser = LexborHTMLParser(html)
    children = [
        (node.tag, node.text_content)
        for node in parser.root.traverse(include_text=True, skip_empty=False)
    ]
    assert children == [
        ("html", None),
        ("head", None),
        ("-text", "\n    "),
        ("meta", None),
        ("-text", "\n    "),
        ("meta", None),
        ("-text", "\n    "),
        ("title", None),
        ("-text", "Title!"),
        ("-text", "\n    "),
        ("-comment", None),
        ("-text", "\n  "),
        ("-text", "\n  "),
        ("body", None),
        ("-text", "\n    "),
        ("p", None),
        ("-text", "Hello "),
        ("strong", None),
        ("-text", "World"),
        ("-text", "!"),
        ("-text", "\n    "),
        ("div", None),
        ("-text", "\n      Div\n    "),
        ("-text", "\n  \n\n"),
    ]
    children = [
        (node.tag, node.text_content)
        for node in parser.root.traverse(include_text=True, skip_empty=True)
    ]
    assert children == [
        ("html", None),
        ("head", None),
        ("meta", None),
        ("meta", None),
        ("title", None),
        ("-text", "Title!"),
        ("-comment", None),
        ("body", None),
        ("p", None),
        ("-text", "Hello "),
        ("strong", None),
        ("-text", "World"),
        ("-text", "!"),
        ("div", None),
        ("-text", "\n      Div\n    "),
    ]


def test_fragment_traversal():
    html = "<div><span>Hello</span><p>World</p></div>"
    p = LexborHTMLParser(html, is_fragment=True)
    nodes = list(p.root.traverse(include_text=True))
    assert len(nodes) == 5
    assert nodes[0].tag == "div"
    assert nodes[1].tag == "span"
    assert nodes[2].tag == "-text"
    assert nodes[3].tag == "p"
    assert nodes[4].tag == "-text"


def test_fragment_navigation():
    html = "<div>First</div><span>Second</span><p>Third</p>"
    parser = LexborHTMLParser(html, is_fragment=True)
    div = parser.root
    span = div.next
    p = span.next
    assert div.tag == "div"
    assert span.tag == "span"
    assert p.tag == "p"
    assert div.prev is None
    assert span.prev.tag == "div"
    assert p.prev.tag == "span"
    assert p.next is None
    assert div.first_child.is_text_node
    assert div.last_child.is_text_node
    assert div.first_child.text_content == "First"


def test_fragment_child_alias():
    html = "<div><span>content</span></div>"
    parser = LexborHTMLParser(html, is_fragment=True)
    div = parser.root
    assert div.child == div.first_child


def test_root_property():
    html = "<body>Hi there</body>"
    html_parser = LexborHTMLParser(html)
    assert html_parser.root.html == "<html><head></head><body>Hi there</body></html>"


def test_head_property():
    html = """
    <html lang="en">
        <head><title>rushter.com</title></head>
        <body></body>
    </html>
    """
    html_parser = LexborHTMLParser(html)
    assert html_parser.head.html == "<head><title>rushter.com</title></head>"


def test_body_property():
    html = "<body>Hi there</body>"
    html_parser = LexborHTMLParser(html)
    assert html_parser.body.html == "<body>Hi there</body>"


def test_iter_with_text():
    html = """
    <div id="description">
        <h1>Title</h1>
        text
        <div>foo</div>
        <img scr="image.jpg">
    </div>
    """
    html_parser = LexborHTMLParser(html)
    expected_tags = ["-text", "h1", "-text", "div", "-text", "img", "-text"]
    actual_tags = [
        node.tag
        for node in html_parser.css_first("#description").iter(include_text=True)
    ]
    assert expected_tags == actual_tags


def test_iter_no_text():
    html = """
    <div id="description">
        <h1>Title</h1>
        text
        <div>foo</div>
        <img scr="image.jpg">
    </div>
    """
    html_parser = LexborHTMLParser(html)
    expected_tags = ["h1", "div", "img"]
    actual_tags = [
        node.tag
        for node in html_parser.css_first("#description").iter(include_text=False)
    ]
    assert expected_tags == actual_tags


@pytest.mark.parametrize("remover", ["decompose", "remove", "unwrap"])
def test_iter_visits_every_child_when_removed_mid_iteration(remover):
    """Removing the yielded node must not end the iteration early.

    ``lxb_dom_node_remove`` clears the ``next`` pointer of the node it unlinks,
    so reading ``node.next`` after resuming from the ``yield`` used to truncate
    the walk to the first child and silently skip the rest.
    """
    tree = LexborHTMLParser("<div><p>1</p><p>2</p><p>3</p><p>4</p></div>")
    div = tree.css_first("div")

    seen = []
    for node in div.iter():
        seen.append(node.text())
        getattr(node, remover)()

    assert seen == ["1", "2", "3", "4"]
    assert tree.css("p") == []


def test_iter_reports_all_children_when_some_are_removed_mid_iteration():
    """Skipping nodes must not disturb the traversal of their siblings."""
    tree = LexborHTMLParser("<div><p>1</p><p>2</p><p>3</p><p>4</p></div>")
    div = tree.css_first("div")

    seen = []
    for node in div.iter():
        seen.append(node.text())
        if node.text() in ("1", "3"):
            node.decompose()

    assert seen == ["1", "2", "3", "4"]
    assert [node.text() for node in tree.css("p")] == ["2", "4"]


def test_node_navigation():
    html = (
        '<div id="parent"><div id="prev"></div><div id="test_node"><h1 id="child">Title</h1>'
        '<div>foo</div><img scr="image.jpg"></div><div id="next"></div></div>'
    )
    html_parser = LexborHTMLParser(html)
    main_node = html_parser.css_first("#test_node")
    assert main_node.prev.id == "prev"
    assert main_node.next.id == "next"
    assert main_node.parent.id == "parent"
    assert main_node.child.id == "child"


def test_traverse():
    html = (
        '<div id="parent"><div id="prev"></div><div id="test_node"><h1 id="child">Title</h1>'
        '<div>foo</div><img scr="image.jpg"></div><div id="next"></div></div>'
    )
    html_parser = LexborHTMLParser(html)
    actual = [node.tag for node in html_parser.root.traverse()]
    expected = ["html", "head", "body", "div", "div", "div", "h1", "div", "img", "div"]
    assert actual == expected


@pytest.mark.parametrize(
    "operation, expected_tags, expected_html",
    [
        ("decompose", "div p b b i", "<div><p>a</p><i>c</i></div>"),
        (
            "unwrap",
            "div p b u b u i",
            "<div><p>a<u>x</u></p><u>y</u><i>c</i></div>",
        ),
        ("replace_with", "div p b b i", "<div><p>a-</p>-<i>c</i></div>"),
    ],
)
@pytest.mark.parametrize("is_fragment", [False, True])
def test_traverse_survives_removing_the_current_node(
    operation, expected_tags, expected_html, is_fragment
):
    """Regression test: removing a nested node crashed the interpreter."""
    html = "<div><p>a<b><u>x</u></b></p><b><u>y</u></b><i>c</i></div>"
    parser = LexborHTMLParser(html, is_fragment=is_fragment)
    div = parser.css_first("div")

    seen = []
    for node in div.traverse():
        seen.append(node.tag)
        if node.tag == "b":
            args = ("-",) if operation == "replace_with" else ()
            getattr(node, operation)(*args)

    assert seen == expected_tags.split()
    assert div.html == expected_html


def test_traverse_visits_the_children_of_unwrapped_top_level_nodes():
    parser = LexborHTMLParser("<b><u>x</u></b><i>y</i>", is_fragment=True)

    seen = []
    for node in parser.root.traverse():
        seen.append(node.tag)
        if node.tag == "b":
            node.unwrap()

    assert seen == ["b", "u", "i"]


@pytest.mark.parametrize("recursive", [True, False])
@pytest.mark.parametrize("is_fragment", [False, True])
def test_traverse_ends_when_an_ancestor_is_removed(recursive, is_fragment):
    html = "<div><p><b><u>x</u></b><s>y</s></p></div><i>z</i>"
    parser = LexborHTMLParser(html, is_fragment=is_fragment)
    start = parser.root if is_fragment else parser.body

    seen = []
    for node in start.traverse():
        seen.append(node.tag)
        if node.tag == "b":
            node.parent.decompose(recursive=recursive)

    assert seen == (["div", "p", "b"] if is_fragment else ["body", "div", "p", "b"])


@pytest.mark.parametrize("unwrap_at, expected", [("div", "div"), ("b", "div p b")])
def test_traverse_ends_when_the_starting_node_is_unwrapped(unwrap_at, expected):
    parser = LexborHTMLParser("<main><div><p><b>x</b></p></div><i>y</i></main>")
    div = parser.css_first("div")

    seen = []
    for node in div.traverse():
        seen.append(node.tag)
        if node.tag == unwrap_at:
            div.unwrap()

    assert seen == expected.split()


def test_traverse_goes_on_when_the_current_node_is_moved_out():
    parser = LexborHTMLParser("<div><b><u>x</u></b><i>y</i></div><p></p>")
    target = parser.css_first("p")

    seen = []
    for node in parser.css_first("div").traverse():
        seen.append(node.tag)
        if node.tag == "b":
            target.insert_child(node, move=True)

    assert seen == ["div", "b", "i"]
    assert target.html == "<p><b><u>x</u></b></p>"


def test_traverse_yields_a_top_level_node_once_when_its_child_is_moved_out():
    parser = LexborHTMLParser("<b><u>x</u></b><i>y</i>", is_fragment=True)

    seen = []
    for node in parser.root.traverse():
        seen.append(node.tag)
        if node.tag == "b":
            node.insert_before(node.first_child, move=True)

    assert seen == ["b", "i"]


@pytest.mark.parametrize("is_fragment", [False, True])
def test_traverse_goes_on_when_the_next_sibling_is_removed_too(is_fragment):
    parser = LexborHTMLParser("<div><b></b><b></b><i></i></div><p></p>", is_fragment=is_fragment)
    div = parser.css_first("div")
    seen = []
    for node in div.traverse():
        seen.append(node.tag)
        if node.tag == "b":
            div.strip_tags(["b"])
    assert seen == ["div", "b", "i"]


def test_traverse_goes_on_after_the_previous_sibling_when_two_nodes_are_removed():
    parser = LexborHTMLParser("<div><a></a><b></b><b></b><i></i></div>")
    div = parser.css_first("div")
    seen = []
    for node in div.traverse():
        seen.append(node.tag)
        if node.tag == "b":
            div.strip_tags(["b"])
    assert seen == ["div", "a", "b", "i"]


@pytest.mark.parametrize("is_fragment", [False, True])
def test_traverse_goes_on_when_an_ancestor_is_unwrapped(is_fragment):
    parser = LexborHTMLParser("<b><u></u><s></s></b><i></i>", is_fragment=is_fragment)
    start = parser.root if is_fragment else parser.body
    bold = parser.css_first("b")
    seen = []
    for node in start.traverse():
        seen.append(node.tag)
        if node.tag == "u":
            bold.unwrap()
    assert seen == (["b", "u", "s", "i"] if is_fragment else ["body", "b", "u", "s", "i"])


@pytest.mark.parametrize("child", ["first_child", "last_child"])
def test_traverse_does_not_visit_a_child_that_replaces_its_parent(child):
    parser = LexborHTMLParser("<div><b><u></u><s></s></b><i></i></div>")
    seen = []
    for node in parser.css_first("div").traverse():
        seen.append(node.tag)
        if node.tag == "b":
            node.replace_with(getattr(node, child), move=True)
    assert seen == ["div", "b", "i"]


def _top_level_nodes(is_template, html="<a></a><b></b><i></i>"):
    if is_template:
        parser = LexborHTMLParser(f"<template>{html}</template>")
        return parser.root.template_fragments()[0]
    parser = LexborHTMLParser(html, is_fragment=True)
    return parser.root


@pytest.mark.parametrize("is_template", [False, True])
def test_traverse_does_not_visit_copies_added_after_top_level_nodes(is_template):
    root = _top_level_nodes(is_template)
    seen = []
    for node in root.traverse():
        seen.append(node.tag)
        assert len(seen) <= 3
        node.insert_after(node)
    assert seen == ["a", "b", "i"]


@pytest.mark.parametrize("is_template", [False, True])
def test_traverse_goes_on_when_a_top_level_node_is_moved_back(is_template):
    root = _top_level_nodes(is_template)
    seen = []
    for node in root.traverse():
        seen.append(node.tag)
        if node.tag == "b":
            node.prev.insert_before(node, move=True)
    assert seen == ["a", "b", "i"]


@pytest.mark.parametrize("is_template", [False, True])
@pytest.mark.parametrize("moved", ["b", "i"])
def test_traverse_yields_nodes_once_when_a_top_level_node_is_moved_under_an_earlier_one(
    is_template, moved
):
    root = _top_level_nodes(is_template, "<a><p></p></a><b><u></u></b><i></i>")
    seen = []
    for node in root.traverse():
        seen.append(node.tag)
        assert len(seen) <= 5
        if node.tag == "p":
            target = node
        elif node.tag == moved:
            target.insert_before(node, move=True)
    assert seen == ["a", "p", "b", "u", "i"]


def test_traverse_with_text():
    html = (
        '<div id="parent"><div id="prev"></div><div id="test_node"><h1 id="child">Title</h1>'
        '<div>foo</div><img scr="image.jpg"></div><div id="next"></div></div>'
    )
    html_parser = LexborHTMLParser(html)
    actual = [node.tag for node in html_parser.root.traverse(include_text=True)]
    expected = [
        "html",
        "head",
        "body",
        "div",
        "div",
        "div",
        "h1",
        "-text",
        "div",
        "-text",
        "img",
        "div",
    ]
    assert actual == expected

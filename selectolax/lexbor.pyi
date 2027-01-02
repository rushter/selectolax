from collections.abc import Iterator
from enum import IntFlag
from typing import NoReturn, TypeVar, overload

_DefaultT = TypeVar("_DefaultT")

LEXBOR_VERSION_MAJOR: int
LEXBOR_VERSION_MINOR: int

class LexborDocumentOptions(IntFlag):
    """Parser options for the Lexbor document.

    These mirror the ``lxb_dom_document_opt`` flags from Lexbor.

    Multiple options can be combined with the bitwise OR operator, or by
    combining their integer values. Both of the following are equivalent:

    >>> LexborDocumentOptions.WO_EVENTS | LexborDocumentOptions.UNDEF
    <LexborDocumentOptions.WO_EVENTS: 1>
    >>> LexborDocumentOptions.WO_EVENTS.value | LexborDocumentOptions.UNDEF.value
    1

    The combined value can be passed directly to the parser::

        LexborHTMLParser(html, options=LexborDocumentOptions.WO_EVENTS)
    """

    """Original Lexbor name: ``LXB_DOM_DOCUMENT_OPT_UNDEF``.

    Default value. No options are set.
    """
    UNDEF = ...

    """Original Lexbor name: ``LXB_DOM_DOCUMENT_OPT_WO_EVENTS``.

    Disables mutation events ("without events"). When set, Lexbor skips the
    document mutation callbacks (``inserted``, ``removed``, ``moved``,
    ``children_changed``, ``connected``, and the attribute callbacks) while
    building or modifying the tree. This can speed up parsing, but it also
    disables behaviors implemented through those callbacks, such as
    ``<selectedcontent>`` copying the selected ``<option>``.
    """
    WO_EVENTS = ...

class LexborAttributes:
    """A dict-like object that represents attributes."""

    @staticmethod
    def create(node: LexborAttributes) -> LexborAttributes: ...
    def keys(self) -> Iterator[str]: ...
    def items(self) -> Iterator[tuple[str, str | None]]: ...
    def values(self) -> Iterator[str | None]: ...
    def __iter__(self) -> Iterator[str]: ...
    def __len__(self) -> int: ...
    def __getitem__(self, key: str) -> str | None: ...
    def __setitem__(self, key: str, value: str | None) -> None: ...
    def __delitem__(self, key: str) -> None: ...
    def __contains__(self, key: str) -> bool: ...
    @overload
    def get(self, key: str, default: _DefaultT) -> _DefaultT | str | None: ...
    @overload
    def get(self, key: str, default: None = ...) -> str | None: ...
    @overload
    def sget(self, key: str, default: _DefaultT) -> str | _DefaultT: ...
    @overload
    def sget(self, key: str, default: str = "") -> str: ...

class LexborSelector:
    """An advanced CSS selector that supports additional operations.

    Think of it as a toolkit that mimics some of the features of XPath.

    Please note, this is an experimental feature that can change in the future.
    """

    def __init__(self, node: LexborNode, query: str): ...
    def css(self, query: str) -> NoReturn: ...
    @property
    def matches(self) -> list[LexborNode]:
        """Returns all possible matches"""

    @property
    def any_matches(self) -> bool:
        """Returns True if there are any matches"""

    def text_contains(
        self, text: str, deep: bool = True, separator: str = "", strip: bool = False
    ) -> LexborSelector:
        """Filter all current matches given text."""

    def any_text_contains(
        self, text: str, deep: bool = True, separator: str = "", strip: bool = False
    ) -> bool:
        """Returns True if any node in the current search scope contains specified text"""

    def attribute_longer_than(
        self, attribute: str, length: int, start: str | None = None
    ) -> LexborSelector:
        """Filter all current matches by attribute length.

        Similar to string-length in XPath.
        """

    def any_attribute_longer_than(
        self, attribute: str, length: int, start: str | None = None
    ) -> bool:
        """Returns True any href attribute longer than a specified length.

        Similar to `string-length` in XPath.
        """

class LexborCSSSelector:
    def __init__(self): ...
    def find(self, query: str, node: LexborNode) -> list[LexborNode]: ...
    def any_matches(self, query: str, node: LexborNode) -> bool: ...

class LexborNode:
    """A class that represents HTML node (element)."""

    parser: LexborHTMLParser

    @property
    def mem_id(self) -> int: ...
    @property
    def child(self) -> LexborNode | None:
        """Alias for the `first_child` property.

        **Deprecated**. Please use `first_child` instead.
        """

    @property
    def first_child(self) -> LexborNode | None:
        """Return the first child node."""

    @property
    def parent(self) -> LexborNode | None:
        """Return the parent node."""

    @property
    def next(self) -> LexborNode | None:
        """Return next node."""

    @property
    def prev(self) -> LexborNode | None:
        """Return previous node."""

    @property
    def last_child(self) -> LexborNode | None:
        """Return last child node."""

    @property
    def html(self) -> str | None:
        """Return HTML representation of the current node including all its child nodes.

        Returns
        -------
        text : str
        """

    def html_pretty(
        self,
        indent: int = 0,
        skip_ws_nodes: bool = False,
        skip_comment: bool = False,
        raw: bool = False,
        without_closing: bool = False,
        tag_with_ns: bool = False,
        without_text_indent: bool = False,
        full_doctype: bool = False,
        html5test: bool = False,
    ) -> str | None:
        """Return pretty-printed HTML for the current node.

        Parameters
        ----------
        indent : int, optional
            Initial indentation level passed to Lexbor. Defaults to ``0``.
        skip_ws_nodes : bool, optional
            Skip text nodes that contain only whitespace.
        skip_comment : bool, optional
            Exclude HTML comment nodes from the serialized output.
        raw : bool, optional
            Serialize text and attribute values without HTML escaping.
        without_closing : bool, optional
            Omit closing tags for non-void elements.
        tag_with_ns : bool, optional
            Include namespace prefixes in serialized tag names when available.
        without_text_indent : bool, optional
            Disable extra indentation added around text and comment content.
        full_doctype : bool, optional
            Serialize the full document type declaration when a doctype node is present.
        html5test : bool, optional
            Serialize using Lexbor's HTML5 test formatting mode.
        """

    def __hash__(self) -> int: ...
    def text_lexbor(self) -> str:
        """Returns the text of the node including text of all its child nodes.

        Uses builtin method from lexbor.
        """

    def text(
        self,
        deep: bool = True,
        separator: str = "",
        strip: bool = False,
        skip_empty: bool = False,
    ) -> str:
        """Return concatenated text from this node.

        Parameters
        ----------
        deep : bool, optional
            When ``True`` (default), include text from all descendant nodes; when
            ``False``, only include direct children.
        separator : str, optional
            String inserted between successive text fragments.
        strip : bool, optional
            If ``True``, apply ``str.strip()`` to each fragment before joining to
            remove surrounding whitespace. Defaults to ``False``.
        skip_empty : bool, optional
            Exclude text nodes whose content is only ASCII whitespace (space,
            tab, newline, form feed or carriage return) when ``True``.
            Defaults to ``False``.

        Returns
        -------
        text : str
            Combined textual content assembled according to the provided options.
        """

    def css(self, query: str) -> list[LexborNode]:
        """Evaluate CSS selector against current node and its child nodes.

        Matches pattern `query` against HTML tree.
        `CSS selectors reference <https://www.w3schools.com/cssref/css_selectors.asp>`_.

        Special selectors:

         - parser.css('p:lexbor-contains("awesome" i)') -- case-insensitive contains
         - parser.css('p:lexbor-contains("awesome")') -- case-sensitive contains


        Parameters
        ----------
        query : str
            CSS selector (e.g. "div > :nth-child(2n+1):not(:has(a))").

        Returns
        -------
        selector : list of `Node` objects
        """

    @overload
    def css_first(
        self, query: str, default: _DefaultT, strict: bool = False
    ) -> LexborNode | _DefaultT:
        """Same as `css` but returns only the first match.

        Parameters
        ----------

        query : str
        default : Any, optional
            Default value to return if there is no match.
        strict: bool, default False
            Set to True if you want to check if there is strictly only one match in the document.


        Returns
        -------
        selector : `LexborNode` or `default`
        """

    @overload
    def css_first(
        self, query: str, default: None = ..., strict: bool = False
    ) -> LexborNode | None:
        """Same as `css` but returns only the first match.

        Parameters
        ----------

        query : str
        default : None, optional
            Default value to return if there is no match.
        strict: bool, default False
            Set to True if you want to check if there is strictly only one match in the document.


        Returns
        -------
        selector : `LexborNode` or None
        """

    def any_css_matches(self, selectors: tuple[str]) -> bool:
        """Returns True if any of CSS selectors matches a node"""

    def css_matches(self, selector: str) -> bool:
        """Returns True if CSS selector matches a node."""

    @property
    def tag_id(self) -> int: ...
    @property
    def tag(self) -> str | None:
        """Return the name of the current tag (e.g. div, p, img).

        For for non-tag nodes, returns the following names:

         * `-text` - text node
         * `-document` - document node
         * `-comment` - comment node
         * `-doctype` - doctype node

        Returns ``None`` for any other non-element node.

        Returns
        -------
        text : str or None
        """

    def decompose(self, recursive: bool = True) -> None:
        """Remove the current node from the tree.

        Parameters
        ----------
        recursive : bool, default True
            Whenever to delete all its child nodes

        Examples
        --------

        >>> tree = LexborHTMLParser(html)
        >>> for tag in tree.css('script'):
        >>>     tag.decompose()
        """

    def strip_tags(self, tags: list[str], recursive: bool = False) -> None:
        """Remove specified tags from the HTML tree.

        Parameters
        ----------
        tags : list
            List of tags to remove.
        recursive : bool, default True
            Whenever to delete all its child nodes

        Examples
        --------

        >>> tree = LexborHTMLParser('<html><head></head><body><script></script><div>Hello world!</div></body></html>')
        >>> tags = ['head', 'style', 'script', 'xmp', 'iframe', 'noembed', 'noframes']
        >>> tree.strip_tags(tags)
        >>> tree.html
        '<html><body><div>Hello world!</div></body></html>'
        """

    @property
    def attributes(self) -> dict[str, str | None]:
        """Get all attributes that belong to the current node.

        The value of empty attributes is None.

        Keys are the attribute names as written in the markup, so a namespaced
        attribute keeps its prefix and stays addressable. This matters whenever
        an element carries both a plain and a prefixed variant of the same local
        name, where reporting local names alone would collapse the two into one
        key and silently drop one of the values:

        >>> tree = LexborHTMLParser("<svg><use href='/a' xlink:href='/b'></use></svg>")
        >>> tree.css_first("use").attributes
        {'href': '/a', 'xlink:href': '/b'}

        Returns
        -------
        attributes : dictionary of all attributes.

        Examples
        --------

        >>> tree = LexborHTMLParser("<div data id='my_id'></div>")
        >>> node = tree.css_first('div')
        >>> node.attributes
        {'data': None, 'id': 'my_id'}
        """

    @property
    def attrs(self) -> LexborAttributes:
        """A dict-like object that is similar to the ``attributes`` property, but operates directly on the Node data.

        Iteration yields the same keys ``attributes`` reports, i.e. the attribute
        names as written in the markup, so every iterated key round-trips
        through ``attrs[key]`` and ``del attrs[key]``.

        .. warning:: Use ``attributes`` instead, if you don't want to modify Node attributes.

        Returns
        -------
        attributes : Attributes mapping object.

        Examples
        --------

        >>> tree = LexborHTMLParser("<div id='a'></div>")
        >>> node = tree.css_first('div')
        >>> node.attrs
        <div attributes, 1 items>
        >>> node.attrs['id']
        'a'
        >>> node.attrs['foo'] = 'bar'
        >>> del node.attrs['id']
        >>> node.attributes
        {'foo': 'bar'}
        >>> node.attrs['id'] = 'new_id'
        >>> node.html
        '<div foo="bar" id="new_id"></div>'
        """

    @property
    def id(self) -> str | None:
        """Get the id attribute of the node.

        Returns None if id does not set, or if the node is not an element node.

        Returns
        -------
        text : str | None
        """

    def iter(
        self, include_text: bool = False, skip_empty: bool = False
    ) -> Iterator[LexborNode]:
        """Iterate over direct children of this node.

        Parameters
        ----------
        include_text : bool, optional
            When ``True``, yield text nodes in addition to element nodes. Defaults
            to ``False``.
        skip_empty : bool, optional
            When ``include_text`` is ``True``, ignore text nodes made up solely
            of ASCII whitespace (space, tab, newline, form feed or carriage
            return). Defaults to ``False``.

        Yields
        ------
        LexborNode
            Child nodes on the same tree level as this node, filtered according
            to the provided options.
        """

    def unwrap(self, delete_empty: bool = False) -> None:
        """Replace node with whatever is inside this node.

        Does nothing if you perform unwrapping second time on the same node.

        Parameters
        ----------
        delete_empty : bool, default False
            If True, removes empty tags.

        Examples
        --------

        >>>  tree = LexborHTMLParser("<div>Hello <i>world</i>!</div>")
        >>>  tree.css_first('i').unwrap()
        >>>  tree.html
        '<html><head></head><body><div>Hello world!</div></body></html>'

        Note: by default, empty tags are ignored, use "delete_empty" to change this.
        """

    def unwrap_tags(self, tags: list[str], delete_empty: bool = False) -> None:
        """Unwraps specified tags from the HTML tree.

        Works the same as the ``unwrap`` method, but applied to a list of tags.

        Parameters
        ----------
        tags : list
            List of tags to remove.
        delete_empty : bool, default False
            If True, removes empty tags.

        Examples
        --------

        >>> tree = LexborHTMLParser("<div><a href="">Hello</a> <i>world</i>!</div>")
        >>> tree.body.unwrap_tags(['i','a'])
        >>> tree.body.html
        '<body><div>Hello world!</div></body>'

        Note: by default, empty tags are ignored, use "delete_empty" to change this.
        """

    def merge_text_nodes(self) -> None:
        """Iterates over all text nodes and merges all text nodes that are close to each other.

        This is useful for text extraction.
        Use it when you need to strip HTML tags and merge "dangling" text.

        Examples
        --------

        >>> tree = LexborHTMLParser("<div><p><strong>J</strong>ohn</p><p>Doe</p></div>")
        >>> node = tree.css_first('div')
        >>> tree.unwrap_tags(["strong"])
        >>> tree.text(deep=True, separator=" ", strip=True)
        "J ohn Doe" # Text extraction produces an extra space because the strong tag was removed.
        >>> node.merge_text_nodes()
        >>> tree.text(deep=True, separator=" ", strip=True)
        "John Doe"
        """

    def traverse(
        self, include_text: bool = False, skip_empty: bool = False
    ) -> Iterator[LexborNode]:
        """Depth-first traversal starting at the current node.

        Parameters
        ----------
        include_text : bool, optional
            When ``True``, include text nodes in the traversal sequence. Defaults
            to ``False``.
        skip_empty : bool, optional
            Skip text nodes that contain only ASCII whitespace (space, tab,
            newline, form feed or carriage return) when ``include_text`` is
            ``True``. Defaults to ``False``.

        Yields
        ------
        LexborNode
            Nodes encountered in depth-first order beginning with the current
            node, filtered according to the provided options.

        Notes
        -----
        Covers the whole fragment when called on the root of an HTML fragment,
        like ``iter()`` and ``text()`` do.

        The current node can be removed, replaced or unwrapped during the walk.
        A replacement is not visited, unless it was the only child of the node. The
        walk ends when the current node is taken out of the walked tree together with
        an ancestor, or when the starting node itself is unwrapped. When both
        neighbours of the current node are removed in the same step as the node, the
        walk goes on after its parent.
        """

    def replace_with(self, value: bytes | str | LexborNode, move: bool = False) -> None:
        """Replace current Node with specified value.

        Parameters
        ----------
        value : str, bytes or Node
            The text or Node instance to replace the Node with.
            When a text string is passed, it's treated as text. All HTML tags will be escaped.
            Convert and pass the ``Node`` object when you want to work with HTML.
        move : bool, optional
            When ``True``, the ``Node`` object is moved instead of copied: it is
            removed from its current position and placed here. Defaults to ``False``.

        Examples
        --------

        >>> tree = LexborHTMLParser('<div>Get <img src="" alt="Laptop"></div>')
        >>> img = tree.css_first('img')
        >>> img.replace_with(img.attributes.get('alt', ''))
        >>> tree.body.child.html
        '<div>Get Laptop</div>'

        >>> html_parser = LexborHTMLParser('<div>Get <span alt="Laptop"><img src="/jpg"> <div></div></span></div>')
        >>> html_parser2 = LexborHTMLParser('<div>Test</div>')
        >>> img_node = html_parser.css_first('img')
        >>> img_node.replace_with(html_parser2.body.child)
        '<div>Get <span alt="Laptop"><div>Test</div> <div></div></span></div>'
        """

    def insert_before(
        self, value: bytes | str | LexborNode, move: bool = False
    ) -> None:
        """Insert a node before the current Node.

        Parameters
        ----------
        value : str, bytes or Node
            The text or Node instance to insert before the Node.
            When a text string is passed, it's treated as text. All HTML tags will be escaped.
            Convert and pass the ``Node`` object when you want to work with HTML.
        move : bool, optional
            When ``True``, the ``Node`` object is moved instead of copied: it is
            removed from its current position and placed here. Defaults to ``False``.

        Examples
        --------

        >>> tree = LexborHTMLParser('<div>Get <img src="" alt="Laptop"></div>')
        >>> img = tree.css_first('img')
        >>> img.insert_before(img.attributes.get('alt', ''))
        >>> tree.body.child.html
        '<div>Get Laptop<img src="" alt="Laptop"></div>'

        >>> html_parser = LexborHTMLParser('<div>Get <span alt="Laptop"><img src="/jpg"> <div></div></span></div>')
        >>> html_parser2 = LexborHTMLParser('<div>Test</div>')
        >>> img_node = html_parser.css_first('img')
        >>> img_node.insert_before(html_parser2.body.child)
        <div>Get <span alt="Laptop"><div>Test</div><img src="/jpg"> <div></div></span></div>'
        """

    def insert_after(self, value: bytes | str | LexborNode, move: bool = False) -> None:
        """Insert a node after the current Node.

        Parameters
        ----------
        value : str, bytes or Node
            The text or Node instance to insert after the Node.
            When a text string is passed, it's treated as text. All HTML tags will be escaped.
            Convert and pass the ``Node`` object when you want to work with HTML.
        move : bool, optional
            When ``True``, the ``Node`` object is moved instead of copied: it is
            removed from its current position and placed here. Defaults to ``False``.

        Examples
        --------

        >>> tree = LexborHTMLParser('<div>Get <img src="" alt="Laptop"></div>')
        >>> img = tree.css_first('img')
        >>> img.insert_after(img.attributes.get('alt', ''))
        >>> tree.body.child.html
        '<div>Get <img src="" alt="Laptop">Laptop</div>'

        >>> html_parser = LexborHTMLParser('<div>Get <span alt="Laptop"><img src="/jpg"> <div></div></span></div>')
        >>> html_parser2 = LexborHTMLParser('<div>Test</div>')
        >>> img_node = html_parser.css_first('img')
        >>> img_node.insert_after(html_parser2.body.child)
        <div>Get <span alt="Laptop"><img src="/jpg"><div>Test</div> <div></div></span></div>'
        """

    def insert_child(self, value: bytes | str | LexborNode, move: bool = False) -> None:
        """Insert a node inside (at the end of) the current Node.

        Parameters
        ----------
        value : str, bytes or Node
            The text or Node instance to insert inside the Node.
            When a text string is passed, it's treated as text. All HTML tags will be escaped.
            Convert and pass the ``Node`` object when you want to work with HTML.
        move : bool, optional
            When ``True``, the ``Node`` object is moved instead of copied: it is
            removed from its current position and placed here. Defaults to ``False``.

        Examples
        --------

        >>> tree = LexborHTMLParser('<div>Get <img src=""></div>')
        >>> div = tree.css_first('div')
        >>> div.insert_child('Laptop')
        >>> tree.body.child.html
        '<div>Get <img src="">Laptop</div>'

        >>> html_parser = LexborHTMLParser('<div>Get <span alt="Laptop"> <div>Laptop</div> </span></div>')
        >>> html_parser2 = LexborHTMLParser('<div>Test</div>')
        >>> span_node = html_parser.css_first('span')
        >>> span_node.insert_child(html_parser2.body.child)
        <div>Get <span alt="Laptop"> <div>Laptop</div> <div>Test</div> </span></div>'
        """

    @property
    def raw_value(self) -> NoReturn:
        """Return the raw (unparsed, original) value of a node.

        Currently, works on text nodes only.

        Returns
        -------

        raw_value : bytes

        Examples
        --------

        >>> html_parser = LexborHTMLParser('<div>&#x3C;test&#x3E;</div>')
        >>> selector = html_parser.css_first('div')
        >>> selector.child.html
        '&lt;test&gt;'
        >>> selector.child.raw_value
        b'&#x3C;test&#x3E;'
        """

    def scripts_contain(self, query: str) -> bool:
        """Returns True if any of the script tags contain specified text.

        The script texts are cached per document, keyed both by the node the
        search was rooted at and by the document's mutation counter, so
        repeating the call on the same subtree is cheap while a different
        subtree - or an edited tree - never reuses the previous answer.

        Parameters
        ----------
        query : str
            The query to check.
        """

    def script_srcs_contain(self, queries: tuple[str]) -> bool:
        """Returns True if any of the script SRCs attributes contain on of the specified text.

        The ``src`` values are cached per document, keyed both by the node the
        search was rooted at and by the document's mutation counter, so
        repeating the call on the same subtree is cheap while a different
        subtree - or an edited tree, including one whose ``src`` was changed
        through ``attrs`` - never reuses the previous answer.

        Parameters
        ----------
        queries : tuple of str
        """

    def remove(self, recursive: bool = True) -> None:
        """An alias for the decompose method."""

    def template_fragments(self) -> list[LexborNode]:
        """Return the content of every ``<template>`` in this subtree, as fragments.

        The content of a ``<template>`` is not part of the document tree, so
        ``css()`` never reaches it. This is how to get at it.

        Returns
        -------
        list of LexborNode
            One fragment per ``<template>``, in document order. Empty when the
            subtree holds no templates.

        Examples
        --------
        >>> tree = LexborHTMLParser("<div><template id='row'><b>x</b></template></div>")
        >>> fragment = tree.css_first('div').template_fragments()[0]
        >>> fragment.css('b')
        [<LexborNode b>]
        >>> fragment.parent.attributes['id']
        'row'
        """

    def select(self, query: str | None = None) -> LexborSelector:
        """Select nodes given a CSS selector.

        Works similarly to the the ``css`` method, but supports chained filtering and extra features.

        Parameters
        ----------
        query : str or None
            The CSS selector to use when searching for nodes.

        Returns
        -------
        selector : The `Selector` class.
        """

    @property
    def text_content(self) -> str | None:
        """Returns the text of the node if it is a text node.

        Returns None for other nodes.
        Unlike the ``text`` method, does not include child nodes.

        Returns
        -------
        text : str or None.
        """

    @property
    def comment_content(self) -> str | None:
        """Extract the textual content of an HTML comment node.

        The text comes from the comment's character data, which is what
        serializing the node would wrap in the markers anyway. Reading it also
        keeps the answer about this node: a top-level comment of a fragment
        serializes with all its siblings.

        Returns
        -------
        str or None
            Comment text with surrounding whitespace removed, or ``None`` if
            the current node is not a comment.

        Examples
        --------
        >>> LexborHTMLParser("<!-- hello -->", is_fragment=True).root.comment_content
        'hello'
        >>> LexborHTMLParser("<div>not a comment</div>", is_fragment=True).root.comment_content is None
        True
        """

    @property
    def inner_html(self) -> str | None:
        """Return HTML representation of the child nodes.

        Works similar to innerHTML in JavaScript.
        Unlike the `.html` property, does not include the current node.
        Can be used to set HTML as well. See the setter docstring.

        Returns
        -------
        text : str or None
        """

    @inner_html.setter
    def inner_html(self, html: str):
        """Set inner HTML to the specified HTML.

        Replaces existing data inside the node.
        Works similar to innerHTML in JavaScript.

        Only available for element nodes.

        Parameters
        ----------
        html : str

        Raises
        ------
        TypeError
            If the current node is not an element node.
        SelectolaxError
            If the HTML could not be parsed into the node.

        """

    def inner_html_pretty(
        self,
        indent: int = 0,
        skip_ws_nodes: bool = False,
        skip_comment: bool = False,
        raw: bool = False,
        without_closing: bool = False,
        tag_with_ns: bool = False,
        without_text_indent: bool = False,
        full_doctype: bool = False,
        html5test: bool = False,
    ) -> str | None:
        """Return pretty-printed HTML representation of the child nodes.

        Parameters
        ----------
        indent : int, optional
            Initial indentation level passed to Lexbor. Defaults to ``0``.
        skip_ws_nodes : bool, optional
            Skip text nodes that contain only whitespace.
        skip_comment : bool, optional
            Exclude HTML comment nodes from the serialized output.
        raw : bool, optional
            Serialize text and attribute values without HTML escaping.
        without_closing : bool, optional
            Omit closing tags for non-void elements.
        tag_with_ns : bool, optional
            Include namespace prefixes in serialized tag names when available.
        without_text_indent : bool, optional
            Disable extra indentation added around text and comment content.
        full_doctype : bool, optional
            Serialize the full document type declaration when a doctype node is present.
        html5test : bool, optional
            Serialize using Lexbor's HTML5 test formatting mode.
        """

    def clone(self) -> LexborNode:
        """Clone the current node.

        You can it use to do temporary modifications without affecting the original HTML tree.

        It is tied to the current parser instance.
        Gets destroyed when parser instance is destroyed.
        """

    @property
    def is_element_node(self) -> bool:
        """Return True if the node represents an element node."""

    @property
    def is_text_node(self) -> bool:
        """Return True if the node represents a text node."""

    @property
    def is_comment_node(self) -> bool:
        """Return True if the node represents a comment node."""

    @property
    def is_document_node(self) -> bool:
        """Return True if the node represents a document node."""

    @property
    def is_empty_text_node(self) -> bool:
        """Check whether the current node is an empty text node.

        Returns
        -------
        bool
            ``True`` when the node is a text node whose data consists solely of
            ASCII whitespace characters (space, tab, newline, form feed or
            carriage return).
        """

class LexborHTMLParser:
    """The lexbor HTML parser.

    Use this class to parse raw HTML.

    ``raw_html`` holds the bytes that were parsed. That is the UTF-8 form of the
    input, so for non-UTF-8 input read with ``encoding=True`` it is the
    transcoded document rather than the bytes that were passed in.

    Notes
    -----
    Not thread-safe: use one parser per thread, or lock the parser. The shared
    per-parser ``LexborCSSSelector`` races on a free-threaded build, so even
    read-only ``css()`` calls can interfere.
    """

    raw_html: bytes

    def __init__(
        self,
        html: str | bytes,
        is_fragment: bool = False,
        fragment_tag: str = "div",
        fragment_namespace: str = "html",
        options: int = 0,
        encoding: bool = False,
        scripting: bool = False,
    ) -> None:
        """Create a parser and load HTML.

        Parameters
        ----------
        html : str or bytes
            HTML content to parse.
            Bytes are parsed as UTF-8; see ``encoding`` to have the encoding
            detected instead.
        is_fragment : bool, optional
            When ``False`` (default), the input is parsed as a full HTML document.
            If the input is only a fragment, the parser still accepts it and inserts any missing required elements,
            (such as `<html>`, `<head>`, and `<body>`) into the tree,
            according to the HTML parsing rules in the HTML Standard.
            This matches how browsers construct the DOM when they load an HTML page.

            When ``True``, the input is parsed as an HTML fragment.
            The parser does not insert any missing required HTML elements.
            Behaves the same way as `DocumentFragment` in browsers.
            When `<html>`, `<head>` or `<body>` are present, ignores them entirely.
            As per the HTML Standard.
        fragment_tag : str, optional
            Context element tag used for fragment parsing. Defaults to ``"div"``.
            Only used when ``is_fragment`` is ``True``.
        fragment_namespace : str, optional
            Context element namespace used for fragment parsing. Defaults to ``"html"``.
            Accepts Lexbor namespace names such as ``"html"``, ``"svg"``, and ``"math"``,
            or a namespace URI recognized by Lexbor. Only used when ``is_fragment`` is ``True``.
        options : int, optional
            Lexbor document options, a combination of :class:`LexborDocumentOptions` flags.
            Defaults to ``0``, which enables DOM mutation events.
            Pass ``options`` only when you need a non-default behaviour.

            Mutation events are the side effects Lexbor applies to the tree after parsing.
            For example, the HTML Standard has `<selectedcontent>` mirror the selected
            `<option>`'s content, so by default the parser clones it into place::

                >>> html = (
                ...     "<select><selectedcontent></selectedcontent>"
                ...     "<option>this gets cloned</option></select>"
                ... )
                >>> LexborHTMLParser(html).css_first("selectedcontent").html
                '<selectedcontent>this gets cloned</selectedcontent>'

            ``WO_EVENTS`` ("without events") turns that off, so the element keeps
            whatever the source actually contained::

                >>> LexborHTMLParser(
                ...     html, options=LexborDocumentOptions.WO_EVENTS
                ... ).css_first("selectedcontent").html
                '<selectedcontent></selectedcontent>'

            Reach for it when you want the raw source rather than the browser-normalised
            tree, for example to round-trip HTML or diff markup between two documents.
            Leave it at ``0`` when you want a tree that matches what a browser would build.

            Several flags can be combined with the bitwise OR operator::

                LexborDocumentOptions.WO_EVENTS | LexborDocumentOptions.UNDEF

            or by passing the equivalent plain integer::

                LexborDocumentOptions.WO_EVENTS.value | LexborDocumentOptions.UNDEF.value

        encoding : bool, optional
            Detect the encoding of ``bytes`` input and transcode it to UTF-8
            before parsing. Defaults to ``False``, which parses bytes as UTF-8.

            Text input is never affected: a ``str`` is already decoded, so there
            is nothing to detect.

            Detection follows the HTML Standard. A byte-order mark wins over any
            declaration, and a ``<meta charset>`` or
            ``<meta http-equiv="content-type" content="...charset=...">``
            declaration is honoured within the first 1024 bytes, which is where
            the Standard stops looking. Bytes that are invalid in the detected
            encoding become U+FFFD rather than being kept as they are::

                >>> raw = '<meta charset="windows-1251"><p>Привет</p>'.encode('windows-1251')
                >>> LexborHTMLParser(raw).text()
                '������'
                >>> LexborHTMLParser(raw, encoding=True).text()
                'Привет'

            Input that declares nothing is decoded as UTF-8, not as the
            windows-1252 a browser would fall back to, so that turning this on
            cannot reinterpret a document that already parsed correctly.

            The encoding is resolved before parsing, so this costs one extra pass
            over non-UTF-8 input and nothing at all for UTF-8.

        scripting : bool, optional
            Parse the way a browser with scripting enabled does. Defaults to
            ``False``, the way a browser with scripting disabled does.

            The HTML Standard parses ``<noscript>`` by this flag. With scripting
            disabled, its content is parsed as markup, so a ``<noscript>`` in
            ``<head>`` that holds an element ``<head>`` does not allow, such as a
            tracking ``<img>``, closes ``<head>``, and every head element after
            it ends up in ``<body>``::

                >>> html = (
                ...     '<head><noscript><img src="p.gif"></noscript>'
                ...     '<link rel="canonical" href="/a"></head>'
                ... )
                >>> LexborHTMLParser(html).css_first("head link") is None
                True

            With scripting enabled, as in a browser that runs scripts, the
            content of ``<noscript>`` is one text node, and the head elements
            after it stay in ``<head>``::

                >>> parser = LexborHTMLParser(html, scripting=True)
                >>> parser.css_first("head link").attributes["href"]
                '/a'

            The flag also applies to HTML parsed into the document later, such
            as an ``inner_html`` assignment, and :meth:`clone` keeps it.

        """

    @property
    def selector(self) -> LexborCSSSelector:
        """Return a lazily created CSS selector helper.

        Returns
        -------
        LexborCSSSelector
            Selector instance bound to this parser.
        """

    @property
    def options(self) -> LexborDocumentOptions:
        """Return the Lexbor document options for this parser.

        Returns
        -------
        LexborDocumentOptions
            The options currently set on the underlying Lexbor document.
        """

    @property
    def root(self) -> LexborNode | None:
        """Return the document root node.

        Returns
        -------
        LexborNode or None
            Root of the parsed document, or ``None`` if unavailable.
        """

    @property
    def body(self) -> LexborNode | None:
        """Return document body.

        Returns
        -------
        LexborNode or None
            ``<body>`` element when present, otherwise ``None``.
        """

    @property
    def head(self) -> LexborNode | None:
        """Return document head.

        Returns
        -------
        LexborNode or None
            ``<head>`` element when present, otherwise ``None``.
        """

    def tags(self, name: str) -> list[LexborNode]:
        """Return all tags that match the provided name.

        Parameters
        ----------
        name : str
            Tag name to search for (e.g., ``"div"``).

        Returns
        -------
        list of LexborNode
            Matching elements in document order.

        Raises
        ------
        ValueError
            If ``name`` is empty or longer than 100 characters.
        SelectolaxError
            If Lexbor cannot locate the elements.
        """

    def text(
        self,
        deep: bool = True,
        separator: str = "",
        strip: bool = False,
        skip_empty: bool = False,
    ) -> str:
        """Returns the text of the node including text of all its child nodes.

        Parameters
        ----------
        strip : bool, default False
            If true, calls ``str.strip()`` on each text part to remove extra white spaces.
        separator : str, default ''
            The separator to use when joining text from different nodes.
        deep : bool, default True
            If True, includes text from all child nodes.
        skip_empty : bool, optional
            Exclude text nodes whose content is only ASCII whitespace (space,
            tab, newline, form feed or carriage return) when ``True``.
            Defaults to ``False``.

        Returns
        -------
        text : str
            Combined textual content assembled according to the provided options.
        """

    @property
    def html(self) -> str | None:
        """Return HTML representation of the page.

        Returns
        -------
        str or None
            Serialized HTML of the current document.
        """

    def html_pretty(
        self,
        indent: int = 0,
        skip_ws_nodes: bool = False,
        skip_comment: bool = False,
        raw: bool = False,
        without_closing: bool = False,
        tag_with_ns: bool = False,
        without_text_indent: bool = False,
        full_doctype: bool = False,
        html5test: bool = False,
    ) -> str | None:
        """Return pretty-printed HTML representation of the page.

        Parameters
        ----------
        indent : int, optional
            Initial indentation level passed to Lexbor. Defaults to ``0``.
        skip_ws_nodes : bool, optional
            Skip text nodes that contain only whitespace.
        skip_comment : bool, optional
            Exclude HTML comment nodes from the serialized output.
        raw : bool, optional
            Serialize text and attribute values without HTML escaping.
        without_closing : bool, optional
            Omit closing tags for non-void elements.
        tag_with_ns : bool, optional
            Include namespace prefixes in serialized tag names when available.
        without_text_indent : bool, optional
            Disable extra indentation added around text and comment content.
        full_doctype : bool, optional
            Serialize the full document type declaration when a doctype node is present.
        html5test : bool, optional
            Serialize using Lexbor's HTML5 test formatting mode.
        """

    def css(self, query: str) -> list[LexborNode]:
        """A CSS selector.

        Matches pattern `query` against HTML tree.
        `CSS selectors reference <https://www.w3schools.com/cssref/css_selectors.asp>`_.

        Special selectors:

         - parser.css('p:lexbor-contains("awesome" i)') -- case-insensitive contains
         - parser.css('p:lexbor-contains("awesome")') -- case-sensitive contains

        Parameters
        ----------
        query : str
            CSS selector (e.g. "div > :nth-child(2n+1):not(:has(a))").

        Returns
        -------
        selector : list of `Node` objects
        """

    @overload
    def css_first(
        self, query: str, default: _DefaultT, strict: bool = False
    ) -> LexborNode | _DefaultT:
        """Same as `css` but returns only the first match.

        Parameters
        ----------

        query : str
        default : Any, optional
            Default value to return if there is no match.
        strict: bool, default False
            Set to True if you want to check if there is strictly only one match in the document.


        Returns
        -------
        selector : `LexborNode` or `default`
        """

    @overload
    def css_first(
        self, query: str, default: None = ..., strict: bool = False
    ) -> LexborNode | None:
        """Same as `css` but returns only the first match.

        Parameters
        ----------

        query : str
        default : None, optional
            Default value to return if there is no match.
        strict: bool, default False
            Set to True if you want to check if there is strictly only one match in the document.


        Returns
        -------
        selector : `LexborNode` or None
        """

    def strip_tags(self, tags: list[str], recursive: bool = False) -> None:
        """Remove specified tags from the node.

        Parameters
        ----------
        tags : list of str
            List of tags to remove.
        recursive : bool, default False
            Whenever to delete all its child nodes

        Examples
        --------

        >>> tree = LexborHTMLParser('<html><head></head><body><script></script><div>Hello world!</div></body></html>')
        >>> tags = ['head', 'style', 'script', 'xmp', 'iframe', 'noembed', 'noframes']
        >>> tree.strip_tags(tags)
        >>> tree.html
        '<html><body><div>Hello world!</div></body></html>'

        Returns
        -------
        None
        """

    def select(self, query: str | None = None) -> LexborSelector | None:
        """Select nodes given a CSS selector.

        Works similarly to the ``css`` method, but supports chained filtering and extra features.

        Parameters
        ----------
        query : str or None
            The CSS selector to use when searching for nodes.

        Returns
        -------
        LexborSelector or None
            Selector bound to the root node, or ``None`` if the document is empty.
        """

    def any_css_matches(self, selectors: tuple[str]) -> bool:
        """Return ``True`` if any of the specified CSS selectors match.

        Parameters
        ----------
        selectors : tuple[str]
            CSS selectors to evaluate.

        Returns
        -------
        bool
            ``True`` when at least one selector matches.
        """

    def scripts_contain(self, query: str) -> bool:
        """Return ``True`` if any script tag contains the given text.

        The script texts are cached per document, keyed both by the node the
        search was rooted at and by the document's mutation counter, so
        repeating the call on the same subtree is cheap while a different
        subtree - or an edited tree - never reuses the previous answer.

        Parameters
        ----------
        query : str
            Text to search for within script contents.

        Returns
        -------
        bool
            ``True`` when a matching script tag is found.
        """

    def script_srcs_contain(self, queries: tuple[str]) -> bool:
        """Return ``True`` if any script ``src`` contains one of the strings.

        The ``src`` values are cached per document, keyed both by the node the
        search was rooted at and by the document's mutation counter, so
        repeating the call on the same subtree is cheap while a different
        subtree - or an edited tree, including one whose ``src`` was changed
        through ``attrs`` - never reuses the previous answer.

        Parameters
        ----------
        queries : tuple of str
            Strings to look for inside ``src`` attributes.

        Returns
        -------
        bool
            ``True`` when a matching source value is found.
        """

    def css_matches(self, selector: str) -> bool:
        """Return ``True`` if the document matches the selector at least once.

        Parameters
        ----------
        selector : str
            CSS selector to test.

        Returns
        -------
        bool
            ``True`` when a match exists.
        """

    def template_fragments(self) -> list[LexborNode]:
        """Return the content of every ``<template>`` in the document, as fragments.

        The content of a ``<template>`` is not part of the document tree, so
        ``css()`` never reaches it. This is how to get at it. See
        :meth:`LexborNode.template_fragments`.

        Returns
        -------
        list of LexborNode
            One fragment per ``<template>``, in document order. Empty when the
            document holds no templates.

        Examples
        --------
        >>> tree = LexborHTMLParser("<template id='row'><b>x</b></template>")
        >>> tree.css('b')
        []
        >>> fragment = tree.template_fragments()[0]
        >>> fragment.css('b')
        [<LexborNode b>]
        >>> fragment.parent.attributes['id']
        'row'
        """

    def merge_text_nodes(self) -> None:
        """Iterates over all text nodes and merges all text nodes that are close to each other.

        This is useful for text extraction.
        Use it when you need to strip HTML tags and merge "dangling" text.

        Examples
        --------

        >>> tree = LexborHTMLParser("<div><p><strong>J</strong>ohn</p><p>Doe</p></div>")
        >>> node = tree.css_first('div')
        >>> tree.unwrap_tags(["strong"])
        >>> tree.text(deep=True, separator=" ", strip=True)
        "J ohn Doe" # Text extraction produces an extra space because the strong tag was removed.
        >>> node.merge_text_nodes()
        >>> tree.text(deep=True, separator=" ", strip=True)
        "John Doe"

        Returns
        -------
        None
        """

    def clone(self) -> LexborHTMLParser:
        """Clone the current document tree.

        You can use it to do temporary modifications without affecting the original HTML tree.
        It is tied to the current parser instance.
        Gets destroyed when the parser instance is destroyed.
        Document options and the ``scripting`` flag are preserved in the cloned parser.
        The document ``head`` and ``body`` are preserved when available.

        Returns
        -------
        LexborHTMLParser
            A parser instance backed by a deep-copied document.
        """

    def unwrap_tags(self, tags: list[str], delete_empty: bool = False) -> None:
        """Unwraps specified tags from the HTML tree.

        Works the same as the ``unwrap`` method, but applied to a list of tags.

        Parameters
        ----------
        tags : list
            List of tags to remove.
        delete_empty : bool
            Whenever to delete empty tags.

        Examples
        --------

        >>> tree = LexborHTMLParser("<div><a href="">Hello</a> <i>world</i>!</div>")
        >>> tree.body.unwrap_tags(['i','a'])
        >>> tree.body.html
        '<body><div>Hello world!</div></body>'

        Returns
        -------
        None
        """

    @property
    def inner_html(self) -> str:
        """Return HTML representation of the child nodes.

        Works similar to innerHTML in JavaScript.
        Unlike the `.html` property, does not include the current node.
        Can be used to set HTML as well. See the setter docstring.

        Returns
        -------
        text : str | None
        """

    @inner_html.setter
    def inner_html(self, html: str) -> None:
        """Set inner HTML to the specified HTML.

        Replaces existing data inside the node.
        Works similar to innerHTML in JavaScript.

        Parameters
        ----------
        html : str

        Returns
        -------
        None
        """

    def inner_html_pretty(
        self,
        indent: int = 0,
        skip_ws_nodes: bool = False,
        skip_comment: bool = False,
        raw: bool = False,
        without_closing: bool = False,
        tag_with_ns: bool = False,
        without_text_indent: bool = False,
        full_doctype: bool = False,
        html5test: bool = False,
    ) -> str | None:
        """Return pretty-printed HTML representation of the child nodes.

        Parameters
        ----------
        indent : int, optional
            Initial indentation level passed to Lexbor. Defaults to ``0``.
        skip_ws_nodes : bool, optional
            Skip text nodes that contain only whitespace.
        skip_comment : bool, optional
            Exclude HTML comment nodes from the serialized output.
        raw : bool, optional
            Serialize text and attribute values without HTML escaping.
        without_closing : bool, optional
            Omit closing tags for non-void elements.
        tag_with_ns : bool, optional
            Include namespace prefixes in serialized tag names when available.
        without_text_indent : bool, optional
            Disable extra indentation added around text and comment content.
        full_doctype : bool, optional
            Serialize the full document type declaration when a doctype node is present.
        html5test : bool, optional
            Serialize using Lexbor's HTML5 test formatting mode.
        """
    def create_node(self, tag: str) -> LexborNode:
        """Given an HTML tag name, e.g. `"div"`, create a single empty node for that tag,
        e.g. `"<div></div>"`.


        Parameters
        ----------
        tag : str
            Name of the tag to create.

        Returns
        -------
        LexborNode
            Newly created element node.

        Raises
        ------
        SelectolaxError
            If the element cannot be created.

        Examples
        --------
        >>> parser = LexborHTMLParser("<div></div>")
        >>> new_node = parser.create_node("span")
        >>> new_node.tag_name
        'span'
        >>> parser.css_first("div").append_child(new_node)
        >>> parser.html
        '<html><head></head><body><div><span></span></div></body></html>'
        """

def create_tag(tag: str) -> LexborNode:
    """
    Given an HTML tag name, e.g. `"div"`, create a single empty node for that tag,
    e.g. `"<div></div>"`.

    Use `LexborHTMLParser(html).create_node(..)` if you need to create a node tied
    to a specific parser instance.
    """

def parse_fragment(html: str) -> list[LexborNode]:
    """
    Removed. Use ``LexborHTMLParser(html, is_fragment=True)`` instead.

    Raises
    ------
    SelectolaxError
        Always.
    """

def extract_html_comment(text: str) -> str:
    """Extract the inner content of an HTML comment string.

    Slicing between the markers keeps this linear in the length of ``text``.
    Matching a pattern instead means trying every split point and rescanning the
    whitespace around each one, which is quadratic for an unterminated comment
    made of whitespace.

    Args:
        text: Raw HTML comment, including the ``<!--`` and ``-->`` markers.

    Returns:
        The comment body with surrounding whitespace stripped.

    Raises:
        ValueError: If the input is not a well-formed HTML comment.

    Examples:
        >>> extract_html_comment("<!-- hello -->")
        'hello'
    """

class SelectolaxError(Exception):
    """An exception that indicates error."""

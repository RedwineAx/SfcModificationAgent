#!/usr/bin/env python3
"""Inspect PLCopen XML SFCs and insert step/transition pairs (ctrlX / CODESYS exports).

The file is edited by splicing bytes, so everything that is not touched
(BOM, line endings, vendor namespaces, formatting) stays exactly as exported.
"""
import argparse
import re
import sys
import uuid
import xml.parsers.expat
from xml.sax.saxutils import escape, quoteattr

VENDOR = "http://www.3s-software.com/plcopenxml/"
ATTR_NAME = "38391c6d-6d4a-42f8-8ee7-9f45e5adafa8"
ATTR_01 = "01580b27-6378-448b-8ecb-0e4b795b58d6"
ATTR_BC = "bc882c11-1e91-4dd8-a6b8-2075724ed18b"
ATTR_INIT = "6844a48e-46c2-4cc8-a185-a478f3b99cc0"
ATTR_62 = "62e1754b-7629-4e63-9cec-10ae0c536f1f"
ATTR_82 = "8294df19-5962-4dee-a874-1051dabb0e3e"
ATTR_ACTIVE_ACTION = "700a583f-b4d4-43e4-8c14-629c7cd3bec8"
START_TAG = re.compile(rb"""<(?:[^>"']|"[^"]*"|'[^']*')*>""")


class SfcError(Exception):
    pass


class Node:
    def __init__(self, tag, attrs, parent, start, tag_end):
        self.tag, self.attrs, self.parent = tag, attrs, parent
        self.start, self.tag_end = start, tag_end
        self.end_tag = self.end = tag_end
        self.children, self.text = [], ""

    def child(self, tag):
        return next((c for c in self.children if c.tag == tag), None)

    def iter(self, tag=None):
        if tag is None or self.tag == tag:
            yield self
        for c in self.children:
            yield from c.iter(tag)


def parse(data):
    root = Node("#document", {}, None, 0, 0)
    stack = [root]
    parser = xml.parsers.expat.ParserCreate()

    def start(tag, attrs):
        pos = parser.CurrentByteIndex
        node = Node(tag, attrs, stack[-1], pos, START_TAG.match(data, pos).end())
        stack[-1].children.append(node)
        stack.append(node)

    def end(_tag):
        node = stack.pop()
        if not data[node.start:node.tag_end].endswith(b"/>"):
            node.end_tag = parser.CurrentByteIndex
            node.end = data.index(b">", node.end_tag) + 1

    def chars(text):
        stack[-1].text += text

    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.CharacterDataHandler = chars
    parser.Parse(data, True)
    return root


class Sfc:
    def __init__(self, data, pou_name=None):
        self.data = data
        self.root = parse(data)
        pous = [p for p in self.root.iter("pou") if next(p.iter("SFC"), None)]
        if pou_name:
            pous = [p for p in pous if p.attrs["name"] == pou_name]
        if len(pous) != 1:
            names = ", ".join(p.attrs["name"] for p in pous) or "none"
            raise SfcError(f"Expected exactly one SFC POU (use --pou). Found: {names}")
        self.pou = pous[0]
        self.body = next(self.pou.iter("SFC"))
        self.elements = {int(e.attrs["localId"]): e for e in self.body.children if "localId" in e.attrs}
        self.consumers = {i: [] for i in self.elements}
        for i, element in self.elements.items():
            for ref in self.inputs(element):
                self.consumers[ref].append(i)

    @staticmethod
    def inputs(element):
        """localIds feeding the element's flow input (the condition input is excluded)."""
        return [
            int(c.attrs["refLocalId"])
            for point in element.children if point.tag == "connectionPointIn"
            for c in point.children if c.tag == "connection"
        ]

    def steps(self):
        return {e.attrs["name"]: i for i, e in self.elements.items() if e.tag == "step"}

    def find_step(self, name):
        matches = [i for n, i in self.steps().items() if n.lower() == name.lower()]
        if len(matches) != 1:
            raise SfcError(f"Step '{name}' not found. Use 'list' to see the step names.")
        return matches[0]

    def condition(self, transition_id):
        condition = self.elements[transition_id].child("condition")
        for connection in condition.iter("connection") if condition else []:
            source = self.elements.get(int(connection.attrs["refLocalId"]))
            if source and source.child("expression"):
                return source.child("expression").text
        return "<non-inline condition>"

    def describe_target(self, i):
        element = self.elements[i]
        if element.tag == "step":
            return element.attrs["name"]
        if element.tag == "jumpStep":
            return f"jump to {element.attrs['targetName']}"
        if element.tag == "transition":
            return f"transition [{self.condition(i)}]"
        after = " | ".join(self.describe_target(c) for c in self.consumers[i])
        return f"{element.tag} -> {after}"

    def outgoing(self, step_id):
        """[(transition localId, passes a parallel join)] reachable directly from a step."""
        found = []

        def walk(i, joined):
            for c in self.consumers[i]:
                tag = self.elements[c].tag
                if tag == "transition":
                    found.append((c, joined))
                else:
                    walk(c, joined or tag == "simultaneousConvergence")

        walk(step_id, False)
        return found

    def previous_steps(self, i):
        names = []
        for ref in self.inputs(self.elements[i]):
            element = self.elements[ref]
            names += [element.attrs["name"]] if element.tag == "step" else self.previous_steps(ref)
        return names

    def show(self, step_name):
        step_id = self.find_step(step_name)
        step = self.elements[step_id]
        sources = self.previous_steps(step_id) + [
            f"jump after {', '.join(self.previous_steps(i))}" for i, e in self.elements.items()
            if e.tag == "jumpStep" and e.attrs["targetName"] == step.attrs["name"]
        ]
        lines = [f"step {step.attrs['name']} (localId {step_id})",
                 f"  entered from: {', '.join(sources) or '-'}"]
        for t, joined in self.outgoing(step_id):
            targets = " | ".join(self.describe_target(c) for c in self.consumers[t])
            note = "  (after a parallel join, shared with other branches)" if joined else ""
            lines.append(f"  transition localId {t} [{self.condition(t)}] -> {targets}{note}")
        return "\n".join(lines)

    def select_transition(self, step_name, transition_id=None):
        options = self.outgoing(self.find_step(step_name))
        if transition_id is not None:
            if transition_id not in [t for t, _ in options]:
                raise SfcError(f"Transition {transition_id} does not follow step '{step_name}'.\n{self.show(step_name)}")
            return transition_id
        if len(options) != 1 or options[0][1]:
            reason = "after a parallel join" if len(options) == 1 else f"{len(options)} transitions"
            raise SfcError(f"Insert position is ambiguous ({reason}), choose with --transition.\n"
                           f"{self.show(step_name)}")
        return options[0][0]

    def check_new_name(self, name):
        if not re.fullmatch(r"(?!.*__)[A-Za-z_]\w*", name, re.ASCII):
            raise SfcError(f"'{name}' is not a valid IEC 61131-3 identifier.")
        used = {n.lower() for n in self.steps()}
        used |= {v.attrs["name"].lower() for v in self.pou.iter("variable")}
        # Variables inherited from the base FB are not in the export; "_" names are reserved for them.
        actions = {a.attrs["name"].lower() for a in self.pou.iter("action") if "name" in a.attrs}
        if name.startswith("_") or name.lower() in used or f"_a{name}_active".lower() in actions:
            raise SfcError(f"Name '{name}' is reserved or already used in this POU.")


def block(lines, indent, newline):
    """Render (depth, text) pairs as complete lines at the given indentation."""
    return "".join(f"{indent}{'  ' * depth}{text}{newline}" for depth, text in lines)


def element_data(attributes):
    return [(1, "<addData>"),
            (2, f'<data name="{VENDOR}sfc/element" handleUnknown="implementation">'),
            (3, '<attributes xmlns="">'),
            *[(4, f'<attribute guid="{g}">{escape(v)}</attribute>') for g, v in attributes],
            (3, "</attributes>"),
            (2, "</data>"),
            (1, "</addData>")]


def insert_step(data, after, name, condition, code="", transition_id=None, pou_name=None):
    """Insert step `name` and a new transition behind the transition that follows step `after`.

    X -> T -> Y   becomes   X -> T -> name -> [condition] -> Y
    Returns (new file content, summary).
    """
    sfc = Sfc(data, pou_name)
    sfc.check_new_name(name)
    if not condition.strip():
        raise SfcError("The transition condition must not be empty.")
    old = sfc.select_transition(after, transition_id)
    newline = "\r\n" if b"\r\n" in data else "\n"
    step_id = max(sfc.elements) + 1
    var_id, transition = step_id + 1, step_id + 2
    action = f"_a{name}_active"
    object_id = str(uuid.uuid4())
    edits = []  # (start, end, replacement)

    def line_start(pos):
        return data.rfind(b"\n", 0, pos) + 1

    def indent_of(pos):
        return data[line_start(pos):pos].decode()

    def add_child(parent, lines):
        """Append lines as the last children of parent."""
        indent = indent_of(parent.start)
        if data[parent.start:parent.tag_end].endswith(b"/>"):
            open_tag = data[parent.start:parent.tag_end - 2].decode().rstrip() + ">"
            text = open_tag + newline + block(lines, indent + "  ", newline) + f"{indent}</{parent.tag}>"
            edits.append((parent.start, parent.end, text))
        else:
            pos = line_start(parent.end_tag)
            edits.append((pos, pos, block(lines, indent + "  ", newline)))

    # 1. New SFC elements, placed right behind the old transition to keep branch order.
    anchor = sfc.elements[old]
    lines = [
        (0, f'<step localId="{step_id}" name="{name}">'),
        (1, '<position x="0" y="0" />'),
        (1, "<connectionPointIn>"),
        (2, f'<connection refLocalId="{old}" />'),
        (1, "</connectionPointIn>"),
        (1, '<connectionPointOut formalParameter="sfc" />'),
        *element_data([(ATTR_NAME, name), (ATTR_01, "FALSE"), (ATTR_BC, "0"), (ATTR_INIT, "FALSE"),
                       (ATTR_62, "FALSE"), (ATTR_ACTIVE_ACTION, action)]),
        (0, "</step>"),
        (0, f'<inVariable localId="{var_id}">'),
        (1, '<position x="0" y="0" />'),
        (1, "<connectionPointOut />"),
        (1, f"<expression>{escape(condition)}</expression>"),
        (0, "</inVariable>"),
        (0, f'<transition localId="{transition}">'),
        (1, '<position x="0" y="0" />'),
        (1, "<connectionPointIn>"),
        (2, f'<connection refLocalId="{step_id}" formalParameter="sfc" />'),
        (1, "</connectionPointIn>"),
        (1, "<condition>"),
        (2, "<connectionPointIn>"),
        (3, f'<connection refLocalId="{var_id}" />'),
        (2, "</connectionPointIn>"),
        (1, "</condition>"),
        *element_data([(ATTR_NAME, condition), (ATTR_01, "FALSE"), (ATTR_BC, "0"), (ATTR_62, "FALSE"),
                       (ATTR_82, "0")]),
        (0, "</transition>"),
    ]
    edits.append((anchor.end, anchor.end,
                  newline + block(lines, indent_of(anchor.start), newline)[:-len(newline)]))

    # 2. Everything that was fed by the old transition is now fed by the new one.
    for consumer in sfc.consumers[old]:
        for point in sfc.elements[consumer].children:
            if point.tag != "connectionPointIn":
                continue
            for c in point.children:
                if c.tag == "connection" and int(c.attrs["refLocalId"]) == old:
                    tag = data[c.start:c.tag_end].decode()
                    edits.append((c.start, c.tag_end,
                                  tag.replace(f'refLocalId="{old}"', f'refLocalId="{transition}"')))

    # 3. The step's active action.
    st = code.replace("\r\n", "\n").rstrip("\n").replace("\n", newline)
    xhtml = '<xhtml xmlns="http://www.w3.org/1999/xhtml"'
    action_lines = [
        (0, f"<action name={quoteattr(action)}>"),
        (1, "<body>"),
        (2, "<ST>"),
        (3, f"{xhtml}>{escape(st)}</xhtml>" if st else f"{xhtml} />"),
        (2, "</ST>"),
        (1, "</body>"),
        (1, "<addData>"),
        (2, f'<data name="{VENDOR}sfc_embedded" handleUnknown="implementation">'),
        (3, '<SFCEmbedded value="true" />'),
        (2, "</data>"),
        (2, f'<data name="{VENDOR}objectid" handleUnknown="discard">'),
        (3, f"<ObjectId>{object_id}</ObjectId>"),
        (2, "</data>"),
        (1, "</addData>"),
        (0, "</action>"),
    ]
    actions = sfc.pou.child("actions")
    if actions:
        add_child(actions, action_lines)
    else:  # PLCopen order: interface, actions, transitions, body
        following = sfc.pou.child("transitions") or sfc.pou.child("body")
        pos = line_start(following.start)
        wrapped = [(0, "<actions>"), *[(d + 1, t) for d, t in action_lines], (0, "</actions>")]
        edits.append((pos, pos, block(wrapped, indent_of(following.start), newline)))

    # 4. Register the action in the project tree, if the export contains one.
    pou_data = sfc.pou.child("addData")
    pou_ids = {n.text for n in pou_data.iter("ObjectId")} if pou_data else set()
    for structure in sfc.root.iter("ProjectStructure"):
        for obj in structure.iter("Object"):
            if obj.attrs.get("ObjectId") in pou_ids:
                add_child(obj, [(0, f'<Object Name="{action}" ObjectId="{object_id}" />')])

    result = data
    for start, end, text in sorted(edits, key=lambda e: e[0], reverse=True):
        result = result[:start] + text.encode() + result[end:]

    check = Sfc(result, sfc.pou.attrs["name"])
    assert check.consumers[old] == [step_id]
    assert check.consumers[step_id] == [transition]
    assert sorted(check.consumers[transition]) == sorted(sfc.consumers[old])

    targets = " | ".join(sfc.describe_target(c) for c in sfc.consumers[old])
    summary = (f"Inserted '{name}' (step {step_id}, transition {transition}) behind '{after}':\n"
               f"  {after} -> [{sfc.condition(old)}] -> {name} -> [{condition}] -> {targets}")
    return result, summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("list", "show", "insert"):
        p = sub.add_parser(command)
        p.add_argument("file")
        p.add_argument("--pou", help="POU name, if the file contains several SFCs")
    sub.choices["show"].add_argument("step")
    insert = sub.choices["insert"]
    insert.add_argument("--after", required=True, help="existing step name")
    insert.add_argument("--name", required=True, help="new step name")
    insert.add_argument("--condition", required=True, help="ST expression of the new transition")
    insert.add_argument("--transition", type=int, help="localId of the branch transition (see 'show')")
    code = insert.add_mutually_exclusive_group()
    code.add_argument("--code", default="", help="ST code of the step's active action")
    code.add_argument("--code-file", help="read the ST code from a file, '-' for stdin")
    insert.add_argument("-o", "--output", required=True, help="output file (may equal the input)")
    args = parser.parse_args(argv)

    try:
        with open(args.file, "rb") as f:
            data = f.read()
        if args.command == "insert":
            st = args.code
            if args.code_file == "-":
                st = sys.stdin.read()
            elif args.code_file:
                with open(args.code_file, encoding="utf-8-sig") as f:
                    st = f.read()
            result, summary = insert_step(data, args.after, args.name, args.condition, st,
                                          args.transition, args.pou)
            with open(args.output, "wb") as f:
                f.write(result)
            print(f"{summary}\nWritten to {args.output}")
        else:
            sfc = Sfc(data, args.pou)
            print(sfc.show(args.step) if args.command == "show" else "\n".join(sfc.steps()))
    except (SfcError, OSError, xml.parsers.expat.ExpatError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()


def _escape(text):

    s = str(text)
    s = s.replace("&", "&amp;")
    s = s.replace("<", "&lt;")
    s = s.replace(">", "&gt;")
    s = s.replace('"', "&quot;")
    s = s.replace("'", "&apos;")
    return s


def _to_xml(value, tag, indent="  ", level=0):

    pad = indent * level

    if isinstance(value, dict):
        lines = [f"{pad}<{tag}>"]
        for k, v in value.items():
            lines.append(_to_xml(v, k, indent, level + 1))
        lines.append(f"{pad}</{tag}>")
        return "\n".join(lines)

    if isinstance(value, list):
        parts = [ _to_xml(item, tag, indent, level) for item in value ]
        return "\n".join(parts)

    return f"{pad}<{tag}>{_escape(value)}</{tag}>"


def to_xml(obj, root_tag="root"):
    return _to_xml(obj, root_tag, level=0) + "\n"
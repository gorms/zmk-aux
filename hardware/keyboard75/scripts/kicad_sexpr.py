"""Small read-only helper for inspecting native KiCad top-level items."""


def expressions(text):
    depth = 0
    quoted = escaped = False
    start = None
    result = []
    for index, char in enumerate(text):
        if quoted:
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == '"':
                quoted = False
            continue
        if char == '"':
            quoted = True
        elif char == '(':
            if depth == 1:
                start = index
            depth += 1
        elif char == ')':
            depth -= 1
            if depth == 1 and start is not None:
                result.append(text[start:index + 1])
    assert depth == 0 and not quoted
    return result

HCL_COMMA = ','
HCL_EQUAL = '='
HCL_LEFTBRACKET = '['
HCL_RIGHTBRACKET = ']'
HCL_LEFTBRACE = '{'
HCL_RIGHTBRACE = '}'
HCL_QUOTE = '"'
QUOTE = '"'

WHITESPACE = [' ', '\t', '\b', '\n', '\r']
SYNTAX = [HCL_COMMA, HCL_EQUAL, HCL_LEFTBRACKET, HCL_RIGHTBRACKET,
          HCL_LEFTBRACE, HCL_RIGHTBRACE]

FALSE_LEN = len('false')
TRUE_LEN = len('true')
NULL_LEN = len('null')


def _is_boundary(string, idx):
    if idx >= len(string):
        return True
    return (string[idx] in WHITESPACE) or (string[idx] in SYNTAX)


def lex_string(string):
    if not string or string[0] != QUOTE:
        return None, string

    i = 1
    out = []

    while i < len(string):
        c = string[i]
        i += 1

        if c == QUOTE:
            while i < len(string) and string[i] in WHITESPACE:
                i += 1
            return ''.join(out), string[i:]

        if c != '\\':
            out.append(c)
            continue

        if i >= len(string):
            raise Exception('End of string escape sequence missing')

        esc = string[i]
        i += 1

        if esc in ['"', '\\', '/']:
            out.append(esc)
        elif esc == "'":
            out.append("'")
        elif esc == 'b':
            out.append('\b')
        elif esc == 'f':
            out.append('\f')
        elif esc == 'n':
            out.append('\n')
        elif esc == 'r':
            out.append('\r')
        elif esc == 't':
            out.append('\t')
        elif esc == 'u':
            if i + 4 > len(string):
                raise Exception('Bad \\u escape: too short')
            hexpart = string[i:i+4]
            for ch in hexpart:
                if ch not in '0123456789abcdefABCDEF':
                    raise Exception('Bad \\u escape: {}'.format(hexpart))
            out.append(chr(int(hexpart, 16)))
            i += 4
        else:
            raise Exception('Unknown escape sequence: \\{}'.format(esc))

    raise Exception('End of string quote missing')


def lex_number(string):
    if not string:
        return None, string

    i = 0
    n = len(string)

    if i < n and string[i] == '-':
        i += 1
        if i >= n:
            return None, string

    if i < n and string[i] == '0':
        i += 1
    elif i < n and string[i].isdigit() and string[i] != '0':
        i += 1
        while i < n and string[i].isdigit():
            i += 1
    else:
        return None, string

    has_frac = False
    has_exp = False

    if i < n and string[i] == '.':
        if i + 1 >= n or not string[i + 1].isdigit():
            return None, string
        has_frac = True
        i += 1
        while i < n and string[i].isdigit():
            i += 1

    if i < n and string[i] in 'eE':
        j = i + 1
        if j < n and string[j] in '+-':
            j += 1
        if j >= n or not string[j].isdigit():
            return None, string
        has_exp = True
        i = j + 1
        while i < n and string[i].isdigit():
            i += 1

    j = i
    while j < n and string[j] in WHITESPACE:
        j += 1

    num_text = string[:i]
    rest = string[j:]

    if has_frac or has_exp:
        return float(num_text), rest
    return int(num_text), rest


def lex_null(string):
    if len(string) >= NULL_LEN and string[:NULL_LEN] == 'null' and _is_boundary(string, NULL_LEN):
        return 'null', string[NULL_LEN:]
    return None, string


def lex_bool(string):
    if len(string) >= TRUE_LEN and string[:TRUE_LEN] == 'true' and _is_boundary(string, TRUE_LEN):
        return True, string[TRUE_LEN:]
    if len(string) >= FALSE_LEN and string[:FALSE_LEN] == 'false' and _is_boundary(string, FALSE_LEN):
        return False, string[FALSE_LEN:]
    return None, string


def lex(string):
    tokens = []

    while len(string):
        val_string, rest = lex_string(string)
        if val_string is not None:
            tokens.append(val_string)
            string = rest
            continue

        val_number, rest = lex_number(string)
        if val_number is not None:
            tokens.append(val_number)
            string = rest
            continue

        val_bool, rest = lex_bool(string)
        if val_bool is not None:
            tokens.append(val_bool)
            string = rest
            continue

        val_null, rest = lex_null(string)
        if val_null is not None:
            tokens.append(None)
            string = rest
            continue

        if string[0] in WHITESPACE:
            string = string[1:]
        elif string[0] in SYNTAX:
            tokens.append(string[0])
            string = string[1:]
        elif string[0].isalpha() or string[0] == '_':
            i = 0
            n = len(string)
            while i < n and (string[i].isalnum() or string[i] in "_-"):
                i += 1
            tokens.append(string[:i])
            string = string[i:]
        else:
            raise Exception("Unknown character: {}".format(string[0]))

    return tokens


def parse_array(tokens):
    arr = []

    t = tokens[0]
    if t == HCL_RIGHTBRACKET:
        return arr, tokens[1:]

    while True:
        val, tokens = parse(tokens)
        arr.append(val)

        t = tokens[0]
        if t == HCL_RIGHTBRACKET:
            return arr, tokens[1:]
        elif t != HCL_COMMA:
            raise Exception('Expected comma after value in array')
        else:
            tokens = tokens[1:]


def parse_object(tokens):
    obj = {}
    t = tokens[0]

    if t == HCL_RIGHTBRACE:
        return obj, tokens[1:]

    while True:
        if len(tokens) == 0:
            raise Exception("Unexpected end of tokens in object")

        t = tokens[0]
        if t == HCL_RIGHTBRACE:
            return obj, tokens[1:]

        key = t
        if type(key) is not str:
            raise Exception('Expected key of type string, got: {}'.format(key))

        tokens = tokens[1:]

        if len(tokens) == 0:
            raise Exception("Unexpected end after key {}".format(key))

        if tokens[0] == HCL_EQUAL:
            tokens = tokens[1:]
            value, tokens = parse(tokens)
            obj[key] = value

            if len(tokens) and tokens[0] == HCL_COMMA:
                tokens = tokens[1:]
            continue

        label = None
        if tokens[0] != HCL_LEFTBRACE:
            if not isinstance(tokens[0], str):
                raise Exception("Expected label or '{' after block name {}".format(key))
            label = tokens[0]
            tokens = tokens[1:]

        if len(tokens) == 0 or tokens[0] != HCL_LEFTBRACE:
            raise Exception("Expected '{' after block header {}".format(key))

        body, tokens = parse_object(tokens[1:])

        if label is not None:
            body['__label__'] = label

        if key in obj:
            existing = obj[key]
            if isinstance(existing, list):
                existing.append(body)
            else:
                obj[key] = [existing, body]
        else:
            obj[key] = [body]

        if len(tokens) and tokens[0] == HCL_COMMA:
            tokens = tokens[1:]


def parse(tokens):
    t = tokens[0]
    if t == HCL_LEFTBRACKET:
        return parse_array(tokens[1:])
    elif t == HCL_LEFTBRACE:
        return parse_object(tokens[1:])
    else:
        return t, tokens[1:]


def loads(string):
    tokens = lex(string)
    tokens = [HCL_LEFTBRACE] + tokens + [HCL_RIGHTBRACE]
    result, rest = parse(tokens)
    return result
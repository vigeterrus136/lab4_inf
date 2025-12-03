import re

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

number_regex = re.compile(
    r"(-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)\s*(.*)",
    re.DOTALL
)
string_regex = re.compile(
    r"(\"(?:[^\\\"]|\\['\"\\/bfnrt]|\\u[0-9a-fA-F]{4})*?\")\s*(.*)",
    re.DOTALL
)
null_regex = re.compile(r"(null)\s*(.*)", re.DOTALL)
bool_regex = re.compile(r"(true|false)\s*(.*)", re.DOTALL)


def lex_string(string):
    match = string_regex.match(string)
    if not match:
        return None, string

    val_string, rest = match.groups()
    return eval(val_string), rest


def lex_number(string):
    match = number_regex.match(string)
    if not match:
        return None, string

    val_number, rest = match.groups()
    return eval(val_number), rest


def lex_null(string):
    match = null_regex.match(string)
    if match is not None:
        _, rest = match.groups()
        return 'null', rest
    else:
        return None, string


def lex_bool(string):
    match = bool_regex.match(string)
    if match is not None:
        val_bool, rest = match.groups()
        return val_bool == 'true', rest
    else:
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
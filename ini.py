from enum import Enum, auto


class Type(Enum):
    NULL = auto()
    BOOL = auto()
    INT = auto()
    FLOAT = auto()
    STR = auto()
    ARR = auto()
    OBJ = auto()

    def to_type(value):
        if isinstance(value, bool):
            return Type.BOOL
        elif isinstance(value, int):
            return Type.INT
        elif isinstance(value, float):
            return Type.FLOAT
        elif isinstance(value, str):
            return Type.STR
        elif isinstance(value, type([])):
            return Type.ARR
        elif isinstance(value, type({})):
            return Type.OBJ
        return Type.NULL


class Ini:
    def dump(obj):
        return Ini.create(obj).to_string()

    def __init__(self, data_type, data):
        self._data, self._data_type = data, data_type

    def create(obj):
        data_type = Type.to_type(obj)
        data = obj
        if data_type == Type.ARR:
            data = [Ini.create(val) for val in obj]
        elif data_type == Type.OBJ:
            data = dict((key, Ini.create(val)) for (key, val) in obj.items())
        return Ini(data_type, data)

    def _flatten(self, prefix='', out=None):
        if out is None:
            out = {}

        if self._data_type == Type.OBJ:
            for k, v in self._data.items():
                new_prefix = f"{prefix}.{k}" if prefix else str(k)
                v._flatten(new_prefix, out)

        elif self._data_type == Type.ARR:
            for idx, v in enumerate(self._data):
                new_prefix = f"{prefix}[{idx}]" if prefix else f"[{idx}]"
                v._flatten(new_prefix, out)

        else:
            key = prefix if prefix else "value"
            out[key] = self._data

        return out

    def to_string(self, tabs=0, prefix=''):
        flat = self._flatten('', {})

        lines = ["[root]"]
        for k, v in flat.items():
            if v is None or v == 'null':
                s = "null"
            elif isinstance(v, bool):
                s = "true" if v else "false"
            else:
                s = str(v)
            lines.append(f"{k} = {s}")

        return "\n".join(lines)
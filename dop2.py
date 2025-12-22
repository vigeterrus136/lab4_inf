import os
import sys
sys.path.append("..")

import configparser
import hcl2
import json
from io import StringIO


def _to_value(v):
    if isinstance(v, dict):
        return json.dumps(v, ensure_ascii=False, indent=2)

    if isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
        return "\n\n".join(json.dumps(x, ensure_ascii=False, indent=2) for x in v)

    return str(v)


def parse(string):
    obj = hcl2.loads(string)
    config = configparser.ConfigParser(interpolation=None)

    if isinstance(obj, dict):
        section = {k: _to_value(v) for k, v in obj.items()}
    else:
        section = {"value": _to_value(obj)}

    config["root"] = section

    buf = StringIO()
    config.write(buf)
    return buf.getvalue()


if __name__ == "__main__":
    input_file = os.path.join(os.path.dirname(__file__), "../data/in.hcl")
    output_file = os.path.join(os.path.dirname(__file__), "../data/out-dop2.ini")

    string = open(input_file, "r", encoding="utf-8").read()
    open(output_file, "w", encoding="utf-8").write(parse(string))
    print("dop2.main complete!")

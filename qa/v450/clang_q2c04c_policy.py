"""Frozen compile-only Clang command and environment policy. Pure data transformations only."""
from __future__ import annotations
from pathlib import PureWindowsPath

class PolicyError(ValueError):
    pass

def _absolute(path: str, label: str) -> str:
    if not isinstance(path, str) or "/" in path:
        raise PolicyError(label + " must be a Windows path")
    p = PureWindowsPath(path)
    if not p.is_absolute() or ".." in p.parts:
        raise PolicyError(label + " must be absolute and traversal-free")
    return str(p)

def build_argv(contract: dict, private_input_dir: str, private_output_dir: str) -> tuple[str, ...]:
    template = contract.get("template", {}).get("argv")
    if not isinstance(template, list) or not template or not all(isinstance(x, str) for x in template):
        raise PolicyError("frozen argv template missing")
    input_dir = _absolute(private_input_dir, "private input directory")
    output_dir = _absolute(private_output_dir, "private output directory")
    input_marker = "$" + "{PRIVATE_INPUT_DIR}"
    output_marker = "$" + "{PRIVATE_OUTPUT_DIR}"
    argv = []
    for item in template:
        item = item.replace(input_marker, input_dir).replace(output_marker, output_dir)
        if "$" + "{PRIVATE_" in item:
            raise PolicyError("unresolved private path placeholder")
        argv.append(item)
    if argv[0] != contract.get("compiler", {}).get("path"):
        raise PolicyError("compiler path differs from Q2C01 pin")
    version = contract.get("version_binding", {}).get("value", "")
    if "-fms-compatibility-version=" + version not in argv:
        raise PolicyError("MSVC compatibility version differs from Q2C01 pin")
    if "/c" not in argv or "/link" in argv or any("fuse-ld" in x or x.startswith("/link:") for x in argv):
        raise PolicyError("command is not compile-only")
    if any(x.startswith("@") for x in argv):
        raise PolicyError("response files are not permitted")
    source_args = [x for x in argv if x.casefold().endswith(".c")]
    if len(source_args) != 1:
        raise PolicyError("exactly one C source must be present in each invocation")
    expected_source = str(PureWindowsPath(input_dir) / "diagnostic_sdk_abi_v417.c")
    if source_args[0].casefold() != expected_source.casefold():
        raise PolicyError("only the first frozen source may be selected")
    output_args = [x for x in argv if x.startswith("/Fo")]
    if len(output_args) != 1:
        raise PolicyError("exactly one explicit object output is required")
    expected_output = "/Fo" + str(PureWindowsPath(output_dir) / "diagnostic_sdk_abi_v417.obj")
    if output_args[0].casefold() != expected_output.casefold():
        raise PolicyError("object output path differs from the frozen contract")
    return tuple(argv)

def build_environment(contract: dict, private_temp_dir: str) -> dict[str, str]:
    template = contract.get("template", {})
    rules = template.get("environment_rules")
    expected_keys = {"SystemRoot", "WINDIR", "TEMP", "TMP", "PATH", "VSLANG"}
    metadata_keys = {"inherit_parent", "case_insensitive_exact_key_set"}
    if not isinstance(rules, dict) or set(rules) != expected_keys | metadata_keys:
        raise PolicyError("environment contract key set drift")
    if rules["inherit_parent"] is not False or rules["case_insensitive_exact_key_set"] is not True:
        raise PolicyError("environment inheritance/case policy drift")
    temp = _absolute(private_temp_dir, "private temp directory")
    env = {key: str(rules[key]).replace("$" + "{PRIVATE_TEMP_DIR}", temp) for key in expected_keys}
    if env["SystemRoot"] != r"C:\Windows" or env["WINDIR"] != r"C:\Windows":
        raise PolicyError("Windows root differs from frozen environment")
    if env["TEMP"].casefold() != temp.casefold() or env["TMP"].casefold() != temp.casefold():
        raise PolicyError("TEMP/TMP must bind to the private temp directory")
    if env["VSLANG"] != "1033":
        raise PolicyError("VSLANG differs from frozen environment")
    if env["PATH"] != r"C:\Program Files\LLVM\bin;C:\Windows\System32":
        raise PolicyError("PATH differs from frozen environment")
    return env

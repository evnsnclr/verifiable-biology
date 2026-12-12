"""Replay both candidates and a version without the statement stub, in isolation."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
PID = "smoluchowski-self-similar-uniqueness"
ST = Path("Statements") / f"{PID}.lean"
PF = Path("proofs") / f"{PID}.lean"
NS = "Bio." + PID.replace("-", "_")
PIN = "0df444a360eaa60ab8c11dca51a86af692955474"
HASH = {
    ST: "c536646f2b9853167637c1d3fb65b0d66b33bae435e31e0e7f390a8f11f6f72d",
    PF: "c3120f4ae539ff54e1bfc85d37ea1edbc1e6b01b8829300b458eddb1c708280a",
}
APPROVED = {"propext", "Classical.choice", "Quot.sound"}
LEAN = ["lean", "-j2", "-DautoImplicit=false", "-DrelaxedAutoImplicit=false"]


def require(ok, why):
    if not ok:
        raise SystemExit(why)


def source(path):
    src = HERE / path if (HERE / path).is_file() else Path.cwd() / path
    data = src.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    require(digest == HASH[path], f"Unexpected SHA-256 for {path}")
    print(digest, path, flush=True)
    return data.decode("utf-8")


def inline(st, proof):
    # Drop the stub theorem and its docstring. Copy its type byte-for-byte
    # onto the proof, retaining the definitions and the proof body.
    defs, target = st.split("theorem statement :")
    defs = defs.rsplit("/--", 1)[0] + "end " + NS + "\n"
    target, _ = target.split(" := by\n  sorry")
    header, body = proof.split("\n\n", 1)
    imports = list(dict.fromkeys(line for line in (header + "\n" + defs).splitlines()
                                 if line.startswith("import Mathlib.")))
    defs = defs[defs.index("/-!"):]
    old = f"theorem proof : type_of% @{NS}.statement :="
    require(body.count(old) == 1, "Unexpected proof header")
    body = body.replace(old, "theorem proof :" + target + " :=")
    return "\n".join(imports) + "\n\n" + defs + "\n" + body


def check(work, libraries, files, module):
    work.mkdir()
    shutil.copyfile("lean-toolchain", work / "lean-toolchain")
    env = dict(os.environ, LEAN_PATH=os.pathsep.join([str(work), *libraries]))

    def run(args):
        proc = subprocess.run(args, cwd=work, env=env, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if proc.stdout:
            print(proc.stdout.rstrip(), flush=True)
        proc.check_returncode()
        return proc.stdout

    for path, contents in files:
        if path != ST:
            require(not re.search(r"\b(sorry|admit|axiom|native_decide)\b", contents),
                    f"Unexpected placeholder or axiom in {path}")
        (work / path).parent.mkdir(exist_ok=True)
        (work / path).write_text(contents, encoding="utf-8")
        print("Compiling", path, flush=True)
        run(LEAN + ["-o", str(path.with_suffix(".olean")), str(path)])
    audit = f"import {module}\n"
    if len(files) == 2:
        audit += f"example : type_of% @_root_.{NS}.statement := @_root_.{NS}.proof\n"
    audit += f"#check @{NS}.proof\n#print axioms {NS}.proof\n"
    (work / "Audit.lean").write_text(audit, encoding="utf-8")
    log = run(LEAN + ["Audit.lean"])
    names = re.findall(rf"'{re.escape(NS)}\.proof' depends on axioms:\s*\[([^\]]*)\]", log)
    require(len(names) == 1 and {a.strip() for a in names[0].split(",")} == APPROVED,
            "Unexpected axiom audit")
    print("Kernel replay of the new declarations with leanchecker", flush=True)
    replay = run(["leanchecker", "-v", module.split(".")[0]])
    require("replaying" in replay and (PID if len(files) == 2 else "Direct") in replay,
            "Expected proof module missing from kernel replay")


def main():
    require(os.environ.get("LEAN_PATH"), "Run lake env python3 -I PATH/verify.py from the biology checkout.")
    version = subprocess.check_output(["lean", "--version"], text=True).strip()
    require("version 4.33.1," in version, "Wrong Lean version")
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True,
                                  cwd=".lake/packages/mathlib").strip()
    require(rev == PIN, "Wrong Mathlib revision")
    print(f"{version}\nMathlib {rev}", flush=True)
    st, proof = source(ST), source(PF)
    direct = inline(st, proof)
    require((HERE / "Direct.lean").read_bytes() == direct.encode("utf-8"),
            "Standalone text differs from the generated no-stub proof")
    print(hashlib.sha256(direct.encode("utf-8")).hexdigest(), "Direct.lean", flush=True)
    # Deliberately exclude the biology project's existing build products.
    packages = Path(".lake/packages").resolve()
    libs = sorted({str(p.resolve()) for p in packages.glob("*/.lake/build/lib/lean") if p.is_dir()})
    require(libs, "Missing dependency builds")
    with tempfile.TemporaryDirectory(prefix="quarter-check-") as tmp:
        print("\n1. Exact candidates. One placeholder in the statement file is expected.", flush=True)
        check(Path(tmp) / "pair", libs, [(ST, st), (PF, proof)], f"proofs.«{PID}»")
        print("\n2. Direct type, no statement import and no placeholder.", flush=True)
        check(Path(tmp) / "direct", libs, [(Path("Direct.lean"), direct)], "Direct")
    print("\nBoth versions passed compilation, the axiom audit and kernel replay.")


if __name__ == "__main__":
    main()

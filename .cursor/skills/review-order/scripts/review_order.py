#!/usr/bin/env python3
"""
Mechanical draft for the review-order skill (repo-agnostic).

Requires git + Python 3 stdlib. Run from anywhere inside a git repo.
See ../change-range.md for arguments.
"""
import argparse
import heapq
import os
import re
import subprocess
from collections import defaultdict, namedtuple

# ---------------------------------------------------------------------------
# git plumbing
# ---------------------------------------------------------------------------

def sh(args, cwd=None, allow_codes=(0,)):
    r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)
    if r.returncode not in allow_codes:
        raise RuntimeError(f"git {' '.join(args)} failed ({r.returncode}): {r.stderr.strip()}")
    return r.stdout


def repo_root():
    return sh(["rev-parse", "--show-toplevel"]).strip()


def is_dirty():
    return bool(sh(["status", "--porcelain"]).strip())


def rev_exists(rev):
    r = subprocess.run(["git", "rev-parse", "--verify", "-q", rev], capture_output=True)
    return r.returncode == 0


def branch_ref(name):
    candidates = [f"refs/heads/{name}", f"refs/remotes/origin/{name}"]
    if name.startswith("origin/"):
        candidates.append(f"refs/remotes/{name}")
    for ref in candidates:
        r = subprocess.run(["git", "show-ref", "--verify", "-q", ref], capture_output=True)
        if r.returncode == 0:
            return ref
    return None


def current_branch():
    return sh(["rev-parse", "--abbrev-ref", "HEAD"]).strip()


def default_base():
    r = subprocess.run(
        ["git", "symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD"],
        capture_output=True,
        text=True,
    )
    remote = r.stdout.strip() if r.returncode == 0 else ""
    if remote:
        local = remote.split("/", 1)[1] if "/" in remote else remote
        return local if rev_exists(local) else remote
    for candidate in ("main", "master", "origin/main", "origin/master"):
        if rev_exists(candidate):
            return candidate
    raise SystemExit("error: cannot detect the base branch; pass --base <ref>")


def merge_base(a, b):
    out = sh(["merge-base", a, b], allow_codes=(0, 1)).strip()
    if not out:
        raise SystemExit(f"error: '{a}' and '{b}' share no history")
    return out


def commit_time(rev):
    return int(sh(["log", "-1", "--format=%ct", rev]).strip())


Range = namedtuple("Range", ["base", "head", "note", "commits_note"])


def resolve_range(targets, working_flag, base_ref):
    notes = []

    if not targets:
        if working_flag or is_dirty():
            notes.append("dirty tree (or --working): current changeset (git diff HEAD + untracked)")
            ahead = sh(["rev-list", "--count", f"{base_ref}..HEAD"]).strip()
            if ahead != "0":
                notes.append(
                    f"left out: {ahead} commit(s) ahead of {base_ref} — "
                    f"`{base_ref}...HEAD --working` includes them"
                )
            return Range("HEAD", None, notes, None)
        base = merge_base(base_ref, "HEAD")
        notes.append(f"clean tree, no target: branch delta merge-base({base_ref}, HEAD)..HEAD")
        return Range(base, "HEAD", notes, None)

    if len(targets) == 1 and (".." in targets[0] or "..." in targets[0]):
        rng = targets[0]
        sep = "..." if "..." in rng else ".."
        base, head = rng.split(sep, 1)
        for r in (base, head):
            if r and not rev_exists(r):
                raise SystemExit(f"error: '{r}' (from range '{rng}') is not a valid ref")
        base, head = base or "HEAD", head or "HEAD"
        if sep == "...":
            fork = merge_base(base, head)
            notes.append(f"{rng}: what {head} added since fork from {base} (merge-base {fork[:9]}..{head})")
            base = fork
        else:
            notes.append(
                f"{rng}: tip-to-tip — for an MR-style diff use three dots `...`"
            )
        if working_flag:
            if sh(["rev-parse", head]).strip() != sh(["rev-parse", "HEAD"]).strip():
                raise SystemExit(f"error: --working needs the range to end at HEAD, but '{head}' is not HEAD")
            notes.append("--working: appending uncommitted work")
            return Range(base, None, notes, None)
        return Range(base, head, notes, None)

    if len(targets) == 1 and targets[0].endswith("^!"):
        rev = targets[0][:-2]
        if not rev_exists(rev):
            raise SystemExit(f"error: '{rev}' is not a valid commit")
        notes.append(f"{targets[0]}: that commit alone")
        if working_flag:
            notes.append("--working: also uncommitted work")
            return Range(f"{rev}^", None, notes, None)
        return Range(f"{rev}^", rev, notes, None)

    if len(targets) == 1:
        rev = targets[0]
        ref = branch_ref(rev)
        if ref:
            base = merge_base(base_ref, ref)
            notes.append(f"'{rev}' is a branch: merge-base({base_ref})..{rev}")
            if working_flag:
                if ref != f"refs/heads/{current_branch()}":
                    raise SystemExit(f"error: --working needs '{rev}' checked out")
                notes.append("--working: plus uncommitted work")
                return Range(base, None, notes, None)
            return Range(base, ref, notes, None)
        if not rev_exists(rev):
            raise SystemExit(f"error: '{rev}' is not a valid commit, branch, or range")
        parent = f"{rev}^" if rev_exists(f"{rev}^") else "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
        notes.append(f"{rev}: that commit through HEAD")
        if working_flag:
            notes.append("--working: plus uncommitted work")
            return Range(parent, None, notes, None)
        return Range(parent, "HEAD", notes, None)

    for r in targets:
        if not rev_exists(r):
            raise SystemExit(f"error: '{r}' is not a valid commit")
    revs = sorted(targets, key=commit_time)
    oldest, newest = revs[0], revs[-1]
    between = sh(["rev-list", "--reverse", f"{oldest}..{newest}"]).split()
    provided_shas = {sh(["rev-parse", r]).strip() for r in revs[1:]}
    if provided_shas == set(between):
        notes.append(f"{len(revs)} contiguous commits → {oldest}^..{newest}")
        return Range(f"{oldest}^", newest, notes, None)
    notes.append(f"{len(revs)} non-contiguous commits: union per commit")
    return Range(None, None, notes, ("union", revs))


FileEntry = namedtuple("FileEntry", [
    "path", "old_path", "status", "added", "deleted", "w_added", "w_deleted", "untracked",
])


def _diff_args(base, head):
    return [base] if head is None else [f"{base}..{head}"]


def name_status(base, head):
    out = sh(["diff", "--find-renames", "-z", "--name-status"] + _diff_args(base, head))
    toks = [t for t in out.split("\0") if t]
    entries = []
    i = 0
    while i < len(toks):
        status = toks[i]
        i += 1
        if status.startswith(("R", "C")):
            old_path, new_path = toks[i], toks[i + 1]
            i += 2
            entries.append((status, old_path, new_path))
        else:
            entries.append((status, None, toks[i]))
            i += 1
    return entries


def numstat(base, head, w=False):
    args = ["diff", "--find-renames", "-z", "--numstat"]
    if w:
        args.insert(1, "-w")
    out = sh(args + _diff_args(base, head))
    toks = [t for t in out.split("\0") if t]
    counts = {}
    i = 0
    while i < len(toks):
        line = toks[i]
        i += 1
        parts = line.split("\t")
        if len(parts) == 3 and parts[2]:
            path = parts[2]
        else:
            path = toks[i + 1]
            i += 2
        try:
            counts[path] = (int(parts[0]), int(parts[1]))
        except ValueError:
            counts[path] = (0, 0)
    return counts


def untracked_files():
    return [f for f in sh(["ls-files", "--others", "--exclude-standard"]).splitlines() if f]


def untracked_linecount(path):
    null = "NUL" if os.name == "nt" else "/dev/null"
    r = subprocess.run(
        ["git", "diff", "--no-index", "--numstat", null, path],
        capture_output=True,
        text=True,
    )
    if not r.stdout.strip():
        return (0, 0)
    parts = r.stdout.strip().split("\t")
    try:
        return (int(parts[0]), int(parts[1]))
    except ValueError:
        return (0, 0)


def normalize_drop(path):
    return os.path.normpath(path.replace("\\", "/")).replace("\\", "/").rstrip("/")


def is_dropped(path, dropped):
    return any(path == d or path.startswith(d + "/") for d in dropped)


def collect_files(rng, dropped=()):
    if rng.commits_note and rng.commits_note[0] == "union":
        entries_by_path = {}
        for rev in rng.commits_note[1]:
            b, h = f"{rev}^", rev
            for status, old_path, path in name_status(b, h):
                na, nw = numstat(b, h), numstat(b, h, w=True)
                a, d = na.get(path, (0, 0))
                wa, wd = nw.get(path, (0, 0))
                entries_by_path[path] = FileEntry(path, old_path, status, a, d, wa, wd, False)
        files = list(entries_by_path.values())
    else:
        ns = name_status(rng.base, rng.head)
        na, nw = numstat(rng.base, rng.head), numstat(rng.base, rng.head, w=True)
        files = []
        for status, old_path, path in ns:
            a, d = na.get(path, (0, 0))
            wa, wd = nw.get(path, (0, 0))
            files.append(FileEntry(path, old_path, status, a, d, wa, wd, False))

    if rng.head is None:
        for path in untracked_files():
            if is_dropped(path, dropped):
                continue
            a, d = untracked_linecount(path)
            files.append(FileEntry(path, None, "A", a, d, a, d, True))
    return files


# ---------------------------------------------------------------------------
# classification (language/path conventions, no repo layout)
# ---------------------------------------------------------------------------

GENERATED_DIR_RE = re.compile(
    r"(^|/)(dist|build|coverage|target|node_modules|out|\.gradle|__pycache__|vendor)(/|$)"
)
LOCKFILE_RE = re.compile(
    r"(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|Cargo\.lock|go\.sum|Gemfile\.lock|poetry\.lock)$"
)
TEST_FILE_RE = re.compile(
    r"(\.spec\.|\.test\.|_test\.(go|py)|Test\.(java|kt)$|Tests\.(java|kt)$|"
    r"UTests?\.java$|/tests?/|/__tests__/|src/test/)",
    re.I,
)
E2E_RE = re.compile(r"(/e2e/|/playwright/|\.e2e\.(spec|test)\.)", re.I)
CONTRACT_NAME_RE = re.compile(
    r"(Dto|DTO|Response|Request|Schema|Contract)\.(java|kt|py|go|rs)$|"
    r"\.d\.ts$|\.(dto|model|types)\.(ts|tsx)$|\.proto$|openapi\.(ya?ml|json)$",
    re.I,
)
JSON_FOUNDATION_NAME_RE = re.compile(
    r"Json\.(kt|java|ts|tsx|js)$|(Codec|Serde|Serializer|Serializers)\.(kt|java|ts|tsx)$",
    re.I,
)
JSON_FOUNDATION_DIR_RE = re.compile(r"(^|/)(json|serde|codec|serialization)(/|$)", re.I)
MODEL_NAME_RE = re.compile(r"Model\.(kt|java|ts|tsx)$")
MIGRATION_RE = re.compile(r"(migrations?|changelog|liquibase|flyway).*\.(sql|xml|ya?ml)$", re.I)
CONFIG_NAME_RE = re.compile(
    r"(^|/)(package\.json|pyproject\.toml|Cargo\.toml|go\.mod|build\.gradle|"
    r"settings\.gradle|gradle\.properties|tsconfig.*\.json|\.gitlab-ci\.yml|"
    r"\.github/workflows/|eslint\.config\.|\.prettierrc|Dockerfile|docker-compose)",
    re.I,
)
ENTRY_NAME_RE = re.compile(
    r"(Controller|Resource|Handler|Router|Routes|Main|Application|App)\.(java|kt|go|py|ts|tsx)$|"
    r"(-routing\.|\.routes\.|app-routing|page\.(tsx|jsx|vue)|layout\.(tsx|jsx))|"
    r"(^|/)(cmd/|cli/|main\.(go|rs|py|ts|js))$",
    re.I,
)
GENERATED_SUFFIX_RE = re.compile(r"\.(js\.map|css\.map|min\.js|min\.css|pb\.go|g\.dart|_pb2\.py)$", re.I)
SOURCE_FOR_JS = (".ts", ".tsx", ".jsx", ".mts", ".cts")
PROSE_DOC_RE = re.compile(r"\.(md|mdx|mdc)$", re.I)


def is_prose_doc(path):
    """Markdown / prose docs — omitted from reading order and code-intent packet."""
    return bool(PROSE_DOC_RE.search(path.replace("\\", "/")))


def subtree_of(path):
    p = path.replace("\\", "/")
    parts = [x for x in p.split("/") if x]
    if not parts:
        return "root"
    if len(parts) >= 2 and parts[0] in ("packages", "apps", "libs", "modules", "services", "crates"):
        return f"{parts[0]}/{parts[1]}"
    if parts[0] == "src" and len(parts) >= 2:
        return f"src/{parts[1]}"
    return parts[0]


def is_shared(path):
    p = "/" + path.replace("\\", "/")
    if path.startswith("packages/") and path.count("/") >= 2:
        return True
    return any(m in p for m in ("/shared/", "/common/", "/libs/", "/lib/", "/core/"))


def sibling_source_changed(path, changed_paths):
    if not (path.endswith(".js") or path.endswith(".js.map")):
        return False
    for ext in SOURCE_FOR_JS:
        if re.sub(r"\.js(\.map)?$", ext, path) in changed_paths:
            return True
    return False


def is_app_source(path):
    """Skip docs/tooling paths for content-based entry/exit heuristics."""
    p = path.replace("\\", "/")
    if re.search(r"(^|/)(scripts?|tools?|\.cursor/|docs/|test-data/)(/|$)", p):
        return False
    return path.endswith((".java", ".kt", ".ts", ".tsx", ".jsx", ".vue", ".go", ".py", ".rs", ".php", ".cs"))


def read_content(path, rev, repo):
    try:
        if rev is None:
            with open(os.path.join(repo, path), encoding="utf-8", errors="ignore") as fh:
                return fh.read()
        r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=repo, capture_output=True)
        return r.stdout.decode("utf-8", errors="ignore") if r.returncode == 0 else ""
    except OSError:
        return ""


def classify(fe, changed_paths, head_rev, repo):
    path = fe.path
    if is_prose_doc(path):
        return "prose", None
    if fe.status.startswith("D"):
        return "deleted", None
    if LOCKFILE_RE.search(path):
        return "lockfile", None
    if GENERATED_DIR_RE.search(path) or GENERATED_SUFFIX_RE.search(path):
        return "generated", None
    if path.endswith(".js.map"):
        return "generated", None
    if path.endswith(".js") and not path.endswith(".config.js"):
        if sibling_source_changed(path, changed_paths):
            return "generated", None
        return "anomaly", "changed .js without matching .ts/.tsx in this diff — verify not stale build output"
    if TEST_FILE_RE.search(path) and not E2E_RE.search(path):
        return "test", None
    if CONFIG_NAME_RE.search(path):
        return "config", None
    if (
        CONTRACT_NAME_RE.search(path)
        or MIGRATION_RE.search(path)
        or is_json_foundation_name(path)
        or MODEL_NAME_RE.search(path)
    ):
        return "contract", None
    if ENTRY_NAME_RE.search(path):
        return "entry", None

    content = read_content(path, head_rev, repo) if is_app_source(path) else ""
    if path.endswith(".java") and re.search(r"\bpublic\s+interface\s+\w+", content):
        return "contract", None
    if content:
        if "@Scheduled" in content or "SseEmitter" in content or re.search(r"\bfun main\b", content):
            return "entry", None
        if re.search(
            r"@(Get|Post|Put|Patch|Delete|Route)Mapping|@(app|router)\.(get|post|put|delete)\(",
            content,
            re.I,
        ):
            return "entry", None
        if is_json_foundation_content(path, content):
            return "contract", None
        if (
            re.search(r"@Serializable\b", content)
            and re.search(r"\bdata\s+class\b", content)
            and not re.search(r"(StoreCore|Controller|Resource|Handler|Adapter)", os.path.basename(path), re.I)
        ):
            return "contract", None

    w_lines = fe.w_added + fe.w_deleted
    if w_lines <= 20 and re.search(r"export (function|const)\b", content) and "class " not in content:
        return "leaf", None
    norm = path.replace("\\", "/")
    if w_lines <= 15 and ("/util/" in norm or "/utils/" in norm):
        return "leaf", None
    return "core", None


def is_json_foundation_name(path):
    base = os.path.basename(path.replace("\\", "/"))
    return bool(JSON_FOUNDATION_NAME_RE.search(base)) or bool(
        JSON_FOUNDATION_DIR_RE.search(path.replace("\\", "/"))
    )


def is_json_foundation_content(path, content):
    """Shared Json { } config or encode/decode helpers — not StoreCore/Resource files."""
    base = os.path.basename(path)
    if re.search(r"(StoreCore|Controller|Resource|Handler|Adapter)", base, re.I):
        return False
    if re.search(r"\bJson\s*\{", content) and re.search(r"\b(val|const)\s+\w*Json\b", content):
        return True
    if re.search(r"\bfun\s+(encode|decode)\w*", content) and (
        "Json" in content or "encodeToString" in content or "decodeFromString" in content
    ):
        return True
    return False


def conventional_test_candidates(path):
    cands = []
    if path.endswith(".ts") and ".spec." not in path and ".test." not in path:
        cands += [path[:-3] + ".spec.ts", path[:-3] + ".test.ts"]
    if path.endswith(".tsx"):
        cands += [path[:-4] + ".spec.tsx", path[:-4] + ".test.tsx"]
    m = re.match(r"(.*)/src/main/java/(.*)\.java$", path)
    if m:
        base, rest = m.group(1), m.group(2)
        for suf in ("UTests", "Tests", "Test"):
            cands.append(f"{base}/src/test/java/{rest}{suf}.java")
    for main in ("commonMain", "jsMain", "jvmMain", "androidMain", "iosMain", "main"):
        token = f"/{main}/"
        if token in path and path.endswith(".kt"):
            test_main = main.replace("Main", "Test") if "Main" in main else "test"
            rel = path.split(token, 1)[1]
            stem = os.path.splitext(os.path.basename(rel))[0]
            dir_part = os.path.dirname(rel)
            prefix = path.split(token, 1)[0] + f"/{test_main}/"
            if dir_part:
                cands.append(f"{prefix}{dir_part}/{stem}Test.kt")
            else:
                cands.append(f"{prefix}{stem}Test.kt")
    if path.endswith(".go") and not path.endswith("_test.go"):
        cands.append(path[:-3] + "_test.go")
    if path.endswith(".py") and not os.path.basename(path).startswith("test_"):
        d, b = os.path.split(path)
        cands.append(os.path.join(d, "test_" + b))
        cands.append(os.path.join(d, b.replace(".py", "_test.py")))
    if path.endswith(".rs") and "/src/" in path:
        cands.append(path.replace("/src/", "/tests/").replace(".rs", "_test.rs"))
    return cands


GRAPH_SKIP_NAMES = {
    "test", "main", "data", "list", "json", "object", "class", "file", "type",
    "value", "result", "error", "config", "store", "core", "name", "this",
    "from", "with", "true", "false", "null", "none", "self", "init", "open",
    "expect", "actual", "public", "private", "override", "return", "when",
    "index", "default", "export", "import", "const", "function",
}

STEM_SUFFIXES = (
    "LocalStorage", "InMemory", "Resources", "Resource", "Bindings", "Binding",
    "StoreCore", "Store", "Adapter", "Json", "Codec", "Core", "Impl",
    "Controller", "Handler", "Fake", "Dto", "DTO", "Shim", "Compat", "Model",
)

KT_TOP_DECL_RE = re.compile(
    r"^(?:(?:public|internal|private|protected|expect|actual|inline|suspend|"
    r"data|sealed|abstract|open|enum|value|const)\s+)*"
    r"(?:class|interface|object|fun|val|typealias)\s+(\w+)",
    re.M,
)
TS_TOP_DECL_RE = re.compile(
    r"^export\s+(?:default\s+)?(?:async\s+)?(?:declare\s+)?"
    r"(?:abstract\s+)?(?:function|class|interface|const|let|type|enum)\s+(\w+)",
    re.M,
)
PY_TOP_DECL_RE = re.compile(r"^(?:async\s+)?(?:def|class)\s+(\w+)", re.M)
GO_TOP_DECL_RE = re.compile(r"^(?:func|type)\s+(\w+)", re.M)


def graph_decls(path, content):
    """Top-level names used to build in-range call/data edges."""
    names = set()
    if path.endswith(".kt"):
        names.update(KT_TOP_DECL_RE.findall(content))
    elif path.endswith((".ts", ".tsx")):
        names.update(TS_TOP_DECL_RE.findall(content))
    elif path.endswith(".py"):
        names.update(PY_TOP_DECL_RE.findall(content))
    elif path.endswith(".go"):
        names.update(GO_TOP_DECL_RE.findall(content))
    elif path.endswith(".java"):
        names.update(declared_symbols(path, content))
    elif path.endswith(".rs"):
        names.update(re.findall(r"^(?:pub\s+)?(?:fn|struct|enum|trait|type)\s+(\w+)", content, re.M))
    stem = os.path.splitext(os.path.basename(path))[0]
    if stem:
        names.add(stem)
    return {n for n in names if len(n) >= 4 and n.lower() not in GRAPH_SKIP_NAMES}


def is_foundation_path(path, file_class=None):
    if file_class == "contract" or is_json_foundation_name(path):
        return True
    return False


def file_diff_text(path, base, head, fe):
    if fe.untracked or base is None:
        return ""
    try:
        return sh(["diff", "-w"] + _diff_args(base, head) + ["--", path])
    except RuntimeError:
        return ""


def added_lines(diff):
    out = []
    for line in diff.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            out.append(line[1:])
    return "\n".join(out)


def contains_ident(text, name):
    return bool(re.search(r"\b" + re.escape(name) + r"\b", text))


def significant_code(line):
    s = re.sub(r"@[\w.]+(?:\([^)]*\))?", "", line)
    s = re.sub(
        r"\bimport\s+[\w.]+(?:serialization|serializable|kotlinx\.serialization|jackson|gson|moshi)[\w.]*",
        "",
        s,
        flags=re.I,
    )
    return s.strip().strip(",").strip()


def is_annotation_or_wire_name_only(path, base, head, fe):
    if fe.untracked or fe.status.startswith(("A", "D")) or base is None:
        return False
    diff = file_diff_text(path, base, head, fe)
    if not diff:
        return False
    plus, minus = [], []
    for line in diff.splitlines():
        if line.startswith("+++") or line.startswith("---"):
            continue
        if line.startswith("+"):
            sig = significant_code(line[1:])
            if sig:
                plus.append(sig)
        elif line.startswith("-"):
            sig = significant_code(line[1:])
            if sig:
                minus.append(sig)
    if not plus and not minus:
        return True
    return sorted(plus) == sorted(minus)


def persistence_coverage(path, files_by_path, attachments, head, repo):
    if attachments.get(path):
        return True
    stem = os.path.splitext(os.path.basename(path))[0]
    if len(stem) < 3:
        return False
    for p, fe in files_by_path.items():
        if p == path:
            continue
        if fe.file_class == "test" or is_json_foundation_name(p) or fe.file_class == "contract":
            content = read_content(p, None if fe.untracked else head, repo)
            if stem in content:
                return True
    return False


def attach_tests(files_by_path, changed_paths, base, head, repo):
    attachments = defaultdict(list)
    claimed = set()
    tests = [p for p, fe in files_by_path.items() if fe.file_class == "test"]
    subjects = [
        p
        for p, fe in files_by_path.items()
        if fe.file_class not in ("test", "generated", "lockfile", "prose", "deleted", "anomaly")
    ]
    subj_syms = {}
    for sp in subjects:
        fe = files_by_path[sp]
        subj_syms[sp] = graph_decls(sp, read_content(sp, None if fe.untracked else head, repo))

    def helper_from_added(tpath, fe):
        diff = file_diff_text(tpath, base, head, fe)
        added = added_lines(diff) if diff else ""
        if not added:
            if fe.untracked or fe.status.startswith("A"):
                added = read_content(tpath, None if fe.untracked else head, repo)
            else:
                return None
        hits = []
        for sp in subjects:
            names = [n for n in subj_syms[sp] if contains_ident(added, n)]
            if not names:
                continue
            foundation = is_foundation_path(sp, files_by_path[sp].file_class)
            hits.append((len(names), 0 if foundation else 1, sp, names))
        if not hits:
            return None
        hits.sort()
        foundations = [h for h in hits if h[1] == 0]
        pool = foundations or hits
        return max(pool, key=lambda h: h[0])[2]

    for tpath in tests:
        fe = files_by_path[tpath]
        if E2E_RE.search(tpath):
            entry = attach_e2e_to_entry(tpath, files_by_path, repo, head)
            if entry:
                attachments[entry].append(tpath)
                claimed.add(tpath)
            continue
        helper = helper_from_added(tpath, fe)
        if not helper:
            continue
        conventional = None
        for sp in subjects:
            if tpath in conventional_test_candidates(sp):
                conventional = sp
                break
        added = added_lines(file_diff_text(tpath, base, head, fe)) or read_content(
            tpath, None if fe.untracked else head, repo
        )
        conv_in_added = False
        if conventional:
            stem = os.path.splitext(os.path.basename(conventional))[0]
            conv_in_added = contains_ident(added, stem) or any(
                contains_ident(added, n) for n in subj_syms.get(conventional, ())
            )
        helper_is_foundation = is_foundation_path(helper, files_by_path[helper].file_class)
        modest = (fe.w_added + fe.w_deleted) <= 40
        if helper_is_foundation and (conventional is None or modest or not conv_in_added):
            attachments[helper].append(tpath)
            claimed.add(tpath)

    for path in subjects:
        if files_by_path[path].file_class in ("test", "generated", "lockfile", "prose", "deleted", "anomaly"):
            continue
        for cand in conventional_test_candidates(path):
            if cand in claimed:
                continue
            if cand in files_by_path and files_by_path[cand].file_class == "test":
                attachments[path].append(cand)
                claimed.add(cand)
                break

    for tpath in tests:
        if tpath in claimed or E2E_RE.search(tpath):
            continue
        fe = files_by_path[tpath]
        content = read_content(tpath, None if fe.untracked else head, repo)
        best, best_score = None, 0
        for sp in subjects:
            score = sum(1 for n in subj_syms[sp] if contains_ident(content, n))
            if is_foundation_path(sp, files_by_path[sp].file_class):
                score *= 2
            if score > best_score:
                best, best_score = sp, score
        if best_score > 0:
            attachments[best].append(tpath)
            claimed.add(tpath)

    unchanged_test = {}
    for path, fe in files_by_path.items():
        if fe.file_class in ("test", "generated", "config", "lockfile", "deleted", "anomaly", "prose"):
            continue
        if attachments.get(path):
            continue
        for cand in conventional_test_candidates(path):
            if cand not in files_by_path and os.path.isfile(os.path.join(repo, cand)):
                if is_annotation_or_wire_name_only(path, base, head, fe) and persistence_coverage(
                    path, files_by_path, attachments, head, repo
                ):
                    break
                unchanged_test[path] = cand
                break

    orphans = []
    for path in tests:
        if path not in claimed:
            orphans.append(path)
    return attachments, unchanged_test, orphans


def attach_e2e_to_entry(e2e_path, files_by_path, repo, head_rev):
    content = read_content(e2e_path, head_rev, repo)
    ids = set(re.findall(r"(?:data-testid|getByTestId)\(?['\"]([\w-]+)['\"]", content))
    ids |= set(re.findall(r"goto\(['\"]([^'\"]+)['\"]", content))
    if not ids:
        return None
    best, score = None, 0
    for path, fe in files_by_path.items():
        if fe.file_class not in ("entry", "core"):
            continue
        c = read_content(path, head_rev, repo)
        s = sum(1 for i in ids if i in c)
        if s > score:
            best, score = path, s
    return best


def exported_symbols(path, content):
    if path.endswith(".java"):
        m = re.search(r"\b(?:class|interface|enum)\s+(\w+)", content)
        return [m.group(1)] if m else [os.path.splitext(os.path.basename(path))[0]]
    if path.endswith((".ts", ".tsx")):
        names = re.findall(r"export\s+(?:class|interface|function|const|enum)\s+(\w+)", content)
        return names or [os.path.splitext(os.path.basename(path))[0]]
    if path.endswith(".kt"):
        m = re.search(r"\b(?:class|interface|object)\s+(\w+)", content)
        return [m.group(1)] if m else [os.path.splitext(os.path.basename(path))[0]]
    return [os.path.splitext(os.path.basename(path))[0]]


def blast_radius(path, content, changed_paths, repo, max_consumers=5, skip_symbols=()):
    """Text-search other files for this file's names.

    A name already known to be conventional (`skip_symbols`) is not searched.
    A name that matches BLAST_SUPPRESS_AT or more files is counted as suppressed
    and left out of the hint: checking it would mean reading too many files.
    Returns (consumer_count, sample_paths, suppressed_symbol_count).
    """
    skip = set(skip_symbols)
    symbols = exported_symbols(path, content)
    consumers = set()
    suppressed = 0
    globs = ("*.ts", "*.tsx", "*.js", "*.java", "*.kt", "*.py", "*.go", "*.rs")
    for sym in symbols:
        if len(sym) < 3 or sym in skip:
            continue
        r = subprocess.run(
            ["git", "grep", "-l", "-F", sym, "--", *globs],
            cwd=repo,
            capture_output=True,
            text=True,
        )
        if r.returncode not in (0, 1):
            continue
        outside = [
            line
            for line in r.stdout.splitlines()
            if line != path and line not in changed_paths
        ]
        if len(outside) >= BLAST_SUPPRESS_AT:
            suppressed += 1
            continue
        consumers.update(outside)
    ordered = sorted(consumers)
    return len(ordered), ordered[:max_consumers], suppressed


TS_DECL_KEYWORDS = (
    r"(?:default\s+)?(?:declare\s+)?(?:abstract\s+)?(?:async\s+)?"
    r"(?:const\s+enum\s+|class\s+|interface\s+|function\s*\*?\s*|const\s+|let\s+|var\s+|enum\s+|type\s+)"
)
TS_DECL_RE = re.compile(r"^[ \t]*export\s+" + TS_DECL_KEYWORDS + r"([A-Za-z_$][\w$]*)", re.M)
TS_DECL_ERE = (
    "^[[:space:]]*export[[:space:]]+"
    + TS_DECL_KEYWORDS.replace(r"\s", "[[:space:]]").replace("(?:", "(").replace(r"\*", "[*]")
)
CONVENTION_MIN_DECLS = 3
MAX_DUPE_SYMBOLS = 40
# A text match in this many files is not a useful hint.
BLAST_SUPPRESS_AT = 100


def declared_symbols(path, content):
    if path.endswith((".ts", ".tsx")):
        return set(TS_DECL_RE.findall(content))
    if path.endswith(".java"):
        stem = os.path.splitext(os.path.basename(path))[0]
        if re.search(r"\b(?:class|interface|enum|record)\s+" + re.escape(stem) + r"\b", content):
            return {stem}
    if path.endswith(".kt"):
        stem = os.path.splitext(os.path.basename(path))[0]
        if re.search(r"\b(?:class|interface|object)\s+" + re.escape(stem) + r"\b", content):
            return {stem}
    return set()


def is_test_path(path):
    return bool(TEST_FILE_RE.search(path))


def possible_duplicates(path, new_symbols, changed_paths, rev, repo):
    ext = os.path.splitext(path)[1]
    found, conventions, errors = {}, [], []
    for sym in sorted(new_symbols):
        name = sym.replace("$", r"\$")
        if ext in (".ts", ".tsx"):
            pattern, pathspec = TS_DECL_ERE + name + "([^A-Za-z0-9_$]|$)", "*.ts"
        elif ext == ".java":
            pattern = f"(class|interface|enum|record)[[:space:]]+{name}([^A-Za-z0-9_$]|$)"
            pathspec = f"*/{sym}.java"
        elif ext == ".kt":
            pattern = f"(class|interface|object)[[:space:]]+{name}([^A-Za-z0-9_$]|$)"
            pathspec = "*.kt"
        else:
            continue
        r = subprocess.run(
            ["git", "grep", "-l", "-E", pattern] + ([rev] if rev else []) + ["--", pathspec],
            cwd=repo,
            capture_output=True,
            text=True,
        )
        if r.returncode not in (0, 1):
            errors.append(f"`{sym}`: {r.stderr.strip() or r.returncode}")
            continue
        prefix = f"{rev}:" if rev else ""
        hits = sorted(p[len(prefix):] if p.startswith(prefix) else p for p in r.stdout.splitlines())
        hits = [
            p
            for p in hits
            if p != path
            and p not in changed_paths
            and not is_test_path(p)
            and not GENERATED_DIR_RE.search(p)
        ]
        if len(hits) + 1 >= CONVENTION_MIN_DECLS:
            conventions.append(sym)
        elif hits:
            found[sym] = hits
    return found, conventions, errors


PROMOTE_PATTERNS = re.compile(
    r"^\+.*\b(return|if\s*\(|=\s*(true|false|null)\b|\?\?|\|\|(?!\|)|@Input\()",
    re.M,
)


def is_pure_rename(status):
    return status.startswith("R") and status != "R0"


def weight_flag(fe, base, head, repo):
    w_lines = fe.w_added + fe.w_deleted
    raw_lines = fe.added + fe.deleted
    if is_pure_rename(fe.status):
        pct = int(fe.status[1:]) if fe.status[1:].isdigit() else 100
        if pct >= 95:
            return "demote", "pure rename — confirm no logic changed with the move"
    if raw_lines > 20 and w_lines <= max(2, raw_lines // 10):
        return "demote", "collapses under `git diff -w` — likely formatting"
    if 0 < w_lines <= 5 and not fe.untracked:
        try:
            diff = sh(["diff"] + _diff_args(base, head) + ["--", fe.path])
        except RuntimeError:
            diff = ""
        if diff and PROMOTE_PATTERNS.search(diff):
            return "promote", "small diff on default/guard/return — behaviour may change broadly"
    return None, None


EXIT_RE = re.compile(
    r"\.(save|saveAndFlush|persist|merge|delete|execute|commit)\s*\(|"
    r"\.(get|post|put|patch|delete)\s*\(|"
    r"fetch\s*\(|axios\.|http\.(get|post)|requests\.(get|post)",
    re.I,
)

FITS_HINT = {
    "contract": "model / contract",
    "entry": "public binding",
    "core": "core logic",
    "leaf": "helper",
    "config": "config / Gradle",
    "lockfile": "lockfile",
    "orphan-test": "**test** — subject outside this range",
    "anomaly": "**anomaly** — .js without source change in diff",
    "deleted": "deleted shim",
    "deleted-referenced": "deleted — still referenced",
}

ROLE_LAYER = {
    "serialization config": 10,
    "codec": 11,
    "model / contract": 12,
    "helper": 15,
    "core logic": 20,
    "in-memory adapter": 30,
    "persistence adapter": 31,
    "adapter": 32,
    "public binding": 40,
    "export surface": 41,
    "deleted — still referenced": 70,
    "deleted shim": 80,
    "config / Gradle": 90,
    "lockfile": 90,
}


def exit_hint(path, content):
    if not is_app_source(path) or not content:
        return None
    if EXIT_RE.search(content):
        if "service" in path.lower() or path.endswith((".ts", ".tsx", ".js")):
            return "outbound I/O (HTTP/API)"
        if path.endswith((".java", ".kt", ".py")):
            return "persistence or side effect"
    return None


def structural_role(path, cls, content=""):
    if cls in FITS_HINT and cls in ("orphan-test", "anomaly", "config", "lockfile", "deleted", "deleted-referenced"):
        return FITS_HINT[cls]
    base = os.path.basename(path)
    pl = path.replace("\\", "/").lower()
    if cls == "contract" or is_json_foundation_name(path):
        if re.search(r"Json\.(kt|java|ts|tsx|js)$", base, re.I) or re.search(
            r"\bfun\s+(encode|decode)", content
        ):
            return "codec"
        if re.search(r"\bJson\s*\{", content) or "SerializersModule" in content:
            return "serialization config"
        return "model / contract"
    if re.search(r"(LocalStorage|DataStore|Persistence|Repository|Dao)\b", base, re.I) or "/storage/" in pl:
        return "persistence adapter"
    if re.search(r"(InMemory|Fake|MemoryStore|MemStore)", base, re.I):
        return "in-memory adapter"
    if re.search(r"Adapter", base, re.I):
        return "adapter"
    if re.search(r"(index|exports?)\.(ts|js|kt)$", base, re.I):
        return "export surface"
    if (
        cls == "entry"
        or re.search(r"(Resource|Resources|Binding|Bindings|Controller|Handler|Router)\.", base, re.I)
        or "/jsmain/" in pl
    ):
        return "public binding"
    if cls == "leaf":
        return "helper"
    if cls == "entry":
        return "public binding"
    return FITS_HINT.get(cls, "core logic")


def stack_layer(r):
    cls = r["cls"]
    if cls == "anomaly":
        return 0
    if cls == "orphan-test":
        return 85
    role = r.get("role") or FITS_HINT.get(cls, "")
    if role in ROLE_LAYER:
        return ROLE_LAYER[role]
    if cls == "contract":
        return 12
    if cls == "leaf":
        return 15
    if cls == "core":
        return 20
    if cls == "entry":
        return 40
    if cls in ("config", "lockfile"):
        return 90
    if cls == "deleted":
        return 80
    if cls == "deleted-referenced":
        return 70
    return 50


def name_stem(path):
    name = os.path.splitext(os.path.basename(path))[0]
    changed = True
    while changed and len(name) > 3:
        changed = False
        for s in STEM_SUFFIXES:
            if name.endswith(s) and len(name) > len(s) + 1:
                name = name[: -len(s)]
                changed = True
                break
    return name


def camel_parts(name):
    return re.findall(r"[A-Z][a-z0-9]*|[a-z0-9]+", name) or ([name] if name else [])


def stack_label_for(comp):
    parts_list = [
        camel_parts(name_stem(p) or os.path.splitext(os.path.basename(p))[0]) for p in comp
    ]
    if not parts_list:
        return "stack"
    best = None  # (file_count, prefix_len, prefix)
    for parts in parts_list:
        lowered = [x.lower() for x in parts]
        for length in range(len(lowered), 0, -1):
            pref = tuple(lowered[:length])
            count = sum(
                1
                for other in parts_list
                if len(other) >= length and tuple(x.lower() for x in other[:length]) == pref
            )
            if count < 2:
                continue
            cand = (count, length, pref)
            if best is None or cand[0] > best[0] or (cand[0] == best[0] and cand[1] > best[1]):
                best = cand
    if best:
        return "-".join(best[2]) + " stack"
    if len(comp) == 1 and parts_list[0]:
        return "-".join(x.lower() for x in parts_list[0]) + " stack"
    parent = os.path.basename(os.path.dirname(comp[0].replace("\\", "/"))) or "stack"
    return parent.replace("_", "-").lower() + " stack"


def import_specs(content):
    specs = []
    specs += re.findall(r"""from\s+['"]([^'"]+)['"]""", content)
    specs += re.findall(r"""import\s+['"]([^'"]+)['"]""", content)
    specs += re.findall(r"""require\(\s*['"]([^'"]+)['"]""", content)
    specs += re.findall(r"""^import\s+(?:static\s+)?([A-Za-z_][\w.*]*)""", content, re.M)
    specs += re.findall(r"""^from\s+([A-Za-z_][\w.]*)\s+import""", content, re.M)
    specs += re.findall(r'''import\s+"([^"]+)"''', content)
    specs += re.findall(r"""^\s*use\s+((?:crate::)?[\w:]+)""", content, re.M)
    return specs


def resolve_import_spec(spec, from_path, row_paths, stem_index, decl_index, pkg_index):
    found = set()
    spec_n = spec.replace("\\", "/").rstrip(";")
    if spec_n.endswith(".*"):
        found.update(p for p in pkg_index.get(spec_n[:-2], []) if p in row_paths and p != from_path)
        return found
    if spec_n.startswith("."):
        base = os.path.dirname(from_path.replace("\\", "/"))
        cand = os.path.normpath(os.path.join(base, spec_n)).replace("\\", "/")
        for p in row_paths:
            pp = os.path.splitext(p.replace("\\", "/"))[0]
            if p.replace("\\", "/") == cand or pp == cand:
                found.add(p)
        return found
    last = spec_n.replace("::", ".").replace("/", ".").split(".")[-1]
    if last in stem_index:
        found.update(p for p in stem_index[last] if p in row_paths and p != from_path)
    if last in decl_index:
        found.update(p for p in decl_index[last] if p in row_paths and p != from_path)
    return found


def fits_hint(r):
    if r["cls"] in ("orphan-test", "anomaly"):
        hint = FITS_HINT[r["cls"]]
    else:
        role = r.get("role") or FITS_HINT.get(r["cls"], r["cls"])
        label = r.get("stack_label")
        n = r.get("n_dependents") or 0
        if label == "shared root":
            hint = f"shared root — {role} (used by {n} file(s) in range)"
        elif label:
            hint = f"{label} — {role}"
        else:
            hint = role
        if r.get("exit"):
            hint += f"; exit: {r['exit']}"
    if r.get("flag") == "promote":
        hint += " ●"
    return hint


def sample_names(paths, limit=3):
    paths = list(paths or [])
    shown = [f"`{os.path.basename(n)}`" for n in paths[:limit]]
    extra = len(paths) - len(shown)
    if not shown:
        return ""
    text = ", ".join(shown)
    if extra > 0:
        text += f", and {extra} more"
    return text


def check_hint(r):
    """Flags for this row: plain words, then names, each with what to do and why.

    A text match is a check, not a claim that callers break.
    """
    checks = []
    if r.get("cycle"):
        checks.append(
            "These files depend on each other in a circle — start here and keep reading in one direction, because there is no first file."
        )
    cls = r.get("cls")
    if cls == "orphan-test":
        checks.append(
            "This test covers code outside this change — read the subject it exercises, because that subject is not in this map."
        )
    elif cls == "anomaly":
        checks.append(
            "A script changed and no matching source file is in this change — check whether that source was left out, because a script edit usually follows its source."
        )
    elif cls == "deleted-referenced":
        names = sample_names(r.get("blast_names"))
        seen = f" Seen in {names}." if names else ""
        checks.append(
            "This file was removed and a name from it still appears in other files — check whether those files break, because the match is text, not a caller."
            + seen
        )
    elif r.get("blast_count"):
        names = sample_names(r.get("blast_names"))
        seen = f" Seen in {names}." if names else ""
        checks.append(
            f"A name from this file appears in {r['blast_count']} other file(s) — check whether they break, because the match is text, not a caller."
            + seen
        )
    if r.get("flag") == "promote":
        checks.append(
            "A few lines change a return value or a guard — read this before the larger files, because a small edit here can change behaviour for every caller."
        )
    elif r.get("flag") == "demote":
        reason = r.get("flag_reason") or ""
        if reason.startswith("pure rename"):
            checks.append(
                "This file was renamed — confirm the logic moved unchanged, because a rename can hide a real edit."
            )
        else:
            checks.append(
                "Almost all of this diff is spacing — look for a real logic change, because formatting is easy to mistake for behaviour."
            )
    if r.get("unchanged_test"):
        test_name = os.path.basename(r["unchanged_test"])
        checks.append(
            f"The test did not change — read it and add a case if behaviour moved, because the source changed and `{test_name}` did not."
        )
    for sym, hits in (r.get("dupes") or {}).items():
        where = sample_names(hits)
        seen = f" Seen in {where}." if where else ""
        checks.append(
            f"The same name is already declared elsewhere — check whether `{sym}` is a second copy, because this is a name match only."
            + seen
        )
    return " · ".join(checks)


def row_contents(rows, files_by_path, head_rev, repo, rng):
    contents = {}
    for r in rows:
        path = r["path"]
        fe = files_by_path[path]
        if r["cls"] in ("deleted", "deleted-referenced"):
            old_rev = rng.base or (f"{rng.commits_note[1][0]}^" if rng.commits_note else None)
            contents[path] = read_content(path, old_rev, repo)
        else:
            contents[path] = read_content(path, None if fe.untracked else head_rev, repo)
    return contents


def decorate_rows_with_graph(rows, files_by_path, head_rev, repo, rng):
    contents = row_contents(rows, files_by_path, head_rev, repo, rng)
    row_paths = {r["path"] for r in rows}
    stem_index = defaultdict(list)
    decl_index = defaultdict(list)
    pkg_index = defaultdict(list)
    unique_decl = {}
    for r in rows:
        path = r["path"]
        content = contents.get(path, "")
        r["role"] = structural_role(path, r["cls"], content)
        r["cycle"] = False
        r["stack_label"] = None
        r["deps"] = set()
        stem = os.path.splitext(os.path.basename(path))[0]
        stem_index[stem].append(path)
        decls = graph_decls(path, content)
        if r["cls"] not in ("orphan-test", "config", "lockfile", "anomaly"):
            for name in decls:
                decl_index[name].append(path)
        m = re.search(r"^package\s+([\w.]+)", content, re.M)
        if m:
            pkg_index[m.group(1)].append(path)
    for name, paths in decl_index.items():
        if len(set(paths)) == 1:
            unique_decl[name] = paths[0]

    skip_dep_cls = {"orphan-test", "config", "lockfile"}
    cls_of = {r["path"]: r["cls"] for r in rows}
    for r in rows:
        path = r["path"]
        content = contents.get(path, "")
        deps = set()
        for spec in import_specs(content):
            deps.update(resolve_import_spec(spec, path, row_paths, stem_index, decl_index, pkg_index))
        for name, other in unique_decl.items():
            if other == path:
                continue
            if contains_ident(content, name):
                deps.add(other)
        deps.discard(path)
        r["deps"] = {d for d in deps if cls_of.get(d) not in skip_dep_cls}

    dependents = defaultdict(set)
    for r in rows:
        for d in r["deps"]:
            dependents[d].add(r["path"])
    for r in rows:
        r["n_dependents"] = len(dependents[r["path"]])
        r["dependents"] = dependents[r["path"]]
    return contents


def weakly_connected(nodes, deps, rev):
    nodes = set(nodes)
    seen = set()
    comps = []
    for start in sorted(nodes):
        if start in seen:
            continue
        stack = [start]
        seen.add(start)
        comp = []
        while stack:
            n = stack.pop()
            comp.append(n)
            for m in (deps.get(n, set()) | rev.get(n, set())) & nodes:
                if m not in seen:
                    seen.add(m)
                    stack.append(m)
        comps.append(comp)
    return comps


def assign_deleted_to_components(deleted_paths, components, by_path):
    """Put deleted shims at the end of the stack they were replaced by."""
    leftover = []
    for p in deleted_paths:
        stem = name_stem(p)
        parts = camel_parts(stem)
        best, best_n = None, 0
        for i, comp in enumerate(components):
            score = 0
            for q in comp:
                qp = camel_parts(name_stem(q))
                n = 0
                while n < len(parts) and n < len(qp) and parts[n].lower() == qp[n].lower():
                    n += 1
                score = max(score, n)
            if score > best_n:
                best, best_n = i, score
        if best is not None and best_n >= 1:
            components[best].append(p)
            story = [q for q in components[best] if by_path[q]["cls"] not in ("deleted", "deleted-referenced")]
            by_path[p]["stack_label"] = stack_label_for(story or components[best])
        else:
            leftover.append(p)
    return leftover


def is_foundation_row(r):
    if r["cls"] == "contract":
        return True
    return r.get("role") in ("codec", "serialization config", "model / contract", "helper")


def feature_key(path):
    parts = camel_parts(name_stem(path) or os.path.splitext(os.path.basename(path))[0])
    if len(parts) >= 2:
        return tuple(x.lower() for x in parts[:2])
    if parts:
        return (parts[0].lower(),)
    return (os.path.basename(path).lower(),)


def is_cross_stack_shared(path, dependents):
    """True when in-range users look like two different feature stacks."""
    if len(dependents) < 2:
        return False
    keys = {feature_key(d) for d in dependents}
    return len(keys) >= 2


def understanding_walk(rows):
    """A→Z story: shared roots, then one feature stack at a time. Not a Δ ranking."""
    by_path = {r["path"]: r for r in rows}
    deps = {r["path"]: set(r.get("deps") or ()) for r in rows}
    rev = defaultdict(set)
    for p, ds in deps.items():
        for d in ds:
            if d in by_path:
                rev[d].add(p)

    remaining = {r["path"] for r in rows}
    ordered = []

    def emit(p):
        if p not in remaining:
            return
        remaining.discard(p)
        ordered.append(p)

    def emit_topo(paths, label=None, force_cycle_start=None):
        paths = [p for p in paths if p in remaining]
        if not paths:
            return
        want = set(paths)
        indeg = {p: len(deps[p] & want & remaining) for p in paths}
        heap = [(stack_layer(by_path[p]), p) for p, d in indeg.items() if d == 0]
        heapq.heapify(heap)
        if force_cycle_start and force_cycle_start in remaining and not heap:
            by_path[force_cycle_start]["cycle"] = True
            heap = [(stack_layer(by_path[force_cycle_start]), force_cycle_start)]
        local = 0
        target = len(paths)
        while local < target:
            if not heap:
                leftover = [p for p in paths if p in remaining]
                if not leftover:
                    break
                pick = min(leftover, key=lambda x: (stack_layer(by_path[x]), x))
                by_path[pick]["cycle"] = True
                heapq.heappush(heap, (stack_layer(by_path[pick]), pick))
            _, p = heapq.heappop(heap)
            if p not in remaining:
                continue
            emit(p)
            if label:
                by_path[p]["stack_label"] = label
            local += 1
            for depent in rev[p]:
                if depent in indeg:
                    indeg[depent] -= 1
                    if indeg[depent] == 0:
                        heapq.heappush(heap, (stack_layer(by_path[depent]), depent))

    # Anomalies first (is this even source?)
    emit_topo(sorted(p for p in remaining if by_path[p]["cls"] == "anomaly"))

    # Shared roots: foundations depended on by 2+ in-range files
    shared = [
        p
        for p in remaining
        if is_foundation_row(by_path[p])
        and is_cross_stack_shared(p, by_path[p].get("dependents") or ())
        and by_path[p]["cls"] not in ("config", "deleted", "lockfile", "orphan-test", "anomaly")
    ]
    shared.sort(key=lambda p: (stack_layer(by_path[p]), p))
    emit_topo(shared, label="shared root")

    LATE = ("config", "lockfile", "deleted", "orphan-test")
    story = [
        p
        for p in remaining
        if by_path[p]["cls"] not in LATE and by_path[p]["cls"] != "deleted-referenced"
    ]
    deleted_paths = [
        p for p in remaining if by_path[p]["cls"] in ("deleted", "deleted-referenced")
    ]
    comps = weakly_connected(story, deps, rev)
    leftover_deleted = assign_deleted_to_components(deleted_paths, comps, by_path)

    def component_key(comp):
        story_nodes = [p for p in comp if by_path[p]["cls"] not in ("deleted", "deleted-referenced")]
        pool = story_nodes or comp
        internal_roots = [p for p in pool if not (deps[p] & set(pool))]
        start = min(internal_roots or pool, key=lambda p: (stack_layer(by_path[p]), p))
        return (stack_layer(by_path[start]), start)

    comps.sort(key=component_key)
    for comp in comps:
        story_only = [p for p in comp if by_path[p]["cls"] not in ("deleted", "deleted-referenced")]
        label = stack_label_for(story_only or comp)
        emit_topo(story_only, label=label)

    emit_topo(sorted(p for p in remaining if by_path[p]["cls"] not in LATE + ("deleted-referenced",)))
    emit_topo(sorted(p for p in remaining if by_path[p]["cls"] == "orphan-test"))
    emit_topo(leftover_deleted)
    emit_topo(sorted(p for p in remaining if by_path[p]["cls"] in ("deleted", "deleted-referenced")))
    emit_topo(sorted(p for p in remaining if by_path[p]["cls"] in ("config", "lockfile")))
    for p in sorted(remaining):
        emit(p)

    return [by_path[p] for p in ordered]


def commits_in_range(rng):
    if rng.commits_note and rng.commits_note[0] == "union":
        return [sh(["log", "-1", "--format=%h %s", r]).strip() for r in rng.commits_note[1]]
    head = rng.head or "HEAD"
    if rng.base is None:
        return []
    return [ln for ln in sh(["log", "--reverse", "--format=%h %s", f"{rng.base}..{head}"]).splitlines() if ln]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("targets", nargs="*")
    ap.add_argument("--working", action="store_true")
    ap.add_argument("--base")
    ap.add_argument("--drop", action="append", default=[], metavar="PATH")
    args = ap.parse_args()

    repo = repo_root()
    os.chdir(repo)
    base_ref = args.base or default_base()
    if not rev_exists(base_ref):
        raise SystemExit(f"error: --base '{base_ref}' is not a valid ref")
    rng = resolve_range(args.targets, args.working, base_ref)
    dropped = {normalize_drop(d) for d in args.drop}
    if dropped and rng.head is None:
        untr = untracked_files()
        bad = sorted(d for d in dropped if not any(is_dropped(u, {d}) for u in untr))
        if bad:
            raise SystemExit("error: --drop matched no untracked file: " + ", ".join(bad))
    files = collect_files(rng, dropped)
    if dropped:
        rng.note.append(f"dropped untracked (not read): {', '.join(sorted(dropped))}")
    changed_paths = {f.path for f in files}

    head_rev = None if rng.head is None else rng.head
    if rng.commits_note and rng.commits_note[0] == "union":
        head_rev = rng.commits_note[1][-1]

    entries = {}
    for fe in files:
        cls, note = classify(fe, changed_paths, head_rev, repo)
        entries[fe.path] = {"fe": fe, "class": cls, "class_note": note}
    FE2 = namedtuple("FE2", FileEntry._fields + ("file_class",))
    files_by_path = {p: FE2(*e["fe"], e["class"]) for p, e in entries.items()}

    attachments, unchanged_test, orphans = attach_tests(
        files_by_path, changed_paths, rng.base, rng.head, repo
    )

    rows = []
    generated_count = 0
    prose_count = 0
    union = bool(rng.commits_note and rng.commits_note[0] == "union")
    dupe_checked, unchecked_dupes, convention_names, dupe_errors = 0, 0, [], []
    blast_suppressed = 0

    for path, fe in files_by_path.items():
        if fe.file_class == "generated":
            generated_count += 1
        elif fe.file_class == "prose":
            prose_count += 1

    for path, fe in files_by_path.items():
        cls = fe.file_class
        if cls in ("generated", "test", "lockfile", "prose"):
            continue
        w_lines = fe.w_added + fe.w_deleted
        blast_count, blast_names = 0, []
        content = ""
        dupes = {}
        skip_symbols = []
        if cls in ("contract", "entry", "core", "leaf") and path.endswith((".ts", ".tsx", ".java", ".kt")) and not union:
            content = read_content(path, head_rev, repo)
            new_symbols = declared_symbols(path, content)
            if not fe.status.startswith("A"):
                old_path = fe.old_path or path
                new_symbols -= declared_symbols(old_path, read_content(old_path, rng.base, repo))
            budget = MAX_DUPE_SYMBOLS - dupe_checked
            unchecked_dupes += max(0, len(new_symbols) - budget)
            to_check = sorted(new_symbols)[: max(0, budget)]
            dupe_checked += len(to_check)
            dupes, conv, errs = possible_duplicates(path, to_check, changed_paths, head_rev, repo)
            convention_names += conv
            dupe_errors += errs
            skip_symbols = conv

        if cls == "deleted":
            old_rev = rng.base or f"{rng.commits_note[1][0]}^"
            content = read_content(path, old_rev, repo)
            blast_count, blast_names, suppressed = blast_radius(
                path, content, changed_paths, repo
            )
            blast_suppressed += suppressed
            if blast_count:
                cls = "deleted-referenced"
        elif cls in ("contract", "entry", "core"):
            if not content:
                content = read_content(path, head_rev, repo)
            blast_count, blast_names, suppressed = blast_radius(
                path, content, changed_paths, repo, skip_symbols=skip_symbols
            )
            blast_suppressed += suppressed

        flag, flag_reason = weight_flag(fe, rng.base, rng.head, repo)
        rows.append({
            "path": path,
            "cls": cls,
            "w": w_lines,
            "tests": attachments.get(path, []),
            "unchanged_test": unchanged_test.get(path),
            "blast_count": blast_count,
            "blast_names": blast_names,
            "flag": flag,
            "flag_reason": flag_reason,
            "subtree": subtree_of(path),
            "shared": is_shared(path),
            "exit": exit_hint(path, content),
            "dupes": dupes,
        })

    for path in orphans:
        fe = files_by_path[path]
        rows.append({
            "path": path,
            "cls": "orphan-test",
            "w": fe.w_added + fe.w_deleted,
            "tests": [],
            "unchanged_test": None,
            "blast_count": 0,
            "blast_names": [],
            "flag": None,
            "flag_reason": None,
            "subtree": subtree_of(path),
            "shared": False,
            "exit": None,
            "dupes": {},
        })

    decorate_rows_with_graph(rows, files_by_path, head_rev, repo, rng)
    rows = understanding_walk(rows)
    commits = commits_in_range(rng)
    label = " ".join(args.targets) if args.targets else "(default range)"
    commit_str = f"{len(commits)} commit(s)" if commits else "uncommitted only"
    if rng.head is None and commits:
        commit_str += " + uncommitted"

    print(
        f"# Review order — {label} · {commit_str} · {len(files)} files in range "
        f"→ {len(rows)} code paths to read (markdown omitted)\n"
    )
    print("**Range:** " + " · ".join(rng.note) + "\n")
    print("**Intent:** _(orchestrator: §0b — code diff only)_\n")
    print(
        "**Commit message check:** _(orchestrator: §0c — verify message claims against §0b inferred; "
        "one-way; see intent-alignment.md)_\n"
    )
    if commits:
        print("**Commits in range (§0c commit-message packet — not §0b):**")
        for subject in commits[:10]:
            print(f"- {subject}")
        if len(commits) > 10:
            print(f"- … {len(commits) - 10} more")
        print()

    entries_found = [f"`{r['path']}`" for r in rows if r["cls"] == "entry"]
    exits_found = [f"`{r['path']}` ({r['exit']})" for r in rows if r.get("exit")]
    flow = " → ".join(
        part
        for part in (
            ", ".join(entries_found) if entries_found else "_entry not detected_",
            ", ".join(exits_found) if exits_found else "_exit not detected_",
        )
    )
    print(f"**Flow:** {flow}\n")
    print("| # | File (+test) | How it fits | Check | Code intent | Δ |")
    print("|---|---|---|---|---|---|")

    last_idx = None
    for i, r in enumerate(rows, 1):
        tests = " + " + ", ".join(f"`{os.path.basename(t)}`" for t in r["tests"]) if r["tests"] else ""
        print(
            f"| {i} | `{r['path']}`{tests} | {fits_hint(r)} | {check_hint(r)} "
            f"| _(§0b subagent)_ | {r['w']} |"
        )
        if r["cls"] in ("contract", "entry", "core", "leaf", "deleted-referenced", "anomaly"):
            last_idx = i
    print()

    if last_idx and last_idx < len(rows):
        below = defaultdict(int)
        for r in rows[last_idx:]:
            below[r["cls"]] += 1
        summary = ", ".join(f"{n} {c}" for c, n in sorted(below.items()))
        print(f"**Stop after {last_idx}** — the rest is {summary} (heuristic; confirm).")
    elif rows:
        print("**No stop line** — behaviour-classified rows run to the end.")
    print()

    unplaced = []
    for err in dupe_errors:
        unplaced.append(
            f"The duplicate-name check could not finish ({err}) — run it again, because a failed check is not a clean result."
        )
    for p, fe in files_by_path.items():
        if fe.file_class == "lockfile":
            pkg = os.path.join(os.path.dirname(p), "package.json")
            if pkg not in changed_paths and os.path.basename(p) == "package-lock.json":
                unplaced.append(
                    f"A lockfile changed and its package manifest did not — check whether the locked versions still match the manifest (`{p}`)."
                )
    if unplaced:
        print("**Flags with no row:** " + " · ".join(unplaced))
        print()

    skipped = []
    if prose_count:
        skipped.append(f"{prose_count} markdown/prose (`.md`/`.mdx`/`.mdc` — out of code-intent scope)")
    if generated_count:
        skipped.append(f"{generated_count} generated/build output")
    for p, fe in files_by_path.items():
        if fe.file_class == "lockfile":
            skipped.append(f"`{p}` (lockfile — verify manifest versions)")
    if union:
        skipped.append("duplicate-name check skipped for non-contiguous commit union")
    if unchecked_dupes:
        skipped.append(f"duplicate-name check: {unchecked_dupes} symbol(s) past budget of {MAX_DUPE_SYMBOLS}")
    if convention_names:
        skipped.append(f"{len(convention_names)} conventional name(s) (3+ decls) not flagged")
    if blast_suppressed:
        skipped.append(
            f"{blast_suppressed} name match(es) in {BLAST_SUPPRESS_AT}+ files not flagged — a hint would send you through too many files"
        )
    print("**Skipped:** " + (" · ".join(skipped) if skipped else "none"))


if __name__ == "__main__":
    main()

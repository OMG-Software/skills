import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "skill" / "bug-hunter"


def load(name):
    path = SKILL / "scripts" / (name + ".py")
    if not path.is_file():
        raise RuntimeError(f"Missing installed skill helper: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_GIT_LOCATION_VARS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
                      "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_PREFIX", "GIT_NAMESPACE")


def isolate_git(test, template_parent):
    """Isolate Git from developer config, templates and repository variables for the rest of the test.

    Stays active through inventory.collect, which invokes git itself; patch.dict restores the environment.
    """
    template = Path(template_parent) / "empty-git-template"
    template.mkdir()
    patcher = patch.dict(os.environ, {
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_COUNT": "0",
        "GIT_CONFIG_PARAMETERS": "",
        "GIT_TEMPLATE_DIR": str(template),
    })
    patcher.start()
    test.addCleanup(patcher.stop)
    # A git hook running this suite sets these to the enclosing repository, which would win over -C.
    for name in _GIT_LOCATION_VARS:
        os.environ.pop(name, None)


class RoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = load("inventory")

    def test_all_references_exist(self):
        for name in set(self.inventory.LANG) | set(self.inventory.NAMES):
            self.assertTrue((SKILL / "references/languages" / (name + ".md")).is_file(), name)
        for name in self.inventory.DOMAINS:
            self.assertTrue((SKILL / "references/domains" / (name + ".md")).is_file(), name)

    def test_multilanguage_and_domain(self):
        route = self.inventory.route
        self.assertEqual(route("migrations/001.py")["languages"], ["python", "sql"])
        self.assertIn("storage-migrations", route("migrations/001.py")["domains"])
        self.assertIn("infrastructure", route(".github/workflows/build.yml")["languages"])
        self.assertIn("identity-crypto-privacy", route("src/auth/token.rs")["domains"])
        self.assertEqual(route("vendor/lib.c")["category"], "vendor-candidate")
        self.assertEqual(route("generated/lib.c")["category"], "generated-candidate")
        self.assertEqual(route("src/unknown.xyz")["languages"], [])

    def test_compound_vendor_directories(self):
        route = self.inventory.route
        for path in ("node_modules/pkg/index.js", "third-party/lib.c", "src/third_party/x.c", "web/vendor/a.js"):
            with self.subTest(path=path):
                self.assertEqual(route(path)["category"], "vendor-candidate")
        self.assertEqual(route("src/vendors.py")["category"], "first-party")

    def test_infrastructure_directories(self):
        route = self.inventory.route
        for path in ("deploy/production.yaml", "charts/app/values.yaml", "manifests/svc.yaml",
                     "ops/kubernetes/svc.yaml", "base/kustomize/patch.yaml", ".github/actions/x/action.yml"):
            with self.subTest(path=path):
                self.assertIn("infrastructure", route(path)["languages"])
                self.assertIn("operations-dependencies", route(path)["domains"])
        self.assertNotIn("infrastructure", route("src/components/charts/Bar.tsx")["languages"])


class FilesystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = load("inventory")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        isolate_git(self, tmp.name)

    def test_non_git_and_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "a.py").write_text("pass")
            (root / "sub").mkdir()
            (root / "sub/file.txt").write_text("hello")
            (root / "link").symlink_to(root / "sub", target_is_directory=True)
            result = self.inventory.collect(root)
            self.assertEqual({f["path"]: f["kind"] for f in result["files"]},
                             {"a.py": "regular", "sub/file.txt": "regular", "link": "symlink"})
            self.assertFalse(result["snapshot"]["atomic"])

    def test_ancestor_symlink_not_followed(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "real").mkdir()
            (root / "real/file").write_text("x")
            (root / "link").symlink_to(root / "real", target_is_directory=True)
            self.assertEqual(self.inventory.path_entry(root, "link/file")["kind"], "symlink-ancestor")


@unittest.skipUnless(shutil.which("git"), "Git unavailable")
class GitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = load("inventory")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        isolate_git(self, tmp.name)
        self.root = Path(tmp.name) / "repo"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.hooksPath", str(self.root / "nonexistent-hooks"))
        (self.root / "old.py").write_text("old")
        (self.root / "remove.py").write_text("old")
        (self.root / ".gitignore").write_text("ignored\n")
        self.git("add", ".")
        self.git("commit", "-qm", "initial")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args])

    def test_whole_working_tree_not_diff(self):
        (self.root / "added.rs").write_text("new")
        (self.root / "ignored").write_text("ignored")
        (self.root / "staged.go").write_text("staged")
        self.git("add", "staged.go")
        (self.root / "remove.py").unlink()
        result = self.inventory.collect(self.root)
        files = {f["path"]: f for f in result["files"]}
        self.assertIn("old.py", files)
        self.assertIn("added.rs", files)
        self.assertIn("staged.go", files)
        self.assertNotIn("ignored", files)
        self.assertEqual(files["remove.py"]["kind"], "missing-or-unreadable")
        self.assertEqual(result["snapshot"]["kind"], "working-tree")

    def test_pinned_commit_ignores_local_changes(self):
        (self.root / "old.py").unlink()
        (self.root / "new.py").write_text("new")
        files = {f["path"]: f for f in self.inventory.collect(self.root, "HEAD")["files"]}
        self.assertIn("old.py", files)
        self.assertNotIn("new.py", files)
        self.assertEqual(files["old.py"]["kind"], "regular")
        self.assertEqual(files["old.py"]["object"], self.git("rev-parse", "HEAD:old.py").decode().strip())

    def test_odd_filenames(self):
        name = "space\tline\nfile.py"
        (self.root / name).write_text("x")
        self.assertIn(name, {f["path"] for f in self.inventory.collect(self.root)["files"]})

    def test_submodule_classification(self):
        sha = self.git("rev-parse", "HEAD").decode().strip()
        self.git("update-index", "--add", "--cacheinfo", "160000," + sha + ",nested")
        self.assertEqual({f["path"]: f["kind"] for f in self.inventory.collect(self.root)["files"]}["nested"], "submodule")

    def test_staged_symlink_replaced_with_regular(self):
        p = self.root / "link"
        p.symlink_to("old.py")
        self.git("add", "link")
        p.unlink()
        p.write_text("new")
        self.assertEqual({f["path"]: f["kind"] for f in self.inventory.collect(self.root)["files"]}["link"], "regular")

    def test_inherited_git_dir_ignored(self):
        other = self.root.parent / "other"
        other.mkdir()
        subprocess.check_output(["git", "-C", str(other), "init", "-q"])
        (other / "elsewhere.py").write_text("x")
        subprocess.check_output(["git", "-C", str(other), "add", "elsewhere.py"])
        with patch.dict(os.environ, {"GIT_DIR": str(other / ".git")}):
            files = {f["path"] for f in self.inventory.collect(self.root)["files"]}
        self.assertIn("old.py", files)
        self.assertNotIn("elsewhere.py", files)

    def test_output_inside_target_rejected(self):
        script = SKILL / "scripts" / "inventory.py"
        for output in (self.root / "inventory.json", self.root / "sub" / ".." / "inventory.json"):
            with self.subTest(output=output):
                r = subprocess.run([sys.executable, str(script), "--root", str(self.root), "--output", str(output)],
                                   capture_output=True, text=True, timeout=30)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("outside the target", r.stderr)
                self.assertFalse((self.root / "inventory.json").exists())

    def test_subdirectory_rejected(self):
        sub = self.root / "sub"
        sub.mkdir()
        with self.assertRaises(ValueError):
            self.inventory.collect(sub)


class CoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.coverage = load("check_coverage")

    def setUp(self):
        self.inv = {"snapshot": {"commit": "abc"}, "files": [{"path": "a.py", "kind": "regular"}], "errors": []}
        self.ledger = {"snapshot": {"commit": "abc"},
                       "files": [{"path": "a.py", "component": "core", "status": "inspected", "reason": "All local paths read"}],
                       "obligations": [{"id": "core:COR", "kind": "category", "status": "complete", "evidence": "Boundary cases checked"}]}

    def check(self):
        return self.coverage.check(self.inv, self.ledger)

    def test_closed(self):
        self.assertTrue(self.check()["mechanically_closed"])

    def test_partial_file(self):
        self.ledger["files"][0]["status"] = "partial"
        self.assertFalse(self.check()["mechanically_closed"])

    def test_missing_file(self):
        self.ledger["files"] = []
        self.assertIn("missing ledger path: a.py", self.check()["errors"])

    def test_duplicate_file(self):
        self.ledger["files"] *= 2
        self.assertIn("duplicate ledger path: a.py", self.check()["errors"])

    def test_unknown_file(self):
        self.ledger["files"][0]["path"] = "b.py"
        self.assertIn("unknown ledger path: b.py", self.check()["errors"])

    def test_snapshot_mismatch(self):
        self.ledger["snapshot"] = {"commit": "def"}
        self.assertIn("snapshot mismatch", self.check()["errors"])

    def test_blocked_obligation(self):
        self.ledger["obligations"][0]["status"] = "blocked"
        self.assertFalse(self.check()["mechanically_closed"])

    def test_no_obligations(self):
        self.ledger["obligations"] = []
        self.assertIn("no investigation obligations", self.check()["errors"])

    def test_unreadable_file(self):
        self.inv["files"][0]["kind"] = "symlink"
        self.assertFalse(self.check()["mechanically_closed"])

    def test_inventory_errors(self):
        self.inv["errors"] = ["read failed"]
        self.assertFalse(self.check()["mechanically_closed"])

    def test_missing_evidence(self):
        self.ledger["obligations"][0]["evidence"] = ""
        self.assertFalse(self.check()["mechanically_closed"])

    def test_duplicate_obligation(self):
        self.ledger["obligations"] *= 2
        self.assertFalse(self.check()["mechanically_closed"])


if __name__ == "__main__":
    unittest.main()

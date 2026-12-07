"""Focused tests for offline installation without touching real harness folders."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

MODULE = Path(__file__).resolve().parents[1] / "tools" / "install.py"
SPEC = importlib.util.spec_from_file_location("atlas_installer", MODULE)
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source" / installer.SKILL_NAME
        (self.source / "references").mkdir(parents=True)
        (self.source / "assets" / "images" / "nested").mkdir(parents=True)
        (self.source / "scripts").mkdir()
        (self.source / "SKILL.md").write_text(
            "---\nname: dexotic-design-atlas\ndescription: Test fixture.\n---\nBody.\n"
        )
        (self.source / "assets/images/nested/test.png").write_bytes(bytes(range(256)))
        (self.source / "scripts/example.py").write_text("print('example')\n")
        self.catalog = {"references": [{"id": "example", "local_path": "assets/images/nested/test.png"}]}
        self.write_catalog()

    def write_catalog(self):
        (self.source / "references/catalog.json").write_text(json.dumps(self.catalog))

    def targets(self, **kwargs):
        options = dict(scope="user", project_dir=self.root / "project", user_home=self.root / "user", environment={})
        options.update(kwargs)
        return installer.resolve_targets(installer.AGENTS, **options)

    def test_native_user_paths_and_environment_overrides(self):
        user = self.root / "user"
        suffix = installer.SKILL_NAME
        self.assertEqual(self.targets(), [
            user / ".claude/skills" / suffix,
            user / ".agents/skills" / suffix,
            user / ".config/opencode/skills" / suffix,
            user / ".hermes/skills" / suffix,
        ])
        configured = self.targets(environment={
            "CLAUDE_CONFIG_DIR": str(self.root / "claude-profile"),
            "XDG_CONFIG_HOME": str(self.root / "config-profile"),
            "HERMES_HOME": str(self.root / "hermes-profile"),
        })
        self.assertEqual(configured[0], self.root / "claude-profile/skills" / suffix)
        self.assertEqual(configured[2], self.root / "config-profile/opencode/skills" / suffix)
        self.assertEqual(configured[3], self.root / "hermes-profile/skills" / suffix)
        self.assertEqual(self.targets(environment={"CLAUDE_CONFIG_DIR": " ", "XDG_CONFIG_HOME": "", "HERMES_HOME": "\t"}), self.targets())

    def test_project_paths_ignore_personal_overrides(self):
        target = self.root / "project"
        paths = self.targets(scope="project", environment={"HERMES_HOME": str(self.root / "other")})
        self.assertEqual(paths, [target / d / "skills" / installer.SKILL_NAME for d in [".claude", ".agents", ".opencode", ".hermes"]])

    def test_full_folder_is_copied_and_dry_run_writes_nothing(self):
        destination = self.root / "destination" / installer.SKILL_NAME
        result = installer.install(self.source, [destination], dry_run=True)
        self.assertEqual(result["status"], "dry-run")
        self.assertFalse(destination.parent.exists())
        result = installer.install(self.source, [destination])
        self.assertEqual(result["images"], 1)
        for source_file in self.source.rglob("*"):
            if source_file.is_file():
                self.assertEqual(source_file.read_bytes(), (destination / source_file.relative_to(self.source)).read_bytes())

    def test_remote_installer_does_not_copy_images(self):
        import hashlib
        image = self.source / "assets/images/example.png"
        image.write_bytes(b"test")
        self.catalog["references"][0] = {"id": "example", "local_path": "assets/images/example.png",
                                        "downloaded_image_url": "https://i.pinimg.com/example.png",
                                        "byte_size": 4, "sha256": hashlib.sha256(b"test").hexdigest()}
        self.write_catalog()
        (self.source / "references/asset-sources.json").write_text('{"mode":"remote-on-demand"}')
        destination = self.root / "dest" / installer.SKILL_NAME
        result = installer.install(self.source, [destination])
        self.assertEqual(result["images"], 0)
        self.assertEqual(result["remote_references"], 1)
        self.assertFalse((destination / "assets/images").exists())
        image.unlink()
        self.assertEqual(installer.validate_source(self.source)["images"], 0)

    def test_preflight_collision_prevents_every_install(self):
        first = self.root / "first" / installer.SKILL_NAME
        second = self.root / "second" / installer.SKILL_NAME
        second.mkdir(parents=True)
        (second / "my-changes.txt").write_text("keep")
        with self.assertRaisesRegex(installer.InstallError, "already exists"):
            installer.install(self.source, [first, second])
        self.assertFalse(first.parent.exists())
        self.assertEqual((second / "my-changes.txt").read_text(), "keep")

    def test_containment_wrong_name_and_catalog_escape_are_rejected(self):
        nested = self.source / "nested" / installer.SKILL_NAME
        with self.assertRaisesRegex(installer.InstallError, "contain each other"):
            installer.install(self.source, [nested])
        with self.assertRaisesRegex(installer.InstallError, "must be named"):
            installer.install(self.source, [self.root / "wrong-name"])
        self.catalog["references"][0]["local_path"] = "../outside.png"
        self.write_catalog()
        with self.assertRaisesRegex(installer.InstallError, "Unsafe catalog path"):
            installer.install(self.source, [self.root / "destination" / installer.SKILL_NAME])

    def test_missing_asset_and_wrong_skill_name_are_rejected(self):
        (self.source / "assets/images/nested/test.png").unlink()
        with self.assertRaisesRegex(installer.InstallError, "Missing or unsafe"):
            installer.validate_source(self.source)
        (self.source / "SKILL.md").write_text("---\nname: wrong-skill\n---\n")
        with self.assertRaisesRegex(installer.InstallError, "must declare name"):
            installer.validate_source(self.source)


if __name__ == "__main__":
    unittest.main()

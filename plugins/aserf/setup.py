"""Build only: copy approved normative resources into wheel from their sole source."""
from pathlib import Path
import shutil
from setuptools import setup
from setuptools.command.build_py import build_py

class ResourcesBuild(build_py):
    def run(self):
        super().run()
        root = Path(__file__).resolve().parent
        dest = Path(self.build_lib)/"aserf"/"_resources"
        for sub in ("schemas/v1", "contracts/v1"):
            output=dest/sub
            output.mkdir(parents=True, exist_ok=True)
            for source in sorted((root/sub).glob("*.json")):
                shutil.copyfile(source, output/source.name)
        for source in sorted((root/"skills").glob("*/**/*")):
            if source.is_file() and source.name in ("skill.json","SKILL.md","synthetic.json"):
                target=dest/source.relative_to(root);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)

setup(cmdclass={"build_py": ResourcesBuild})

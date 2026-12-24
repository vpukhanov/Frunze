"""Build and verify the local Apple Silicon player from a clean copy of Frunze."""
import argparse
import hashlib
import plistlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1] / 'Unity' / 'Frunze'


def run(*command):
    subprocess.run(command, check=True)


def build(stage):
    project = stage / 'Frunze'
    for item in ['Assets', 'Packages', 'ProjectSettings']:
        shutil.copytree(PROJECT / item, project / item,
                        ignore=shutil.ignore_patterns('.DS_Store', '._*'))
    app = stage / 'Frunze.app'
    run('unity', 'build', project, '--target', 'StandaloneOSX', '--output', app,
        '--non-interactive', '--no-tail', '--timeout', '2400')
    # Build diagnostics are local. They do not belong inside the app seal.
    report = app / 'unity-build.provenance.json'
    if report.is_file():
        report.rename(stage / report.name)
    with (app / 'Contents/Info.plist').open('rb') as f:
        info = plistlib.load(f)
    binary = app / 'Contents/MacOS' / info['CFBundleExecutable']
    run('lipo', binary, '-verify_arch', 'arm64')
    # The local identity is ad hoc. No keychain or distribution account is needed.
    run('codesign', '--force', '--deep', '--sign', '-', '--timestamp=none', app)
    run('codesign', '--verify', '--deep', '--strict', app)
    return app, info['CFBundleShortVersionString']


def package(app, out):
    archive = app.parent / 'Frunze Mac.zip'
    run('ditto', '-c', '-k', '--keepParent', '--norsrc', '--noextattr', app, archive)
    expanded = app.parent / 'extracted'
    run('ditto', '-x', '-k', archive, expanded)
    run('codesign', '--verify', '--deep', '--strict', expanded / app.name)
    run('diff', '-qr', app, expanded / app.name)
    # File providers may attach FinderInfo to bundles under Documents.
    # Seal and verify the clean archive before moving it there.
    out.mkdir(parents=True, exist_ok=True)
    run('ditto', '--norsrc', '--noextattr', app, out / app.name)
    run('codesign', '--verify', '--deep', out / app.name)
    shutil.copyfile(archive, out / archive.name)
    digest = hashlib.sha256()
    with (out / archive.name).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(block)
    print('ZIP SHA-256', digest.hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='New or empty output directory')
    args = parser.parse_args()
    if sys.platform != 'darwin':
        parser.error('Run on macOS with the Unity Editor and Apple command line tools installed.')
    out = args.out.resolve()
    if out == PROJECT or PROJECT in out.parents:
        parser.error('Choose an output directory outside the Unity project.')
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error('Choose a new or empty output directory.')
    with tempfile.TemporaryDirectory(prefix='frunze-mac-') as scratch:
        app, version = build(Path(scratch))
        package(app, out)
    print('Frunze', version, 'is ready at', out / 'Frunze.app')


if __name__ == '__main__':
    main()

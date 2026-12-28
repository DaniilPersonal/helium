# Copyright 2026 The Helium Authors
# You can use, redistribute, and/or modify this source code under
# the terms of the GPL-3.0 license that can be found in the LICENSE file.
"""Tests for pgo_profile.py"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pgo_profile

sys.path.pop(0)

PROFILE = b'profile data'
COMPRESSED = subprocess.run(['zstd', '-q'], input=PROFILE, capture_output=True, check=True).stdout


def run(monkeypatch, output, entries, require):
    """Runs the CLI against a fake server, and returns its exit code"""

    def fetch(url, **_):
        if entries is None:
            raise OSError('offline')
        return json.dumps(entries).encode() if url.endswith('index.json') else COMPRESSED

    monkeypatch.setattr(pgo_profile, 'fetch', fetch)
    argv = ['pgo_profile.py', '--id', 'windows-x86_64', '-o', str(output)]
    monkeypatch.setattr(sys, 'argv', argv + ['--require'] * require)
    return pgo_profile.main()


def entry(version=pgo_profile.CHROMIUM_VERSION, sha256=None):
    """Returns an index entry"""
    return {
        'version': version,
        'sha256': sha256 or hashlib.sha256(COMPRESSED).hexdigest(),
        'file': 'helium.profdata.zst'
    }


def test_writes_verified_profile_of_the_same_branch(monkeypatch, tmp_path):
    """A profile of another patch version is accepted"""
    parts = pgo_profile.CHROMIUM_VERSION.split('.')
    other_patch = '.'.join(parts[:3] + [str(int(parts[3]) + 5)])
    output = tmp_path / 'helium.profdata'
    assert run(monkeypatch, output, [entry(other_patch)], True) == 0
    assert output.read_bytes() == PROFILE


@pytest.mark.parametrize('entries', [None, [], [entry('1.0.1.0')], [entry(sha256='0' * 64)]],
                         ids=['offline', 'empty', 'other branch', 'bad checksum'])
@pytest.mark.parametrize('require', [False, True])
def test_without_valid_profile(monkeypatch, tmp_path, entries, require):
    """No file is left behind, and only --require makes it an error"""
    output = tmp_path / 'helium.profdata'
    output.write_bytes(b'stale')
    assert run(monkeypatch, output, entries, require) == int(require)
    assert not list(tmp_path.iterdir())

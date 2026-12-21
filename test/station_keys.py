#!/usr/bin/env python3
"""Offline checks for LOST station keys (PF4/PF5/PF6)."""
import subprocess, tempfile
from pathlib import Path
source = (Path(__file__).resolve().parents[1] / 'native/Sources/main.swift').read_text()
keys = source[source.index('enum StationKey:'):source.index('final class StationApp:')]
with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
    tmp = Path(tmp)
    swift = tmp / 'keys.swift'
    swift.write_text('import Foundation\nimport Carbon\nimport SystemConfiguration\n' + keys + '''
let path = "/Users/exrectormini/LOST/LOST.app"
precondition(StationKey.enabled(host:"Mac-mini-AK", bundle:path))
precondition(!StationKey.enabled(host:"MacBook", bundle:path))
precondition(!StationKey.enabled(host:"Mac-mini-AK", bundle:"/tmp/LOST.app"))
precondition(StationKey.mute.code == UInt32(kVK_F3))
precondition(StationKey.panel.code == UInt32(kVK_F4))
precondition(StationKey.call.code == UInt32(kVK_F5))
precondition(StationKey.desktop.code == UInt32(kVK_F6))
var filter = StationKeyFilter()
for key in StationKey.allCases {
    precondition(filter.accept(key, down:true, now:1))
    precondition(!filter.accept(key, down:true, now:2))
    precondition(!filter.accept(key, down:false, now:2.1))
    precondition(filter.accept(key, down:true, now:2.2))
    precondition(!filter.accept(key, down:false, now:2.3))
    precondition(filter.accept(key, down:true, now:2.8))
}
''')
    subprocess.run(['swift', str(swift)], check=True)
    print('keys OK')

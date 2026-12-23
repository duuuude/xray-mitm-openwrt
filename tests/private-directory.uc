// Append to the RPC module in place of its final return inside a disposable OpenWrt image.
import { stat } from 'fs';

for (let kind in [ 'rpc', 'plan' ]) {
	let first = privateDirectory(kind);
	let second = privateDirectory(kind);
	assert(first && second && first != second);
	for (let path in [ first, second ]) {
		let info = stat(path);
		assert(index(path, '/tmp/xray-mitm-' + kind + '.') == 0);
		assert(info.type == 'directory' && info.uid == 0 && (info.mode & 0777) == 0700);
		assert(rmdir(path));
	}
}
assert(privateDirectory('invalid') == null);
print('Private directory checks passed\n');

"""Makes models/split.*.bin from the MIT-licensed 6-part Demucs model.
Takes the STFT and inverse STFT out of the graph (js/split-worker.js does them with an FFT), runs attention one head at a time (less memory, same answer),
stores weights as 16-bit floats, and cuts the file into pieces small enough to host.
Source: https://huggingface.co/kramp/htdemucs-6s-webgpu-onnx  (htdemucs_6s.onnx)
Needs: onnx, numpy.   Run: python3 tools/slim_demucs.py htdemucs_6s.onnx models/"""
import glob, os, sys
import numpy as np, onnx
from onnx import helper as H, numpy_helper as NH, TensorProto as T
src, out = sys.argv[1], sys.argv[2]
tmp = src + '.cut.onnx'
SPEC, FREQ, TIME = '/Reshape_2_output_0', '/Add_3_output_0', '/Add_4_output_0'
onnx.utils.extract_model(src, tmp, ['mix', SPEC], [FREQ, TIME], check_model=False)
m = onnx.load(tmp); g = m.graph
for n in g.node:
    for l in (n.input, n.output):
        for i, v in enumerate(l):
            l[i] = {SPEC: 'spec', FREQ: 'freq', TIME: 'time'}.get(v, v)
del g.input[:], g.output[:], g.value_info[:]
F = T.FLOAT
g.input.extend([H.make_tensor_value_info('mix', F, [1, 2, 343980]), H.make_tensor_value_info('spec', F, [1, 4, 2048, 336])])
g.output.extend([H.make_tensor_value_info('freq', F, [1, 6, 4, 2048, 336]), H.make_tensor_value_info('time', F, [1, 6, 2, 343980])])
casts = []; keep = []
for t in g.initializer:
    a = NH.to_array(t)
    if a.dtype == np.float32 and a.size > 256:
        for ax in range(a.ndim):  # a folded embedding is the same along time: let it broadcast
            if a.shape[ax] > 1 and a.ndim == 4 and a.shape[0] == 1 and np.array_equal(a, np.broadcast_to(np.take(a, [0], ax), a.shape)): a = np.take(a, [0], ax)
        h = a.astype(np.float16)
        assert np.isfinite(h).all()
        keep.append(NH.from_array(h, t.name + '_h')); casts.append(H.make_node('Cast', [t.name + '_h'], [t.name], to=F))
    else: keep.append(t)
del g.initializer[:]; g.initializer.extend(keep)
nodes = casts + list(g.node); del g.node[:]; g.node.extend(nodes)
# attention: one head at a time instead of all eight, same answer for a fraction of the memory
use = {}
for n in g.node:
    for x in n.input: use.setdefault(x, []).append(n)
made = {o: n for n in g.node for o in n.output}; new = []; gone = set()
for n in g.node:
    if n.op_type != 'Softmax': continue
    a, b = made[n.input[0]], use[n.output[0]]
    assert a.op_type == 'MatMul' and len(b) == 1 and b[0].op_type == 'MatMul' and len(use[a.output[0]]) == 1
    b = b[0]; q, k, v, o = a.input[0], a.input[1], b.input[1], b.output[0]; H8 = range(8); part = lambda z: [f'{o}.{z}{i}' for i in H8]
    grp = [H.make_node('Split', [z], part(t), axis=0) for z, t in ((q, 'q'), (k, 'k'), (v, 'v'))]
    for i in H8: grp += [H.make_node('MatMul', [part('q')[i], part('k')[i]], [part('m')[i]]), H.make_node('Softmax', [part('m')[i]], [part('s')[i]], axis=-1), H.make_node('MatMul', [part('s')[i], part('v')[i]], [part('o')[i]])]
    grp.append(H.make_node('Concat', part('o'), [o], axis=0)); new.append((b.name, grp)); gone |= {a.name, n.name}
swap = dict(new); nodes = []
for n in g.node: nodes += [] if n.name in gone else swap.get(n.name, [n])
del g.node[:]; g.node.extend(nodes); print(len(new), 'attention blocks')
b = m.SerializeToString(); os.remove(tmp)
for f in glob.glob(os.path.join(out, 'split.*.bin')): os.remove(f)
S = 24 << 20
for i in range(0, len(b), S): open(os.path.join(out, f'split.{i // S}.bin'), 'wb').write(b[i:i + S])
print(len(b), 'bytes in', -(-len(b) // S), 'pieces')

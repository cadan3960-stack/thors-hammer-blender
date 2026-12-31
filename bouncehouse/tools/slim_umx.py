"""Rebuilds models/lite.*.bin, the small splitter used on phones: Open-Unmix UMX-HQ (MIT), stored in 8 bits.
   pip install onnx onnxruntime ; python slim_umx.py <folder with drums.onnx bass.onnx vocals.onnx> <models folder>
   The three files are model.onnx from huggingface.co/MixDirective/open-unmix-umxhq-{drums,bass,vocals}-onnx """
import os, sys, tempfile
import numpy as np, onnx, onnxruntime as ort
from onnxruntime.quantization import quantize_dynamic, QuantType
src, out = sys.argv[1:3]
for i, n in enumerate(['drums', 'bass', 'vocals']):
    a, t, o = os.path.join(src, n + '.onnx'), os.path.join(tempfile.mkdtemp(), 'q.onnx'), os.path.join(out, f'lite.{i}.bin')
    quantize_dynamic(a, t, weight_type=QuantType.QInt8, op_types_to_quantize=['MatMul', 'LSTM'])
    m = onnx.load(t); del m.metadata_props[:]
    for x in m.graph.node: x.doc_string = ''; del x.metadata_props[:]
    b = m.SerializeToString(); open(o, 'wb').write(b)
    x = (np.abs(np.random.default_rng(0).normal(size=(1, 2, 2049, 200))) * np.linspace(8, .05, 2049)[None, None, :, None]).astype('f4')
    p, q = (ort.InferenceSession(z).run(None, {'magnitude': x})[0] for z in (a, b))
    print(n, len(b), 'bytes, error', round(10 * np.log10(((p - q) ** 2).sum() / (p ** 2).sum()), 1), 'dB', sorted({x.op_type for x in m.graph.node}))

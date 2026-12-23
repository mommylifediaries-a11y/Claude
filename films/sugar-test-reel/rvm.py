"""Robust Video Matting (free, MIT/GPL-3 model by PeterL1n, ~/tools/rvm): a steady person matte with clean hair, frame after
frame. Her note 23 Dec: things placed behind people flickered through Gagan's hair and her shirt with the old U2-Net mask."""
import numpy as np, cv2, os
_S = {}
MODEL = os.path.expanduser('~/tools/rvm/rvm_mobilenetv3_fp32.onnx')
def matte(img, t, model=MODEL, ds=.375):
    """img BGR uint8 (H, W, 3), fed in time order; returns (H, W, 1) float alpha. A jump in t restarts the memory (warmed up on the frame)."""
    import onnxruntime as ort
    if model not in _S:
        so = ort.SessionOptions(); so.intra_op_num_threads = 2
        _S[model] = {'sess': ort.InferenceSession(model, so, providers=['CPUExecutionProvider']), 't': None, 'r': None}
    st = _S[model]; sess = st['sess']
    if st['t'] == t and st.get('last') is not None: return st['last']   # asked twice for the same frame
    x = (img[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None]
    def run(r):
        o = sess.run(None, {'src': x, 'r1i': r[0], 'r2i': r[1], 'r3i': r[2], 'r4i': r[3], 'downsample_ratio': np.float32([ds])})
        return o[1], o[2:]
    if st['t'] is None or not (0 < t - st['t'] < .1):
        r = [np.zeros((1, 1, 1, 1), np.float32)] * 4
        for _ in range(6): _, r = run(r)       # warm the memory up on this frame
        st['r'] = r
    pha, st['r'] = run(st['r']); st['t'] = t
    st['last'] = pha[0, 0][..., None].astype(np.float32); return st['last']

"""brotli का छोटा रूप: node के zlib से (pip बंद है)"""
import subprocess
MODE_GENERIC, MODE_TEXT, MODE_FONT = 0, 1, 2
class error(Exception): pass
def _n(js, b):
    r = subprocess.run(["node", "-e", "const z=require('zlib'),c=[];process.stdin.on('data',d=>c.push(d)).on('end',()=>process.stdout.write(" + js + "))"], input=b, capture_output=True)
    if r.returncode: raise error(r.stderr.decode()[-300:])
    return r.stdout
def decompress(b, *a, **k): return _n("z.brotliDecompressSync(Buffer.concat(c))", bytes(b))
def compress(b, mode=0, quality=11, lgwin=22, lgblock=0): return _n("z.brotliCompressSync(Buffer.concat(c),{params:{[z.constants.BROTLI_PARAM_QUALITY]:%d,[z.constants.BROTLI_PARAM_MODE]:%d}})" % (quality, mode), bytes(b))

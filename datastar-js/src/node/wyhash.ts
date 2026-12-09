// Bun.hash on Node: Bun.hash(data) is Zig's std.hash.Wyhash (final v4) with seed 0, so the ETags the
// app derives from it (page-cache.ts, static-assets.ts) are the same on both runtimes.

const M64 = (1n << 64n) - 1n;
const S0 = 0xa0761d6478bd642fn;
const S1 = 0xe7037ed1a0b428dbn;
const S2 = 0x8ebc6af09c88c6e3n;
const S3 = 0x589965cc75374cc3n;

function mix(a: bigint, b: bigint): bigint {
  const x = a * b;
  return (x & M64) ^ (x >> 64n);
}

export function wyhash(input: Uint8Array, seed = 0n): bigint {
  const view = new DataView(input.buffer, input.byteOffset, input.byteLength);
  const u64 = (i: number) => view.getBigUint64(i, true);
  const u32 = (i: number) => BigInt(view.getUint32(i, true));
  const len = input.length;
  let s0 = seed ^ mix(seed ^ S0, S1);
  let a: bigint;
  let b: bigint;
  if (len <= 16) {
    if (len >= 4) {
      const end = len - 4;
      const quarter = (len >> 3) << 2;
      a = (u32(0) << 32n) | u32(quarter);
      b = (u32(end) << 32n) | u32(end - quarter);
    } else if (len > 0) {
      a = BigInt((input[0]! << 16) | (input[len >> 1]! << 8) | input[len - 1]!);
      b = 0n;
    } else {
      a = 0n;
      b = 0n;
    }
  } else {
    let i = 0;
    if (len >= 48) {
      let s1 = s0;
      let s2 = s0;
      for (; i + 48 < len; i += 48) {
        s0 = mix(u64(i) ^ S1, u64(i + 8) ^ s0);
        s1 = mix(u64(i + 16) ^ S2, u64(i + 24) ^ s1);
        s2 = mix(u64(i + 32) ^ S3, u64(i + 40) ^ s2);
      }
      s0 ^= s1 ^ s2;
    }
    for (; i + 16 < len; i += 16) s0 = mix(u64(i) ^ S1, u64(i + 8) ^ s0);
    a = u64(len - 16);
    b = u64(len - 8);
  }
  const x = (a ^ S1) * (b ^ s0);
  return mix((x & M64) ^ S0 ^ BigInt(len), (x >> 64n) ^ S1);
}

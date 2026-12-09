// The Bun APIs the app calls, on Node (installed by register.ts before any app module loads), with
// Bun's results where a caller can see them:
// - Bun.hash: wyhash, so ETags match Bun's.
// - Bun.escapeHTML: @kitajs/html escapes with it when a global Bun exists, so pages match Bun's.
// - Bun.password: bcrypt with Bun's SHA-512 pre-hash above 72 bytes, so hashes verify on both.
// - Bun.file, Bun.write, Bun.Image (sharp): image serving and the original-image mirror.
// - CompressionStream: Bun's "brotli" and "zstd" formats and its { level } option, which Node's
//   ignores (src/lib/compress.ts asks for brotli level 4; Node would compress at 11).
import { createHash, randomBytes } from "node:crypto";
import { createReadStream, statSync } from "node:fs";
import { copyFile, mkdir, readFile, stat, writeFile } from "node:fs/promises";
import { dirname } from "node:path";
import { Duplex, Readable } from "node:stream";
import { constants, createBrotliCompress, createGzip, createZstdCompress } from "node:zlib";
import { wyhash } from "./wyhash";

const utf8 = new TextEncoder();

function bytesOf(data: string | ArrayBufferView | ArrayBuffer): Uint8Array {
  if (typeof data === "string") return utf8.encode(data);
  if (data instanceof ArrayBuffer) return new Uint8Array(data);
  return new Uint8Array(data.buffer, data.byteOffset, data.byteLength);
}

const HTML_ESCAPES: Record<string, string> = {
  "&": "&amp;",
  "<": "&lt;",
  ">": "&gt;",
  '"': "&quot;",
  "'": "&#x27;",
};

function escapeHTML(value: unknown): string {
  const text = String(value);
  return /[&<>"']/.test(text) ? text.replace(/[&<>"']/g, (c) => HTML_ESCAPES[c]!) : text;
}

/** Bun hashes passwords longer than bcrypt's 72 bytes with SHA-512 first. */
function bcryptKey(password: string | ArrayBufferView): Uint8Array {
  const bytes = bytesOf(password);
  return bytes.length > 72 ? createHash("sha512").update(bytes).digest() : bytes;
}

const password = {
  async hash(
    password: string | ArrayBufferView,
    options: { algorithm: string; cost?: number },
  ): Promise<string> {
    if (options?.algorithm !== "bcrypt") throw new Error("Bun.password on Node: bcrypt only");
    const { bcrypt } = await import("hash-wasm");
    const hash = await bcrypt({
      password: bcryptKey(password),
      salt: randomBytes(16),
      costFactor: options.cost ?? 10,
      outputType: "encoded",
    });
    return hash.replace(/^\$2a\$/, "$2b$"); // same algorithm; Bun writes $2b$
  },
  async verify(password: string | ArrayBufferView, hash: string): Promise<boolean> {
    if (!/^\$2[aby]\$/.test(hash)) throw new Error("Bun.password on Node: bcrypt only");
    const { bcryptVerify } = await import("hash-wasm");
    return bcryptVerify({ password: bcryptKey(password), hash });
  },
};

/** Bun.file: a lazy Blob over a path; a Response streams it. */
class NodeBunFile extends Blob {
  readonly path: string;

  constructor(path: string) {
    super([]);
    this.path = path;
  }

  override get size(): number {
    try {
      return statSync(this.path).size;
    } catch {
      return 0;
    }
  }

  async exists(): Promise<boolean> {
    try {
      return (await stat(this.path)).isFile();
    } catch {
      return false;
    }
  }

  override stream() {
    return Readable.toWeb(createReadStream(this.path)) as unknown as ReturnType<Blob["stream"]>;
  }

  override async bytes() {
    return new Uint8Array(await readFile(this.path));
  }

  override async arrayBuffer() {
    return (await this.bytes()).buffer;
  }

  override async text() {
    return readFile(this.path, "utf8");
  }
}

async function write(dest: string, data: NodeBunFile | ArrayBufferView | string): Promise<number> {
  await mkdir(dirname(dest), { recursive: true });
  if (data instanceof NodeBunFile) {
    await copyFile(data.path, dest);
    return data.size;
  }
  const bytes = bytesOf(data);
  await writeFile(dest, bytes);
  return bytes.byteLength;
}

/** Bun.Image, the calls src/lib/image-transform.ts makes, on sharp (loaded on first use). */
class NodeImage {
  readonly #input: NodeBunFile | ArrayBufferView;
  readonly #maxPixels?: number;
  #resize?: [number, number, { fit?: "inside"; withoutEnlargement?: boolean }];
  #webp?: { quality?: number };

  constructor(input: NodeBunFile | ArrayBufferView, options?: { maxPixels?: number }) {
    this.#input = input;
    this.#maxPixels = options?.maxPixels;
  }

  resize(width: number, height: number, options: { fit?: "inside"; withoutEnlargement?: boolean }) {
    this.#resize = [width, height, options];
    return this;
  }

  webp(options: { quality?: number }) {
    this.#webp = options;
    return this;
  }

  async bytes(): Promise<Uint8Array> {
    const { default: sharp } = await import("sharp");
    const input = this.#input instanceof NodeBunFile ? this.#input.path : bytesOf(this.#input);
    let image = sharp(input, { limitInputPixels: this.#maxPixels ?? true });
    if (this.#resize) image = image.resize(...this.#resize);
    if (this.#webp) image = image.webp(this.#webp);
    return new Uint8Array(await image.toBuffer());
  }
}

const compressors: Record<string, (level?: number) => Duplex> = {
  brotli: (level) =>
    createBrotliCompress(
      level === undefined ? {} : { params: { [constants.BROTLI_PARAM_QUALITY]: level } },
    ),
  gzip: (level) => createGzip(level === undefined ? {} : { level }),
  zstd: (level) =>
    createZstdCompress(
      level === undefined ? {} : { params: { [constants.ZSTD_c_compressionLevel]: level } },
    ),
};

const NodeCompressionStream = globalThis.CompressionStream;

/** A readable/writable pair, as CompressionStream is: zlib's stream for Bun's formats. */
class BunCompressionStream {
  readonly readable: ReadableStream<Uint8Array>;
  readonly writable: WritableStream<BufferSource>;

  constructor(format: string, options?: { level?: number }) {
    const compressor = compressors[format];
    const pair = compressor
      ? Duplex.toWeb(compressor(options?.level))
      : new NodeCompressionStream(format as CompressionFormat);
    this.readable = pair.readable as ReadableStream<Uint8Array>;
    this.writable = pair.writable as WritableStream<BufferSource>;
  }
}

Object.assign(globalThis, {
  Bun: {
    hash: (data: string | ArrayBufferView | ArrayBuffer, seed: number | bigint = 0) =>
      wyhash(bytesOf(data), BigInt(seed)),
    escapeHTML,
    password,
    file: (path: string) => new NodeBunFile(path),
    write,
    Image: NodeImage,
  },
  CompressionStream: BunCompressionStream,
});

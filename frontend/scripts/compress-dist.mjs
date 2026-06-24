import { brotliCompress, gzip } from 'node:zlib'
import { promisify } from 'node:util'
import { readdir, readFile, writeFile } from 'node:fs/promises'
import { join, extname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { constants } from 'node:zlib'

const brotli = promisify(brotliCompress)
const gzipAsync = promisify(gzip)
const distDir = fileURLToPath(new URL('../dist/static/', import.meta.url))
const compressibleExtensions = new Set(['.css', '.html', '.js', '.json', '.map', '.svg', '.txt'])

async function walk(dir) {
  const entries = await readdir(dir, { withFileTypes: true })
  const files = await Promise.all(entries.map(async (entry) => {
    const fullPath = join(dir, entry.name)
    return entry.isDirectory() ? walk(fullPath) : fullPath
  }))
  return files.flat()
}

const files = (await walk(distDir)).filter((file) => compressibleExtensions.has(extname(file)))

await Promise.all(files.flatMap(async (file) => {
  const source = await readFile(file)
  return [
    writeFile(`${file}.br`, await brotli(source, {
      params: {
        [constants.BROTLI_PARAM_QUALITY]: 11,
      },
    })),
    writeFile(`${file}.gz`, await gzipAsync(source, { level: 9 })),
  ]
}))

console.log(`Compressed ${files.length} static assets`)

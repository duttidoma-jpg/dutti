// Safari запрашивает MP4 частями. Проверяем оба адреса с теми же файлами.
const http = require('node:http');
const fs = require('node:fs');
const types = {html:'text/html; charset=utf-8', js:'text/javascript', mp4:'video/mp4', jpg:'image/jpeg'};
http.createServer((req, res) => {
  const path = new URL(req.url, 'http://localhost').pathname;
  const file = path.replace(/^\/(dutti\/)?/, '') || 'index.html';
  if (file === 'favicon.ico') return res.writeHead(204).end();
  if (!/^(index\.html|content\.js|media\/((fly|dim|lit)\.mp4|(out|far)\.jpg))$/.test(file))
    return res.writeHead(404).end();
  const size = fs.statSync(file).size;
  const range = /^bytes=(\d+)-(\d*)$/.exec(req.headers.range);
  const start = range ? Number(range[1]) : 0;
  const end = range?.[2] ? Math.min(Number(range[2]), size-1) : size-1;
  if (start > end) return res.writeHead(416, {'Content-Range': 'bytes */'+size}).end();
  if (range) res.setHeader('Content-Range', `bytes ${start}-${end}/${size}`);
  res.writeHead(range ? 206 : 200, {
    'Accept-Ranges': 'bytes', 'Content-Length': end-start+1,
    'Content-Type': types[file.split('.').pop()]
  });
  fs.createReadStream(file, {start,end}).pipe(res);
}).listen(4173,'127.0.0.1');

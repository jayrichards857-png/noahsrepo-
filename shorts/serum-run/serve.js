// Tiny static file server for the render page.
const http = require('http'), fs = require('fs'), path = require('path');
const types = {'.html':'text/html','.js':'text/javascript','.json':'application/json','.woff2':'font/woff2','.mp3':'audio/mpeg','.png':'image/png'};
module.exports = (root, port) => new Promise(res => {
  const srv = http.createServer((req, r) => {
    const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
    fs.readFile(p, (e, data) => { if (e) { r.writeHead(404); return r.end(); }
      r.writeHead(200, {'Content-Type': types[path.extname(p)] || 'application/octet-stream'}); r.end(data); });
  }).listen(port, () => res(srv));
});

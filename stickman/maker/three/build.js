// Puts the 3D code and three.js into one file for the browser. three's font reader imports opentype.js from a website; here it comes from npm.
const path = require('path');
module.exports = (entry, outfile) => require('esbuild').build({
  entryPoints: [entry], bundle: true, format: 'iife', outfile, logLevel: 'error',
  plugins: [{ name: 'opentype', setup: b => b.onResolve({ filter: /cdn\.jsdelivr\.net.*opentype/ }, () => ({ path: path.join(__dirname, 'node_modules/opentype.js/dist/opentype.module.js') })) }],
});

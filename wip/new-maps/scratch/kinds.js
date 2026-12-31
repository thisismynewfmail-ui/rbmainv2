var fs=require('fs'),vm=require('vm');
global.window=global;
['gl.js','geometry.js','shapes.js'].forEach(function(f){vm.runInThisContext(fs.readFileSync(process.argv[2]+'/static/js/engine/'+f,'utf8'),{filename:f});});
var m=Geometry.build();
Object.keys(m).forEach(function(k){var p=m[k].positions,lo=[9,9,9],hi=[-9,-9,-9];for(var i=0;i<p.length;i+=3)for(var j=0;j<3;j++){lo[j]=Math.min(lo[j],p[i+j]);hi[j]=Math.max(hi[j],p[i+j]);}
console.log(k, 'tris',m[k].indices.length/3,'lo',lo.map(v=>v.toFixed(2)).join(','),'hi',hi.map(v=>v.toFixed(2)).join(','), global.Shapes&&Shapes.native&&Shapes.native[k]?'native '+JSON.stringify(Shapes.native[k]):'');});

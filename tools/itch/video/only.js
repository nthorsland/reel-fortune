// run setup shot 0 quickly then only listed shots
const all=require('/tmp/cap/shots_g.js');const keep=process.env.KEEP.split(',');
module.exports=[Object.assign({},all[0],{dur:1/30,cam:null}),...all.filter(s=>keep.includes(s.name))];

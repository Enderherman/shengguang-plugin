const mf=require('mineflayer'),fs=require('fs');const S=ms=>new Promise(r=>setTimeout(r,ms));const say=c=>fs.appendFileSync(process.env.HOME+'/t/s/ty/in',c+'\n');
const T=JSON.parse(process.argv[2]);const name='LouTi';
(async()=>{const b=mf.createBot({host:'127.0.0.1',port:25660,username:name,version:'26.1'});b.on('kicked',r=>console.log('kick',JSON.stringify(r).slice(0,300)));
await new Promise(r=>b.once('spawn',r));await S(2500);say('gamemode survival '+name);
for(const t of T){const p=()=>b.entity.position;say(`minecraft:tp ${name} ${t.from.join(' ')}`);await S(3000);console.log('##',t.n,'从',p().toString());
 for(const[x,z,y]of t.path){const V=p().constructor;let ok=false,t0=Date.now();b.setControlState('forward',true);
  while(Date.now()-t0<(t.ms||6000)){await b.lookAt(new V(x,p().y+1.6,z),true);if(Math.hypot(p().x-x,p().z-z)<.25){ok=true;break}await S(40)}
  b.clearControlStates();await S(400);console.log(ok?'  到':'  卡住',x,z,'->',p().x.toFixed(2),p().y.toFixed(2),p().z.toFixed(2),Math.abs(p().y-y)<.3?'高度对':'高度不对，应为 '+y)}}
b.quit();setTimeout(()=>process.exit(),300)})();

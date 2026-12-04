export function pageForPath(path,base='/'){
 const prefix=base.replace(/\/+$/,'')+'/';
 const relative=(path.startsWith(prefix)?path.slice(prefix.length):path===prefix.slice(0,-1)?'':path.replace(/^\/+/,''));
 const clean=relative.replace(/(?:^|\/)index\.html$/,'').replace(/^\/+|\/+$/g,'');
 return clean==='register'||clean==='verify'?clean:'home';
}
export function readDraft(serialized,initial,now=Date.now()){
 const obj=JSON.parse(serialized||'null');
 if(!obj||typeof obj!=='object'||!Number.isFinite(obj.time)||obj.time>now||now-obj.time>=7200000||!obj.data||typeof obj.data!=='object'||Array.isArray(obj.data))return null;
 const data={...initial};
 for(const [key,value] of Object.entries(initial)){
  const saved=obj.data[key];
  if(typeof value==='boolean')data[key]=false;
  else if(Array.isArray(value))data[key]=Array.isArray(saved)?saved.filter(v=>typeof v==='string').slice(0,30):[];
  else if(typeof saved==='string')data[key]=saved;
 }
 const step=Number.isInteger(obj.step)?Math.min(3,Math.max(0,obj.step)):0;
 const id=typeof obj.id==='string'&&/^[a-f0-9]{32}$/i.test(obj.id.replace(/-/g,''))?obj.id:undefined;
 return {data,step,save:true,id};
}
export function validRegistryRecord(r){return !!r&&typeof r==='object'&&['pending','confirmed'].includes(r.status)&&typeof r.receipt==='string'&&/^SH-[A-F0-9]{12}$/.test(r.receipt)&&typeof r.submitted==='string'&&Number.isFinite(Date.parse(r.submitted))&&typeof r.pdf_hash==='string'&&/^[a-f0-9]{64}$/.test(r.pdf_hash);}

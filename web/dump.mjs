import {routes,leads,ties,ZB,ZLOW} from './cables.js'; import fs from 'fs';
const o={leads:leads()}; for(const [n,z] of [['tall',ZB],['low',ZLOW]])for(const b of ['','server','all','server-short','all-short','server-g','all-g','server-short-g','all-short-g','bundle-g','bundle-short-g'])o[n+b]=routes(z,b);
o.ties=Object.fromEntries([['old',['','server','all','server-short','all-short']],['new',['','server','all','bundle','server-short','all-short','bundle-short']]].flatMap(([n,l])=>l.map(k=>[n+k,ties(k,n=='new')])));
fs.writeFileSync('web/routes.json',JSON.stringify(o));

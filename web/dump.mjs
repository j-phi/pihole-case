import {routes,leads,ZB,ZLOW} from './cables.js'; import fs from 'fs';
const o={leads:leads()}; for(const [n,z] of [['tall',ZB],['low',ZLOW]])for(const b of ['','server','all'])o[n+b]=routes(z,b);
fs.writeFileSync('web/routes.json',JSON.stringify(o));

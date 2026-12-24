import {routes,leads,ZB,ZLOW} from './cables.js'; import fs from 'fs';
fs.writeFileSync('web/routes.json',JSON.stringify({tall:routes(ZB),low:routes(ZLOW),leads:leads()}));

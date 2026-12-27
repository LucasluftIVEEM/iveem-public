// O painel usa textos próprios. Extrai apenas o conteúdo necessário ao seletor de idioma.
const fs=require('node:fs');
global.window={};
require('../../assets/iveem-native-i18n.js');
const names=['IVEEM_NATIVE_NOTICES','IVEEM_LANGUAGE_CONTROL_COPY','IVEEM_HYBRID_NOTICES'];
fs.writeFileSync("ciencia/controle.js",names.map(k=>'window.'+k+'='+JSON.stringify(window[k])+';').join('\n')+'\n');

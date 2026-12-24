// Only the browser bundle supplies the table. Layout and world exporters
// import the same modules in Node and keep their original place identifiers.
const table=typeof __FRUNZE_PLACES__==='undefined'?{}:__FRUNZE_PLACES__
const other={'School No. 21':'Школа № 21','Yandex':'Яндекс',
             'Flight':'Полёт','Walk':'Пешком','Fly to pin':'К метке по воздуху'}
export function placeLabel(name) {
 if(!name)return ''
 const address=name.replace(/ \/ (?=\d)/g,' к')
 return table[address]||table[address.replace(' к',' k')]||other[name]||name
}
export const decimal=(n,digits)=>n.toFixed(digits).replace('.',',')

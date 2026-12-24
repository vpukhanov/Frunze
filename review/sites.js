// The way IDs match the installed Unity anchors. Views and their real-world
// sources are shared with the gallery in tools/architecture/review/views.js.
const sites = [
  [99779099, "Frunze 45", "Роза ветров", "roza vestibule counter45 pharmacy lower2 upper45 rooftop45"],
  [94511643, "Frunze 47", "Avenue tower", "tower47 loggias entry47"],
  [95867670, "Frunze 49", "Apartments", "block49 balcony49 door49"],
  [95867655, "Frunze 49 к2", "Shop corner", "ozon parcel49 wing49 long49"],
  [94511646, "Frunze 51", "Avenue frontage", "south51 tiles entry51"],
  [95867646, "Frunze 51 к2", "Brick apartments", "masonry"],
  [95867668, "Frunze 51 к3", "Courtyard", "court"],
  [118481774, "Frunze 51 к4", "Tyre workshop", "tyres tyres6 tyrewall washer"],
  [95867660, "Frunze 53", "Shops and apartments", "avenue entry pickup deck lift"],
  [95867619, "Frunze · ТП-848", "Transformer station", "utilities"],
  [95867635, "Frunze · Service shed", "Service yard", "workyard utilities"],
  [938592047, "Frunze · South kiosk", "Market frontage", "counter kiosks"],
  [938592048, "Frunze · Middle kiosk", "Market frontage", "roller kiosks"],
  [938592049, "Frunze · North kiosk", "Market frontage", "lowstall kiosks"],
  [894952980, "Frunze 56В", "ПиццаФабрика", "restaurant pizzanorth seating dining kitchen"],
  [1495438872, "Frunze 56Г", "Clinic and florist", "clinicview petals label brickwork cooling"],
  [481261831, "Frunze 56Д", "Лента", "doors tram lockers merchandise sign racks"],
  [364446968, "Frunze 56И", "Service bays", "four reception"],
  [94511642, "Ilyinskaya 30", "Apartment courtyard", "balconies gable"],
  [103101946, "Ilyinskaya 19", "Street frontage", "parapet"],
  [109972592, "Ilyinsky Lane 21", "Apartments", "lane21 laneentry"],
  [95867627, "Ilyinsky Lane 25", "Parcel centre", "lane25 packages pickuproof"],
  [169317900, "Leskova 21", "Apartment tower", "tall21 base21"],
  [95867597, "Leskova 23 · West", "Shorter wing", "west23 street23"],
  [95867575, "Leskova 23 · East", "Longer wing", "east23 entry23"],
  [920041902, "Leskova · Construction", "Unfinished block", "building skeleton eastfront eastport worksfence mast hut"],
  [95867592, "Leskova · ТП-849", "Transformer station", "tp849"],
  [95867617, "Leskova · Service shed", "Long outbuilding", "longroom"],
  [432077750, "Leskova 23A", "Wildberries", "shop23a services"],
  [95867673, "Lebedevskaya 24", "Apartment block", "flat24 entry24"],
  [109830384, "Lebedevskaya · ГРП-68", "Gas regulator", "utility68"],
  [95867595, "Lebedevskaya 26", "Kindergarten 99", "garden99 class99"],
  [95867666, "Lebedevskaya 26 · Annex", "Service wing", "wing99"],
  [95867607, "Yaroslavskaya 33А", "Шинко", "shinko yard bay shinkoin"],
  [95867625, "Dunayka · Pump station", "Round service building", "pump"]
]

// These five meshes come directly from the main survey catalog.
export const platformSites = [
  [169317857, "Frunze 43/30", "ТЦ Лес", "lescentre lesdoors"],
  [95867642, "Frunze 45А", "Камелия", "flowers ramp45"],
  [94511645, "Leskova 28", "Four stair towers", "les28 lifts28"],
  [94687310, "Frunze 41", "Three stepped sections", "rose41 crown41"],
  [837349635, "Frunze 54Б", "Волга парк", "volga54 end54"]
]

export const byWay = new Map(sites.concat(platformSites).map(([id,name,detail,views])=>
  [id,{id,name,detail,views:views.split(' ')}]))
